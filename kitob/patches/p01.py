"""p01: 1-10 betlar (0-based 0..9) tuzatishlari."""
import math
import pymupdf

R = 'lmroman10-regular.otf'
B = 'lmroman10-bold.otf'
I = 'lmroman10-italic.otf'
S8 = 'lmroman8-regular.otf'
S6 = 'lmroman6-regular.otf'
TEAL = (0.082, 0.627, 0.639)   # 0x15a0a3
CYAN = (0.0, 0.8, 1.0)
THIN = 1.83                    # ", " dagi ingichka bo'shliq (TeX \, )

_fc = {}


def _font(L, key):
    if key not in _fc:
        _fc[key] = pymupdf.Font(fontfile=L.FILES[key])
    return _fc[key]


def tw(L, s, key=R, size=10.91):
    w = 0.0
    parts = s.split('\u2009')
    for i, p in enumerate(parts):
        w += _font(L, key).text_length(p, fontsize=size)
        if i < len(parts) - 1:
            w += THIN
    return w


def put(L, page, x, y, s, key=R, size=10.91, color=(0, 0, 0)):
    """matn yozadi (\u2009 = ingichka bo'shliq), keyingi x ni qaytaradi"""
    parts = s.split('\u2009')
    for i, p in enumerate(parts):
        if p:
            L.text(page, (x, y), p, font=key, size=size, color=color)
            x += _font(L, key).text_length(p, fontsize=size)
        if i < len(parts) - 1:
            x += THIN
    return x


def sub(L, page, x, y, s, size=7.97, dy=1.65):
    return put(L, page, x, y + dy, s, S8, size)


def rwidth(L, rs):
    """runs: [(text, key, size, dy, color)] umumiy kengligi"""
    return sum(tw(L, t, k, s) for (t, k, s, dy, c) in rs)


def runs(L, page, x, y, rs):
    for (t, k, s, dy, c) in rs:
        x = put(L, page, x, y + dy, t, k, s, c)
    return x


def N(t):
    return (t, R, 10.91, 0, (0, 0, 0))


def SB(t):
    return (t, S8, 7.97, 1.65, (0, 0, 0))


def copy_from(L, doc, dst_page, src_pno, clip, dx, dy):
    """boshqa (yoki shu) betning asl nusxasidan bo'lakni dst_page ga ko'chiradi (cover qilmaydi)"""
    src = L.orig(doc, 0)
    clip = pymupdf.Rect(clip)
    dst_page.show_pdf_page(clip + (dx, dy, dx, dy), src, src_pno, clip=clip, overlay=True)


def dashed_path(page, pts_ops, color=CYAN, width=0.6):
    """pts_ops: ('M',x,y) ('L',x,y) ('C',x1,y1,x2,y2,x3,y3) ketma-ketligi, [3 2] punktir"""
    sh = page.new_shape()
    cur = None
    for op in pts_ops:
        if op[0] == 'M':
            cur = pymupdf.Point(op[1], op[2])
        elif op[0] == 'L':
            p = pymupdf.Point(op[1], op[2])
            sh.draw_line(cur, p)
            cur = p
        elif op[0] == 'C':
            p1 = pymupdf.Point(op[1], op[2])
            p2 = pymupdf.Point(op[3], op[4])
            p3 = pymupdf.Point(op[5], op[6])
            sh.draw_bezier(cur, p1, p2, p3)
            cur = p3
    sh.finish(color=color, width=width, dashes='[3 2] 0', closePath=False, lineCap=0)
    sh.commit(overlay=True)


