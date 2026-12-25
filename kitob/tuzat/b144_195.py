"""144–195-betlar: spirtlar oxiri, ko'p atomli spirtlar, efirlar, fenollar, aldegid-ketonlar.

Avval bloklar ko'chiriladi (bk.copy asl nusxadan oladi), keyin matn tuzatiladi.
"""
import pymupdf

from lib import L, L10, LB, L10B, TG, LM, BLACK, TEAL, WHITE, put, line

LI = pymupdf.Font(fontfile=LM % '10-italic')
CY = (0, .8, 1)
GREY = (142 / 255,) * 3
YELLOW = (1, 1, .4)
HEAD = (.706, .91, .91)          # jadval sarlavhasi foni
DASH, RDASH = '[3 2] 0', '[2 2] 0'


def edges(n):
    """n-betdagi punktir ramkaning chap va o'ng chizig'i"""
    if n <= 148:
        return 51.2, 544.0
    return (43.05, 539.1) if n % 2 else (57.15, 553.6)


def dline(pg, p, q, w=.6, d=DASH):
    pg.draw_line(p, q, color=CY, width=w, dashes=d)


def frame(bk, n, y0, y1, top=True, bot=True):
    x0, x1 = edges(n)
    clear_sides(bk, n, y0 - 1.5 if top else y0, y1 + 1.5 if bot else y1)
    pg = bk.page(n)
    r = 9.6
    k = r * (1 - .5523)
    sh = pg.new_shape()
    ya, yb = y0 + r if top else y0, y1 - r if bot else y1
    sh.draw_line((x0, ya), (x0, yb))
    sh.draw_line((x1, ya), (x1, yb))
    if top:
        sh.draw_bezier((x0, ya), (x0, y0 + k), (x0 + k, y0), (x0 + r, y0))
        sh.draw_line((x0 + r, y0), (x1 - r, y0))
        sh.draw_bezier((x1 - r, y0), (x1 - k, y0), (x1, y0 + k), (x1, ya))
    if bot:
        sh.draw_bezier((x0, yb), (x0, y1 - k), (x0 + k, y1), (x0 + r, y1))
        sh.draw_line((x0 + r, y1), (x1 - r, y1))
        sh.draw_bezier((x1 - r, y1), (x1 - k, y1), (x1, y1 - k), (x1, yb))
    sh.finish(color=CY, width=.6, dashes=DASH, closePath=False)
    sh.commit()


def clear_sides(bk, n, y0, y1):
    x0, x1 = edges(n)
    bk.cover(n, (x0 - 3, y0, x0 + 10.2, y1))
    bk.cover(n, (x1 - 10.2, y0, x1 + 3, y1))


def block(bk, n, y0, y1, dy, src=None):
    """asl betdagi y0..y1 oralig'ini (ramka ichi) dy ga surib qo'yadi"""
    m = src or n
    x0, x1 = edges(m)
    bk.copy(m, (x0 + 1, y0, x1 - 1, y1), n, (edges(n)[0] + 1, y0 + dy))


# ---------------------------------------------------------------- ramkalarni birlashtirish

def merge(bk, n, y0, y1, bands, top=True, bot=True):
    """y0..y1 dagi bo'lingan ramkalarni bittaga aylantiradi; bands — eski gorizontal chiziqlar"""
    x0, x1 = edges(n)
    a = y0 - 1 if top else y0 + .4
    b = y1 + 1 if bot else y1 - .6
    clear_sides(bk, n, a, b)
    edge = ([(y0 - 2, y0 + 2)] if top else []) + ([(y1 - 2, y1 + 2)] if bot else [])
    for p, q in bands + edge:
        bk.cover(n, (x0 - 3, p, x1 + 3, q))
    frame(bk, n, y0, y1, top, bot)


def merges(bk):
    merge(bk, 157, 62.6, 235.0, [(163.0, 175.5)], top=False)
    merge(bk, 157, 246.4, 651.0, [])
    merge(bk, 158, 63.5, 718.6, [(188.0, 201.5)], bot=False)
    merge(bk, 171, 109.6, 722.0, [(219.0, 232.5), (278.0, 287.8)], bot=False)
    merge(bk, 184, 383.3, 633.0, [(562.5, 574.5)])
    merge(bk, 185, 166.0, 718.4, [(519.8, 529.8)])


