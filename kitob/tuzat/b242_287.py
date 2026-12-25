"""Xatolar ro'yxati: birlashtirilgan kitobning 242–287-betlari.

Matnlar ustidan bo'yab qayta yoziladi, bloklar vektor holida ko'chiriladi (bk.copy).
282–287-betlardagi jadval va ramkalar bo'sh joyi olib tashlanib qayta joylanadi; § sarlavhalari
o'z betlarida qoladi (22.2 — 283, 22.3 — 285, 22.4 — 286).
"""
import pymupdf

from lib import (L, LB, L10, L10B, LM, BLACK, TEAL, GREY, WHITE, rgb, put, line)

LI = pymupdf.Font(fontfile=LM % '12-italic')
CYAN = (0, 0.8, 1)
INK = rgb(28, 28, 40)
D45 = (0.45, '[2.2576 1.505] 0')          # 250, 282–287-betlardagi ramka chizig'i
D62 = (0.62, '[3.099 2.066] 0')           # 263–265-betlardagi ramka chizig'i
BANNER = rgb(181, 231, 233)
K = 0.5523


def mid(pg, cx, base, s, font, size, color):
    put(pg, cx - font.text_length(s, size) / 2, base, s, font, size, color)


def frame(pg, x0, y0, x1, y1, style=D45, top=True, bottom=True, r=9):
    """yumaloq burchakli punktir ramka; top/bottom=False — bet bo'linganda ochiq tomon"""
    sh = pg.new_shape()
    P = pymupdf.Point

    def corner(a, c, b):
        sh.draw_bezier(a, a + (c - a) * K, b + (c - b) * K, b)

    def seg(a, b):
        sh.draw_line(a, b)

    # chap tomon, pastki chiziq, o'ng tomon
    ya = y0 + r if top else y0
    yb = y1 - r if bottom else y1
    if bottom:
        seg(P(x0, ya), P(x0, yb))
        corner(P(x0, yb), P(x0, y1), P(x0 + r, y1))
        seg(P(x0 + r, y1), P(x1 - r, y1))
        corner(P(x1 - r, y1), P(x1, y1), P(x1, yb))
        seg(P(x1, yb), P(x1, ya))
    else:
        seg(P(x0, ya), P(x0, yb))
    if top:
        if not bottom:
            corner(P(x0, ya), P(x0, y0), P(x0 + r, y0))
            seg(P(x0 + r, y0), P(x1 - r, y0))
            corner(P(x1 - r, y0), P(x1, y0), P(x1, ya))
            seg(P(x1, ya), P(x1, y1))
        else:
            corner(P(x1, ya), P(x1, y0), P(x1 - r, y0))
            seg(P(x1 - r, y0), P(x0 + r, y0))
            corner(P(x0 + r, y0), P(x0, y0), P(x0, ya))
    elif not bottom:
        seg(P(x1, y0), P(x1, y1))
    w, d = style
    sh.finish(color=CYAN, width=w, dashes=d, closePath=False, fill=None)
    sh.commit()


def erase_frame(pg, x0, y0, x1, y1):
    """eski ramka chiziqlari va burchaklarini oq bilan o'chiradi (ichki matnga tegmaydi)"""
    for r in ((x0 - 1.6, y0, x0 + 1.6, y1), (x1 - 1.6, y0, x1 + 1.6, y1),
              (x0, y0 - 1.8, x1, y0 + 1.8), (x0, y1 - 1.8, x1, y1 + 1.8)):
        pg.draw_rect(r, color=None, fill=WHITE, width=0)
    for cx in (x0, x1 - 11):
        for cy in (y0, y1 - 11):
            pg.draw_rect((cx - 1, cy - 1, cx + 12, cy + 12), color=None, fill=WHITE, width=0)


# ---------------------------------------------------------------- 242, 244, 249, 250

def p242(bk):
    pg = bk.page(242)
    for x0, x1, y in ((296.5, 337.7, 616.6), (294.5, 336.0, 684.6), (295.0, 337.0, 718.0)):
        formula(pg, (x0 + x1) / 2 - 1, y + 9.6, 'suyult. HNO_3', 7.8, rgb(80, 80, 80))