def reframe(L, page, xl, xr, y_old, r_old, y_new, r=7.6, y0=None, down_origin=None, shrink=False,
            verts_keep=()):
    """ramka pastki chizig'ini y_old dan y_new ga ko'chiradi (punktir fazasini moslab).
    y0: tomonlar yo'lining pastdan boshlanish y si (yuqoriga chizilgan), down_origin: pastga
    chizilgan qisqa bo'lak boshlanish y si."""
    ya = y_old - r_old                       # eski yoy boshlanishi
    ys = min(ya, y_new - r)
    ys += 1.5
    if down_origin is not None:
        k = math.ceil((ys - down_origin) / 5.0)
        s = down_origin + 5 * k
    else:
        k = math.floor((y0 - 3 - ys) / 5.0)
        s = y0 - 3 - 5 * k
    yc = y_new - r                           # yangi yoy boshlanishi
    if shrink:
        L.cover(page, (xl - 2.5, s - 1.95, xr + 2.5, y_old + 1.5), (1, 1, 1))
    else:
        L.cover(page, (xl - 2.5, s - 1.95, xl + r_old + 2.5, y_old + 1.5), (1, 1, 1))
        L.cover(page, (xr - r_old - 2.5, s - 1.95, xr + 2.5, y_old + 1.5), (1, 1, 1))
        L.cover(page, (xl + r_old + 2.5, y_old - 0.8, xr - r_old - 2.5, y_old + 0.8), (1, 1, 1))
    mid = (xl + xr) / 2.0
    k0 = 0.5523 * r
    dashed_path(page, [('M', xl, s), ('L', xl, yc),
                       ('C', xl, yc + k0, xl + r - k0, y_new, xl + r, y_new),
                       ('L', mid, y_new)])
    dashed_path(page, [('M', xr, s), ('L', xr, yc),
                       ('C', xr, yc + k0, xr - r + k0, y_new, xr - r, y_new),
                       ('L', mid, y_new)])


def apply(doc, L):
    p1(doc, L)
    p2(doc, L)
    p3(doc, L)
    p4(doc, L)
    p5(doc, L)
    p6(doc, L)
    p7_8(doc, L)
    p9(doc, L)
    p10(doc, L)


# ---------------------------------------------------------------- 1-bet
def p1(doc, L):
    pg = doc[0]
    # 1-band, 2-qator: "Tarkibida doim C; ko'pincha H, O, N, ..."
    y = 272.7
    L.cover(pg, (154.0, 262.5, 455.0, 277.0), (1, 1, 1))
    x = 154.6
    x = put(L, pg, x, y, ' ')
    x = put(L, pg, x, y, 'C', B, 10.91, TEAL)
    x = put(L, pg, x, y, '; ko\u2018pincha ')
    x = put(L, pg, x, y, 'H', B, 10.91, TEAL)
    x = put(L, pg, x, y, ',\u2009O,\u2009N,\u2009S,\u2009P, galogenlar (F,\u2009Cl,\u2009Br,\u2009I) bo\u2018ladi.')

    # 2-band jadvali pastki chegarasi: jadvalni yopish, ramkani pastga tushirish
    L.cover(pg, (66.0, 738.2, 544.0, 739.6), (1, 1, 1))
    reframe(L, pg, 56.7, 552.8, 738.9, 6.0, 751.5, r=7.6, y0=769.5)
    # jadval pastki chizig'i
    pg.draw_line((102.55, 742.7), (506.9, 742.7), color=CYAN, width=0.5)
    for xv in (102.8, 137.1):
        pg.draw_line((xv, 737.6), (xv, 742.7), color=CYAN, width=0.5)


