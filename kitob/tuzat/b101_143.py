"""101–143-betlar: xatolar ro'yxati (id 46, 49, 58–80) bo'yicha tuzatishlar.

Koordinatalar qism PDF sahifasiniki (birlashtirilgan kitobdagi bilan bir xil).
"""
import numpy as np
import pymupdf

from lib import LM, L, LB, L10, L10B, TB, BLACK, WHITE, line, put, rgb

L12I = pymupdf.Font(fontfile=LM % '12-italic')
L7 = pymupdf.Font(fontfile=LM % '7-regular')
L8B = pymupdf.Font(fontfile=LM % '8-bold')
MATH = pymupdf.Font(fontfile='/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf')

CYAN = (0, 0.8, 1)
TEAL2 = rgb(20, 143, 148)
YELLOW = rgb(255, 255, 102)
MAROON = rgb(122, 12, 42)
XL, XR = 51.0, 544.3                              # punktir ramka chetlari


def R(*a):
    return pymupdf.Rect(*a)


def cover(pg, rect, color=WHITE):
    pg.draw_rect(R(rect), color=None, fill=color, width=0)


def dash(pg, p1, p2, width=0.6, dashes='[3 2] 0', color=CYAN):
    pg.draw_line(p1, p2, color=color, width=width, dashes=dashes)


def pixel(pg, x, y):
    pm = pg.get_pixmap(dpi=600, clip=R(x, y, x + .3, y + .3))
    return tuple(v / 255 for v in pm.pixel(0, 0)[:3])


def frame(pg, y0, y1, x0=XL, x1=XR):
    r = R(x0, y0, x1, y1)
    pg.draw_rect(r, color=CYAN, width=0.6, dashes='[3 2] 0', radius=9 / min(r.width, r.height))


# ---------------------------------------------------------------- 46, 70: ramka burchaklari
# (tomon, y0, y1, 'T' tepa / 'B' past / 'M' o'rta): ikki marta chizilgan chiziqchalar
DOUBLED = {
    101: [('L', 722.5, 733.0, 'B'), ('R', 722.5, 733.2, 'B'), ('R', 664.2, 665.5, 'M')],
    102: [('L', 75.8, 84.6, 'T'), ('R', 77.0, 86.4, 'T')],
    103: [('L', 752.0, 762.5, 'B'), ('R', 751.9, 762.7, 'B')],
    104: [('L', 75.8, 85.3, 'T'), ('R', 77.0, 86.4, 'T'), ('L', 736.0, 746.5, 'B'), ('R', 736.0, 746.8, 'B')],
    105: [('L', 75.8, 84.0, 'T'), ('R', 77.0, 86.4, 'T'), ('L', 730.4, 740.5, 'B'), ('R', 730.0, 740.8, 'B')],
    106: [('L', 75.8, 86.4, 'T'), ('R', 77.0, 86.4, 'T'), ('L', 725.0, 735.5, 'B'), ('R', 724.9, 735.7, 'B')],
    108: [('L', 75.8, 85.8, 'T'), ('R', 77.0, 86.4, 'T')],
    109: [('L', 751.9, 764.9, 'B'), ('R', 751.9, 763.2, 'B')],
    110: [('R', 383.4, 394.2, 'M'), ('L', 383.6, 386.8, 'M'), ('L', 490.0, 495.0, 'M'), ('R', 490.0, 495.0, 'M')],
    112: [('L', 352.0, 355.2, 'M'), ('R', 352.0, 354.8, 'M')],
    113: [('L', 682.0, 685.4, 'M'), ('R', 682.0, 685.6, 'M')],
}
SLIVERS = {127: [(55.6, 74.6, 58.4, 76.8)], 129: [(56.0, 74.4, 58.3, 77.3), (551.4, 74.4, 554.2, 77.2)]}