def blue_left(bk, n, x, y0, y1, ext):
    """raster rasmning kesilib qolgan ko'k fonini chapga, yumaloq burchak bilan to'ldiradi"""
    sh = bk.page(n).new_shape()
    P = pymupdf.Point
    r, a, b = 6, x - ext, x + 0.6
    sh.draw_line(P(b, y0), P(a + r, y0))
    sh.draw_bezier(P(a + r, y0), P(a + r - r * K, y0), P(a, y0 + r - r * K), P(a, y0 + r))
    sh.draw_line(P(a, y0 + r), P(a, y1 - r))
    sh.draw_bezier(P(a, y1 - r), P(a, y1 - r + r * K), P(a + r - r * K, y1), P(a + r, y1))
    sh.draw_line(P(a + r, y1), P(b, y1))
    sh.draw_line(P(b, y1), P(b, y0))
    sh.finish(color=None, fill=rgb(205, 238, 243), width=0, closePath=True)
    sh.commit()


def p244_249(bk):
    blue_left(bk, 244, 148.8, 234.15, 313.75, 15.9)
    blue_left(bk, 244, 93.7, 328.65, 407.1, 15.9)
    blue_left(bk, 244, 95.2, 421.65, 500.1, 15.9)
    blue_left(bk, 249, 112.0, 543.9, 634.4, 13.6)
    blue_left(bk, 249, 54.6, 655.9, 743.75, 8.2)          # ramka 42,9 pt da — 8 pt gacha
    # 244: "kabi H–NO₂" -> "H–NO₂ dagi kabi"
    pg = bk.page(244)
    for cx, mol in ((162.3, 'H–NO'), (439.6, 'H–NH')):
        pg.draw_rect((cx - 36, 624.5, cx + 36, 639.5), color=None, fill=WHITE, width=0)
        size, tail = 11.97, ' dagi kabi'
        w = L10.text_length(mol, size) + L10.text_length('2', size * .7) + L10.text_length(tail, size)
        x = cx - w / 2
        put(pg, x, 635.6, mol, L10, size, INK)
        x += L10.text_length(mol, size)
        put(pg, x, 637.4, '2', L10, size * .7, INK)
        x += L10.text_length('2', size * .7)
        put(pg, x, 635.6, tail, L10, size, INK)


def formula(pg, cx, base, s, size=11.57, color=BLACK):
    """s ichida _2 — pastki indeks; markazi cx"""
    parts, i = [], 0
    while i < len(s):
        if s[i] == '_':
            parts.append((s[i + 1], size * .7, 1.7))
            i += 2
        else:
            if parts and parts[-1][2] == 0:
                parts[-1] = (parts[-1][0] + s[i], size, 0)
            else:
                parts.append((s[i], size, 0))
            i += 1
    w = sum(L10.text_length(t, z) for t, z, _ in parts)
    x = cx - w / 2
    for t, z, dy in parts:
        put(pg, x, base + dy, t, L10, z, color)
        x += L10.text_length(t, z)
    return w


def p250(bk):
    pg = bk.page(250)
    shift = 41.5
    bk.cover(250, (40, 385, 570, 781))
    for x in (55.6, 551.0):                               # 1-ramkaning eski yon chiziqlari
        pg.draw_rect((x, 62, x + 3, 386), color=None, fill=WHITE, width=0)
    pg.draw_rect((55.6, 62, 554, 64.6), color=None, fill=WHITE, width=0)
    frame(pg, 57.1, 63.6, 552.4, 394)
    bk.copy(250, (59, 447.5, 550.5, 726), 250, (59, 447.5 - shift))
    frame(pg, 57.1, 444.6 - shift, 552.4, 772)

    cap, grey = TEAL_CAP, rgb(142, 142, 142)
    rows = (
        (703.0, '(CH_3)_2NH', 'ikkilamchi amin',
         (('(CH_3)_2N–N=O', 'N-nitrozoamin (sariq moy)', 374), ('H_2O', 'suv', 478))),
        (740.0, '(CH_3)_3N', 'uchlamchi amin',
         (('[(CH_3)_3NH]NO_2', 'nitrit tuzi (gaz ajralmaydi)', 390),)),
    )
    for base, amine, aname, prods in rows:
        for (cx, w, fill) in ((159.75, 88, rgb(213, 238, 239)), (251.9, 43, rgb(221, 244, 220))):
            pg.draw_rect((cx - w / 2, base - 11.3, cx + w / 2, base + 5.2), color=None, fill=fill,
                         width=0, radius=0.25)
        formula(pg, 159.75, base, amine)
        formula(pg, 251.9, base, 'HNO_2')
        mid(pg, 215, base, '+', L10, 11.57, grey)
        mid(pg, 159.75, base + 15, aname, L10B, 10.06, cap)
        mid(pg, 251.9, base + 15, 'nitrit kislota', L10B, 10.06, cap)
        ay = base - 3.7
        pg.draw_line((290, ay), (328, ay), color=rgb(34, 34, 34), width=0.7)
        pg.draw_polyline([(326.2, ay - 3), (330.8, ay), (326.2, ay + 3), (326.2, ay - 3)], color=None,
                         fill=rgb(34, 34, 34), width=0)
        for prod, name, cx in prods:
            formula(pg, cx, base, prod)
            mid(pg, cx, base + 15, name, L10B, 10.06, cap)
        if len(prods) == 2:
            mid(pg, 443, base, '+', L10, 11.57, grey)


