"""p03: 21-30-betlar (0-based 20..29) tuzatishlari."""
import pymupdf

WHITE = (1, 1, 1)
CY = (0.0, 0.8, 1.0)
R = 6.76          # ramka burchak radiusi
FREG = 'texgyretermes-regular.otf'
FBOLD = 'texgyretermes-bold.otf'


# ----------------------------------------------------------------- yordamchilar
def mvs(doc, L, pno, items):
    """items: (rect, dx, dy[, bg]); avval hammasini yopadi, keyin siljitilgan nusxalarni qo'yadi"""
    page = doc[pno]
    src = L.orig(doc, pno)
    cols = []
    for it in items:
        bg = it[3] if len(it) > 3 else None
        cols.append(bg if bg is not None else L.sample(page, pymupdf.Rect(it[0])))
    for it, c in zip(items, cols):
        L.cover(page, it[0], c)
    for it in items:
        r = pymupdf.Rect(it[0])
        page.show_pdf_page(r + (it[1], it[2], it[1], it[2]), src, pno, clip=r, overlay=True)


def _stroke(page, sh):
    sh.finish(color=CY, fill=None, width=0.75, dashes='[2.25 1.8] 0', closePath=False)
    sh.commit(overlay=True)


def reframe_bottom(page, x0, x1, y_old, y_new):
    top = min(y_old, y_new) - R - 0.8
    for xa, xb in ((x0 - 1.1, x0 + R + 1.6), (x1 - R - 1.6, x1 + 1.1)):
        L_cover(page, (xa, top, xb, y_old + 1.7))
    L_cover(page, (x0 + R, y_old - 0.8, x1 - R, y_old + 1.7))
    sh = page.new_shape()
    sh.draw_line((x0, top), (x0, y_new - R))
    sh.draw_bezier((x0, y_new - R), (x0, y_new - 3.03), (x0 + 3.03, y_new), (x0 + R, y_new))
    sh.draw_line((x0 + R, y_new), (x1 - R, y_new))
    sh.draw_bezier((x1 - R, y_new), (x1 - 3.03, y_new), (x1, y_new - 3.03), (x1, y_new - R))
    sh.draw_line((x1, y_new - R), (x1, top))
    _stroke(page, sh)


def reframe_top(page, x0, x1, y_old, y_new):
    bot = max(y_old, y_new) + R + 0.8
    for xa, xb in ((x0 - 1.1, x0 + R + 1.6), (x1 - R - 1.6, x1 + 1.1)):
        L_cover(page, (xa, min(y_old, y_new) - 1.7, xb, bot))
    L_cover(page, (x0 + R, y_old - 1.7, x1 - R, y_old + 0.6))
    sh = page.new_shape()
    sh.draw_line((x0, bot), (x0, y_new + R))
    sh.draw_bezier((x0, y_new + R), (x0, y_new + 3.03), (x0 + 3.03, y_new), (x0 + R, y_new))
    sh.draw_line((x0 + R, y_new), (x1 - R, y_new))
    sh.draw_bezier((x1 - R, y_new), (x1 - 3.03, y_new), (x1, y_new + 3.03), (x1, y_new + R))
    sh.draw_line((x1, y_new + R), (x1, bot))
    _stroke(page, sh)


def L_cover(page, rect):
    page.draw_rect(pymupdf.Rect(rect), color=None, fill=WHITE, width=0, overlay=True)


def tlen(L, text, size, font=FREG):
    return pymupdf.Font(fontfile=L.FILES[font]).text_length(text, size)


def put(L, page, x, y, s, size, font=FREG, color=(0, 0, 0)):
    L.text(page, (x, y), s, font=font, size=size, color=color)


# ----------------------------------------------------------------- sahifalar
def p21(doc, L):
    page = doc[20]
    # [0] jadval pastki chizig'i ramkaga tegib turgan: ramkani 7 pt pastga tushirish
    reframe_bottom(page, 51.12, 543.88, 764.5, 771.5)
    # [1] "bilan" ortiqcha: qatorni qayta yoyish
    words = ['xossasiga', 'qarab', 'berilgan', 'an’anaviy', '(trivial)', 'nomlar.',
             'Nomning', 'tuzilishi', 'qat’iy', 'qoidaga', 'bog‘liq']
    size = 11.75
    ws = [tlen(L, w, size) for w in words]
    avail = 529.8 - 65.5
    extra = 1.45
    ngap = len(words) - 1
    g = (avail - sum(ws)) / (ngap + (extra - 1))
    L_cover(page, (65.0, 231.8, 531.0, 244.2))
    L_cover(page, (65.0, 245.5, 131.5, 258.2))
    x = 65.5
    for i, (w, wl) in enumerate(zip(words, ws)):
        put(L, page, x, 241.3, w, size)
        x += wl + g * (extra if w == 'nomlar.' else 1)
    put(L, page, 65.5, 253.4, 'emas.', size)


