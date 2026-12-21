"""p09: pages 81-90 (0-based 80..89)
 - imlo: -dien -> -diyen (butun betlarda bir xil), kopolimerlanish -> sopolimerlanish (87), 1932-yilda (89),
   1,2-uglerod -> 1,2-diyen (81)
 - kimyo: Vagner tenglamasi 4[O] -> 2[O] (86)
 - dizayn: jadval baseline (82), ramkadan chiqqan formulalar (86, 90) kichraytirildi
Skipped: 83 (orphan equation), 84 (orphan label) -- pagination.
"""
import re
import pymupdf

FRAME = (0.0, 0.8, 1.0)


# ----------------------------------------------------------------------------- helpers
def _font(L, name):
    ff = L.fontfile(name)
    return ff, pymupdf.Font(fontfile=ff)


def _fn(ff):
    import os
    return 'F' + os.path.basename(ff).replace('.otf', '').replace('-', '')


def _col(c):
    return ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)


def _mode_bg(src, rect):
    """most common colour in rect (background) of the frozen original page"""
    pm = src.get_pixmap(dpi=144, clip=pymupdf.Rect(rect))
    cnt = {}
    n = pm.width * pm.height
    s = pm.samples
    nc = pm.n
    for i in range(0, n * nc, nc):
        k = (s[i], s[i + 1], s[i + 2])
        cnt[k] = cnt.get(k, 0) + 1
    k = max(cnt, key=cnt.get)
    return tuple(v / 255 for v in k)


def _tokens(line):
    toks = []
    cur = None
    prev = None
    for sp in line['spans']:
        for ch in sp['chars']:
            if ch['c'] == ' ':
                cur = None
                prev = None
                continue
            b = ch['bbox']
            if cur is None or (prev is not None and b[0] - prev > 1.2):
                cur = dict(text='', x0=b[0], x1=b[2], font=sp['font'], size=sp['size'],
                           color=sp['color'], oy=ch['origin'][1], fonts=set())
                toks.append(cur)
            cur['text'] += ch['c']
            cur['x1'] = b[2]
            cur['fonts'].add((sp['font'], round(sp['size'], 1)))
            prev = b[2]
    return toks


def _yellow_box(src, rect):
    for dr in src.get_drawings():
        f = dr.get('fill')
        if f and abs(f[0] - 1) < .01 and abs(f[1] - 1) < .01 and abs(f[2] - 0.4) < .02:
            r = dr['rect']
            if r.height < 25 and r.contains(pymupdf.Rect(rect) + (1, 1, -1, -1)):
                return r
    return None