TEAL_CAP = rgb(11, 116, 128)


# ---------------------------------------------------------------- 252, 255, 262–265

def p252_265(bk):
    pg = bk.page(252)
    pg.draw_rect((262.6, 658.8, 292.3, 670.6), color=None, fill=WHITE, width=0)
    put(pg, 263.1, 667.2, 'glykys', LI, 11.4, rgb(34, 34, 34), x1=292.0)

    pg = bk.page(255)
    pg.draw_rect((46, 744.6, 300, 749), color=None, fill=WHITE, width=0)
    pg.draw_line((42.9, 746.7), (300, 746.7), color=CYAN, width=0.6, dashes='[3.01 2.007] 0')

    pg = bk.page(262)                                     # serin + valin
    put(pg, 461.5, 680.1, '+', L, 17.6, rgb(68, 68, 68))

    pg = bk.page(263)                                     # "Umumiy tenglamalar" ramkasi
    erase_frame(pg, 42.9, 191.6, 542.3, 664.5)
    frame(pg, 42.75, 191.5, 542.25, 664.5, D62)

    pg = bk.page(264)                                     # "... turlari" ramkasi, ortiqcha chiziq
    erase_frame(pg, 57.1, 148.5, 556.4, 230.6)
    erase_frame(pg, 57.1, 241.8, 556.4, 619.0)
    pg.draw_rect((55, 624.5, 559, 634), color=None, fill=WHITE, width=0)
    frame(pg, 56.9, 148.4, 556.6, 230.6, D62)
    frame(pg, 56.9, 241.7, 556.6, 619.0, D62)

    pg = bk.page(265)                                     # Denaturatsiya ramkasi
    erase_frame(pg, 42.8, 375.4, 542.3, 536.9)
    frame(pg, 42.75, 375.4, 542.25, 536.9, D62)
    # qaytmas -> ko'pincha qaytmas
    pg.draw_rect((59.8, 402.5, 125, 415.6), color=None, fill=WHITE, width=0)
    put(pg, 60.5, 412.2, '(ko‘pincha', L10, 10.88, INK)
    put(pg, 60.5, 427.7, 'qaytmas)', L10, 10.88, INK)
    pg.draw_rect((383.5, 402.5, 540, 416), color=None, fill=WHITE, width=0)
    put(pg, 384.4, 412.2, '1° saqlanadi; ko‘pincha', L10, 10.88, INK)
    put(pg, 384.4, 427.7, 'qaytmas cho‘kma', L10, 10.88, INK)


# ---------------------------------------------------------------- 271–277

def notches(pg, rects):
    for r in rects:
        pg.draw_rect(r, color=None, fill=BANNER, width=0)


def p271_272_275(bk):
    pg = bk.page(271)
    notches(pg, ((29, 223.6, 42.2, 227.6), (545, 223.6, 555, 227.6)))
    bk.cover(271, (25, 575.6, 570, 781))                  # "Tasnifi" jadvaldan ajratildi
    bk.copy(271, (25, 575.6, 570, 771), 271, (25, 584.6))

    pg = bk.page(272)
    notches(pg, ((43.25, 261, 56.4, 264.4), (559.4, 261, 569.25, 264.4),
                 (43.25, 346.4, 56.4, 350.5), (559.4, 346.4, 569.25, 350.5)))
    pg = bk.page(275)
    notches(pg, ((29, 441.5, 42.4, 445.5), (545.3, 441.5, 555, 445.5)))