# ---------------------------------------------------------------- 2-bet
def p2(doc, L):
    pg = doc[1]
    # 1-bet jadvalidan qolgan bo'lak (yolg'iz chiziq va "q" dumi)
    L.cover(pg, (87.0, 63.0, 494.5, 66.2), (1, 1, 1))
    L.cover(pg, (127.5, 55.0, 136.0, 62.05), (1, 1, 1))
    for xv in (88.38, 122.65, 492.27):
        L.cover(pg, (xv - 0.45, 55.0, xv + 0.45, 63.0), (1, 1, 1))
    # xatboshi qator oralig'i
    pg2 = pg
    # (line 1: baseline 80.6, line 2: baseline ~103.4)
    L.move(doc, 1, (53.5, 91.0, 530.0, 113.0), 0, -4.6, bg=(1, 1, 1))
    L.move(doc, 1, (53.5, 70.5, 530.0, 85.2), 0, 5.0, bg=(1, 1, 1))

    # 3-band jadvali: Tarkibi
    L.cover(pg, (187.5, 196.8, 333.0, 209.8), (1, 1, 1))
    put(L, pg, 188.3, 206.4, 'doim C; elementlar kam')
    L.cover(pg, (187.5, 210.6, 260.0, 223.0), (1, 1, 1))
    put(L, pg, 188.3, 219.9, '(C,\u2009H,\u2009O,\u2009N va b.)')
    # Qizdirilganda
    L.cover(pg, (187.5, 264.5, 312.0, 277.8), (1, 1, 1))
    put(L, pg, 188.3, 274.3, 'ko\u2018pi yonadi yoki parchalanadi')
    # 4-band oxirgi band: NaOH -> fenol
    L.cover(pg, (320.0, 651.8, 527.5, 664.5), (1, 1, 1))
    words = ['fenolda', 'va', 'sirka', 'kislotada', 'har', 'xil', 'xossa']
    x0, x1 = 320.6, 526.2
    tot = sum(tw(L, w) for w in words)
    gap = (x1 - x0 - tot) / (len(words) - 1)
    x = x0
    for w in words:
        put(L, pg, x, 661.2, w)
        x += tw(L, w) + gap


def p3(doc, L):
    pg = doc[2]
    W = (1, 1, 1)
    # --- "C" va "C*" belgilarini chizmaning chap tomoniga (2s yozuvi ustiga) ko'chirish
    L.move(doc, 2, (280.3, 179.8, 297.8, 196.6), -122.6, 0, bg=W)
    L.move(doc, 2, (451.0, 180.0, 473.5, 196.6), -125.8, 0, bg=W)
    # --- "+E" strelkasi 2s yozuviga tegmasin
    L.cover(pg, (302.0, 198.5, 337.8, 219.5), W)
    y = 213.7
    pg.draw_line((276.0, y), (318.2, y), color=(0, 0, 0), width=0.8)
    pg.draw_line((315.6, y - 2.5), (318.6, y), color=(0, 0, 0), width=0.8, )
    pg.draw_line((315.6, y + 2.5), (318.6, y), color=(0, 0, 0), width=0.8)
    xe = 288.6
    xe = put(L, pg, xe, 208.7, '+', R, 10.91)
    put(L, pg, xe + 0.3, 208.7, 'E', I, 10.91)
    # o'ng sxemadagi "2s" yozuvini qayta joylash (chap sxemadagi 2s dan nusxa)
    copy_from(L, doc, pg, 2, (158.2, 206.8, 170.6, 219.0), 167.8, 0)
    # --- 5-band 3-qator
    L.cover(pg, (82.0, 339.4, 473.0, 352.5), W)
    put(L, pg, 83.0, 348.8,
        'Uglerod atomlari o\u2018zaro va boshqa elementlar (H,\u2009O,\u2009N,\u2009Hal) bilan mustahkam bog\u2018lanadi.')
    # --- 6-band: sp-belgilari 4-betga (chizma bilan birga) ko'chiriladi, ramka qisqartiriladi
    reframe(L, pg, 56.7, 552.8, 705.6, 6.0, 688.0, r=7.6, y0=818.3, shrink=True)


def p4(doc, L):
    pg = doc[3]
    W = (1, 1, 1)
    DY = 24.0
    # 2-ramkani pastga siljitish
    L.move(doc, 3, (30.0, 186.0, 565.0, 530.0), 0, DY, bg=W)
    # 1-ramka pastki chegarasini pastga cho'zish
    reframe(L, pg, 42.45, 538.5, 181.1, 6.0, 181.1 + DY, r=7.6, down_origin=174.5)
    # chizmani ramka tepasidan pastga tushirish
    L.move(doc, 3, (46.0, 63.6, 535.0, 178.0), 0, DY, bg=W)
    # 3-betda ramka tagida qolib ketgan sp-belgilarini chizma ustiga
    copy_from(L, doc, pg, 2, (212.0, 690.5, 422.0, 705.0), -14.3, -620.5)


