"""p13: kitob 121-130 betlari tuzatishlari (0-based indeks = bet-1)."""
import pymupdf

TEAL = (0.0820000022649765, 0.6269999742507935, 0.6389999985694885)
YEL = (1.0, 1.0, 0.4)
WHITE = (1, 1, 1)
GRAY38 = (0x38 / 255,) * 3
CYAN = (0.0, 0.8, 1.0)


# ------------------------------------------------------------------ yordamchilar
def tl(L, key, size, s):
    return pymupdf.Font(fontfile=L.FILES[key]).text_length(s, fontsize=size)


def dele(page, rect):
    """rect ichidagi MATN glifini o'chiradi (grafika/rasm tegilmaydi)"""
    page.add_redact_annot(pymupdf.Rect(rect), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)


def snap(doc, pno):
    s = pymupdf.open()
    s.insert_pdf(doc, from_page=pno, to_page=pno)
    return s


def mv(doc, pno, src, rect, dx, dy, bg=WHITE, newrect=None):
    """src (snap) sahifasidan rect bo'lagini siljitib/masshtablab ko'rsatadi"""
    page = doc[pno]
    r = pymupdf.Rect(rect)
    page.draw_rect(r, color=None, fill=bg, width=0, overlay=True)
    nr = pymupdf.Rect(newrect) if newrect is not None else r + (dx, dy, dx, dy)
    page.show_pdf_page(nr, src, 0, clip=r, overlay=True, keep_proportion=False)


def phase_of(page, x, ya, yb):
    """x ustunida (ya..yb) punktir chiziqning birinchi 'yoqilgan' bo'lagi boshlanishi (pt)"""
    pm = page.get_pixmap(dpi=288, clip=pymupdf.Rect(x - 1, ya, x + 1, yb))
    on = []
    for row in range(pm.height):
        hit = False
        for col in range(pm.width):
            r, g, b = pm.pixel(col, row)[:3]
            if r < 120 and g > 150 and b > 200:
                hit = True
                break
        on.append(hit)
    for i in range(1, len(on)):
        if on[i] and not on[i - 1]:
            return ya + i / 4.0
    return ya


def vdash(page, x, y0, y1, ys, color=CYAN, width=0.6, on=3.0, per=5.0):
    """x da vertikal punktir chiziqni qayta chizadi (dash fazasi ys ga mos)"""
    import math
    k = math.floor((y0 - ys) / per)
    y = ys + k * per
    while y < y1:
        a, b = max(y, y0), min(y + on, y1)
        if b > a:
            page.draw_line((x, a), (x, b), color=color, width=width, overlay=True)
        y += per


def shrink_table(doc, pno, rect, new_x1, frame_x, ph_range, tmp):
    """jadvalni (rect) gorizontal siqib new_x1 gacha toraytiradi; ramka chizig'i (frame_x)
    atrofidagi 2 pt li bo'lak olib tashlanib, chiziq qayta chiziladi"""
    page = doc[pno]
    ph = phase_of(page, frame_x, ph_range[0], ph_range[1])
    src = snap(doc, pno)
    r = pymupdf.Rect(rect)
    s0, s1 = frame_x - 1.0, frame_x + 1.1
    cover = pymupdf.Rect(r.x0 - 0.4, r.y0 - 0.9, r.x1 + 1.6, r.y1 + 0.9)
    page.draw_rect(cover, color=None, fill=WHITE, width=0, overlay=True)
    k = (new_x1 - r.x0) / ((s0 - r.x0) + (r.x1 - s1))
    a = r.x0 + (s0 - r.x0) * k
    page.show_pdf_page(pymupdf.Rect(r.x0, r.y0, a, r.y1), src, 0,
                       clip=pymupdf.Rect(r.x0, r.y0, s0, r.y1), overlay=True, keep_proportion=False)
    page.show_pdf_page(pymupdf.Rect(a, r.y0, new_x1, r.y1), src, 0,
                       clip=pymupdf.Rect(s1, r.y0, r.x1, r.y1), overlay=True, keep_proportion=False)
    vdash(page, frame_x, cover.y0, cover.y1, ph)