def p277(bk):
    bk.cover(277, (20, 126, 575, 781))
    for y0, y1, dy in ((126, 320, 13), (320, 386, 13), (386, 465, 13), (465, 585, 13),
                       (600, 691.5, -23), (691.5, 772, -13)):
        bk.copy(277, (20, y0, 575, y1), 277, (20, y0 + dy))
    pg = bk.page(277)
    d = 13
    notches(pg, ((29, 396 + d, 42.4, 399.4 + d), (545.3, 396 + d, 555, 399.4 + d), (29, 447.4 + d, 42.4, 450.5 + d),
                 (545.3, 447.4 + d, 555, 450.5 + d)))


# ---------------------------------------------------------------- "diyen", atamalar

def word(pg, x0, x1, base, s, font, size, color, center=False, cover=None, bg=WHITE):
    pg.draw_rect((x0 - .5, base - size * .76, (cover or x1) + .5, base + size * .24), color=None,
                 fill=bg, width=0)
    if center:
        mid(pg, (x0 + x1) / 2, base, s, font, size, color)
    else:
        put(pg, x0, base, s, font, size, color)


def band(pg, x0, x1, y0, y1):
    """sariq tagchiziqli sarlavha: eski matnni o'chirib, fonni o'z balandligida qayta bo'yaydi"""
    pg.draw_rect((x0, y0 - 1.2, x1, y1 + 1.2), color=None, fill=WHITE, width=0)
    pg.draw_rect((x0, y0, x1, y1), color=None, fill=rgb(255, 255, 102), width=0)


def terms(bk):
    pg = bk.page(273)
    band(pg, 62, 312, 483.5, 495.0)
    put(pg, 63.6, 492.4, 'Diyen monomerlar va sopolimerlanish', L10B, 12.95, INK)
    for base in (550.0, 619.1):
        word(pg, 81.9, 130.6, base, 'butadiyen-1,3', L10B, 7.77, TEAL_CAP, True)
    word(pg, 98.0, 190.2, 655.0, 'butadiyen-stirol kauchuk', L10B, 7.77, TEAL_CAP, True)

    pg = bk.page(275)
    word(pg, 58.5, 173.1, 611.8, 'izopren (2-metilbutadiyen-1,3)', L10B, 7.77, TEAL_CAP, True)

    pg = bk.page(276)
    for x0, x1, base, s in (
            (187.6, 229.3, 284.3, 'butadiyen'),
            (74.5, 153, 371.4, 'butadiyen-stirol'), (187.6, 281, 371.4, 'butadiyen + stirol'),
            (74.5, 150, 410.8, 'butadiyen-nitril'), (187.6, 243, 410.8, 'butadiyen +')):
        word(pg, x0, x1, base, s, L10, 10.88, INK)
    word(pg, 301.0, 349.6, 481.1, 'butadiyen-1,3', L10B, 7.77, TEAL_CAP, True)
    pg.draw_rect((69, 490, 388, 501), color=None, fill=WHITE, width=0)
    put(pg, 69.8, 498.1, 'sintetik kauchuk monomeri: etanoldan butadiyen olish (S. V. Lebedev)',
        L10, 10.36, rgb(122, 122, 140))

    pg = bk.page(279)
    word(pg, 61.4, 161.9, 534.3, 'Polibutadiyen (PB)', L10, 12.49, BLACK, cover=170)
    band(pg, 61.5, 372, 641.0, 652.5)
    put(pg, 62.5, 649.8, 'Polikondensatsiya orqali olinadigan polimerlar', L10B, 12.49, BLACK)

    pg = bk.page(280)
    word(pg, 75.7, 116.1, 660.9, 'Jelatin', L10, 12.49, BLACK, cover=122)


# ---------------------------------------------------------------- 282–287: ramkalarni zichlash

def odd_dx(src, dst):
    """toq betlarda matn 14,2 pt chaproqda"""
    return (0 if dst % 2 == 0 else -14.2) - (0 if src % 2 == 0 else -14.2)