# ---------------------------------------------------------------- 144–148

def p144_145(bk):
    x0, x1 = edges(144)
    # 83: Zaysev izohi butanol-2 reaksiyasi ostiga
    bk.cover(144, (x0 - 1, 705.6, x1 + 1, 709))
    pg = bk.page(144)
    for x in (x0, x1):
        dline(pg, (x, 706), (x, 720))
    dline(pg, (x0, 720), (x1, 720))
    put(pg, 65.5, 713, 'Zaysev qoidasi: asosiy mahsulot buten-2', L10, 10.96)
    # 81
    bk.cover(144, (63, 229.4, 412, 241.4))
    put(pg, 65.5, 238.16, 'metanol va etanol aralashmasidan 3 ta efir: dimetil, dietil va metiletil efir',
        L10, 10.96, GREY)
    # 82
    bk.cover(144, (234.6, 391.4, 531.5, 404.4))
    line(pg, 236.3, 529.8, 400.65,
         [('ugleroddan ajraladi. Metanolda qo‘shni uglerod yo‘q — alken', L, BLACK)], 11.46)

    # 145: izoh olib tashlandi, reaksiyalar biroz yuqoriga
    bk.cover(145, (x0 + 1.5, 70, x1 - 1.5, 180.5))
    bk.copy(145, (x0 + 2, 90, x1 - 2, 180), 145, (x0 + 2, 78))
    pg = bk.page(145)
    # 84: ramka parchalari
    bk.cover(145, (56, 253.4, 540, 262.6))
    # 82
    bk.cover(145, (234.6, 239.6, 346, 251.8))
    put(pg, 236.0, 248.26, 'ugleroddan ajraladi', L10, 10.96, GREY)


def p147_148(bk):
    bk.cover(147, (56, 580.8, 540, 589.8))                 # 84
    # 85: 148-betda davom etgan jadvalga sarlavha qatori
    h = 17.6
    bk.cover(148, (46, 56, 549, 242 + h))
    bk.copy(147, (49, 681.5, 546, 699.2), 148, (49, 61.7))
    bk.copy(148, (49, 61.8, 546, 242), 148, (49, 61.8 + h - .4))


# ---------------------------------------------------------------- 151: bo'sh joyni to'ldirish

def show(bk, n, src, dst):
    q, i = bk.locate(n)
    bk.page(n).show_pdf_page(pymupdf.Rect(dst), bk.frozen[q], i, clip=pymupdf.Rect(src))


def stretch_table(bk, n, ys, xl, xr, cols, top, e, src=None, head=True):
    """jadval qatorlarini e ga balandlatib top dan boshlab qayta teradi"""
    pg = bk.page(n)
    y = top
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        h = b - a + e
        if i == 0 and head:
            pg.draw_rect((xl, y, xr, y + h), color=None, fill=HEAD, width=0)
        bk.copy(n, (xl + .5, a + 1.3, xr - .5, b - .9), n, (xl + .5, y + e / 2 + 1.3))
        for x in cols:
            pg.draw_rect((x - .7, y, x + .7, y + h), color=None,
                         fill=HEAD if i == 0 and head else WHITE, width=0)
            dline(pg, (x, y), (x, y + h), .4, RDASH)
        if i:
            dline(pg, (xl, y), (xr, y), .4, RDASH)
        y += h
    pg.draw_rect((xl, top, xr, y), color=CY, width=.4)
    return y


