# "Qurtcha" molekula chizmalari (muallif namunalari asosida, kitob uslubida, vektor).
# Har bir fig_*(pg, y) -> pastki y; fix.py ularni kartalar ichiga 'inner' blok qilib qo'yadi.
import fitz
from olib import *

# atom turlari: (to'ldirish, chegara, matn rangi)
KIND = {
    'p': ((0.776, 0.894, 0.898), (0.33, 0.58, 0.62), (0, 0, 0)),        # birlamchi CH3
    's': (MAROON, MAROON, (1, 1, 1)),                                     # ikkilamchi CH2
    't': ((0.953, 0.792, 0.596), (0.80, 0.56, 0.28), (0, 0, 0)),         # uchlamchi CH
    'q': ((0.141, 0.227, 0.373), (0.141, 0.227, 0.373), (1, 1, 1)),      # to'rtlamchi C
    'cl': ((0.835, 0.918, 0.749), (0.45, 0.65, 0.30), (0, 0, 0)),
    'no': ((0.886, 0.851, 0.949), (0.55, 0.42, 0.75), (0, 0, 0)),
    'oh': ((0.957, 0.808, 0.796), (0.75, 0.36, 0.36), (0, 0, 0)),
    'h': ((1, 1, 1), (0.33, 0.58, 0.62), (0, 0, 0)),
    'c': (MAROON, MAROON, (1, 1, 1)),                                     # xlorlanishdagi markaziy C
}
BOND = (0.33, 0.58, 0.62)
CAP = (0.33, 0.58, 0.62)     # bosqich izohlari
RED2 = (0.60, 0.20, 0.20)
LAB = 6.6                     # doiradagi yozuv o'lchami


def circ(pg, x, y, R, fill=None, color=None, width=0.6, dashes=None):
    sh = pg.new_shape(); sh.draw_circle(fitz.Point(x, y), R)
    sh.finish(fill=fill, color=color, width=width, dashes=dashes); sh.commit()


def line(pg, x0, y0, x1, y1, color=BOND, width=1.1, dashes=None):
    sh = pg.new_shape(); sh.draw_line(fitz.Point(x0, y0), fitz.Point(x1, y1))
    sh.finish(color=color, width=width, dashes=dashes); sh.commit()


def ctext(pg, x, y, s, f='b', size=LAB, color=(0, 0, 0)):
    """markazi (x) bo'yicha, tayanch chizig'i y."""
    rich(pg, x - rich_len(s, f, size) / 2, y, s, f, size, color)


def atom(pg, x, y, s, kind='p', R=8.6, size=LAB):
    fill, st, tc = KIND[kind]
    circ(pg, x, y, R, fill, st, 0.6)
    ctext(pg, x, y + size * 0.33, s, 'b', size, tc)


def bond(pg, a, b, R=8.6, Rb=None, dashes=None, color=BOND):
    """a, b — doira markazlari; chiziq doira chetidan chetigacha."""
    Rb = R if Rb is None else Rb
    (x0, y0), (x1, y1) = a, b
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    line(pg, x0 + ux * R, y0 + uy * R, x1 - ux * Rb, y1 - uy * Rb, color, 1.1, dashes)


def stub(pg, x, y, dx, R=8.6, color=MAROON):
    """uzilgan bog' (radikal): doira chetidan punktir."""
    s = 1 if dx > 0 else -1
    line(pg, x + s * (R + 1.5), y, x + s * (R + abs(dx)), y, color, 1.2, '[2.2 1.8] 0')


def eyes(pg, x, y, R=8.6):
    """qurt boshi: ikki mo'ylov va ko'z."""
    for dx in (-3.2, 3.2):
        tip = fitz.Point(x + dx * 1.45, y - R - 4.2)
        line(pg, x + dx * 0.72, y - R + 0.4, tip.x, tip.y, BOND, 0.75)
        circ(pg, tip.x, tip.y, 1.6, (1, 1, 1), (0.2, 0.2, 0.2), 0.5)
        circ(pg, tip.x, tip.y, 0.55, (0.1, 0.1, 0.1), None)


def ghost(pg, x, y, s, R=9.5, kind='oh'):
    fill, st, _ = KIND[kind]
    circ(pg, x, y, R, (1, 0.96, 0.95) if kind == 'oh' else (0.95, 0.98, 0.93), st, 0.7, '[1.6 1.2] 0')
    ctext(pg, x, y + LAB * 0.33, s, 'b', LAB)


def pillg(pg, x, y, s, size=LAB + 0.4):
    w = rich_len(s, 'b', size) + 8
    rrect(pg, fitz.Rect(x - w / 2, y - 6.5, x + w / 2, y + 6.5), 3.5, fill=KIND['cl'][0], color=KIND['cl'][1], width=0.6)
    ctext(pg, x, y + size * 0.33, s, 'b', size)


def darrow(pg, x0, y0, x1, y1, color=(0.45, 0.65, 0.30)):
    """punktir strelka (ajralib chiqish)."""
    line(pg, x0, y0, x1, y1, color, 0.7, '[1.8 1.4] 0')
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5; ux, uy = (x1 - x0) / L, (y1 - y0) / L
    for s in (1, -1):
        line(pg, x1, y1, x1 - 3 * ux + s * 1.8 * uy, y1 - 3 * uy - s * 1.8 * ux, color, 0.7)


def rarrow(pg, x0, x1, y, top=None, bot=None, color=MAROON, size=7.2):
    """reaksiya strelkasi (to'q qizil), ustida/ostida shart."""
    line(pg, x0, y, x1 - 1, y, color, 1.0)
    sh = pg.new_shape(); sh.draw_polyline([fitz.Point(x1 - 4.5, y - 2.6), fitz.Point(x1, y), fitz.Point(x1 - 4.5, y + 2.6)])
    sh.finish(color=color, width=1.0, closePath=False); sh.commit()
    if top: ctext(pg, (x0 + x1) / 2, y - 4.0, top, 'b', size, color)
    if bot: ctext(pg, (x0 + x1) / 2, y + 9.5, bot, 'b', size, color)


def cap(pg, x, y, s, size=8.6):
    ctext(pg, x, y, s, 'b', size, CAP)


def lead(pg, y, label, rest=''):
    """karta ichidagi kichik sarlavha qatori (▸ teal qalin + matn)."""
    return para(pg, y, '<span class="t">%s</span> %s' % (label, rest))


def chainh(pg, x, y, kinds, labels, ST=21.0, R=8.6, head=True):
    """gorizontal zanjir; markazlar ro'yxatini qaytaradi."""
    xs = [x + k * ST for k in range(len(kinds))]
    for a, b in zip(xs, xs[1:]): bond(pg, (a, y), (b, y), R)
    if head: eyes(pg, xs[0], y, R)
    for xx, k, s in zip(xs, kinds, labels): atom(pg, xx, y, s, k, R)
    return xs