def p22(doc, L):
    page = doc[21]
    # [2] yuqoridagi ramka jadvalga yopishgan: ramka tepasini 5 pt yuqoriga ko'tarish
    reframe_top(page, 51.12, 543.88, 66.5, 61.5)
    # [3] jadval 3- va 4-qator orasida uzilgan: pastki qismni 8 pt yuqoriga siljitish,
    #     ramka pastini ham 8 pt yuqoriga, undan keyingi ramkani ham 8 pt yuqoriga
    mvs(doc, L, 21, [((55, 411.9, 541, 474.6), 0, -8.0, WHITE)])
    reframe_bottom(page, 51.12, 543.88, 483.5, 475.5)
    mvs(doc, L, 21, [((40, 494, 555, 782), 0, -8.0, WHITE)])


def p23(doc, L):
    page = doc[22]
    # [5] "Br" ramka tepasiga tegib turibdi: ramka tepasini 5 pt yuqoriga ko'tarish
    reframe_top(page, 51.12, 543.88, 66.5, 61.5)


def p24(doc, L):
    page = doc[23]
    # [7] jadval 4- va 5-qator orasida uzilgan: pastki qismni 8 pt yuqoriga, ramka pastini ham
    mvs(doc, L, 23, [((55, 571.4, 541, 695.0), 0, -8.0, WHITE)])
    reframe_bottom(page, 51.12, 543.88, 704.25, 696.25)
    # [8] 8-qatordagi haddan tashqari kengaygan so'z oralari: tabiiy (biroz kengroq) oraliq
    words = ['Raqam', 'va', 'harf', 'orasiga', 'tire', '(–)', 'qo‘yiladi;', 'nom', 'bir', 'so‘z',
             'bo‘lib', 'yoziladi:']
    size = 11.7
    L_cover(page, (111.5, 659.0, 520.0, 671.2))
    x = 112.1
    for w in words:
        put(L, page, x, 667.7, w, size)
        x += tlen(L, w, size) + 4.6


def p25(doc, L):
    page = doc[24]
    # [9] qizil raqamlar atomlar ustiga markazlanadi (atomning tepasida bog' bo'lsa, bog'dan o'ngga)
    digs = [  # (digit bbox, dx)
        ((109.0, 135.5, 113.8, 148.1), -13.4), ((140.1, 136.2, 145.0, 148.8), -6.9),
        ((171.3, 136.1, 176.2, 148.7), -13.05), ((202.5, 135.6, 207.4, 148.2), -13.4),
        ((233.7, 135.5, 238.6, 148.1), -13.4), ((264.9, 135.4, 269.7, 148.0), -13.35),
        ((352.7, 150.3, 358.5, 165.5), -16.15), ((390.2, 151.1, 396.1, 166.4), -8.9),
        ((427.8, 151.0, 433.7, 166.2), -15.95), ((465.4, 151.1, 471.2, 166.4), -8.9),
        ((503.0, 150.1, 508.8, 165.4), -16.1)]
    mvs(doc, L, 24, [((r[0] - 0.3, r[1], r[2] + 0.3, r[3]), dx, 0.0, WHITE) for r, dx in digs])
    # [10] chap ichki ramka: matn bloki 6 pt yuqoriga (C9H20 ramka chizig'iga tegmasin)
    mvs(doc, L, 24, [((72, 207.0, 285, 274.2), 0, -6.0, WHITE)])
    # [11] "Yodda tuting" bloki tepasi to'g'ri burchakli bo'lib qolgan: yumaloq tepa
    col = (0.86667, 0.9451, 0.94902)
    x0, x1, yt, yb, r = 51.02, 544.26, 492.0, 498.9, 8.0
    k = 0.5523 * r
    sh = page.new_shape()
    sh.draw_line((x0, yb), (x0, yt + r))
    sh.draw_bezier((x0, yt + r), (x0, yt + r - k), (x0 + r - k, yt), (x0 + r, yt))
    sh.draw_line((x0 + r, yt), (x1 - r, yt))
    sh.draw_bezier((x1 - r, yt), (x1 - r + k, yt), (x1, yt + r - k), (x1, yt + r))
    sh.draw_line((x1, yt + r), (x1, yb))
    sh.finish(color=None, fill=col, closePath=True, width=0)
    sh.commit(overlay=True)