def p5(doc, L):
    pg = doc[4]
    W = (1, 1, 1)
    L.cover(pg, (409.0, 127.0, 504.0, 224.0), W)
    cx, cy = 450.8, 175.1
    STROKE = (0.42, 0.35, 0.82)
    FILL = (0.84, 0.82, 0.97)

    def P(x, y, a):
        ca, sa = math.cos(a), math.sin(a)
        return pymupdf.Point(cx + x * ca + y * sa, cy - x * sa + y * ca)

    def lobe(a, big=True):
        sh = pg.new_shape()
        if big:
            Ln, w = 37.0, 10.0
            seg = [((0, 0), (4, -7), (14, -w), (0.62 * Ln, -w)),
                   ((0.62 * Ln, -w), (0.9 * Ln, -w), (Ln, -0.45 * w), (Ln, 0)),
                   ((Ln, 0), (Ln, 0.45 * w), (0.9 * Ln, w), (0.62 * Ln, w)),
                   ((0.62 * Ln, w), (14, w), (4, 7), (0, 0))]
        else:
            seg = [((0, 0), (-1.5, -3.8), (-8.5, -4.6), (-9.6, 0)),
                   ((-9.6, 0), (-8.5, 4.6), (-1.5, 3.8), (0, 0))]
        for (p0, c1, c2, p1) in seg:
            sh.draw_bezier(P(*p0, a), P(*c1, a), P(*c2, a), P(*p1, a))
        sh.finish(color=STROKE, fill=FILL, width=0.6, closePath=True)
        sh.commit(overlay=True)

    angs = [math.radians(30), math.radians(150), math.radians(270)]
    for a in angs:
        lobe(a, big=True)
    for a in angs:
        lobe(a, big=False)
    pg.draw_circle((cx, cy), 1.45, color=STROKE, fill=STROKE, width=0.3)
    # 120 gradus yoyi (ikki uchi strelkali) va yozuvi
    r = 46.0
    a0, a1 = math.radians(30), math.radians(-90)
    n = 40
    pts = []
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        pts.append(pymupdf.Point(cx + r * math.cos(t), cy - r * math.sin(t)))
    pg.draw_polyline(pts, color=(0, 0, 0), width=0.72)

    def head(tip, d):
        L_, hw = 4.6, 1.9
        dl = math.hypot(*d)
        u = (d[0] / dl, d[1] / dl)
        nrm = (-u[1], u[0])
        b = (tip[0] - u[0] * L_, tip[1] - u[1] * L_)
        tri = [pymupdf.Point(*tip), pymupdf.Point(b[0] + nrm[0] * hw, b[1] + nrm[1] * hw),
               pymupdf.Point(b[0] - nrm[0] * hw, b[1] - nrm[1] * hw)]
        pg.draw_polyline(tri, color=(0, 0, 0), fill=(0, 0, 0), width=0.3, closePath=True)

    head((pts[0].x, pts[0].y), (-0.5, -0.866))
    head((pts[-1].x, pts[-1].y), (-1.0, 0.0))
    put(L, pg, 494.5, 201.0, '120\u00b0', 'lmroman8-bold.otf', 7.2)


def p6(doc, L):
    pg = doc[5]
    W = (1, 1, 1)
    # jadval sarlavhasi
    bg = L.sample(pg, (148.0, 521.0, 151.0, 523.0), margin=0.5)
    L.cover(pg, (66.0, 519.3, 151.8, 537.0), bg)
    put(L, pg, 70.7, 531.8, 'Oks. darajasi', B, 10.91)
    # oxirgi xatboshi: "CH2OH —" / "−1." bo'linishi
    L.cover(pg, (413.5, 718.8, 527.5, 732.3), W)
    rs = [
        [N('CH'), SB('3'), N(':')],
        [N('\u22123,')],
        [N('CH'), SB('2'), N('OH:')],
        [N('\u22121.')],
    ]
    wid = [rwidth(L, r_) for r_ in rs]
    gap = (526.2 - 414.3 - sum(wid)) / (len(rs) - 1)
    x = 414.3
    for r_, w_ in zip(rs, wid):
        runs(L, pg, x, 728.0, r_)
        x += w_ + gap
    L.cover(pg, (54.0, 732.6, 290.0, 746.8), W)
    y2 = 741.6
    x = 54.9
    x = runs(L, pg, x, y2, [N('CH'), SB('3'), N(' \u2013COOH:')])
    x += 4.9
    x = runs(L, pg, x, y2, [N('CH'), SB('3'), N(':'), N(' \u22123,'), N(' COOH:')])
    x += 4.9
    runs(L, pg, x, y2, [N('+3.')])