# ---------------------------------------------------------------- 1. metanning xlorlanishi
def fig_xlor(pg, y):
    yy = lead(pg, y + 11, 'Chizmada:', 'har bosqichda bitta H atomi Cl ga almashadi, HCl ajraladi.')
    cy = yy + 40
    R, Rc, D = 8.4, 9.6, 21.0
    mols = [('metan', 'CH_4', 'gaz', 'HHHH'), ('xlormetan', 'CH_3Cl', 'gaz', 'HHCH'),
            ('dixlormetan', 'CH_2Cl_2', 'suyuq', 'HCCH'.replace('HCCH', 'HCCH')),
            ('trixlormetan', 'CHCl_3', 'suyuq', 'CCCH'), ('tetraxlormetan', 'CCl_4', 'suyuq', 'CCCC')]
    # o'rinbosarlar tartibi: yuqori, chap, o'ng, past
    subs = [['H', 'H', 'H', 'H'], ['H', 'H', 'Cl', 'H'], ['H', 'Cl', 'Cl', 'H'], ['Cl', 'Cl', 'Cl', 'H'], ['Cl', 'Cl', 'Cl', 'Cl']]
    X = [100.0 + k * 102.5 for k in range(5)]
    for k, cx in enumerate(X):
        pos = [(cx, cy - D), (cx - D, cy), (cx + D, cy), (cx, cy + D)]
        for (px, py), s in zip(pos, subs[k]):
            bond(pg, (cx, cy), (px, py), Rc, R)
        for (px, py), s in zip(pos, subs[k]):
            atom(pg, px, py, s, 'cl' if s == 'Cl' else 'h', R, 6.4)
        atom(pg, cx, cy, 'C', 'c', Rc, 7.4)
        nm, fm, st, _ = mols[k]
        ctext(pg, cx, cy + D + R + 12.5, nm, 'b', 9.6)
        ctext(pg, cx, cy + D + R + 24.5, fm, 'r', 9.6)
        ctext(pg, cx, cy + D + R + 34.5, st, 'r', 7.6, GRAY)
        if k < 4:
            a0, a1 = cx + D + R + 5, X[k + 1] - D - R - 5
            rarrow(pg, a0, a1, cy, '+ Cl_2', '– HCl', size=6.8)
    ctext(pg, (X[0] + X[1]) / 2 + 9, cy - 22, 'hν', 'i', 9.6, ORANGE)
    return cy + D + R + 38


# ---------------------------------------------------------------- 2. nitrolanish mexanizmi
def fig_nitro(pg, y):
    yy = lead(pg, y + 11, 'Qanday boradi?', 'H va OH suv bo‘lib ajraladi, qolgan bo‘laklar birlashadi.')
    cy1, cy2 = yy + 40, yy + 78
    R = 9.6
    # 1-bosqich
    a, b = (92.0, cy1), (132.0, cy1)
    c, d = (92.0, cy2), (132.0, cy2)
    bond(pg, a, b, R); bond(pg, c, d, R)
    atom(pg, *a, 'CH_3', 'p', R, 7.0); atom(pg, *b, 'H', 'h', R, 7.0)
    atom(pg, *c, 'OH', 'oh', R, 7.0); atom(pg, *d, 'NO_2', 'no', R, 7.0)
    # almashinish yo'nalishlari (egri strelkalar)
    my0 = (cy1 + cy2) / 2
    for (p0, c1, c2, p3, col) in (((134.0, cy1 + R), (137.0, my0 + 4), (118.0, cy2 - 8), (100.5, cy2 - R + 1.5), ORANGE),
                                  ((126.0, cy2 - R), (114.0, my0 + 2), (104.0, cy1 + 13), (97.5, cy1 + R + 0.5), (0.55, 0.35, 0.75))):
        sh = pg.new_shape(); sh.draw_bezier(fitz.Point(*p0), fitz.Point(*c1), fitz.Point(*c2), fitz.Point(*p3))
        sh.finish(color=col, width=1.0, closePath=False); sh.commit()
        ux, uy = p3[0] - c2[0], p3[1] - c2[1]; L = (ux * ux + uy * uy) ** 0.5; ux, uy = ux / L, uy / L
        for sg in (1, -1):
            line(pg, p3[0], p3[1], p3[0] - 3.6 * ux + sg * 2.2 * uy, p3[1] - 3.6 * uy - sg * 2.2 * ux, col, 1.0)
    rich(pg, 147.0, cy1 + 3.6, 'CH_4', 'r', 10.4); rich(pg, 147.0, cy2 + 3.6, 'HNO_3', 'r', 10.4)
    cap(pg, 112.0, cy2 + 26, '1. Boshlang‘ich')
    my = (cy1 + cy2) / 2
    rarrow(pg, 186.0, 236.0, my, 'HNO_3 (suyult.)', '140 °C', size=6.8)
    # 2-bosqich
    l, r = (262.0, my), (352.0, my)
    atom(pg, *l, 'CH_3', 'p', R, 7.0); atom(pg, *r, 'NO_2', 'no', R, 7.0)
    stub(pg, l[0], my, 12, R); stub(pg, r[0], my, -12, R)
    gx, gy = (l[0] + r[0]) / 2, yy + 16
    ghost(pg, gx, gy, 'H_2O', 11.0)
    darrow(pg, l[0] + 6, my - R - 3, gx - 9, gy + 9, RED2); darrow(pg, r[0] - 6, my - R - 3, gx + 9, gy + 9, RED2)
    cap(pg, (l[0] + r[0]) / 2, cy2 + 26, '2. H va OH ajraladi')
    rarrow(pg, 382.0, 422.0, my, 'birlashadi', size=6.8)
    # 3-bosqich
    p, q = (440.0, my), (464.0, my)
    bond(pg, p, q, R); eyes(pg, *p, R)
    atom(pg, *p, 'CH_3', 'p', R, 7.0); atom(pg, *q, 'NO_2', 'no', R, 7.0)
    text(pg, 480.0, my - 2.0, 'nitrometan', 'b', 9.0)
    rich(pg, 480.0, my + 10.0, 'CH_3NO_2', 'r', 9.4)
    cap(pg, 458.0, cy2 + 26, '3. Birlashish')
    return cy2 + 32