def p151(bk):
    n = 151
    x0, x1 = edges(n)
    bk.cover(n, (x0 - 3, 56, x1 + 3, 781))
    pg = bk.page(n)
    cx = (x0 + x1) / 2
    caps = ('−1 − 1 − 2 − 2 + 1 + 1 + 4 = 0  (4 ta C–H: +4; 2 ta O–H: +2) — yig‘indi 0',
            '−1 + 0 − 1 − 6 + 3 + 5 = 0  (5 ta C–H va 3 ta O–H dagi +8)')
    s = 1.3
    y = 72
    for lab, dia, cap in (((56, 140.3, 170, 156.8), (170.5, 69.5, 279, 146.5), caps[0]),
                          ((56, 247.3, 156, 263.8), (156.5, 176.5, 320, 254.5), caps[1])):
        show(bk, n, lab, (lab[0], y, lab[2], y + lab[3] - lab[1]))
        w, h = (dia[2] - dia[0]) * s, (dia[3] - dia[1]) * s
        show(bk, n, dia, (cx - w / 2, y + 8, cx + w / 2, y + 8 + h))
        y += 8 + h + 13
        put(pg, cx - L10.text_length(cap, 10.96) / 2, y, cap, L10, 10.96, GREY)
        y += 16
    block(bk, n, 283.5, 331.0, y - 283.5)                 # xulosa bloki
    y += 331.0 - 283.5 + 10
    frame(bk, n, 63.5, y)
    # 5 Fizik xossalari
    top = y + 12
    dy = top - 352.2
    block(bk, n, 356, 466, dy)
    end = stretch_table(bk, n, [470.9, 488.25, 505.5, 522.7, 539.9, 557.2], 57.65, 524.65,
                        [139.9, 228.65, 325.9, 447.45], 470.9 + dy + 4, 12)
    ny = end + 14
    block(bk, n, 564.5, 614, ny - 564.5)
    frame(bk, n, top, ny + 614 - 564.5 + 8)


# ---------------------------------------------------------------- 168: bo'sh joyni to'ldirish

def p168(bk):
    n = 168
    x0, x1 = edges(n)
    bk.cover(n, (x0 - 3, 56, x1 + 3, 781))
    pg = bk.page(n)
    xl, xr, e = 71.9, 538.95, 7.5
    y = stretch_table(bk, n, [63, 80.25, 98, 115.3, 146.1, 176.75, 193.9], xl, xr, [212, 380.2], 63, e)
    y1 = y + 11
    frame(bk, n, 56.5, y1, top=False)
    top = y1 + 10
    dy = top - 215.6
    block(bk, n, 220, 295, dy)                           # sarlavha, matn, C7H8O
    y = stretch_table(bk, n, [297.9, 315.1, 332.4, 349.6, 366.9, 384.1, 401.4], xl, xr,
                      [229.1, 433.1], 297.9 + dy, e)
    dy = y - 401.4
    block(bk, n, 403.5, 424.5, dy + 2)
    y = stretch_table(bk, n, [426.5, 443.75, 460.9, 478.1, 495.4], xl, xr, [227.65, 406.65], 426.5 + dy + 2, e)
    dy = y - 495.4
    block(bk, n, 498, 518.5, dy + 3)
    y = stretch_table(bk, n, [536.75, 554.1, 571.1, 588.4, 605.7], xl, xr, [219.8, 437.65], 518.5 + dy + 9, e)
    frame(bk, n, top, y + 10)


# ---------------------------------------------------------------- 165: ramkalar o'rni almashadi

def p165(bk):
    n = 165
    x0, x1 = edges(n)
    bk.cover(n, (x0 - 3, 461.5, x1 + 3, 790))
    # spirtlarning ichki molekulyar degidratlanishi — "Ishlatilishi"dan oldin
    bk.copy(n, (x0 + 4, 612, x1 - 4, 780), n, (x0 + 4, 466))
    frame(bk, n, 464, 637.5)
    block(bk, n, 471.5, 601, 644.5 - 469.6)
    frame(bk, n, 644.5, 778)


# ---------------------------------------------------------------- 169–170: fizik xossalar jadvali

def p169_170(bk):
    xl, xr = 57.65, 524.65
    bk.cover(169, (xl - 1, 708.2, xr + 1, 781))
    bk.copy(169, (xl - .5, 735.9, xr + .5, 770.2), 169, (xl - .5, 710.3))     # gidroxinon, pirogallol
    bk.copy(170, (71.4, 64.2, 539.5, 81.4), 169, (xl - .5, 746.0))            # floroglyutsin
    pg = bk.page(169)
    for y in (709.8, 745.6):
        dline(pg, (xl, y), (xr, y), .4, RDASH)
    for x in (xl, xr):
        pg.draw_line((x, 707.5), (x, 710.6), color=CY, width=.4)
    for x in (177.9, 330.9, 427.9):
        dline(pg, (x, 707.5), (x, 710.6), .4, RDASH)
    # 170: qator ketdi; izoh va qolgan bloklar yuqoriga suriladi
    x0, x1 = edges(170)
    bk.cover(170, (x0 - 3, 56, x1 + 3, 781))
    bk.copy(170, (x0 + 1, 90, x1 - 1, 136.5), 170, (x0 + 1, 63))
    bk.copy(170, (x0 - 3, 147, x1 + 3, 781), 170, (x0 - 3, 120))
    frame(bk, 170, 56.5, 118, top=False)