def seq(L, page, x, y, toks):
    """toks: (matn, shrift_kaliti, o'lcham, dy, rang, oldingi_bo'shliq)"""
    for t in toks:
        s, key, size, dy, col, gap = (list(t) + [None] * 6)[:6]
        col = col or (0, 0, 0)
        gap = gap or 0
        x += gap
        L.text(page, (x, y + (dy or 0)), s, font=key, size=size, color=col)
        x += tl(L, key, size, s)
    return x


# ------------------------------------------------------------------ sarlavha (kolontitul) belgisi
def header_pill(L, page, text='Tabiiy manbalar'):
    """bob nomini 'Tabiiy manbalar' ga almashtiradi (raqamsiz: tartib 8 Arenlar -> 9 Spirtlar)"""
    k = 'lmroman12-bold.otf'
    tw = tl(L, k, 13.0, text)
    W = tw + 26
    left = (page.number + 1) % 2 == 0       # juft bet: pill chapda
    if left:
        x0, x1 = 28.3, 28.3 + W
        dele(page, (28.5, 26, 114.5, 47))
    else:
        x1 = 566.8
        x0 = x1 - W
        dele(page, (481.0, 26, 567, 47))
    r = pymupdf.Rect(x0, 27.6, x1, 49.4)
    page.draw_rect(r, color=TEAL, fill=YEL, width=0.4, radius=0.5, overlay=True)
    L.text(page, (x0 + 13.4, 41.4), text, font=k, size=13.0, color=(0, 0, 0))