def corners(bk):
    for n, items in DOUBLED.items():
        pg = bk.page(n)
        for side, a, b, kind in items:
            y0, y1 = {'T': (a + 1.0, b + .6), 'B': (a - .6, b - 1.0), 'M': (a - .2, b + .2)}[kind]
            sx0, sx1, x = (50.2, 52.0, 51.1) if side == 'L' else (542.9, 545.0, 544.05)
            cover(pg, (sx0, y0, sx1, y1))
            dash(pg, (x, y0), (x, y1))
    for n, rects in SLIVERS.items():
        for r in rects:
            cover(bk.page(n), r)


# ---------------------------------------------------------------- 63: yuqoriga chiqib qolgan bog'lar
# (chiziqchaning x, uning eski tayanch chizig'i, qator tayanch chizig'i)
BONDS = {
    115: [(195.5, 83.6, 87.9), (241.3, 321.8, 326.1), (237.1, 416.7, 421.0), (191.3, 672.2, 676.5),
          (260.1, 672.2, 676.5)],
    116: [(156.5, 474.2, 478.5), (196.9, 741.9, 746.3)],
    117: [(186.2, 204.6, 209.0), (194.3, 364.7, 369.0), (244.9, 460.1, 464.5), (179.8, 525.9, 530.2),
          (249.1, 525.9, 530.2)],
    121: [(304.1, 541.0, 545.3)],
}


def bonds(bk):
    S = 600 / 72
    for n, items in BONDS.items():
        pg = bk.page(n)
        for x, y, base in items:
            bg = pixel(pg, x + 2.7, y - .9)
            pm = pg.get_pixmap(dpi=600, clip=R(x - 8, base - 6, x + 22, base - 1))
            a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3]
            ink = (a < 110).all(2).any(0)
            xs = (np.nonzero(ink)[0] + pm.x + .5) / S
            left = max(v for v in xs if v < x + .7)
            right = min(v for v in xs if v > x + 4.5)
            cover(pg, (x - .15, y - 4.9, x + 5.7, y - 1.9), bg)
            w = L.text_length('–', 11.96)
            put(pg, (left + right) / 2 - w / 2, base, '–', L, 11.96)


# ---------------------------------------------------------------- 58, 59: Ag2O, "o't olish"
def p107_108(bk):
    pg = bk.page(107)
    s = '2) Kumush(I) oksidning ammiakli eritmasi bilan'
    cover(pg, (65.0, 673.6, 213, 691.0))
    pg.draw_rect(R(65.5, 674.3, 70.6 + L10B.text_length(s, 10.96), 690.2), color=None, fill=YELLOW,
                 width=0, radius=.25)
    put(pg, 68.0, 685.0, s, L10B, 10.96)

    def nh3(n, cx, base):
        g = bk.page(n)
        w = L10.text_length('NH', 9.0) + L7.text_length('3', 6.3)
        x = cx - w / 2
        put(g, x, base, 'NH', L10, 9.0, TEAL2)
        put(g, x + L10.text_length('NH', 9.0), base + 1.3, '3', L7, 6.3, TEAL2)

    nh3(107, 315.0, 408.6)
    nh3(107, 305.0, 706.6)
    nh3(108, 301.4, 77.6)
    nh3(108, 302.0, 130.8)
    nh3(108, 326.6, 168.6)

    pg = bk.page(108)
    cover(pg, (313.4, 429.8, 442, 442.8))
    put(pg, 315.0, 438.96, 'olish xavfi yo‘q modda.', L, 11.46)


# ---------------------------------------------------------------- 60: Kekule ramkasi va ko'k blok
def p110(bk):
    pg = bk.page(110)
    for x in (51.15, 543.95):
        dash(pg, (x, 248.3), (x, 251.8))
    blue = pixel(pg, 70, 535)
    cover(pg, (65.0, 541.0, 76.5, 553.0))
    cover(pg, (519.0, 541.0, 530.4, 553.0))
    cover(pg, (65.0, 550.6, 530.4, 553.0))
    k, r, top, bot = .5523, 9.0, 541.0, 550.6
    for x0, x1, d in ((65.5, 76.5, 1), (529.8, 519.0, -1)):
        sh = pg.new_shape()
        sh.draw_line((x0, top), (x0, bot - r))
        sh.draw_bezier((x0, bot - r), (x0, bot - r + r * k), (x0 + d * (r - r * k), bot), (x0 + d * r, bot))
        sh.draw_line((x0 + d * r, bot), (x1, bot))
        sh.draw_line((x1, bot), (x1, top))
        sh.draw_line((x1, top), (x0, top))
        sh.finish(color=None, fill=blue, width=0, closePath=True)
        sh.commit()