# ---------------------------------------------------------------- 176, 178, 182: jadval va ramkalar

def p176(bk):
    n = 176
    x0, x1 = edges(n)
    bk.cover(n, (x0 - 3, 56, x1 + 3, 781))
    block(bk, n, 64.5, 87.5, 0)                          # 4) Gidrogenlash
    block(bk, n, 100, 247.5, 0)
    block(bk, n, 259, 444.5, 0)                          # 5)
    block(bk, n, 446, 513.4, 9)                          # 6)
    block(bk, n, 513.4, 611, 17)                         # 7)
    xl, xr = 71.6, 539.2
    bk.copy(n, (xl - .6, 614.5, xr + .6, 680.6), n, (xl - .6, 640.5))
    bk.copy(n, (xl - .6, 707.4, xr + .6, 738.6), n, (xl - .6, 707.1))
    dline(bk.page(n), (xl, 707), (xr, 707), .4, RDASH)
    frame(bk, n, 63.5, 748)


def p178(bk):
    n = 178
    x0, x1 = edges(n)
    xl, xr = 71.6, 539.2
    bk.cover(n, (x0 - 3, 229, x1 + 3, 781))
    block(bk, n, 236, 556.4, 0)
    bk.copy(n, (xl - .6, 591.4, xr + .6, 626.9), n, (xl - .6, 556.8))
    block(bk, n, 628.5, 657.5, -16)
    block(bk, n, 660, 751, -7)
    dline(bk.page(n), (xl, 556.8), (xr, 556.8), .4, RDASH)
    frame(bk, n, 233, 751)


def p182(bk):
    n = 182
    x0, x1 = edges(n)
    xl, xr = 71.9, 539.1
    bk.cover(n, (x0 - 3, 683.7, x1 + 3, 781))
    bk.copy(n, (xl - .6, 708, xr + .6, 726.3), n, (xl - .6, 683.9))
    block(bk, n, 728, 771.5, -15)
    pg = bk.page(n)
    pg.draw_line((xl + .2, 683.6), (xr - .2, 683.6), color=WHITE, width=1.2)
    dline(pg, (xl, 683.6), (xr, 683.6), .4, RDASH)
    frame(bk, n, 683.7, 764, top=False)
    # 96: karbonil kislorodi ham sp2
    bk.cover(n, (226, 668.6, 250, 682.2))
    put(pg, 228.5, 678.4, '6', L, 11.53)
    bk.cover(n, (317, 666.8, 500, 682.6))
    s = 'karbonil C da 3 + O da 3 ta sp'
    put(pg, 320, 678.4, s, L, 11.53)
    put(pg, 320 + L.text_length(s, 11.53), 674.1, '2', L10, 8.6)


# ---------------------------------------------------------------- 185–186: sarlavha keyingi betga

def p185_186(bk):
    bk.cover(185, (40, 721, 556, 766))
    x0, x1 = edges(186)
    bk.cover(186, (x0 - 3, 56, x1 + 3, 781))
    bk.copy(185, (42.5, 722.5, 540, 762.5), 186, (56.8, 62))
    for a, b, dy in ((66, 142, 43.5), (148, 251, 37), (256, 366, 34), (374, 461, 28),
                     (466, 501, 25), (502, 541, 23), (544, 583, 20), (585.5, 624, 17),
                     (624.5, 668, 18), (687, 726.5, -1), (731, 766.6, -7)):
        block(bk, 186, a, b, dy)
    frame(bk, 186, 107, 767.5)


# ---------------------------------------------------------------- matn tuzatishlari