def p26(doc, L):
    page = doc[25]
    # [13] rasm kartochkalari: teglar bir xil balandlikda, teg va matn orasida bo'shliq
    mvs(doc, L, 25, [
        ((107.9, 201.8, 152.0, 217.9), 0, 3.03, WHITE),
        ((72, 218.0, 188, 257.8), 0, 7.0, WHITE),
        ((272.8, 197.9, 322.5, 213.9), 0, 7.05, WHITE),
        ((245, 213.95, 350, 254.0), 0, 11.0, WHITE),
        ((440.5, 208.6, 490.2, 224.5), 0, -3.7, WHITE),
        ((393, 224.6, 537, 251.5), 0, 0.2, WHITE),
    ])
    # [14] 1-qator: so'z oralari haddan tashqari kengaygan -> tabiiy oraliq
    w = [('Dastlabki', 222.2, 275.9), ('vakili', 286.0, 315.9), ('–', 326.0, 332.4),
         ('metan', 342.5, 377.6), ('CH4', 387.8, 413.0), ('tabiatda', 422.4, 463.5),
         ('o‘simlik', 472.3, 510.1), ('va', 518.8, 529.8)]
    mv = []
    x = 222.2
    for name, a, b in w:
        y1 = 466.8
        mv.append(((a - 0.4, 450.0, b + 0.4, y1), x - a, 0.0, WHITE))
        x += (b - a) + 5.0
    mvs(doc, L, 25, mv)
    # [15] strelka H2O ga yopishgan: strelkani o'ngga siljitish
    mvs(doc, L, 25, [((281.9, 695.8, 295.4, 712.8), 13.5, 0.0, WHITE)])


def p27(doc, L):
    # [16] strelka uchi mahsulotga yopishgan: mahsulot (formula + nomi) 3.5 pt o'ngga;
    #      "1200 °C" yozuvi strelka chizig'iga tegmasin: 1.5 pt yuqoriga
    rows = [(348.8, 310.9, 340.9), (346.4, 371.6, 401.6), (343.2, 417.0, 446.9),
            (340.3, 462.3, 492.3), (341.8, 507.6, 537.6), (339.0, 552.9, 582.9),
            (339.4, 598.2, 628.2), (354.9, 687.0, 716.9), (336.1, 732.3, 762.3)]
    items = [((px - 1.8, yt - 0.3, 470.0, yb + 0.3), 3.5, 0.0, WHITE) for px, yt, yb in rows]
    items.append(((307.0, 187.5, 346.3, 201.6), 0, -1.5, WHITE))
    mvs(doc, L, 26, items)


def p28(doc, L):
    page = doc[27]
    # [17] oxirgi tenglama ramka pastiga juda yaqin: ramkani 5 pt pastga
    reframe_bottom(page, 51.12, 543.88, 758.5, 763.5)
    # [18] "M. Bertlo" boshqa matn bilan bir xil (12.2 pt) o'lchamda; qator qayta yoyiladi
    words = [('CH4', 183.7, 205.4), ('ni', 209.5, 218.8), ('birinchi', 222.4, 259.5),
             ('marta', 263.0, 292.3), ('uglerod', 295.9, 332.4), ('disulfid', 336.0, 371.6),
             ('va', 375.1, 386.1), ('vodorod', 389.6, 429.5), ('sulfid', 433.1, 459.3),
             ('aralashmasini', 462.9, 529.8)]
    wb = tlen(L, 'M. Bertlo', 12.2, FBOLD)
    endb = 135.3 + wb
    tot = sum(b - a for _, a, b in words)
    g = (529.8 - endb - tot) / len(words)
    mv = []
    x = endb + g
    for name, a, b in words:
        y1 = 268.6 if name == 'CH4' else 265.4
        mv.append(((a - 0.3, 253.3, b + 0.3, y1), x - a, 0.0, WHITE))
        x += (b - a) + g
    mv.append(((134.9, 252.6, 181.8, 265.0), 0, 0, WHITE))   # eski "M. Bertlo" ni yopish (qayta yoziladi)
    # eski nusxani ko'chirmaslik uchun faqat yopamiz
    src_items = mv[:-1]
    mvs(doc, L, 27, src_items)
    L_cover(page, (134.9, 252.6, 181.8, 265.0))
    put(L, page, 135.3, 264.1, 'M. Bertlo', 12.2, FBOLD, (0.0745, 0.5608, 0.5804))
    # strelka "8 Cu" ga yopishgan: strelka + "t°" 2.5 pt, mahsulotlar 5 pt o'ngga
    mvs(doc, L, 27, [((334.6, 282.5, 353.8, 306.0), 2.5, 0.0, WHITE),
                     ((354.5, 291.0, 462.0, 323.0), 5.0, 0.0, WHITE)])