def fig_nitro_izo(pg, y):
    yy = para(pg, y + 11, '<span class="t">Ikkilamchi va uchlamchi holatlar.</span> Almashinish tezligi: <b>3° &gt; 2° &gt; 1°</b> – eng oson <i>uchlamchi</i> uglerodning H atomi almashadi.')
    R, D = 8.8, 23.0
    # 1-qator: izobutan -> 2-metil-2-nitropropan
    cy = yy + 36
    cx = 130.0
    for (dx, dy) in ((0, -D), (-D, 0), (0, D)):
        bond(pg, (cx, cy), (cx + dx, cy + dy), R); atom(pg, cx + dx, cy + dy, 'CH_3', 'p', R)
    bond(pg, (cx, cy), (cx + D, cy), R); atom(pg, cx + D, cy, 'H', 'h', R)
    atom(pg, cx, cy, 'CH', 't', R)
    ctext(pg, cx, cy + D + R + 11, 'izobutan (3° C–H)', 'r', 8.4, GRAY)
    rarrow(pg, 186.0, 246.0, cy, 'HNO_3, t°', size=6.8)
    cx2 = 300.0
    for (dx, dy) in ((0, -D), (-D, 0), (0, D)):
        bond(pg, (cx2, cy), (cx2 + dx, cy + dy), R); atom(pg, cx2 + dx, cy + dy, 'CH_3', 'p', R)
    bond(pg, (cx2, cy), (cx2 + D + 2, cy), R); atom(pg, cx2 + D + 2, cy, 'NO_2', 'no', R)
    atom(pg, cx2, cy, 'C', 'q', R)
    text(pg, 352.0, cy - 2.0, '2-metil-2-nitropropan', 'b', 9.4)
    text(pg, 352.0, cy + 10.0, 'uchlamchi (3°) – eng oson', 'r', 9.2)
    # 2-qator: propan -> 2-nitropropan
    cy2 = cy + D + R + 38
    xs = chainh(pg, 108.0, cy2, ['p', 's', 'p'], ['CH_3', 'CH_2', 'CH_3'], 22.0, R)
    rarrow(pg, 186.0, 246.0, cy2, 'HNO_3, t°', size=6.8)
    xs2 = chainh(pg, 278.0, cy2, ['p', 't', 'p'], ['CH_3', 'CH', 'CH_3'], 22.0, R)
    bond(pg, (xs2[1], cy2), (xs2[1], cy2 + D), R); atom(pg, xs2[1], cy2 + D, 'NO_2', 'no', R)
    text(pg, 352.0, cy2 - 2.0, '2-nitropropan', 'b', 9.4)
    text(pg, 352.0, cy2 + 10.0, 'ikkilamchi (2°) – asosiy mahsulot', 'r', 9.2)
    return cy2 + D + R + 4


# ---------------------------------------------------------------- 3. Vyurs / Kolbe: shoxlangan "qurtlar"
def _mono(pg, cx, cy, kind, nb, side, R, D):
    """markaz + shoxlar (nb=2 yoki 3); side=+1: bo'sh tomoni o'ngda."""
    if nb == 2: br = [(-side * 0.72 * D, -0.72 * D), (-side * 0.72 * D, 0.72 * D)]
    else: br = [(0, -D), (-side * D, 0), (0, D)]
    for dx, dy in br:
        bond(pg, (cx, cy), (cx + dx, cy + dy), R); atom(pg, cx + dx, cy + dy, 'CH_3', 'p', R)
    atom(pg, cx, cy, 'CH' if nb == 2 else 'C', kind, R)


def dimer(pg, y, title, kind, nb, lg, lgk, arr, ghosts, eq, prod, pf, note):
    yy = para(pg, y + 11, title)
    R, D = 8.3, 21.0
    top = yy + 18
    cy = top + (14 if ghosts else 0) + (D + R if nb == 3 else 0.72 * D + R) + 2
    # 1) boshlang'ich: 2 ×
    text(pg, 70.0, cy + 4.2, '2 ×', 'b', 10.4)
    cx = 120.0 if nb == 2 else 124.0
    bond(pg, (cx, cy), (cx + D + 1, cy), R); atom(pg, cx + D + 1, cy, lg, lgk, R, 6.2 if len(lg) > 2 else LAB)
    _mono(pg, cx, cy, kind, nb, 1, R, D)
    rarrow(pg, 162.0, 205.0, cy, arr, size=6.8)
    # 2) dum uziladi
    l, r = 250.0, 310.0
    _mono(pg, l, cy, kind, nb, 1, R, D); _mono(pg, r, cy, kind, nb, -1, R, D)
    stub(pg, l, cy, 10, R); stub(pg, r, cy, -10, R)
    gy = top + 4
    if ghosts == 'CO2':
        for gx in (271.0, 289.0):
            ghost(pg, gx, gy, 'CO_2', 8.4); darrow(pg, l + (6 if gx < 280 else 54), cy - 9, gx, gy + 9, RED2)
    else:
        pillg(pg, 280.0, gy, ghosts)
        darrow(pg, l + 8, cy - 8, 275.0, gy + 7); darrow(pg, r - 8, cy - 8, 285.0, gy + 7)
    rarrow(pg, 350.0, 392.0, cy, 'birlashadi', size=6.8)
    # 3) mahsulot
    a, b = 440.0, 464.0
    bond(pg, (a, cy), (b, cy), R)
    _mono(pg, a, cy, kind, nb, 1, R, D); _mono(pg, b, cy, kind, nb, -1, R, D)
    yb = cy + (D + R if nb == 3 else 0.72 * D + R) + 10
    cap(pg, 120.0, yb, '1. Boshlang‘ich'); cap(pg, 280.0, yb, '2. Dum uziladi'); cap(pg, 452.0, yb, '3. Birlashish')
    # tenglama va mahsulot
    ye = yb + 19
    w = rich_len(eq, 'r', BODY); rich(pg, 297.0 - w / 2, ye, eq, 'r', BODY)
    s1 = 'Mahsulot: '; s3 = '   %s   %s' % (pf, note)
    w1 = tlen(s1, 'r', BODY); w2 = tlen(prod, 'b', BODY); w3 = rich_len(s3, 'r', BODY)
    x = 297.0 - (w1 + w2 + 10 + w3) / 2; ym = ye + 19
    text(pg, x, ym, s1, 'r', BODY)
    rrect(pg, fitz.Rect(x + w1 - 1, ym - 10.5, x + w1 + w2 + 9, ym + 4.2), 3.5, fill=KIND['p'][0], color=None)
    text(pg, x + w1 + 4, ym, prod, 'b', BODY)
    rich(pg, x + w1 + w2 + 10, ym, s3, 'r', BODY)
    return ym + 6


def fig_vyurs(pg, y):
    yy = dimer(pg, y, '<span class="t">Izopropil xlorid</span> (ikkilamchi uglerod): Cl “dumi” NaCl bo‘lib ketadi, radikallar birlashadi.',
               't', 2, 'Cl', 'cl', '+ 2Na', '2NaCl', '2 (CH_3)_2CHCl + 2 Na → (CH_3)_2CH–CH(CH_3)_2 + 2 NaCl',
               '2,3-dimetilbutan', 'C_6H_{14}', '(3 ta C → 6 ta C)')
    return dimer(pg, yy + 4, '<span class="t">tert-Butil xlorid</span> (uchlamchi uglerod):',
                 'q', 3, 'Cl', 'cl', '+ 2Na', '2NaCl', '2 (CH_3)_3CCl + 2 Na → (CH_3)_3C–C(CH_3)_3 + 2 NaCl',
                 '2,2,3,3-tetrametilbutan', 'C_8H_{18}', '(4 ta C → 8 ta C)')