def p7_8(doc, L):
    W = (1, 1, 1)
    p7 = doc[6]
    p8 = doc[7]
    # ---- 7-bet: "Azotli birikmalar" qatorini shu betga olib kirish, ramkani pastroqda yopish
    reframe(L, p7, 56.7, 552.8, 742.1, 6.0, 779.0, r=7.6, y0=781.5)
    DX, DY = 14.4, 680.5
    for (x0, x1) in ((57.0, 166.5), (168.0, 309.2), (310.5, 525.9)):
        copy_from(L, doc, p7, 7, (x0, 63.7, x1, 91.0), DX, DY)
    for xv in (69.1, 181.4, 324.2):
        p7.draw_line((xv, 739.5), (xv, 771.9), color=CYAN, width=0.5)
    p7.draw_line((541.0, 739.5), (541.0, 771.9), color=CYAN, width=0.6, dashes='[3 2] 0')
    p7.draw_line((69.1, 771.9), (541.0, 771.9), color=CYAN, width=0.5)
    # ---- 8-bet: ko'chirilgan qatorni olib tashlash, mazmunni yuqoriga surish
    L.cover(p8, (54.0, 58.4, 527.8, 59.6), W)
    L.cover(p8, (54.0, 59.5, 527.8, 62.1), W)
    L.cover(p8, (54.0, 62.9, 527.8, 92.0), W)
    L.cover(p8, (41.0, 69.0, 44.0, 104.0), W)
    L.cover(p8, (536.8, 69.0, 540.0, 104.0), W)
    L.move(doc, 7, (30.0, 104.0, 565.0, 775.0), 0, -35.0, bg=W)


def p9(doc, L):
    pg = doc[8]
    W = (1, 1, 1)
    # IUPAC yillari
    L.cover(pg, (313.8, 599.3, 346.0, 612.0), W)
    put(L, pg, 314.3, 608.8, '1979, 1993).')
    # C4H8 tarmog'i: ramkadan chiqib ketgan buten-1 formulasi
    # 1) quti va strelkalarni 10 pt chapga, buten-2 formula va yozuvini ham
    L.move(doc, 8, (380.0, 392.0, 520.0, 440.6), -10.0, 0, bg=W)
    L.move(doc, 8, (334.0, 439.8, 437.0, 471.0), -10.0, 0, bg=W)
    # 2) formula va yozuv (ramka ichiga sig'adigan qilib)
    L.cover(pg, (462.0, 439.8, 571.0, 455.4), W)
    L.cover(pg, (496.0, 458.6, 536.0, 471.0), W)
    y = 451.0
    x0 = 442.0
    x = x0
    G = 0.3
    D = 1.5
    x = runs(L, pg, x, y, [N('CH'), SB('2')])
    x = put(L, pg, x + G, y, '=')
    x = put(L, pg, x + G, y, 'CH')
    x = put(L, pg, x + D, y, '\u2013')
    x = runs(L, pg, x + D, y, [N('CH'), SB('2')])
    x = put(L, pg, x + D, y, '\u2013')
    x = runs(L, pg, x + D, y, [N('CH'), SB('3')])
    xc = (x0 + x) / 2.0
    put(L, pg, xc - tw(L, 'buten-1') / 2.0, 467.8, 'buten-1')
    # 3) o'ng strelkani qayta chizish
    L.cover(pg, (441.0, 410.9, 512.0, 441.2), W)
    tip = (xc, 438.2)
    st = (440.6, 410.6)
    dx, dy = tip[0] - st[0], tip[1] - st[1]
    dl = math.hypot(dx, dy)
    u = (dx / dl, dy / dl)
    n_ = (-u[1], u[0])
    pg.draw_line(st, (tip[0] - u[0] * 0.8, tip[1] - u[1] * 0.8), color=CYAN, width=0.8)
    for sg in (1, -1):
        e = (tip[0] - u[0] * 3.6 + sg * n_[0] * 2.0, tip[1] - u[1] * 3.6 + sg * n_[1] * 2.0)
        pg.draw_line(e, tip, color=(0.08, 0.63, 0.64), width=0.8)
    # ramkaning o'ng chizig'i (cover olib ketgan bo'lagi)
    pg.draw_line((552.8, 439.3), (552.8, 457.3), color=CYAN, width=0.6, dashes='[3 2] 0')


