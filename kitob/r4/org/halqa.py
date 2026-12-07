"""Alkenlar tuzilish formulalarini 'halqa va chiziq' ko'rinishida chizish (uglerod = halqa, bog' = 1/2 chiziq)."""
import fitz
from olib import text, tlen

TEAL = (0x15 / 255, 0xA0 / 255, 0xA3 / 255)
ORNG = (0.87, 0.52, 0.18)
MARN = (0x7B / 255, 0x0D / 255, 0x2A / 255)
NAVY = (0.16, 0.22, 0.36)
RED = (0.80, 0.22, 0.20)
COL = {'CH3': TEAL, 'CH2': MARN, 'CH': ORNG, 'C': ORNG}
PW, PH, LK = 30.0, 13.0, 6.5          # halqa eni, balandligi, tik bog' uzunligi
FS, SS, NS = 7.6, 5.4, 8.2             # yozuv, indeks, raqam o'lchami


def _pill(p, cx, cy, lab):
    c = COL[lab]
    r = fitz.Rect(cx - PW / 2, cy - PH / 2, cx + PW / 2, cy + PH / 2)
    sh = p.new_shape(); sh.draw_rect(r, radius=0.5)
    sh.finish(color=c, fill=(1, 1, 1), width=1.5); sh.commit()
    base, sub = ('CH', lab[2:]) if lab.startswith('CH') else ('C', '')
    w = tlen(base, 'b', FS) + (tlen(sub, 'b', SS) if sub else 0)
    x = cx - w / 2; y = cy + FS * 0.34
    text(p, x, y, base, 'b', FS, c)
    if sub: text(p, x + tlen(base, 'b', FS), y + 1.6, sub, 'b', SS, c)


def _line(p, a, b, col, w=1.4):
    sh = p.new_shape(); sh.draw_line(a, b); sh.finish(color=col, width=w, lineCap=1); sh.commit()


def draw(p, region, chain, bonds, nums, branches=()):
    """region: formula maydoni; branches: [(i, 'up'|'down', [label, ...]), ...]"""
    R = fitz.Rect(region)
    n = len(chain)
    g = min(16.0, (R.width - 14 - n * PW) / max(1, n - 1))
    st = PH + LK
    up = max([len(b[2]) for b in branches if b[1] == 'up'] + [0])
    dn = max([len(b[2]) for b in branches if b[1] == 'down'] + [0])
    top_extra = max(up * st, 10.5)                 # raqamlar yoki yuqori shox
    H = top_extra + PH + dn * st
    y_main = R.y0 + (R.height - H) / 2 + top_extra + PH / 2
    W = n * PW + (n - 1) * g
    xs = [R.x0 + (R.width - W) / 2 + PW / 2 + i * (PW + g) for i in range(n)]
    upset = {b[0] for b in branches if b[1] == 'up'}
    # asosiy bog'lar
    for i, k in enumerate(bonds):
        a, b = xs[i] + PW / 2 + 1.5, xs[i + 1] - PW / 2 - 1.5
        if k == 2:
            _line(p, (a, y_main - 2.0), (b, y_main - 2.0), RED, 1.3)
            _line(p, (a, y_main + 2.0), (b, y_main + 2.0), RED, 1.3)
        else:
            _line(p, (a, y_main), (b, y_main), NAVY, 1.4)
    # shoxlar
    for i, d, labs in branches:
        s = -1 if d == 'up' else 1
        cy = y_main
        for lab in labs:
            ny = cy + s * st
            _line(p, (xs[i], cy + s * (PH / 2 + 1.2)), (xs[i], ny - s * (PH / 2 + 1.2)), NAVY, 1.4)
            _pill(p, xs[i], ny, lab); cy = ny
    for x, lab in zip(xs, chain): _pill(p, x, y_main, lab)
    # raqamlar
    for i, (x, k) in enumerate(zip(xs, nums)):
        s = str(k); w = tlen(s, 'b', NS)
        if i in upset: tx, ty = x - PW / 2 - w - 1.0, y_main - PH / 2 - 1.5
        else: tx, ty = x - w / 2, y_main - PH / 2 - 2.6
        text(p, tx, ty, s, 'b', NS, MARN)