# ---------------------------------------------------------------- 61, 62
def p112_113(bk):
    pg = bk.page(112)
    cover(pg, (65.9, 742.6, 529.0, 746.6))                       # yaxlit oq chiziq o'rniga punktir
    dash(pg, (65.5, 744.9), (529.6, 744.9), .4, '[2 2] 0')
    for x in (174.3, 302.8):
        dash(pg, (x, 742.4), (x, 746.8), .4, '[2 2] 0')
    cover(pg, (90, 747.6, 172.5, 761.4))
    cover(pg, (326, 747.6, 505, 761.4))
    put(pg, 96.9, 756.9, 'fenilen', L, 11.46)
    x = line(pg, 333.4, None, 756.9, [('ikki o‘rinbosarli halqa (', L, BLACK)], 11.46)
    put(pg, x, 756.9, 'o-, m-, p-', L12I, 11.46)
    put(pg, x + L12I.text_length('o-, m-, p-', 11.46), 756.9, ')', L, 11.46)

    pg = bk.page(113)
    cover(pg, (270.0, 140.6, 500, 153.6))
    put(pg, 272.3, 149.9, 'tetraenlar, dialkinlar va dieninlar bilan izomer.', L, 11.46)


# ---------------------------------------------------------------- 77: "Struktura holatida"
def titles(bk):
    size = 12.45
    parts = [('Tuzilish formulasida: ', LB), ('\U0001d70e', MATH), ('-bog‘lar va gibridlanish (1- va 2-vakil)', LB)]
    # (bet, matn x, tayanch, eski sariq fon, oq bilan yopish boshi, yangi fon boshi, o'ng bo'shliq, radius)
    for n, x, base, box, cx0, bx0, pad, rad in (
            (111, 94.6, 85.6, (91.2, 73.1, 460.8, 91.8), 90.4, 91.2, 3.1, 2.8),
            (136, 97.2, 432.6, (77.4, 419.3, 469.2, 440.5), 92.0, 88.0, 9.0, 10.2)):
        pg = bk.page(n)
        cover(pg, (cx0, box[1] - .8, box[2] + 1.0, box[3] + .8))
        end = x + sum(f.text_length(t, size) for t, f in parts)
        r = R(bx0, box[1], end + pad, box[3])
        pg.draw_rect(r, color=None, fill=YELLOW, width=0, radius=rad / r.height)
        if rad > 5:                                 # chap tomoni raqam doirasiga ulanadi
            cover(pg, (cx0 - .2, box[1], r.x0 + 12, box[3]), YELLOW)
        cur = x
        for t, f in parts:
            put(pg, cur, base, t, f, size)
            cur += f.text_length(t, size)


# ---------------------------------------------------------------- 67, 68, 69
def p121(bk):
    put(bk.page(121), 293.6, 680.4, '5', L, 11.96)


def p125(bk):
    pg = bk.page(125)
    pg.draw_circle((75.05, 378.3), 9.55, color=None, fill=MAROON, width=0)
    s, size = '16', 9.96
    put(pg, 75.05 - L10B.text_length(s, size) / 2, 381.6, s, L10B, size, WHITE)


def p126(bk):
    pg = bk.page(126)
    cover(pg, (323.2, 471.0, 419.6, 518.6))
    for i, s in enumerate(('organik', 'qoldiqlarning', 'havosiz', 'parchalanishidan')):
        put(pg, 325.8, 479.1 + 11.97 * i, s, L10, 9.96)