def p10(doc, L):
    pg = doc[9]
    W = (1, 1, 1)
    # ---- "H2SO4, 170 °C"
    L.cover(pg, (286.8, 747.0, 339.5, 759.4), W)
    pg.draw_line((286.8, 748.5), (339.5, 748.5), color=CYAN, width=0.5)
    rs = [('H', S8, 7.97, 0, (0, 0, 0)), ('2', S6, 5.98, 1.0, (0, 0, 0)),
          ('SO', S8, 7.97, 0, (0, 0, 0)), ('4', S6, 5.98, 1.0, (0, 0, 0)),
          (', 170 \u00b0C', S8, 7.97, 0, (0, 0, 0))]
    wd = rwidth(L, rs)
    runs(L, pg, 313.4 - wd / 2.0, 755.7, rs)
    # ---- jadvalning yarim ko'rinib qolgan keyingi qatori (11-betda to'liq) olib tashlanadi, ramka yopiladi
    L.cover(pg, (87.0, 769.4, 494.5, 778.8), W)
    reframe(L, pg, 42.5, 538.6, 771.3, 6.0, 776.5, r=7.6, y0=925.5)
    # ---- alanin: Fisher proyeksiyasi (COOH tepada, CH3 pastda; L: NH2 chapda, D: NH2 o'ngda)
    T = 'texgyretermes-regular.otf'
    sz, ssz = 12.03, 8.91
    TX = [('x', T, sz, 0, (0, 0, 0))]

    def grp(parts):
        return [(t, T, (ssz if sb else sz), (2.7 if sb else 0), (0, 0, 0)) for (t, sb) in parts]

    COOH = [('COOH', 0)]
    CH3 = [('CH', 0), ('3', 1)]
    H2N = [('H', 0), ('2', 1), ('N', 0)]
    HH = [('H', 0)]
    # chap (L)
    L.cover(pg, (181.0, 345.0, 207.0, 363.0), W)
    L.cover(pg, (140.5, 375.0, 165.6, 392.5), W)
    L.cover(pg, (222.8, 375.0, 259.5, 392.5), W)
    L.cover(pg, (188.0, 405.0, 200.5, 421.0), W)
    # o'ng (D)
    L.cover(pg, (373.5, 345.0, 399.5, 363.0), W)
    L.cover(pg, (322.0, 375.0, 358.6, 392.5), W)
    L.cover(pg, (415.4, 375.0, 440.0, 392.5), W)
    L.cover(pg, (380.5, 405.0, 393.0, 421.0), W)

    def centered(cx, y, parts):
        r_ = grp(parts)
        runs(L, pg, cx - rwidth(L, r_) / 2.0, y, r_)

    def right_al(xr, y, parts):
        r_ = grp(parts)
        runs(L, pg, xr - rwidth(L, r_), y, r_)

    def left_al(xl, y, parts):
        runs(L, pg, xl, y, grp(parts))

    Lc, Rc = 194.1, 386.6
    centered(Lc, 357.2, COOH)
    right_al(164.6, 387.4, H2N)
    left_al(223.8, 387.4, HH)
    centered(Lc, 416.3, CH3)
    centered(Rc, 357.2, COOH)
    right_al(357.2, 387.4, HH)
    left_al(416.4, 387.4, H2N)
    centered(Rc, 416.3, CH3)