def p162(bk):
    n = 162
    bk.cover(n, (174.8, 161.6, 541, 175.8))
    bk.cover(n, (70.5, 176.2, 300, 189.4))
    pg = bk.page(n)
    put(pg, 175.5, 171.6, '(', L, 11.53)
    x = 175.5 + L.text_length('(', 11.53)
    # asl bo'laklar: (boshi, oxiri, qator)
    parts = [(261.8, 293.9, 0), (297.8, 338.5, 0), (343.5, 352.3, 0), (356.3, 377.9, 0),
             (383.2, 453.1, 0), (457.9, 469.1, 0), (473.2, 539.4, 0), (71.8, 148.0, 1)]
    gap = (539.6 - x - sum(b - a for a, b, _ in parts)) / (len(parts) - 1)
    for a, b, row in parts:
        y0, y1 = (162.4, 175.9) if not row else (175.9, 189.4)
        bk.copy(n, (a, y0, b, y1), n, (x, 162.4))
        x += b - a + gap
    bk.copy(n, (152.0, 175.9, 245, 189.4), n, (71.6, 175.9))
    assert gap > 3, gap


def p172(bk):
    n = 172
    bk.cover(n, (70.5, 497.4, 541, 524.4))
    pg = bk.page(n)
    line(pg, 71.8, 539.2, 507.45,
         [('karbonat kislotalardan kuchsiz', LB, TEAL),
          ('. Toshko‘mir smolasidan olingani uchun', L, BLACK),
          (' karbol', LB, TEAL)], 11.53)
    line(pg, 71.8, None, 520.9,
         [('kislota', LB, TEAL), (' deb ham ataladi; indikator rangini o‘zgartirmaydi.', L, BLACK)], 11.53)


HEADS = ((188, 'Ketonlar nomenklaturasi', 233.0, 250.4, 104.3, 245.75),
         (188, 'Ketonlarda oksidlanish darajasi', 397.4, 414.9, 104.3, 409.1),
         (188, 'Ketonlarning olinishi', 554.4, 571.7, 104.3, 566.0),
         (189, 'Ketonlarning kimyoviy xossalari', 525.2, 542.6, 90.0, 537.1))


def p188_189(bk):
    # 99: 11-ramkaning yuqori chizig'i
    x0, x1 = edges(188)
    clear_sides(bk, 188, 227, 241)
    frame(bk, 188, 228.3, 241.2, bot=False)
    # 100: sariq fon sarlavha matnidan uzun bo'lsin
    for n, text, y0, y1, x, base in HEADS:
        pg = bk.page(n)
        size = 11.955
        end = x + LB.text_length(text, size) + 9
        cut = x - 8.5 if n == 188 else x - 5
        bk.cover(n, (cut, y0 - .3, end + 2, y1 + .3))
        r = (y1 - y0) / 2
        pg.draw_rect((cut - .5, y0, end - r, y1), color=None, fill=YELLOW, width=0)
        pg.draw_rect((end - 2 * r - 1, y0, end, y1), color=None, fill=YELLOW, width=0, radius=.5)
        put(pg, x, base, text, LB, size)