# ---------------------------------------------------------------- 71: odorant rasmi tepasi
def p127(bk):
    pg = bk.page(127)
    xref = next(i['xref'] for i in pg.get_image_info(xrefs=True) if i['width'] == 1240 and i['height'] == 200)
    pix = pymupdf.Pixmap(bk.page(127).parent, xref)
    if pix.alpha:
        pix = pymupdf.Pixmap(pix, 0)
    if pix.n != 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    a = np.frombuffer(pix.samples, np.uint8).reshape(200, 1240, 3)
    add = 26
    b = np.full((200 + add, 1240, 3), 255, np.uint8)
    b[add:] = a
    cx, cy, rad = 1123.6, 67.4 + add, 88.0
    yy, xx = np.mgrid[0:200 + add, 0:1240].astype(float)
    d = np.hypot(xx + .5 - cx, yy + .5 - cy)
    # kesilgan qalpoq: teri rangi ustun bo'yicha yuqoriga davom ettiriladi
    top = a[1:5].astype(float).mean(0)
    k = np.ones(9) / 9
    top = np.stack([np.convolve(top[:, c], k, 'same') for c in range(3)], 1)
    cap = (d < rad - .5) & (yy < add + 2)
    for c in range(3):
        b[:, :, c][cap] = np.clip(top[xx[cap].astype(int), c], 0, 255).astype(np.uint8)
    ring_rgb = np.array((41, 171, 226), float)
    alpha = np.clip(2.0 - np.abs(d - rad), 0, 1) * (yy < add + 4)
    b = (b * (1 - alpha[..., None]) + ring_rgb * alpha[..., None]).astype(np.uint8)
    s = (432.5 - 177.4) / 1240
    new = pymupdf.Pixmap(pymupdf.csRGB, 1240, 200 + add, b.tobytes(), False)
    cover(pg, (177.0, 135.0, 433.0, 182.0))
    pg.insert_image(R(177.4, 181.6 - (200 + add) * s, 432.5, 181.6), pixmap=new)


# ---------------------------------------------------------------- 72, 73, 74
def p128(bk):
    pg = bk.page(128)
    for x0, x1, base, s in ((107.3, 155.2, 117.12, 'riforming,'), (203.4, 252.2, 117.12, 'riforming)'),
                            (125.9, 171.2, 130.68, 'riforming'), (229.6, 278.4, 130.68, 'riforming)')):
        cover(pg, (x0 - .8, base - 8.4, x1 + .8, base + 3.2))
        put(pg, x0, base, s, L10, 10.91, x1=x1)
    cover(pg, (138.6, 388.6, 463.0, 400.6))
    put(pg, 140.3, 397.2, 'butadiyen olinadi; ulardan kauchuk va plastmassalar sintez qilinadi.', L10, 10.91)


def p129(bk):
    pg = bk.page(129)
    cover(pg, (372.75, 468.0, 376.9, 475.4))
    put(pg, 372.75, 472.9, '8', L7, 6.97)


def p131(bk):
    pg = bk.page(131)
    cover(pg, (202.5, 650.2, 493.5, 674.6))
    put(pg, 207.8, 658.8, 'koks kuydiriladi: uchuvchan moddalar chiqadi, uglerod grafitsimon', L10, 9.96, x1=491.0)
    put(pg, 207.8, 670.7, 'tuzilishga o‘ta boshlaydi, mustahkamlik 30–40 baravar ortadi', L10, 9.96)


# ---------------------------------------------------------------- 75, 76, 78, 79
def p135(bk):
    pg = bk.page(135)
    # "Jadvalda n = 3 (propanol)." olib tashlanadi; qolgan qator bo'shliq o'rtasiga tushiriladi
    cover(pg, (60.0, 248.4, 533.0, 279.4))
    bk.copy(135, R(60, 248.6, 453.6, 266.6), 135, (60, 254.4))
    cover(pg, (310.5, 430.2, 500.0, 441.9))
    put(pg, 312.2, 438.8, 'spirtda bitta C–O bog‘i', L, 11.46)