def fig_kolbe(pg, y):
    yy = dimer(pg, y, '<span class="t">Izobutirat</span> (ikkilamchi uglerod): COO “dumi” CO<sub>2</sub> bo‘lib uziladi, radikallar birlashadi.',
               't', 2, 'COO', 'oh', 'anod: –2e^–', 'CO2', '2 (CH_3)_2CHCOONa + 2 H_2O → (CH_3)_2CH–CH(CH_3)_2 + 2 CO_2 + H_2 + 2 NaOH',
               '2,3-dimetilbutan', 'C_6H_{14}', '(3 ta C → 6 ta C)')
    return yy


def fig_kolbe_b(pg, y):
    yy = dimer(pg, y + 4, '<span class="t">Pivalat</span> (uchlamchi uglerod):',
               'q', 3, 'COO', 'oh', 'anod: –2e^–', 'CO2', '2 (CH_3)_3CCOONa + 2 H_2O → (CH_3)_3C–C(CH_3)_3 + 2 CO_2 + H_2 + 2 NaOH',
               '2,2,3,3-tetrametilbutan', 'C_8H_{18}', '(4 ta C → 8 ta C)')
    return para(pg, yy + 16, '<span class="t">Eslatma:</span> karboksil guruh CO<sub>2</sub> sifatida ketadi, qolgan radikallar birlashadi (<i>n</i> + <i>n</i> = 2<i>n</i>). Shoxlangan kislota tuzlarida mahsulot unumi tekis zanjirlilarga qaraganda pastroq bo‘lishi mumkin.') + 4


# ---------------------------------------------------------------- 4. uglerod atomlari turlari
def fig_turlar(pg, y):
    yy = lead(pg, y + 11, 'Chizmada:', 'atom turi qo‘shni C atomlari soniga qarab rang bilan ajratiladi.')
    R, ST = 9.2, 34.0
    cy = yy + 40
    x0 = 210.0
    xs = [x0 + k * ST for k in range(5)]
    kinds = ['p', 'q', 's', 't', 'p']; labs = ['CH_3', 'C', 'CH_2', 'CH', 'CH_3']
    for a, b in zip(xs, xs[1:]): bond(pg, (a, cy), (b, cy), R)
    for xx, yy2 in ((xs[1], cy - 26), (xs[1], cy + 26), (xs[3], cy - 26)):
        bond(pg, (xx, cy), (xx, yy2), R); atom(pg, xx, yy2, 'CH_3', 'p', R)
    for k, (xx, kd, lb) in enumerate(zip(xs, kinds, labs)):
        atom(pg, xx, cy, lb, kd, R)
        ctext(pg, xx + (7 if k == 1 else 0), cy + R + 9.5, str(k + 1), 'b', 8.0, CAP)
    text(pg, 80.0, cy - 2.0, '2,2,4-trimetilpentan', 'b', 9.6)
    rich(pg, 80.0, cy + 10.5, 'C_8H_{18}', 'r', 10.0)
    # rang kaliti
    yk = cy + 50
    items = [('p', 'birlamchi (1°)', '5 ta'), ('s', 'ikkilamchi (2°)', '1 ta'),
             ('t', 'uchlamchi (3°)', '1 ta'), ('q', 'to‘rtlamchi (4°)', '1 ta')]
    for k, (kd, s, n) in enumerate(items):
        x = 80.0 + k * 113.0
        circ(pg, x + 4, yk - 3.4, 4.6, KIND[kd][0], KIND[kd][1], 0.6)
        rich(pg, x + 12, yk, s + ': ' + n, 'r', 9.0)
    return yk + 6


# ---------------------------------------------------------------- 5. alkil radikallari
def fig_alkil(pg, y):
    yy = lead(pg, y + 11, 'Chizmada:', 'radikalda zanjirning bitta uchi “uzilgan” (punktir) bo‘ladi.')
    R = 8.6
    c1, c2 = yy + 30, yy + 64
    rows = [((80.0, c1), ['p'], ['CH_3'], 'metil', '–CH_3', None),
            ((318.0, c1), ['p', 's'], ['CH_3', 'CH_2'], 'etil', '–C_2H_5', None),
            ((80.0, c2), ['p', 's', 's'], ['CH_3', 'CH_2', 'CH_2'], 'propil', '–CH_2CH_2CH_3', None),
            ((318.0, c2), ['p', 't', 'p'], ['CH_3', 'CH', 'CH_3'], 'izopropil', '–CH(CH_3)_2', 1)]
    for (x, cy), kd, lb, nm, fm, mid in rows:
        xs = chainh(pg, x + 10, cy, kd, lb, 22.0, R, head=False)
        if mid is None:
            stub(pg, xs[-1], cy, 11, R); xe = xs[-1] + R + 18
        else:
            line(pg, xs[mid], cy + R + 1.5, xs[mid], cy + R + 10, MAROON, 1.2, '[2.2 1.8] 0'); xe = xs[-1] + R + 9
        text(pg, xe, cy - 2.0, nm, 'b', 9.8)
        rich(pg, xe, cy + 10.0, fm, 'r', 9.8)
    return c2 + R + 10


# ---------------------------------------------------------------- 6. IUPAK: 2 ta misol (qurtcha)
def fig_iupak(pg, y):
    yy = lead(pg, y + 11, 'Misollar:', 'asosiy zanjir – gorizontal qator, o‘rinbosarlar – undan chiqqan tarmoqlar.')
    R, ST = 8.4, 25.0
    cy = yy + 44
    # A: 2-metilgeksan
    xa = 86.0
    xs = [xa + k * ST for k in range(6)]
    for a, b in zip(xs, xs[1:]): bond(pg, (a, cy), (b, cy), R)
    bond(pg, (xs[1], cy), (xs[1], cy - 24), R); atom(pg, xs[1], cy - 24, 'CH_3', 'p', R)
    for k, (xx, kd, lb) in enumerate(zip(xs, ['p', 't', 's', 's', 's', 'p'], ['CH_3', 'CH', 'CH_2', 'CH_2', 'CH_2', 'CH_3'])):
        atom(pg, xx, cy, lb, kd, R); ctext(pg, xx, cy + R + 9, str(k + 1), 'b', 7.8, CAP)
    # B: izooktan (2,2,4-trimetilpentan)
    xb = 352.0
    xs2 = [xb + k * ST + (4 if k else 0) for k in range(5)]
    for a, b in zip(xs2, xs2[1:]): bond(pg, (a, cy), (b, cy), R)
    for xx, dy in ((xs2[1], -24), (xs2[1], 24), (xs2[3], -24)):
        bond(pg, (xx, cy), (xx, cy + dy), R); atom(pg, xx, cy + dy, 'CH_3', 'p', R)
    for k, (xx, kd, lb) in enumerate(zip(xs2, ['p', 'q', 's', 't', 'p'], ['CH_3', 'C', 'CH_2', 'CH', 'CH_3'])):
        atom(pg, xx, cy, lb, kd, R); ctext(pg, xx + (11.5 if k == 1 else 0), cy + R + 9, str(k + 1), 'b', 7.8, CAP)
    ya = cy + 44
    pa = para(pg, ya, '<b>A.</b> Eng uzun zanjir 6 ta C – <i>geksan</i>; metil chap uchga yaqin, raqamlash chapdan: C-2. Nomi: <b>2-metilgeksan</b>.', x0=TX0, x1=292.0, align='left')
    pb = para(pg, ya, '<b>B.</b> Eng uzun zanjir 5 ta C – <i>pentan</i>; chapdan 2,2,4, o‘ngdan 2,4,4; 2 &lt; 4 – chapdan. Nomi: <b>2,2,4‑trimetilpentan</b>.', x0=302.0, x1=TX1, align='left')
    return max(pa, pb) + 4


