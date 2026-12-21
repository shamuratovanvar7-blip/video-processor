"""Rebuild Organik_kimyo_1-qism_ramka.pdf with the latest chapter files.

usage: assemble_1qism.py BASE.pdf ALKANLAR.pdf SIKLO.pdf ALKENLAR.pdf OUT_STAGE1.pdf

BASE pages 1..12 (Kirish) + the three chapter files + BASE pages from Alkadiyenlar (old 76) on.
Pages are renumbered 1..N.  Where the new page number has the other parity than the page was
laid out for, its header and footer strips are swapped for those of a neighbouring page of the
same chapter (mirror layout: chapter badge / page badge on the other side).  The page-number
badges themselves are drawn by renumber_1qism.py after flatten_forms.py."""
import sys, json
import fitz
import numpy as np

BASE, ALK, SIK, ALE, OUT = sys.argv[1:6]
W, H = 595.28, 841.89
HEAD = fitz.Rect(0, 0, W, 56)
FOOT = fitz.Rect(0, 776, W, H)

base, alk, sik, ale = (fitz.open(f) for f in (BASE, ALK, SIK, ALE))
# (doc, index, page number the page was laid out for)
plan = [(base, i, i + 1) for i in range(12)]
plan += [(alk, i, 13 + i) for i in range(len(alk))]
plan += [(sik, i, 41 + i) for i in range(len(sik))]
plan += [(ale, i, 52 + i) for i in range(len(ale))]
first_rest = 75  # index of old page 76 (V-bob Alkadiyenlar)
plan += [(base, i, i + 1) for i in range(first_rest, len(base))]


def badge_img(doc, i):
    """pixels of the yellow chapter badge in the header (location independent)"""
    pm = doc[i].get_pixmap(clip=fitz.Rect(0, 26, W, 51), dpi=144)
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[:, :, :3].astype(int)
    yel = (a[:, :, 0] > 240) & (a[:, :, 1] > 240) & (a[:, :, 2] < 140)
    cols = np.where(yel.sum(0) > 5)[0]
    if not len(cols):
        return None
    # the badge is the widest yellow run
    runs, s = [], cols[0]
    for p, q in zip(cols, cols[1:]):
        if q != p + 1:
            runs.append((s, p)); s = q
    runs.append((s, cols[-1]))
    s, e = max(runs, key=lambda r: r[1] - r[0])
    return a[:, s:e + 1]


def badge_x(doc, i):
    """x extent (pt) of the yellow chapter badge in the header"""
    pm = doc[i].get_pixmap(clip=fitz.Rect(0, 26, W, 51), dpi=144)
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[:, :, :3].astype(int)
    yel = (a[:, :, 0] > 240) & (a[:, :, 1] > 240) & (a[:, :, 2] < 140)
    cols = np.where(yel.sum(0) > 5)[0]
    return cols.min() / 2 - 1.2, cols.max() / 2 + 1.7


def same_badge(d1, i1, d2, i2):
    a, b = badge_img(d1, i1), badge_img(d2, i2)
    if a is None or b is None:
        return False
    if abs(a.shape[1] - b.shape[1]) > 2:
        return False
    w = min(a.shape[1], b.shape[1])
    return np.abs(a[:, :w] - b[:, :w]).mean() < 6


out = fitz.open()
# insert contiguous runs in one call each, so shared fonts are copied once
k = 0
while k < len(plan):
    doc, i0, _ = plan[k]; m = k
    while m + 1 < len(plan) and plan[m + 1][0] is doc and plan[m + 1][1] == plan[m][1] + 1:
        m += 1
    out.insert_pdf(doc, from_page=i0, to_page=plan[m][1])
    k = m + 1
info = []
for k, (doc, i, old) in enumerate(plan):
    new = k + 1
    flip = (new - old) % 2 == 1
    donor = None
    if flip:
        for j in (i + 1, i - 1):
            if 0 <= j < len(doc) and same_badge(doc, i, doc, j):
                donor = j
                break
        own_badge = donor is None   # single-page chapter: borrow the strips, keep its own badge
        if own_badge:
            donor = i - 1 if i > 0 else i + 1
        pg = out[k]
        for r in (HEAD, FOOT):
            pg.add_redact_annot(r)
        pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=1, text=0)
        for r in (HEAD, FOOT):
            pg.draw_rect(r, color=None, fill=(1, 1, 1), width=0)
            pg.show_pdf_page(r, doc, donor, clip=r)
        if own_badge:
            dx0, dx1 = badge_x(doc, donor); ox0, ox1 = badge_x(doc, i)
            pg.draw_rect(fitz.Rect(dx0, 27.4, dx1, 49.7), color=None, fill=(1, 1, 1), width=0)
            bar = fitz.Rect(0, 29.8, 564.1, 47.3) if new % 2 else fitz.Rect(31.2, 29.8, W, 47.3)
            pg.draw_rect(fitz.Rect(dx0, 29.8, dx1, 47.3) & bar, color=None, fill=(0.082, 0.627, 0.639), width=0)
            nx0 = dx1 - (ox1 - ox0) if new % 2 else dx0
            pg.show_pdf_page(fitz.Rect(nx0, 27.4, nx0 + ox1 - ox0, 49.7), doc, i,
                             clip=fitz.Rect(ox0, 27.4, ox1, 49.7))
    info.append(dict(new=new, old=old, flip=flip, donor=donor))
out.save(OUT, garbage=3, deflate=True)
json.dump(info, open(OUT + '.json', 'w'))
print('pages', len(out), 'flipped', sum(x['flip'] for x in info))