def p138(bk):
    pg = bk.page(138)
    cover(pg, (176.6, 411.8, 221.6, 425.4))
    line(pg, 178.0, None, 421.3, [('C', LB, TEAL2), ('2', L8B, TEAL2, 9.1, 1.8), ('H', LB, TEAL2),
                                  ('6', L8B, TEAL2, 9.1, 1.8), ('O', LB, TEAL2)], 11.46)


def p139(bk):
    pg = bk.page(139)
    cover(pg, (113.6, 453.2, 142.8, 466.2))
    put(pg, 115.6, 462.72, 'besh', LB, 11.46, TEAL2, x1=139.9)


def p141_titles(bk):
    pg = bk.page(141)
    s = '4) Murakkab efirlarni gidrolizlash'
    old = R(70.0, 139.0, 353.0, 161.0)
    cover(pg, old)
    hl = R(72.5, 141.0, 76.0 + TB.text_length(s, 11.96) + 3.5, 160.4)
    cover(pg, hl, YELLOW)
    put(pg, 76.0, 152.8, s, TB, 11.96)
    cover(pg, (67.6, 428.4, 74.6, 439.4), YELLOW)
    put(pg, 68.0, 437.2, '5', L10B, 10.96)


# ---------------------------------------------------------------- joylashtirish yordamchilari
class Snapshot:
    """betlarning hozirgi (tuzatilgan) holati: bitta hujjatda, shunda resurslar bir marta ko'chadi"""

    def __init__(self, bk, pages):
        self.doc = pymupdf.open()
        self.index = {}
        for n in pages:
            i = bk.locate(n)[1]
            self.index[n] = len(self.doc)
            self.doc.insert_pdf(bk.page(n).parent, from_page=i, to_page=i, links=False, annots=False,
                                final=False)

    def __call__(self, n):
        return self.doc, self.index[n]


def xbounds(snap, y0, y1, x0=54.0, x1=541.0):
    doc, i = snap
    pm = doc[i].get_pixmap(dpi=200, clip=R(x0, y0, x1, y1))
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3].astype(int)
    xs = np.nonzero((a.sum(2) < 745).any(0))[0]
    s = 200 / 72
    return (pm.x + xs.min()) / s - 1.0, (pm.x + xs.max() + 1) / s + 1.0


def place(pg, snap, y0, y1, ny, scale=1.0, x=None):
    """asl (y0..y1) bo'lakni ny balandlikka qo'yadi (markazi saqlanadi); yangi pastki chetni qaytaradi"""
    x0, x1 = x or (xbounds(snap, y0, y1) if scale != 1 else (53.0, 542.3))
    if scale != 1:
        scale = max(1.0, min(scale, 486 / (x1 - x0)))
    w, h = (x1 - x0) * scale, (y1 - y0) * scale
    cx = (x0 + x1) / 2
    if scale != 1:
        cx = min(max(cx, 54 + w / 2), 541 - w / 2)
    pg.show_pdf_page(R(cx - w / 2, ny, cx + w / 2, ny + h), *snap, clip=R(x0, y0, x1, y1))
    return ny + h


def clear(pg):
    cover(pg, (0, 52, pg.rect.width, 781))


BOTTOM = 773.0


# ---------------------------------------------------------------- 64: 116-bet, umumiy tenglama
def p116(bk):
    pg = bk.page(116)
    for x0, x1 in ((50.0, 61.5), (533.8, 545.8)):
        cover(pg, (x0, 694.5, x1, 738.0))
    cover(pg, (50.0, 706.0, 545.8, 728.0))
    for x in (51.1, 544.1):
        dash(pg, (x, 694.5), (x, 738.0))
    # pastki chet ham boshqa ramkalar kabi yumaloq
    for x0, x1 in ((50.0, 62.0), (533.0, 545.8)):
        cover(pg, (x0, 762.0, x1, 779.0))
    cover(pg, (50.0, 768.0, 545.8, 779.0))
    r, b, k = 9.0, 774.6, .5523
    for x, d in ((51.1, 1), (544.1, -1)):
        dash(pg, (x, 737.5), (x, b - r))
        pg.draw_bezier((x, b - r), (x, b - r + r * k), (x + d * (r - r * k), b), (x + d * r, b),
                       color=CYAN, width=.6, dashes='[3 2] 0')
    dash(pg, (51.1 + r, b), (544.1 - r, b))