# ---------------------------------------------------------------- 7. zanjir izomeriyasi
def fig_izomer(pg, y):
    yy = lead(pg, y + 11, 'Chizmada:', 'zanjir tekis yoki shoxlangan; shoxlanish ortgani sari t<sub>qay</sub> pasayadi.')
    R, ST = 8.2, 18.4
    def row(x, cy, nm, sub, kinds, labs, br, t):
        text(pg, x, cy - 1.0, nm, 'b', 9.6); text(pg, x, cy + 9.5, sub, 'r', 8.2, GRAY)
        X = x + 70.0
        xs = [X + k * ST for k in range(len(kinds))]
        for a, b in zip(xs, xs[1:]): bond(pg, (a, cy), (b, cy), R)
        for k, dy in br: bond(pg, (xs[k], cy), (xs[k], cy + dy), R); atom(pg, xs[k], cy + dy, 'CH_3', 'p', R)
        eyes(pg, xs[0], cy, R)
        for xx, kd, lb in zip(xs, kinds, labs): atom(pg, xx, cy, lb, kd, R, 6.2)
        rich(pg, x + 226.0 - rich_len(t, 'r', 9.0), cy + 3.4, t, 'r', 9.0)
    xl, xr = 74.0, 306.0
    ch = yy + 18
    rich(pg, xl, ch, 'C_4H_{10} – 2 ta izomer', 'b', 9.4, MAROON)
    rich(pg, xr, ch, 'C_5H_{12} – 3 ta izomer', 'b', 9.4, MAROON)
    r1 = ch + 24
    row(xl, r1, 'butan', 'n-butan', ['p', 's', 's', 'p'], ['CH_3', 'CH_2', 'CH_2', 'CH_3'], [], 't_{qay} = −0,5 °C')
    row(xl, r1 + 44, 'izobutan', '2-metilpropan', ['p', 't', 'p'], ['CH_3', 'CH', 'CH_3'], [(1, -21)], 't_{qay} = −11,7 °C')
    row(xr, r1, 'pentan', 'n-pentan', ['p', 's', 's', 's', 'p'], ['CH_3', 'CH_2', 'CH_2', 'CH_2', 'CH_3'], [], 't_{qay} = 36,1 °C')
    row(xr, r1 + 44, 'izopentan', '2-metilbutan', ['p', 't', 's', 'p'], ['CH_3', 'CH', 'CH_2', 'CH_3'], [(1, -21)], 't_{qay} = 27,8 °C')
    row(xr, r1 + 90, 'neopentan', '2,2-dimetilpropan', ['p', 'q', 'p'], ['CH_3', 'C', 'CH_3'], [(1, -21), (1, 21)], 't_{qay} = 9,5 °C')
    return r1 + 90 + 21 + R + 4


# ---------------------------------------------------------------- 8. qaynash harorati grafigi
TQ = [-161.5, -88.6, -42.1, -0.5, 36.1, 68.7, 98.4, 125.7, 150.8, 174.1]


def fig_tqay(pg, y):
    yy = lead(pg, y + 11, 'Qaynash harorati qanday o‘zgaradi?', 'zanjir uzaygan sari t<sub>qay</sub> ortadi.')
    X0, X1 = 150.0, 470.0
    Yt = yy + 16; Yb = Yt + 104
    def px(n): return X0 + (n - 0.5) * (X1 - X0) / 10
    def py(t): return Yb - (t + 200) * (Yb - Yt) / 400
    G = (0.82, 0.88, 0.89)
    for t in (-200, -100, 0, 100, 200):
        line(pg, X0, py(t), X1, py(t), G, 0.5, None if t in (-200,) else '[1.5 1.5] 0')
        s = ('−%d' % -t) if t < 0 else str(t); w = tlen(s, 'r', 8.0); text(pg, X0 - 4 - w, py(t) + 2.8, s, 'r', 8.0)
    line(pg, X0, Yt, X0, Yb, (0.4, 0.5, 0.52), 0.6); line(pg, X0, Yb, X1, Yb, (0.4, 0.5, 0.52), 0.6)
    for n in range(1, 11):
        s = str(n); w = tlen(s, 'r', 8.0); text(pg, px(n) - w / 2, Yb + 10, s, 'r', 8.0)
    line(pg, X0, py(20), X1, py(20), MAROON, 0.8, '[3 2] 0')
    text(pg, X0 + 6, py(20) - 4, '20 °C – xona harorati', 'r', 8.2, MAROON)
    pts = [fitz.Point(px(n + 1), py(t)) for n, t in enumerate(TQ)]
    sh = pg.new_shape(); sh.draw_polyline(pts); sh.finish(color=MAROON, width=1.4, closePath=False); sh.commit()
    for p in pts: circ(pg, p.x, p.y, 2.6, (1, 1, 1), MAROON, 1.0)
    text(pg, px(2.4), py(-130), 'gaz', 'b', 9.4, CAP); text(pg, px(7.4), py(60), 'suyuqlik', 'b', 9.4, CAP)
    w = rich_len('Uglerod atomlari soni, n', 'r', 8.6); rich(pg, (X0 + X1) / 2 - w / 2, Yb + 22, 'Uglerod atomlari soni, n', 'r', 8.6)
    rich(pg, X0 - 52, Yt - 2, 't_{qay}, °C', 'r', 8.6)
    return Yb + 26