def flow_blocks():
    r283 = [63.38, 85.13, 106.88, 128.63, 150.38, 172.13, 193.88, 215.63, 238.13]
    t283 = [501.4, 523.1, 544.9, 566.6, 588.4, 610.1, 631.9]
    r284 = [63.38, 85.13, 106.88, 128.63, 150.38, 172.13, 193.88, 215.63, 238.13, 259.88, 281.63, 303.38]
    t284 = [436.9, 458.6, 480.4, 502.1, 524.6, 546.4, 568.1, 589.9, 611.6, 633.4, 655.1]
    r285 = [63.38, 85.13, 106.88, 128.63, 150.38, 172.13]
    r286 = [63.38, 85.13, 106.88, 128.63, 150.38, 172.13, 193.88, 215.63, 238.13, 259.88, 281.63,
            303.38, 325.13, 347.0]
    s286 = [597.9, 633.9, 655.6, 677.4, 713.4, 749.4]
    u287 = [202.1, 223.9, 245.6, 281.6, 316.9, 339.4, 374.6, 397.1, 418.9]
    v287 = [516.9, 538.6, 573.9, 609.9, 645.9, 681.9, 703.6, 739.6]

    def tail(n, ys):
        """oxirgi ikki qator ajralmaydi"""
        a = [[(n, p, q)] for p, q in zip(ys, ys[1:])]
        if len(a) > 1:
            a[-2:] = [a[-2] + a[-1]]
        return a

    def table(first, *parts):
        chunks = [[first]]
        for p in parts:
            chunks += p
        return ('frame', chunks, 9)

    return [
        ('frame', [[(282, 69.6, 268.6)]], 9),
        ('frame', [[(282, 378.8, 616.0)]], 10),
        table((282, 695.6, 766.4), tail(283, r283)),
        ('banner', (283, 310.0, 408.5)),
        table((283, 430.6, t283[0]), tail(283, t283)),
        table((283, 705.6, 776.4), tail(284, r284)),
        table((284, 365.8, t284[0]), tail(284, t284)),
        table((284, 705.6, 776.4), tail(285, r285)),
        ('banner', (285, 245.0, 310.5)),
        ('frame', [[(285, 332.5, 633.0)]], 10),
        table((285, 705.6, 776.4), tail(286, r286)),
        ('banner', (286, 418.0, 482.0)),
        table((286, 499.4, s286[0]), tail(286, s286), [[(287, 63.38, 99.38)]]),
        table((287, 138.9, u287[0]), tail(287, u287)),
        table((287, 453.6, v287[0]), tail(287, v287)),
    ]


def reflow_ilova(bk):
    TOP, BOT, PT = 63.4, 778.0, 7.2
    for n in range(282, 288):
        bk.cover(n, (20, 50, 578, 781))

    def fx(n):
        return (57.1, 552.4) if n % 2 == 0 else (42.9, 538.2)

    def place(seg, m, y):
        n, y0, y1 = seg
        x0, x1 = fx(n)
        dx = odd_dx(n, m)
        bk.copy(n, (x0 + 1.4, y0 - .4, x1 - 1.4, y1 + .4), m, (x0 + 1.4 + dx, y - .4))
        return y1 - y0

    page, y, prev = 282, TOP, None
    blocks = flow_blocks()
    log = []
    for i, b in enumerate(blocks):
        if b[0] == 'banner':
            n, y0, y1 = b[1]
            h = y1 - y0
            nxt = blocks[i + 1]
            need = h + 6 + PT + sum(s[2] - s[1] for s in nxt[1][0]) + nxt[2]
            gap = 0 if y == TOP else 12
            if y + gap + need > BOT:
                page, y, gap = page + 1, TOP, 0
            bk.copy(n, (20, y0, 575, y1), page, (20 + odd_dx(n, page), y + gap))
            log.append(('banner', n, page, round(y + gap, 1)))
            y, prev = y + gap + h, 'banner'
            continue
        _, chunks, pb = b
        heights = [sum(s[2] - s[1] for s in c) for c in chunks]
        gap = 0 if y == TOP else (10 if prev == 'banner' else 8)
        if y + gap + PT + heights[0] + (pb if len(chunks) == 1 else 0) > BOT:
            page, y, gap = page + 1, TOP, 0
        start, cy, top = y + gap, y + gap + PT, True
        for j, (c, h) in enumerate(zip(chunks, heights)):
            if cy + h + (pb if j == len(chunks) - 1 else 0) > BOT:
                x0, x1 = fx(page)
                frame(bk.page(page), x0, start, x1, cy + .4, top=top, bottom=False)
                page, start, cy, top = page + 1, TOP, TOP, False
            for seg in c:
                cy += place(seg, page, cy)
        x0, x1 = fx(page)
        frame(bk.page(page), x0, start, x1, cy + pb, top=top)
        log.append(('frame', chunks[0][0][0], page, round(start, 1), round(cy + pb, 1)))
        y, prev = cy + pb, 'frame'
    return log


def apply(bk):
    p242(bk)
    p244_249(bk)
    p250(bk)
    p252_265(bk)
    p271_272_275(bk)
    p277(bk)
    terms(bk)
    reflow_ilova(bk)