# ---------------------------------------------------------------- 65: bet pastidagi bo'shliq
def p117(bk, snaps):
    pg, snap = bk.page(117), snaps(117)
    clear(pg)
    # (y0, y1, masshtab, oldidagi oraliq)
    y = 62.4
    for y0, y1, sc, gap in ((71.5, 90.0, 1, 9), (94.5, 180.0, 1.12, 15), (189.5, 225.5, 1, 24),
                            (232.0, 251.5, 1, 26), (255.5, 341.0, 1.12, 15), (350.0, 386.0, 1, 24),
                            (392.0, 411.5, 1, 26), (415.0, 501.5, 1.12, 15), (510.0, 547.0, 1, 24),
                            (559.5, 606.5, 1, 26)):
        y = place(pg, snap, y0, y1, y + gap, sc)
    frame(pg, 62.4, BOTTOM)


def p133(bk, snaps):
    pg, snap = bk.page(133), snaps(133)
    clear(pg)
    full = (49.0, 546.3)
    y = place(pg, snap, 60.0, 108.0, 60.0, x=full)            # IX-bob
    y = place(pg, snap, 110.0, 153.5, y + 10, x=full)         # 9.1-§
    top = y + 11
    y = place(pg, snap, 167.0, 233.0, top + 11)               # sarlavha va matn
    y = place(pg, snap, 233.0, 266.9, y + 4)                  # jadval sarlavhasi
    # jadval qatorlari: matn ko'chiriladi, chiziqlar yangidan chiziladi
    rows = (266.6, 283.8, 314.5, 331.7, 348.9, 366.1, 396.8, 427.4, 458.1)
    cols = (163.1, 260.5, 381.1)
    pad, t0, lines = 2.9, y, []
    for a, b in zip(rows, rows[1:]):
        place(pg, snap, a + .5, b - .5, y + pad + .5)
        y += b - a + 2 * pad
        lines.append(y)
    for x in (65.6, *cols, 529.6):
        cover(pg, (x - .8, t0 + .3, x + .8, y))
    for x in cols:
        dash(pg, (x, t0), (x, y), .4, '[2 2] 0')
    for v in (t0, *lines[:-1]):
        dash(pg, (65.6, v), (529.6, v), .4, '[2 2] 0')
    for x in (65.6, 529.6):
        pg.draw_line((x, t0), (x, y), color=CYAN, width=.4)
    pg.draw_line((65.4, y), (529.8, y), color=CYAN, width=.4)
    frame(pg, top, y + 9)
    y = place(pg, snap, 466.0, 511.0, y + 9 + 12, x=full)     # 9.2-§
    top = y + 9
    y = place(pg, snap, 525.0, 547.5, top + 12)
    y = place(pg, snap, 548.5, 589.5, y + 8)
    frame(pg, top, y + 11)
    top = y + 11 + 13
    y = place(pg, snap, 615.0, 637.5, top + 12)
    y = place(pg, snap, 638.5, 653.5, y + 8)
    frame(pg, top, BOTTOM if abs(BOTTOM - y - 11) < 14 else y + 11)


def p136(bk, snaps):
    pg, snap = bk.page(136), snaps(136)
    clear(pg)
    y = place(pg, snap, 74.0, 99.5, 74.0)
    y = place(pg, snap, 102.0, 258.0, y + 16, 1.15)
    y = place(pg, snap, 268.0, 364.0, y + 22)
    y = place(pg, snap, 371.0, 389.0, y + 18)
    mid = y + 11
    frame(pg, 62.4, mid)
    top = mid + 10
    y = place(pg, snap, 417.0, 442.0, top + 9)
    y = place(pg, snap, 443.0, 484.0, y + 6)
    y = place(pg, snap, 485.0, 631.0, y + 14, 1.2)
    frame(pg, top, BOTTOM)