# (pno, karta x0, x1, formula y0, y1, zanjir, bog'lar, raqamlar, shoxlar)
L, R_ = (66.0, 290.5), (305.0, 529.5)
CARDS = [
    (3, *L, 106, None, ['CH2', 'CH2'], [2], [1, 2], []),
    (3, *R_, 106, None, ['CH3', 'CH', 'CH2'], [1, 2], [3, 2, 1], []),
    (3, *L, 228, None, ['CH3', 'CH2', 'CH', 'CH2'], [1, 1, 2], [4, 3, 2, 1], []),
    (3, *R_, 228, None, ['CH3', 'CH', 'CH', 'CH3'], [1, 2, 1], [1, 2, 3, 4], []),
    (3, *L, 350, None, ['CH3', 'C', 'CH2'], [1, 2], [3, 2, 1], [(1, 'down', ['CH3'])]),
    (3, *R_, 350, None, ['CH3', 'CH2', 'CH2', 'CH', 'CH2'], [1, 1, 1, 2], [5, 4, 3, 2, 1], []),
    (3, *L, 472, None, ['CH3', 'CH', 'CH', 'CH2', 'CH3'], [1, 2, 1, 1], [1, 2, 3, 4, 5], []),
    (3, *R_, 472, None, ['CH3', 'CH2', 'C', 'CH2'], [1, 1, 2], [4, 3, 2, 1], [(2, 'down', ['CH3'])]),
    (3, *L, 594, None, ['CH3', 'CH', 'CH', 'CH2'], [1, 1, 2], [4, 3, 2, 1], [(1, 'down', ['CH3'])]),
    (3, *R_, 594, None, ['CH3', 'C', 'CH', 'CH3'], [1, 2, 1], [1, 2, 3, 4], [(1, 'down', ['CH3'])]),
    (4, 185.0, 410.0, 83, None, ['CH3', 'C', 'C', 'CH3'], [1, 2, 1], [1, 2, 3, 4], [(1, 'down', ['CH3']), (2, 'down', ['CH3'])]),
    (4, *L, 458, None, ['CH2', 'CH', 'CH2', 'CH3'], [2, 1, 1], [1, 2, 3, 4], []),
    (4, *R_, 458, None, ['CH3', 'CH', 'CH', 'CH3'], [1, 2, 1], [1, 2, 3, 4], []),
    (4, *L, 561, None, ['CH2', 'C', 'CH3'], [2, 1], [1, 2, 3], [(1, 'down', ['CH3'])]),
    (4, *R_, 561, None, ['CH2', 'CH', 'CH', 'CH3'], [2, 1, 1], [1, 2, 3, 4], [(2, 'down', ['CH3'])]),
    (5, *L, 95, None, ['CH3', 'C', 'CH', 'CH3'], [1, 2, 1], [1, 2, 3, 4], [(1, 'down', ['CH3'])]),
    (5, *R_, 78, None, ['CH2', 'C', 'CH2', 'CH3'], [2, 1, 1], [1, 2, 3, 4], [(1, 'down', ['CH2', 'CH3'])]),
    (5, *L, 223, None, ['CH2', 'CH', 'C', 'CH3'], [2, 1, 1], [1, 2, 3, 4], [(2, 'up', ['CH3']), (2, 'down', ['CH3'])]),
    (5, *R_, 223, None, ['CH3', 'C', 'C', 'CH3'], [1, 2, 1], [1, 2, 3, 4], [(1, 'up', ['CH3']), (2, 'down', ['CH3'])]),
    (5, *L, 377, None, ['CH3', 'C', 'CH', 'CH', 'CH3'], [1, 2, 1, 1], [1, 2, 3, 4, 5], [(1, 'down', ['CH3']), (3, 'down', ['CH3'])]),
    (5, *R_, 360, None, ['CH3', 'CH', 'CH', 'C', 'CH3'], [1, 2, 1, 1], [1, 2, 3, 4, 5], [(3, 'up', ['CH3']), (3, 'down', ['CH3'])]),
    (5, *L, 497, None, ['CH2', 'C', 'CH', 'CH2', 'CH3'], [2, 1, 1, 1], [1, 2, 3, 4, 5], [(1, 'up', ['CH3']), (2, 'down', ['CH2', 'CH3'])]),
    (5, *R_, 515, None, ['CH3', 'CH', 'CH', 'CH', 'CH3'], [1, 2, 1, 1], [1, 2, 3, 4, 5], [(3, 'down', ['CH3'])]),
]
CAPS = ('ratsional', 'qo‘sh bog‘ 1', 'qo‘sh bog‘ 2', '2-metil', '3-metil', '2-etil', '4-metil', 'alfavit', 'raqamlash')


def apply(orig, ed, rmtext, cover):
    for pno, x0, x1, y0, y1, ch, bo, nu, br in CARDS:
        if y1 is None:
            ys = [l['bbox'][1] for b in orig[pno].get_text('dict')['blocks'] for l in b.get('lines', [])
                  if l['bbox'][1] > y0 + 8 and x0 < (l['bbox'][0] + l['bbox'][2]) / 2 < x1
                  and ''.join(s['text'] for s in l['spans']).strip().startswith(CAPS)]
            y1 = min(ys) - 1.5
        reg = fitz.Rect(x0 + 2.5, y0 + 1.6, x1 - 2.5, y1)
        rmtext(ed[pno], reg); cover(ed[pno], reg)
        draw(ed[pno], reg, ch, bo, nu, br)