def p195(bk):
    bk.cover(195, (56, 61.2, 527, 65.2))                   # 102
    # 103: CnH2n+1 boshqa atomlar bilan bir o'lchamda
    n = 195
    x0, x1 = edges(n)
    bk.cover(n, (x0 + 2, 697.5, x1 - 2, 739.3))
    pg = bk.page(n)
    dline(pg, (x0, 699.4), (x0, 728))                                # ramkaning uzilgan joyi
    size, base = 12.0, 719.8

    def cn(x):
        for s, f, sz, dy in (('C', L, size, 0), ('n', LI, 9, 2), ('H', L, size, 0),
                             ('2', L10, 9, 2), ('n', LI, 9, 2), ('+1', L10, 9, 2)):
            put(pg, x, base + dy, s, f, sz)
            x += f.text_length(s, sz)
        return x

    def label(cx, s):
        put(pg, cx - L10.text_length(s, 11) / 2, 734.7, s, L10, 11, GREY)

    def width(s):
        x = 0
        for t, f, sz in s:
            x += f.text_length(t, sz)
        return x

    cnw = width((('C', L, 12), ('n', LI, 9), ('H', L, 12), ('2', L10, 9), ('n', LI, 9), ('+1', L10, 9)))
    tail = '–CH'
    w = cnw + width(((tail, L, 12), ('2', L10, 9), ('–', L, 12)))
    a = 50.0
    pg.draw_rect((a, 708.6, a + w + 8, 724.6), color=None, fill=(.82, .933, .933), width=0, radius=.2)
    x = cn(a + 4)
    put(pg, x, base, tail, L, size)
    x += L.text_length(tail, size)
    put(pg, x, base + 2, '2', L10, 9)
    put(pg, x + L10.text_length('2', 9), base, '–', L, size)
    a2 = a + w + 8.6
    bk.copy(n, (131.0, 708, 153.4, 725.5), n, (a2, 708))             # OH
    put(pg, a2 + 26, base, '+', L, size)
    ox = a2 + 40
    bk.copy(n, (180.8, 708, 210.0, 725.5), n, (ox, 708))             # 2[O]
    label(a + (a2 + 22 - a) / 2, 'birlamchi spirt')
    label(ox + 16, 'oksidlovchi')
    ar = ox + 34
    bk.copy(n, (224.0, 698.0, 343.0, 723.8), n, (ar, 698.0))         # strelka
    p0 = ar + 124
    x = cn(p0)
    put(pg, x, base, '–', L, size)
    x += L.text_length('–', size) + 1
    bk.copy(n, (402.2, 708, 442.4, 725.5), n, (x, 708))              # COOH
    label((p0 + x + 40) / 2, 'karbon kislota')
    x += 45
    put(pg, x, base, '+ H', L, size)
    x += L.text_length('+ H', size)
    put(pg, x, base + 2, '2', L10, 9)
    put(pg, x + L10.text_length('2', 9), base, 'O', L, size)
    label(x + 1, 'suv')
    x += L10.text_length('2', 9) + L.text_length('O', size) + 6
    bk.copy(189, (473.0, 142.6, 526.0, 160.4), n, (x, 707.6))        # "umumiy" odatdagi o'lchamda
    assert x + 53 < x1 - 3, x


# ---------------------------------------------------------------- 87, 89: yuqori "minus" -> oddiy bog'

RAISED = {
    153: [(183.66, 554.95, 189.07), (373.82, 554.95, 379.03)],
    160: [(291.79, 430.23), (322.76, 450.05), (291.79, 469.88), (317.05, 489.7), (297.51, 509.53)],
    163: [(195.95, 619.94)],
    164: [(205.06, 86.23), (190.22, 131.79), (231.61, 177.34), (287.54, 317.4), (286.95, 361.66),
          (279.1, 405.92), (356.45, 702.56), (410.73, 702.56)],
    165: [(163.23, 129.08), (356.58, 129.08), (416.6, 129.08), (149.23, 173.34), (375.67, 173.34),
          (462.87, 173.34), (157.41, 261.86), (356.68, 261.86), (422.42, 261.86)],
    171: [(158.39, 252.76), (116.6, 343.32), (185.23, 437.08), (319.54, 437.08), (196.06, 577.99),
          (177.72, 695.98)],
    172: [(124.36, 82.29)],
}


def dashes(bk):
    for n, items in RAISED.items():
        q, i = bk.locate(n)
        pix = bk.frozen[q][i].get_pixmap(dpi=288)
        z = 4
        pg = bk.page(n)
        for x, y, *_ in items:
            w = 5.4
            # fon rangi: chiziqchaning ustidagi nuqtalar
            seen = [pix.pixel(int((x + d) * z), int((y - 5.6) * z))[:3] for d in (.8, 2.7, 4.6)]
            col = max(set(seen), key=seen.count)
            bg = tuple(v / 255 for v in col)
            pg.draw_rect((x - .25, y - 4.6, x + w + .25, y - .9), color=None, fill=bg, width=0)
            put(pg, x, y + 4.34, '–', L, 11.8, x1=x + w)


def apply(bk):
    merges(bk)
    p144_145(bk)
    p147_148(bk)
    p151(bk)
    p165(bk)
    p168(bk)
    p169_170(bk)
    p176(bk)
    p178(bk)
    p182(bk)
    p185_186(bk)
    dashes(bk)
    p162(bk)
    p172(bk)
    p188_189(bk)
    p195(bk)