# ------------------------------------------------------------------ asosiy
def apply(doc, L):
    # ===== 121 =====
    p = doc[120]
    # etilbenzol / stirol: strukturalar oldingi betda, yetim izohlar
    dele(p, (178, 63.6, 230, 74))
    dele(p, (320, 63.6, 350, 74))
    # Markovnikov qoidasi ikki marta: 1-nusxa (ramka ostida) o'chiriladi
    dele(p, (64, 613.4, 531, 626))
    # 2-nusxa: qirqilgan va yarim ko'ringan -> bitta to'liq nusxa
    dele(p, (64, 645.5, 545, 673.5))
    c = GRAY38
    k10 = 'lmroman10-regular.otf'
    x = 65.5
    x = seq(L, p, x, 658.0, [('Markovnikov: H ko‘proq gidrogenlangan C (=CH', k10, 10.9, 0, c)])
    x = seq(L, p, x, 658.0, [('2', k10, 9.8, 1.7, c)])
    seq(L, p, x + 0.5, 658.0, [(') ga, galogen yoki OH — halqa bilan', k10, 10.9, 0, c)])
    seq(L, p, 65.5, 671.6, [('bog‘langan CH ga.', k10, 10.9, 0, c)])

    # ===== 122 =====
    p = doc[121]
    # reaksiya: 5 C6H5CH=CH2 + 10 KMnO4 + 15 H2SO4 -> 5 C6H5COOH + 5 CO2 + 5 K2SO4 + 10 MnSO4 + 20 H2O
    mv(doc, 121, snap(doc, 121), (338.5, 245, 432.5, 275), 6.0, 0)
    BOX = (0.9097999930381775, 0.8509799838066101, 0.9451000094413757)
    p.draw_rect(pymupdf.Rect(283.2, 255.7, 343.4, 270.8), color=None, fill=BOX, width=0,
                radius=0.2, overlay=True)
    k12 = 'lmroman12-regular.otf'
    x = seq(L, p, 285.7, 266.6, [('10 KMnO', k12, 12.0, 0, (0, 0, 0))])
    seq(L, p, x, 266.6, [('4', k10, 10.8, 1.8, (0, 0, 0))])
    # box3 dagi '12' -> '15' (siljigan nusxada 2 belgisi x=367.9..373.8)
    p.draw_rect(pymupdf.Rect(367.7, 257.0, 374.2, 270.5), color=None, fill=BOX, width=0, overlay=True)
    L.text(p, (367.9, 266.6), '5', font=k12, size=12.0)
    # mahsulot qatori
    dele(p, (287.0, 294.0, 293.3, 308.0))
    L.text(p, (287.2, 304.2), '5', font=k12, size=11.5)
    mv(doc, 121, snap(doc, 121), (350.0, 293.0, 440.0, 310.5), 5.75, 0)
    p.draw_rect(pymupdf.Rect(343.3, 295.0, 349.4, 308.5), color=None, fill=WHITE, width=0, overlay=True)
    L.text(p, (343.5, 304.2), '10', font=k12, size=11.5)
    p.draw_rect(pymupdf.Rect(413.1, 295.0, 419.2, 308.5), color=None, fill=WHITE, width=0, overlay=True)
    L.text(p, (413.35, 304.2), '0', font=k12, size=11.5)

    # ===== 124 .. 130 : kolontitul =====
    for n in range(124, 131):
        header_pill(L, doc[n - 1])

    # ===== 125 =====
    p = doc[124]
    k8 = 'lmroman8-regular.otf'
    p.draw_rect(pymupdf.Rect(249.0, 634.3, 297.6, 643.6), color=None, fill=WHITE, width=0, overlay=True)
    L.text(p, (249.8 + 2.67, 641.3), 'Ni, 800–900', font=k8, size=8.0)
    # 'kat · ,bosim' -> 'kat., bosim'
    p.draw_rect(pymupdf.Rect(278.0, 651.2, 308.8, 660.6), color=None, fill=WHITE, width=0, overlay=True)
    L.text(p, (278.3, 658.2), '., bosim', font=k8, size=8.0)
    # yonilg'i -> yoqilg'i
    while p.search_for('yonilg'):
        L.rt(p, 'yonilg', 'yoqilg')
    # rasmdagi 'seperator' -> 'separator'
    _fix_separator(p)

    # ===== 126 =====
    p = doc[125]
    while p.search_for('yonilg'):
        L.rt(p, 'yonilg', 'yoqilg')
    # zichlik oralig'i (suvdan yengil -> 1,0 dan oshmasin)
    L.rt(p, '(0,77–1,1,', '(0,77–1,0,')
    # butadiyen -> butadien (qator oxiridagi so'zlar chapga suriladi)
    r0, _ = L.find_span(p, 'butadiyen')
    w_y = tl(L, k10, 10.9, 'y')
    L.rt(p, 'butadiyen', 'butadien')
    mv(doc, 125, snap(doc, 125), (190.0, 431.5, 470.0, 446.5), -w_y, 0)
    # islohot -> reforming (2-qator tarkibi qayta yoziladi)
    dele(p, (106.5, 107.8, 392.0, 121.5))
    ck = k10
    sb = 'lmroman8-regular.otf'
    sp = 3.64
    x = 107.1
    toks = [('reforming,', ck, 10.9, 0), (' ', ck, 10.9, 0), ('bug‘-gaz', ck, 10.9, 0), (' ', ck, 10.9, 0),
            ('reforming):', ck, 10.9, 0), (' ', ck, 10.9, 0), ('H', ck, 10.9, 0), ('2', sb, 8.0, 1.7),
            (',', ck, 10.9, 0), (' ', ck, 10.9, 0), ('CH', ck, 10.9, 0), ('4', sb, 8.0, 1.7), (',', ck, 10.9, 0),
            (' ', ck, 10.9, 0), ('CO', ck, 10.9, 0), ('2', sb, 8.0, 1.7), (',', ck, 10.9, 0), (' ', ck, 10.9, 0),
            ('CO', ck, 10.9, 0), (' ', ck, 10.9, 0), ('aralashmasi.', ck, 10.9, 0)]
    for s, key, size, dy in toks:
        if s.strip():
            L.text(p, (x, 117.1 + dy), s, font=key, size=size)
        x += tl(L, key, size, s)
        if s in ('2', '4'):
            x += 0.5
    # matn bloklarini rasm yoniga ko'tarish
    sn = snap(doc, 125)
    mv(doc, 125, sn, (50.0, 313.0, 372.0, 406.7), 0, -98.0)
    mv(doc, 125, sn, (50.0, 563.5, 395.0, 622.5), 0, -52.0)
    # jadval ramkadan chiqib ketgan -> torayt
    shrink_table(doc, 125, (54.7, 629.8, 545.0, 710.9), 526.0, 538.4, (716.0, 745.0), None)

    # ===== 127 =====
    p = doc[126]
    # gazoyl: C13H28-C17H36 (jadval)
    dele(p, (309.0, 478.5, 318.0, 486.0))
    dele(p, (325.0, 478.5, 334.0, 486.0))
    k7 = 'lmroman7-regular.otf'
    L.text(p, (309.5, 484.3), '17', font=k7, size=7.0)
    L.text(p, (325.4, 484.3), '36', font=k7, size=7.0)
    _fix_gazoyl_fig(p)

    # ===== 129 =====
    p = doc[128]
    dele(p, (424.5, 337.5, 541.5, 350.0))
    kk = 'lmroman10-regular.otf'
    new = 'Tarkibiga asosan uglerod,'
    wnat = tl(L, kk, 10.9, new)
    sx = (540.6 - 425.2) / wnat
    p.insert_text((425.2, 346.9), new, fontname='Flmroman10regular', fontfile=L.FILES[kk],
                  fontsize=10.9, color=(0, 0, 0), morph=(pymupdf.Point(425.2, 346.9), pymupdf.Matrix(sx, 1)),
                  overlay=True)
    L.rt(p, '600–1100', '600–1000')

    # ===== 130 =====
    p = doc[129]
    shrink_table(doc, 129, (54.7, 318.8, 540.4, 437.9), 526.0, 538.4, (445.0, 480.0), None)