def reword(doc, L, pno, subs, limit=None):
    """subs(token_text) -> new text or None.  Re-sets tokens whose text changes and shifts the rest of the
    line (justified lines are compressed instead, highlighted labels get a wider box)."""
    page = doc[pno]
    srcdoc = L.orig(doc, pno)
    src = srcdoc[pno]
    raw = src.get_text('rawdict')
    jobs = []
    for b in raw['blocks']:
        for line in b.get('lines', []):
            toks = _tokens(line)
            if not toks:
                continue
            new = [subs(t['text']) for t in toks]
            if not any(n is not None and n != t['text'] for n, t in zip(new, toks)):
                continue
            jobs.append((line, toks, new))
    redacts, covers, inserts, moves, boxes = [], [], [], [], []
    for line, toks, new in jobs:
        lb = pymupdf.Rect(line['bbox'])
        bg = _mode_bg(src, lb + (-1, -1, 1, 1))
        n = len(toks)
        diffs = []
        for t, nt in zip(toks, new):
            if nt is None or nt == t['text']:
                diffs.append(0.0)
                continue
            ff, fo = _font(L, t['font'])
            diffs.append(fo.text_length(nt, t['size']) - fo.text_length(t['text'], t['size']))
        total = sum(diffs)
        single_gray = (n == 1 and toks[0]['color'] == 0x8e8e8e)
        justified = (lb.x1 >= 527 and n >= 6)
        box = _yellow_box(src, lb)
        first = next(i for i, d in enumerate(new) if new[i] is not None and new[i] != toks[i]['text'])
        shifts = []
        cum = 0.0
        gaps = [toks[i + 1]['x0'] - toks[i]['x1'] for i in range(n - 1)]
        compr = [0.0] * n          # cumulative compression before token i
        if justified and abs(total) > 0:
            idx = [i for i in range(first, n - 1) if gaps[i] > 3.0]
            c = total / max(len(idx), 1)
            acc = 0.0
            for i in range(n):
                compr[i] = acc
                if i in idx:
                    acc += c
        for i, t in enumerate(toks):
            s = cum
            if justified and i > first and abs(total) > 0:
                s = cum - compr[i]
            if single_gray:
                s = -diffs[i] / 2
            shifts.append(s)
            cum += diffs[i]
        if box is not None and abs(total) > 0:
            nb = pymupdf.Rect(box.x0, box.y0, box.x1 + total, box.y1)
            boxes.append((box, nb, bg))
        for i, (t, nt) in enumerate(zip(toks, new)):
            changed = nt is not None and nt != t['text']
            rect = pymupdf.Rect(t['x0'] - 0.3, lb.y0 + 0.3, t['x1'] + 0.3, lb.y1 + 2.4)
            if changed:
                redacts.append((rect, bg))
                inserts.append((t, nt, t['x0'] + shifts[i]))
            elif abs(shifts[i]) > 0.05 or (box is not None and abs(total) > 0):
                covers.append((rect, bg))
                moves.append((rect, shifts[i]))
    for r, bg in redacts:
        page.add_redact_annot(r, fill=bg)
    if redacts:
        page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    for old, nb, bg in boxes:
        page.draw_rect(pymupdf.Rect(old.x0 - 0.6, old.y0 - 0.6, nb.x1 + 0.6, old.y1 + 0.6), color=None, fill=(1, 1, 1),
                       width=0, overlay=True)
        page.draw_rect(nb, color=None, fill=(1, 1, 0.4), width=0, radius=0.25, overlay=True)
    for r, bg in covers:
        page.draw_rect(r, color=None, fill=bg, width=0, overlay=True)
    # restore the box fill under moved tokens (cover paints bg over it)
    for old, nb, bg in boxes:
        page.draw_rect(nb, color=None, fill=(1, 1, 0.4), width=0, radius=0.25, overlay=True)
    for r, dx in moves:
        page.show_pdf_page(r + (dx, 0, dx, 0), srcdoc, pno, clip=r, overlay=True)
    for t, nt, x in inserts:
        ff, fo = _font(L, t['font'])
        morph = None
        lim = limit.get(nt) if limit else None
        if lim is not None:
            w = fo.text_length(nt, t['size'])
            if x + w > lim:
                morph = (pymupdf.Point(x, t['oy']), pymupdf.Matrix((lim - x) / w, 1))
        page.insert_text((x, t['oy']), nt, fontname=_fn(ff), fontfile=ff, fontsize=t['size'],
                         color=_col(t['color']), overlay=True, morph=morph)


def fix_digit(doc, L, pno, phrase, old, new):
    """replace a single glyph `old` by `new` in every occurrence of `phrase` (same advance width assumed)"""
    page = doc[pno]
    src = L.orig(doc, pno)[pno]
    items = []
    for b in src.get_text('rawdict')['blocks']:
        for line in b.get('lines', []):
            chars = [(c, sp) for sp in line['spans'] for c in sp['chars']]
            txt = ''.join(c['c'] for c, _ in chars)
            k = txt.find(phrase)
            while k >= 0:
                c, sp = chars[k + phrase.find(old)]
                items.append((c, sp))
                k = txt.find(phrase, k + 1)
    for c, sp in items:
        page.add_redact_annot(pymupdf.Rect(c['bbox']) + (0.1, 0.5, -0.1, -0.5), fill=(1, 1, 1))
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    for c, sp in items:
        ff, fo = _font(L, sp['font'])
        page.insert_text(c['origin'], new, fontname=_fn(ff), fontfile=ff, fontsize=sp['size'],
                         color=_col(sp['color']), overlay=True)


def dien(t):
    if 'dien' in t:
        return t.replace('dien', 'diyen')
    return None


def scale_row(doc, L, pno, rect, s, anchor_x, y_line=None, strip=None):
    """shrink the vector/text row `rect` (current page state) horizontally+vertically by s about its left edge
    anchor_x; frame stroke inside the clip is dropped from the copy and redrawn in the cover zone."""
    page = doc[pno]
    r = pymupdf.Rect(rect)
    snap = pymupdf.open('pdf', doc.tobytes())
    sp = snap[pno]
    # remove frame strokes touching the thin strip from the throw-away copy
    if strip is not None:
        sp.add_redact_annot(pymupdf.Rect(strip))
        sp.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                            graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,
                            text=pymupdf.PDF_REDACT_TEXT_NONE)
    page.draw_rect(r, color=None, fill=(1, 1, 1), width=0, overlay=True)
    w = (r.x1 - anchor_x) * s
    h = r.height * s
    ty = r.y0 + (r.height - h) / 2
    tr = pymupdf.Rect(anchor_x, ty, anchor_x + w, ty + h)
    # note: clip starts at anchor_x
    page.show_pdf_page(tr, snap, pno, clip=pymupdf.Rect(anchor_x, r.y0, r.x1, r.y1), overlay=True)
    # redraw the right frame stroke across the cover zone
    page.draw_line((544.3, r.y0), (544.3, r.y1), color=FRAME, width=0.6, dashes='[3 2] 0', overlay=True)