def p29(doc, L):
    page = doc[28]
    dy = -15.7
    # [20] 1-tenglamada H2O strelkaga yopishgan: strelka va o'ngdagilar 4 pt o'ngga;
    #      3- va 4-tenglama orasidagi ortiqcha masofa (15.7 pt) olib tashlanadi
    mvs(doc, L, 28, [((243.0, 190.0, 475.0, 233.0), 4.0, 0.0, WHITE),
                     ((55.0, 340.2, 541.0, 475.0), 0, dy, WHITE)])
    reframe_bottom(page, 51.12, 543.88, 485.75, 485.75 + dy)
    mvs(doc, L, 28, [((40.0, 492.0, 555.0, 782.0), 0, dy, WHITE)])
    # [21] Kolbe: "izopropil" radikali ro'yxatga qo'shiladi (qator siljigan koordinatalarda)
    yb = 554.9 + dy
    L_cover(page, (322.5, 544.0 + dy, 466.0, 558.8 + dy))
    bold = (L, 12.3, FBOLD)
    x = 323.4
    for w in ('izopropil,', 'izobutil,', 'uchlamchi', 'butil'):
        put(L, page, x, yb, w, 12.3, FBOLD)
        x += tlen(L, w, 12.3, FBOLD) + 4.4
    put(L, page, x - 4.4, yb, '.', 11.8)


def p30(doc, L):
    page = doc[29]
    TAG = (0.70589, 0.9098, 0.9098)
    # [24] atama bir xil: "shoxlangan" -> "tarmoqlangan"; "tekis" -> "to'g'ri"
    words = ['Tarmoqlangan', 'kislota', 'tuzlarida', 'mahsulot', 'unumi', 'to‘g‘ri',
             'zanjirlilarga', 'qaraganda', 'pastroq', 'bo‘lishi']
    size = 11.65
    ws = [tlen(L, w, size) for w in words]
    avail = 529.8 - 65.5
    g = (avail - sum(ws)) / (len(words) - 1)
    L_cover(page, (65.0, 601.0, 531.0, 613.0))
    L_cover(page, (65.0, 614.0, 112.0, 626.8))
    x = 65.5
    for w, wl in zip(words, ws):
        put(L, page, x, 610.2, w, size)
        x += wl + g
    put(L, page, 65.5, 623.6, 'mumkin.', size)
    # [25] teglar: ikki ustun bo'lib tekislanadi, "n(n + 1)/2" dagi ortiqcha bo'shliqlar olib tashlanadi
    mvs(doc, L, 29, [((366.4, 728.6, 530.5, 745.0), -135.37, 0.0, WHITE)])
    seq = [('n', 234.6, 241.42, 0), ('xil', 245.7, 259.34, 4.3), ('→', 263.55, 274.46, 4.2),
           ('n(n', 278.65, 297.34, 4.2), ('+', 303.16, 310.15, 3.6), ('1)/2', 315.75, 336.58, 3.6),
           ('xil', 343.75, 357.39, 4.2), ('alkan', 361.59, 390.99, 4.2)]
    tot = sum(b - a for _, a, b, _ in seq) + sum(g_ for *_, g_ in seq)
    x = 312.755 - tot / 2
    mv = []
    for name, a, b, g_ in seq:
        x += g_
        mv.append(((a - 0.3, 746.9, b + 0.3, 760.2), x - a, 0.0, TAG))
        x += b - a
    mvs(doc, L, 29, mv)


def apply(doc, L):
    for fn in (p21, p22, p23, p24, p25, p26, p27, p28, p29, p30):
        fn(doc, L)