# ---------------------------------------------------------------- ZANJIR (halqalar) uslubi
LK = {'p': (0.30, 0.60, 0.64), 's': MAROON, 't': (0.86, 0.53, 0.22), 'q': (0.141, 0.227, 0.373), 'n': (0.86, 0.53, 0.22)}
LW, LH, LS, LT_ = 35.0, 13.4, 27.0, 1.9
VW = 21.0    # shox halqasining eni     # halqa uzunligi, balandligi, qadami, chiziq qalinligi


def _stadium(pg, cx, cy, w, h, col, vertical=False):
    if vertical: w, h = VW, w
    r = fitz.Rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    sh = pg.new_shape(); sh.draw_rect(r, radius=0.5); sh.finish(color=col, width=LT_, fill=None); sh.commit()


def _arc(pg, cx, cy, r, a0, a1, col, n=10):
    import math
    pts = [fitz.Point(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    sh = pg.new_shape(); sh.draw_polyline(pts); sh.finish(color=col, width=LT_, closePath=False); sh.commit()


def links(pg, x, y, groups, branches=(), size=6.6):
    """groups: [(yorliq, tur)] gorizontal zanjir (x — birinchi halqa markazi);
    branches: [(indeks, +1 yuqori / -1 past, yorliq, tur)]. Halqalar bir-biriga kirib turadi."""
    xs = [x + k * LS for k in range(len(groups))]
    r = LH / 2
    # shoxlar (vertikal halqalar) — asosiy zanjir ostida
    vb = []
    for i, up, s, kd in branches:
        vy = y - up * (LH / 2 + LW / 2 - 4.2)
        _stadium(pg, xs[i], vy, LW, LH, LK[kd], vertical=True); vb.append((xs[i], vy, up, s, kd))
    for k, (s, kd) in enumerate(groups):
        _stadium(pg, xs[k], y, LW, LH, LK[kd])
        if k:   # oldingi halqaning o'ng uchi ustdan o'tadi (yuqori chorak)
            pk = groups[k - 1][1]; ex = xs[k - 1] + LW / 2 - r
            _arc(pg, ex, y, r, -90, 0, LK[pk])
    for vx, vy, up, s, kd in vb:   # shox halqasi asosiy zanjirni bir tomondan "o'rab" turadi
        rv = VW / 2; ey = vy + up * (LW / 2 - rv)
        _arc(pg, vx, ey, rv, 0 if up > 0 else 180, 90 if up > 0 else 270, LK[kd])
        ctext(pg, vx, vy - up * 3.0 + size * 0.33, s, 'b', size, LK[kd])
    for k, (s, kd) in enumerate(groups):
        ctext(pg, xs[k], y + size * 0.36, s, 'b', size, LK[kd])
    return xs


def fig_gomolog_z(pg, y):
    yy = para(pg, y + 11, '<span class="t">Gomologlar – zanjir:</span> har bir CH<sub>2</sub> – zanjirning bitta bo‘g‘ini; yangi bo‘g‘in qo‘shilganda M<sub>r</sub> 14 ga ortadi.')
    rows = [('metan', 'CH_4', 1, 16), ('etan', 'C_2H_6', 2, 30), ('propan', 'C_3H_8', 3, 44),
            ('butan', 'C_4H_{10}', 4, 58), ('pentan', 'C_5H_{12}', 5, 72), ('geksan', 'C_6H_{14}', 6, 86)]
    P = 20.0; c0 = yy + 17
    for i, (nm, fm, n, mr) in enumerate(rows):
        cy = c0 + i * P
        text(pg, 80.0, cy + 3.6, nm, 'b', 10.0); rich(pg, 128.0, cy + 3.6, fm, 'r', 10.0)
        if n == 1: g = [('CH_4', 'p')]
        else: g = [('CH_3', 'p')] + [('CH_2', 's')] * (n - 3) + ([('CH_2', 'n')] if n > 2 else []) + [('CH_3', 'p')]
        links(pg, 196.0, cy, g)
        mt = 'M_r = %d' % mr; rich(pg, 470.0 - rich_len(mt, 'r', 10.0), cy + 3.6, mt, 'r', 10.0)
        if i: rich(pg, 478.0, cy - P / 2 + 3.0, '+ CH_2 (+14)', 'b', 7.6, MAROON)
    NM = ['Geptan', 'Oktan', 'Nonan', 'Dekan', 'Undekan', 'Dodekan', 'Tridekan', 'Tetradekan', 'Pentadekan',
          'Geksadekan', 'Geptadekan', 'Oktadekan', 'Nonadekan', 'Eykozan']
    def row(n): return [str(n), NM[n - 7], 'C_{%d}H_{%d}' % (n, 2 * n + 2), str(14 * n + 2)]
    tb = table(pg, c0 + 5 * P + 16, ['n', 'Nomi', 'Formula', 'M_r'] * 2,
               [row(n) + row(n + 7) for n in range(7, 14)], [0.6, 1.6, 1.4, 0.8] * 2)
    yl = tb + 16
    return para(pg, yl, '<span style="color:#4d99a3"><b>Ko‘k-yashil</b></span> – zanjir uchlari (CH<sub>3</sub>), <span style="color:#7b0d2a"><b>bordo</b></span> – CH<sub>2</sub> bo‘g‘ini, <span style="color:#db8738"><b>to‘q sariq</b></span> – yangi qo‘shilgan bo‘g‘in.', bullet=False, size=9.6, align='left') + 2


def _izocell(pg, x, cy, nm, t, groups, br):
    links(pg, x, cy, groups, br)
    w = (len(groups) - 1) * LS
    s = nm; tq = 't_{qay} = ' + t
    text(pg, x - LW / 2, cy + (43.0 if any(b[1] < 0 for b in br) else 18.0), s, 'b', 8.8)
    xr = x - LW / 2 + tlen(s, 'b', 8.8) + 6
    rich(pg, xr, cy + (43.0 if any(b[1] < 0 for b in br) else 18.0), tq, 'r', 8.6, GRAY)


_P, _S, _T, _Q = ('CH_3', 'p'), ('CH_2', 's'), ('CH', 't'), ('C', 'q')


def fig_izomer_a(pg, y):
    """Zanjir izomeriyasi, 1-qism: C4H10 va C5H12 (sahifaga bo'linishi uchun alohida blok)."""
    yy = para(pg, y + 11, '<span class="t">Izomeriya – zanjir ko‘rinishida:</span> bo‘g‘inlar soni bir xil, ulanish tartibi har xil; shoxlanish ortgani sari t<sub>qay</sub> pasayadi.')
    P, S, T, Q = _P, _S, _T, _Q
    BR = 'CH_3'
    xl, xr = 94.0, 322.0
    y0 = yy + 16
    rich(pg, xl - 14, y0, 'C_4H_{10} – 2 ta izomer', 'b', 9.2, MAROON)
    c = y0 + 22
    _izocell(pg, xl, c, 'butan', '−0,5 °C', [P, S, S, P], [])
    _izocell(pg, xr, c, 'izobutan', '−11,7 °C', [P, T, P], [(1, 1, BR, 'p')])
    c += 40
    rich(pg, xl - 14, c, 'C_5H_{12} – 3 ta izomer', 'b', 9.2, MAROON)
    c += 22
    _izocell(pg, 80.0, c, 'pentan', '36,1 °C', [P, S, S, S, P], [])
    _izocell(pg, 240.0, c, 'izopentan', '27,8 °C', [P, T, S, P], [(1, 1, BR, 'p')])
    _izocell(pg, 405.0, c, 'neopentan', '9,5 °C', [P, Q, P], [(1, 1, BR, 'p'), (1, -1, BR, 'p')])
    return c + 52


def fig_izomer_b(pg, y):
    """Zanjir izomeriyasi, 2-qism: C6H14, rang izohi va xulosa."""
    P, S, T, Q = _P, _S, _T, _Q
    BR = 'CH_3'
    xl, xr = 94.0, 322.0
    rich(pg, xl - 14, y + 12, 'C_6H_{14} – 5 ta izomer', 'b', 9.2, MAROON)
    c = y + 34
    _izocell(pg, xl, c, 'geksan', '68,7 °C', [P, S, S, S, S, P], [])
    _izocell(pg, xl, c + 60, '2-metilpentan', '60,3 °C', [P, T, S, S, P], [(1, 1, BR, 'p')])
    _izocell(pg, xl, c + 120, '3-metilpentan', '63,3 °C', [P, S, T, S, P], [(2, 1, BR, 'p')])
    r = y + 44
    _izocell(pg, xr, r, '2,2-dimetilbutan', '49,7 °C', [P, Q, S, P], [(1, 1, BR, 'p'), (1, -1, BR, 'p')])
    _izocell(pg, xr, r + 88, '2,3-dimetilbutan', '58,0 °C', [P, T, T, P], [(1, 1, BR, 'p'), (2, 1, BR, 'p')])
    yb = max(c + 120 + 24, r + 88 + 24) + 8
    yb = para(pg, yb + 6, '<span style="color:#4d99a3"><b>Ko‘k-yashil</b></span> – CH<sub>3</sub>, <span style="color:#7b0d2a"><b>bordo</b></span> – CH<sub>2</sub>, <span style="color:#db8738"><b>to‘q sariq</b></span> – CH (shox chiqqan joy), <span style="color:#243a5f"><b>ko‘k</b></span> – C (4 ta shox).', bullet=False, size=9.6, align='left')
    return para(pg, yb + 14, '<span class="t">Xulosa:</span> shoxlangan zanjir ixchamroq, molekulalararo tortishish kamayadi – t<sub>qay</sub> pasayadi: 68,7 &gt; 63,3 &gt; 60,3 &gt; 58,0 &gt; 49,7 °C (C<sub>6</sub>H<sub>14</sub>).') + 4


# ---------------------------------------------------------------- radikal izomerlari (sharcha ko'rinishi)
_KD = {'CH_3': 'p', 'CH_2': 's', 'CH': 't', 'C': 'q'}


def _rad(pg, x, cy, it, R=8.6, ST=22.0):
    lb, br, val, iu, tar, tur = it
    xs = [x + k * ST for k in range(len(lb))]
    for a, b in zip(xs, xs[1:]): bond(pg, (a, cy), (b, cy), R)
    for i, d in br:
        bond(pg, (xs[i], cy), (xs[i], cy - d * 24), R); atom(pg, xs[i], cy - d * 24, 'CH_3', 'p', R)
    for xx, s in zip(xs, lb): atom(pg, xx, cy, s, _KD[s], R)
    if val is None:
        stub(pg, xs[-1], cy, 11, R); xe = xs[-1] + R + 17
    else:
        line(pg, xs[val], cy + R + 1.5, xs[val], cy + R + 10, MAROON, 1.2, '[2.2 1.8] 0'); xe = xs[-1] + R + 9
    text(pg, xe, cy - 1.5, iu, 'b', 9.8)
    text(pg, xe + tlen(iu, 'b', 9.8) + 5, cy - 1.5, tur, 'b', 9.8, MAROON)
    text(pg, xe, cy + 10.5, ('tarixiy: ' + tar) if tar else 'tarixiy nomi yo‘q', 'r', 8.8, GRAY)


def _ext(it, R=8.6):
    lb, br, val, *_ = it
    up = R + 24 if any(d > 0 for _, d in br) else R
    dn = R + 24 if any(d < 0 for _, d in br) else (R + 10 if val is not None else R)
    return up, max(dn, 14.0)


def fig_radikal(pg, y, items, note=False):
    yy = y + 4
    if note:
        yy = lead(pg, y + 11, 'Sharcha ko‘rinishi:', 'punktir – erkin valentlik (radikalning “uzilgan” bog‘i); 1°, 2°, 3° – radikal turi.') + 2
    rows = [items[k:k + 2] for k in range(0, len(items), 2)]
    top = yy
    for row in rows:
        up = max(_ext(it)[0] for it in row); dn = max(_ext(it)[1] for it in row)
        cy = top + (up if note else max(up, 8.6 + 7)) + 4
        for it, x in zip(row, (84.0, 322.0)): _rad(pg, x, cy, it)
        top = cy + dn + 6
    return top


RAD3 = [(['CH_3', 'CH_2', 'CH_2'], [], None, 'propil', 'n-propil', '1°'),
        (['CH_3', 'CH', 'CH_3'], [], 1, '1-metiletil', 'izopropil', '2°')]
RAD4 = [(['CH_3', 'CH_2', 'CH_2', 'CH_2'], [], None, 'butil', 'n-butil', '1°'),
        (['CH_3', 'CH', 'CH_2'], [(1, 1)], None, '2-metilpropil', 'izobutil', '1°'),
        (['CH_3', 'CH_2', 'CH', 'CH_3'], [], 2, '1-metilpropil', 'ikkilamchi butil', '2°'),
        (['CH_3', 'C', 'CH_3'], [(1, 1)], 1, '1,1-dimetiletil', 'uchlamchi butil', '3°')]
RAD5A = [(['CH_3', 'CH_2', 'CH_2', 'CH_2', 'CH_2'], [], None, 'pentil', 'n-pentil', '1°'),
         (['CH_3', 'CH', 'CH_2', 'CH_2', 'CH_3'], [], 1, '1-metilbutil', None, '2°'),
         (['CH_3', 'CH_2', 'CH', 'CH_2', 'CH_3'], [], 2, '1-etilpropil', None, '2°'),
         (['CH_3', 'C', 'CH_2'], [(1, 1), (1, -1)], None, '2,2-dimetilpropil', 'neopentil', '1°')]
RAD5B = [(['CH_3', 'CH', 'CH_2', 'CH_2'], [(1, 1)], None, '3-metilbutil', 'izopentil', '1°'),
         (['CH_3', 'CH_2', 'CH', 'CH_2'], [(2, 1)], None, '2-metilbutil', None, '1°'),
         (['CH_3', 'CH_2', 'C', 'CH_3'], [(2, 1)], 2, '1,1-dimetilpropil', 'uchlamchi pentil', '3°'),
         (['CH_3', 'CH', 'CH', 'CH_3'], [(1, 1)], 2, '1,2-dimetilpropil', None, '2°')]


def fig_rad3(pg, y): return fig_radikal(pg, y, RAD3, note=True)
def fig_rad4(pg, y): return fig_radikal(pg, y, RAD4)
def fig_rad5a(pg, y): return fig_radikal(pg, y, RAD5A)
def fig_rad5b(pg, y): return fig_radikal(pg, y, RAD5B)


def fig_izo_head(pg, y):
    pill(pg, y + 2, 1, 'Zanjir izomeriyasi: C_4H_{10} – C_6H_{14}', h=18.0)
    return fig_izomer_a(pg, y + 22)


# ---------------------------------------------------------------- ratsional nomenklatura: markaziy C (metan) + radikallar
ORNG = (0.86, 0.53, 0.22)
HALO = (1.0, 0.925, 0.85)


def _arrow(pg, x0, y0, x1, y1, color=NAVY):
    line(pg, x0, y0, x1, y1, color, 0.7)
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5; ux, uy = (x1 - x0) / L, (y1 - y0) / L
    sh = pg.new_shape()
    sh.draw_polyline([fitz.Point(x1 - 3.2 * ux + 1.8 * uy, y1 - 3.2 * uy - 1.8 * ux), fitz.Point(x1, y1),
                      fitz.Point(x1 - 3.2 * ux - 1.8 * uy, y1 - 3.2 * uy + 1.8 * ux)])
    sh.finish(color=color, width=0.7, closePath=False); sh.commit()


def _ratcell(pg, x, y, n, title, cen, arms, rname, iupac, yo=128.0, co=66.0):
    """arms: [(dx, dy, [labels...], radical_name, label_side)] — markazdan yo'nalish bo'yicha zanjir."""
    R, Rc, D = 8.4, 11.0, 25.0
    circ(pg, x - 98, y + 4.6, 6.2, MAROON, None)
    ctext(pg, x - 98, y + 7.6, str(n), 'b', 8.4, (1, 1, 1))
    text(pg, x - 88, y + 8.2, title, 'b', 10.4)
    cx, cy = x, y + co
    circ(pg, cx, cy, Rc + 5.5, HALO, ORNG, 0.7, '[1.6 1.3] 0')
    for dx, dy, labs, nm, side in arms:
        pts = [(cx + dx * D * (k + 1), cy + dy * D * (k + 1)) for k in range(len(labs))]
        prev = (cx, cy); pr = Rc
        for (px, py) in pts:
            bond(pg, prev, (px, py), pr, R); prev = (px, py); pr = R
        for (px, py), lb in zip(pts, labs):
            atom(pg, px, py, lb, 'p' if lb == 'CH_3' else 't', R, 6.4)
        ex, ey = pts[-1]
        # radikal nomi va strelka
        if side == 'up':
            tx, ty = ex + (-9 if dx < 0 else 9 if dx > 0 else 0), ey - R - 17
            ctext(pg, tx, ty, nm, 'b', 7.8, NAVY); _arrow(pg, tx, ty + 2.5, ex + (-2 if dx < 0 else 2 if dx > 0 else 0), ey - R - 1)
        else:
            w = tlen(nm, 'b', 7.8)
            text(pg, ex - R - 20 - w, ey + 2.8, nm, 'b', 7.8, NAVY); _arrow(pg, ex - R - 17, ey, ex - R - 1.2, ey)
    circ(pg, cx, cy, Rc, MAROON, NAVY, 0.6)
    ctext(pg, cx, cy + 3.3, cen, 'b', 9.6, (1, 1, 1))
    # markaziy C izohi
    a = 0.70
    line(pg, cx + (Rc + 5.5) * a, cy + (Rc + 5.5) * a, cx + 44, cy + 26, ORNG, 0.6)
    text(pg, cx + 47, cy + 25, 'markaziy C', 'b', 7.6, ORNG)
    text(pg, cx + 47, cy + 34, '(metan)', 'b', 7.6, ORNG)
    yb = y + yo
    ctext(pg, cx, yb, rname, 'r', 10.6)
    s = 'IUPAK: ' + iupac; w = rich_len(s, 'b', 9.4) + 14
    rrect(pg, fitz.Rect(cx - w / 2, yb + 5, cx + w / 2, yb + 20), 3.0, fill=BAND, color=(0.0, 0.8, 1.0), width=0.7, dashes='[2 1.6] 0')
    ctext(pg, cx, yb + 15.6, s, 'b', 9.4)
    return yb + 22


def fig_ratsional(pg, y):
    yy = para(pg, y + 11, '<span class="t">Sharcha ko‘rinishi:</span> eng ko‘p shoxlangan uglerod – <b>markaziy C (metan)</b>; unga bog‘langan radikallar alifbo tartibida o‘qiladi: <b>radikallar + metan</b>.')
    xl, xr = 182.0, 412.0
    t = yy + 12
    b1 = _ratcell(pg, xl, t, 1, 'Izobutan', 'CH', [(-1, 0, ['CH_3'], 'metil', 'up'), (1, 0, ['CH_3'], 'metil', 'up'),
                                                   (0, 1, ['CH_3'], 'metil', 'down')], 'trimetilmetan', '2-metilpropan', yo=118.0)
    _ratcell(pg, xr, t, 2, 'Neopentan', 'C', [(0, -1, ['CH_3'], 'metil', 'up'), (-1, 0, ['CH_3'], 'metil', 'up'),
                                              (1, 0, ['CH_3'], 'metil', 'up'), (0, 1, ['CH_3'], 'metil', 'down')],
             'tetrametilmetan', '2,2-dimetilpropan', yo=118.0)
    t2 = b1 + 14
    b3 = _ratcell(pg, xl, t2, 3, 'Izopentan', 'CH', [(-1, 0, ['CH_3'], 'metil', 'up'), (1, 0, ['CH_3'], 'metil', 'up'),
                                                     (0, 1, ['CH_2', 'CH_3'], 'etil', 'down')], 'etildimetilmetan', '2-metilbutan', yo=122.0, co=44.0)
    _ratcell(pg, xr, t2, 4, '3-Metilpentan', 'CH', [(-1, 0, ['CH_2', 'CH_3'], 'etil', 'up'), (1, 0, ['CH_2', 'CH_3'], 'etil', 'up'),
                                                    (0, 1, ['CH_3'], 'metil', 'down')], 'dietilmetilmetan', '3-metilpentan', yo=122.0, co=44.0)
    return b3 + 4