# ------------------------------------------------------------------ rasm ichidagi yozuvlar
def _fix_separator(p):
    """GQIZ rasmida 'seperator' -> 'separator' (italik, kulrang)"""
    r = pymupdf.Rect(209.5, 537.0, 241.5, 546.5)
    pm = p.get_pixmap(dpi=144, clip=pymupdf.Rect(205, 535, 209, 547))
    bg = tuple(c / 255 for c in pm.pixel(1, 5)[:3])
    p.draw_rect(r, color=None, fill=bg, width=0, overlay=True)
    f = pymupdf.Font('heit')
    size = 28.6 / f.text_length('separator', fontsize=1)
    p.insert_text((211.0, 543.0), 'separator', fontname='heit', fontsize=size, color=(0.2, 0.2, 0.2),
                  overlay=True)


def _fix_gazoyl_fig(p):
    """kolonna rasmida 'C13H28 dan C35H72' -> 'C13H28 dan C17H36'"""
    r = pymupdf.Rect(370.0, 233.0, 392.8, 244.0)
    pm = p.get_pixmap(dpi=144, clip=pymupdf.Rect(395, 236, 398, 240))
    bg = tuple(c / 255 for c in pm.pixel(1, 2)[:3])
    p.draw_rect(r, color=None, fill=bg, width=0, overlay=True)
    col = (0.1, 0.1, 0.1)
    fs, sub = 6.4, 4.3
    x, y = 372.0, 240.0
    f = pymupdf.Font('helv')
    for s, size, dy in (('C', fs, 0), ('17', sub, 1.6), ('H', fs, 0), ('36', sub, 1.6)):
        p.insert_text((x, y + dy), s, fontname='helv', fontsize=size, color=col, overlay=True)
        x += f.text_length(s, fontsize=size)