def p137(bk, snaps):
    pg, snap = bk.page(137), snaps(137)
    clear(pg)
    y = place(pg, snap, 72.0, 218.0, 74.0, 1.2)
    y = place(pg, snap, 225.0, 269.0, y + 24)
    f1 = y + 14
    frame(pg, 62.4, f1)
    top = f1 + 11
    y = place(pg, snap, 292.0, 317.0, top + 10)
    y = place(pg, snap, 318.0, 348.0, y + 9)
    y = place(pg, snap, 358.0, 483.0, y + 26, 1.12)
    f2 = y + 14
    frame(pg, top, f2)
    y = place(pg, snap, 494.0, 538.0, f2 + 10, x=(49.0, 546.3))
    top = y + 10
    y = place(pg, snap, 551.0, 574.5, top + 10)
    place(pg, snap, 575.0, 633.0, y + 9)
    frame(pg, top, BOTTOM)


# ---------------------------------------------------------------- 80: jadval yaxlit (141–142)
def p141_142(bk, snaps):
    s1, s2 = snaps(141), snaps(142)
    full = (49.0, 546.3)
    pg = bk.page(141)
    clear(pg)
    y = place(pg, s1, 60.5, 119.6, 61.0, x=full)
    y = place(pg, s1, 123.6, 413.6, y + 12, x=full)
    y = place(pg, s1, 420.6, 552.0, y + 15, x=full)
    y = place(pg, s1, 555.0, 598.0, y + 12, x=full)
    top = y + 13
    place(pg, s1, 608.0, 734.6, top + 6)
    frame(pg, top, BOTTOM)

    pg = bk.page(142)
    clear(pg)
    tx = (65.0, 530.4)
    y = place(pg, s1, 736.8, 754.45, 68.0, x=tx)          # jadval sarlavhasi
    y = place(pg, s1, 754.45, 771.7, y, x=tx)             # metanol
    y = place(pg, s2, 62.4, 96.3, y, x=tx)                # etanol, propanol-1
    dash(pg, (65.6, y + .2), (529.8, y + .2), .4, '[2 2] 0')
    y = place(pg, s2, 319.6, 356.0, y + .4, x=tx)         # propanol-2, butanol-1
    f = y + 6
    frame(pg, 62.4, f)
    y = place(pg, s2, 110.2, 287.0, f + 4, x=full)        # vodorod bog'lar
    top = y + 5
    y = place(pg, s2, 361.0, 410.0, top + 4)              # metanol zahar
    frame(pg, top, y + 5)
    place(pg, s2, 424.0, 760.0, 424.0, x=full)            # 9.6-§: joyida qoladi


# ----------------------------------------------------------------
def p120(bk):
    """66: bet tepasidagi ikkinchi (ortiqcha) ramka chizig'i"""
    pg = bk.page(120)
    cover(pg, (59.0, 70.7, 536.0, 74.0))
    for x0, x1 in ((50.0, 61.5), (533.8, 545.8)):
        cover(pg, (x0, 70.7, x1, 89.0))
    for x in (51.1, 544.1):
        dash(pg, (x, 70.7), (x, 89.0))


def apply(bk):
    corners(bk)
    bonds(bk)
    p107_108(bk)
    p110(bk)
    p112_113(bk)
    titles(bk)
    p116(bk)
    p120(bk)
    p121(bk)
    p125(bk)
    p126(bk)
    p127(bk)
    p128(bk)
    p129(bk)
    p131(bk)
    p135(bk)
    p138(bk)
    p139(bk)
    p141_titles(bk)
    # qayta joylashtirish: matn tuzatishlaridan keyin
    snaps = Snapshot(bk, (117, 133, 136, 137, 141, 142))
    for f in (p117, p133, p136, p137, p141_142):
        f(bk, snaps)
