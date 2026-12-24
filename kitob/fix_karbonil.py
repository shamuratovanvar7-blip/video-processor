"""XIII bob: C=O qutblanishi rasmi qo'shiladi, etanal va aseton gidrogenlanishi muallif namunasidagi
uslubda (strelkalar, ajratib ko'rsatilgan guruhlar) qayta chiziladi.
usage: python3 fix_karbonil.py IN.pdf OUT.pdf"""
import os, sys, copy, tempfile, subprocess
import numpy as np
import pymupdf
import reflow2 as R
import reflow_2qism as Q
import fix_uglevod as F

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST, END = 33, 42                     # XIII bob betlari (0-asosli)
SIDES = (56.7, 553.2)                   # toq indeksli betdagi ramka yon chiziqlari
SCALE = tuple(map(float, os.environ.get('SC', '0.9,0.9,0.82').split(',')))              # aldegid, keton, qutblanish rasmlari
KEEP = float(os.environ.get("KP", "7"))  # blok ichidagi oq bandlar kengligi
PAD = 6                                 # rasm ustida va ostidagi oq joy (bet shu yerdan bo'linishi mumkin)
# (rasm, asl bet, olib tashlanadigan [sa, sb] yoki qo'yiladigan joy)
PLACE = [(2, 37, 383.0, 383.0), (0, 37, 497.0, 546.0), (1, 41, 157.0, 209.0)]


def figures(src):
    """oxiriga bitta bet: uchta rasm ramka yon chiziqlari bilan; qaytaradi {rasm: (y0, y1)}"""
    out = tempfile.mkdtemp()
    subprocess.run(['xelatex', '-interaction=batchmode', '-halt-on-error', '-output-directory', out,
                    os.path.join(HERE, 'qosh', 'karbonil.tex')], check=True, stdout=subprocess.DEVNULL)
    fig = pymupdf.open(os.path.join(out, 'karbonil.pdf'))
    assert len(src) % 2 == 1
    pg = src.new_page(width=R.W if hasattr(R, 'W') else 595.28, height=841.89)
    bands, y = {}, 80.0
    for k in range(len(fig)):
        r = fig[k].rect * SCALE[k]
        x = (SIDES[0] + SIDES[1]) / 2 - r.width / 2
        y1 = y + r.height + 2 * PAD
        pg.show_pdf_page(pymupdf.Rect(x, y + PAD, x + r.width, y1 - PAD), fig, k)
        for side in SIDES:
            pg.draw_line((side, y), (side, y1), color=R.CYAN, width=0.6, dashes='[3 2] 0')
        bands[k] = (y, y1)
        y = y1 + 40
    return len(src) - 1, bands


def rows(src, b):
    """jadvalning qator chiziqlari (sarlavha qatoridan keyingilari)"""
    if getattr(b, 'segs', None) and len(b.segs) > 1:
        v0, v1, sp, s0 = b.segs[-1]
    else:
        v0, v1, sp, s0 = b.y0, b.y1, b.pno, b.y0
    pm = src[sp].get_pixmap(dpi=144, clip=pymupdf.Rect(75, s0, 535, s0 + v1 - v0))
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n).astype(int)
    line = ((a[:, :, 0] < 225) & (a[:, :, 2] > 190) & (a[:, :, 1] > 180)).mean(axis=1) > 0.45
    ys = [v0 + y / 2 for y in range(1, len(line)) if line[y] and not line[y - 1]]
    return [(y + 0.4, y + 0.4) for y in ys[1:-1]]


def tighten(b, keep=KEEP):
    """blok ichidagi keng oq bandlar `keep` pt gacha qisqartiriladi (bo'linish nuqtalari saqlanadi)"""
    for p, q in sorted(b.cuts, reverse=True):
        if q - p <= keep + 1:
            continue
        a, c = p + keep / 2, q - keep / 2
        d = c - a
        segs = []
        for v0, v1, sp, s0 in Q.get_segs(b):
            if v0 < a:
                segs.append((v0, min(v1, a), sp, s0))
            if v1 > c:
                u = max(v0, c)
                segs.append((u - d, v1 - d, sp, s0 + u - v0))
        b.segs = segs
        b.cuts = sorted((u - d, v - d) if u >= q else ((u, u + keep) if (u, v) == (p, q) else (u, v))
                        for u, v in b.cuts)
        b.y1 -= d


def splice(b, sp_old, sa, sb, fp, band):
    """blok ichidagi asl betning [sa, sb] bo'lagi o'rniga rasm (band) qo'yiladi"""
    segs = Q.get_segs(b)
    for i, (v0, v1, sp, s0) in enumerate(segs):
        if sp == sp_old and s0 <= sa and sb <= s0 + v1 - v0:
            break
    else:
        return False
    va = v0 + sa - s0
    vb = va + sb - sa
    h = band[1] - band[0]
    d = h - (sb - sa)
    b.segs = (segs[:i] + [(v0, va, sp, s0), (va, va + h, fp, band[0]), (va + h, v1 + d, sp, sb)]
              + [(u + d, v + d, p, s) for u, v, p, s in segs[i + 1:]])
    b.cuts = sorted([(p, q) for p, q in b.cuts if q <= va] + [(p + d, q + d) for p, q in b.cuts if p >= vb]
                    + [(va - 2, va + PAD), (va + h - PAD, va + h + 2)])
    b.y1 += d
    return True


if __name__ == '__main__':
    inp, outp = sys.argv[1], sys.argv[2]
    R.LIM = 781.0
    src = pymupdf.open(inp)
    doc = pymupdf.open(inp)
    fp, bands = figures(src)
    blocks = F.cap_gaps(src, Q.chapter_blocks(src, FIRST + 1, END))
    for x in blocks:
        x.cuts = F.keep_heads(src[x.pno], x)
    blocks = F.glue_titles(src, Q.merge_heads(src, blocks))
    for x in blocks:                      # jadval qatorlari orasidagi chiziqdan ham bo'linishi mumkin
        x.cuts = sorted(set(x.cuts) | set(rows(src, x)))
    for k, p, sa, sb in PLACE:
        assert any(splice(b, p, sa, sb, fp, bands[k]) for b in blocks), (k, p, sa, sb)
    for x in blocks:
        tighten(x)
    found = []
    for gs in (1.0, 0.85, 0.7, 0.55):
        bl = []
        for x in blocks:
            y = copy.copy(x)
            y.gap = x.gap * gs
            bl.append(y)
        for mb in (6.0, 5.0, 4.0, 3.0):
            try:
                found.append((R.layout_pages(bl, Q.TOP, mb), gs, mb))
            except RuntimeError as e:
                print('  ', mb, e)
    print('topildi:', sorted({len(f[0]) for f in found}), [(gs, mb, int(F.fill([p[-1]]))) for p, gs, mb in found if mb in (6.0, 3.0)])
    for j, items in enumerate(found[0][0]):
        print('BET', j + 1, [(next(k for k, x in enumerate(blocks) if (x.pno, x.y0) == (it[0].pno, it[0].y0)), int(it[1]), int(it[2])) for it in items])
    pages, how = F.choose(src, blocks, found, END - FIRST)
    print(END - FIRST, how)
    F.compose(doc, src, FIRST, blocks, pages, 0)
    doc.save(outp, garbage=4, deflate=True, deflate_images=True, deflate_fonts=True, use_objstms=1)
    print('jami', len(doc), os.path.getsize(outp))