# ----------------------------------------------------------------------------- patch
def apply(doc, L):
    # ---- 81: "1,2-uglerod: kumulyatsiyalangan" -> "1,2-diyen: kumulyatsiyalangan" (visible layer = lower y0 > 126)
    pg = doc[80]
    for r in pg.search_for('1,2-uglerod: kumulyatsiyalangan'):
        if r.y0 < 126 or r.y0 > 130:
            continue
        ff, fo = _font(L, 'LMRoman10-Regular')
        size = 10.91
        old = '1,2-uglerod: kumulyatsiyalangan'
        new = '1,2-diyen: kumulyatsiyalangan'
        cx = (r.x0 + r.x1) / 2
        w = fo.text_length(new, size)
        pg.add_redact_annot(pymupdf.Rect(r.x0 - 0.5, r.y0 - 0.3, r.x1 + 0.5, r.y1 + 0.3), fill=(1, 1, 1))
        pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
        pg.insert_text((cx - w / 2, 135.8), new, fontname=_fn(ff), fontfile=ff, fontsize=size, color=(0, 0, 0),
                       overlay=True)

    # ---- 90: "Sopolimerlanish" yorlig'ida eski 'K' harfining qoldig'i
    doc[89].draw_rect(pymupdf.Rect(76.4, 189.5, 77.8, 201.0), color=None, fill=(1, 1, 0.4), width=0, overlay=True)

    # ---- 89: "Sis- va trans-poliizopren" yorlig'ida eski harf qoldig'i
    doc[88].draw_rect(pymupdf.Rect(76.1, 76.2, 77.4, 87.8), color=None, fill=(1, 1, 0.4), width=0, overlay=True)

    # ---- 82: sikloalkenlar baseline (was 1.3pt lower than the rest of the row)
    pg = doc[81]
    L.rt(pg, 'sikloalkenlar', 'sikloalkenlar', occ=1, dy=-1.3, bg=(1, 1, 1))

    # ---- 86: Vagner (tenglashtirish): 4 [O] -> 2 [O]  (ikkala tenglama)
    pg = doc[85]
    fix_digit(doc, L, 85, '4 [O]', '4', '2')

    # ---- 83: CH2-CH2-OH: bog' chizig'i (–) ustki indeks bo'lib turardi -> asl baseline'ga
    pg = doc[82]
    pg.add_redact_annot(pymupdf.Rect(240.4, 150.0, 245.9, 158.2), fill=(1, 1, 1))
    pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    ff, fo = _font(L, 'LMRoman12-Regular')
    pg.insert_text((240.6, 161.8), '\u2013', fontname=_fn(ff), fontfile=ff, fontsize=11.5, color=(0, 0, 0),
                   overlay=True)

    # ---- spelling: -dien -> -diyen on pages 82..90 (+ 87 kopolimerlanish, 89 1932-yilda)
    def subs_default(t):
        return dien(t)

    def subs87(t):
        if t == 'Kopolimerlanish:':
            return 'Sopolimerlanish:'
        return dien(t)

    def subs89(t):
        if t == '1932-yil':
            return '1932-yilda'
        return dien(t)

    for pno in range(81, 90):
        fn = {86: subs87, 88: subs89}.get(pno, subs_default)
        reword(doc, L, pno, fn, limit={'(butadiyen-stirol)': 162.6, '(butadiyen-nitril)': 162.6} if pno == 88 else None)

    # ---- 82: jadvaldagi 'y' tushuvchi chizig'ining qoldig'i (ko'chirilgan so'z ostida)
    doc[81].draw_rect(pymupdf.Rect(342.4, 205.6, 344.4, 206.9), color=None, fill=(1, 1, 1), width=0, overlay=True)

    # ---- frame overflow rows
    # 86: Vagner tenglamasi (butadien) mahsuloti ramka chizig'iga tegib turardi
    scale_row(doc, L, 85, (66.0, 506.0, 548.0, 546.5), 0.955, 66.0, strip=(543.2, 600, 545.6, 610))
    # 90: SKS mahsuloti ramkadan chiqib ketgan
    scale_row(doc, L, 89, (66.0, 207.0, 562.0, 246.5), 0.94, 66.0, strip=(543.2, 300, 545.6, 310))
