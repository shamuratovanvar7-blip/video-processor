"""p14: betlar 131-140 (0-based 130..139) tuzatishlari"""
import pymupdf

WHITE = (1, 1, 1)
CYAN = (0.0, 0.8, 1.0)      # ramka chizig'i rangi
FRAME_DASH = '[3 2] 0'
FRAME_W = 0.6


def _font(name):
    import patchlib as L
    return pymupdf.Font(fontfile=L.FILES[name])


def _strokes(page, items, color, width, dashes):
    sh = page.new_shape()
    for it in items:
        if it[0] == 'l':
            sh.draw_line(it[1], it[2])
        else:
            sh.draw_bezier(it[1], it[2], it[3], it[4])
    sh.finish(color=color, fill=None, width=width, dashes=dashes, closePath=False)
    sh.commit()


def frame_bottom(page, y_cover_from, y_cover_to, y_new, x0=51.15, x1=544.15, r=9.66, old_bottom=None):
    """ramka pastki qismini qayta chizish: eski pastki chiziq/burchaklarni oq bilan yopib,
    yangi pastki chiziqni y_new da chizadi"""
    k = 0.5523 * r
    # chap/o'ng burchak va yon chiziq qoldiqlari
    page.draw_rect(pymupdf.Rect(x0 - 1.7, y_cover_from, x0 + r + 1.5, y_cover_to), color=None, fill=WHITE, width=0, overlay=True)
    page.draw_rect(pymupdf.Rect(x1 - r - 1.5, y_cover_from, x1 + 1.7, y_cover_to), color=None, fill=WHITE, width=0, overlay=True)
    if old_bottom is not None:
        page.draw_rect(pymupdf.Rect(x0 + r, old_bottom - 0.6, x1 - r, old_bottom + 0.7), color=None, fill=WHITE, width=0, overlay=True)
    ys = y_new - r
    P = pymupdf.Point
    _strokes(page, [('l', P(x0, y_cover_from), P(x0, ys)),
                    ('c', P(x0, ys), P(x0, ys + k), P(x0 + r - k, y_new), P(x0 + r, y_new)),
                    ('l', P(x0 + r, y_new), P(x1 - r, y_new)),
                    ('c', P(x1 - r, y_new), P(x1 - r + k, y_new), P(x1, ys + k), P(x1, ys)),
                    ('l', P(x1, ys), P(x1, y_cover_from))], CYAN, FRAME_W, FRAME_DASH)


def frame_top(page, y_cover_from, y_cover_to, y_new, x0=51.15, x1=544.0, r=6.0, y_old=None):
    k = 0.5523 * r
    page.draw_rect(pymupdf.Rect(x0 - 1.7, y_cover_from, x0 + r + 1.5, y_cover_to), color=None, fill=WHITE, width=0, overlay=True)
    page.draw_rect(pymupdf.Rect(x1 - r - 1.5, y_cover_from, x1 + 1.7, y_cover_to), color=None, fill=WHITE, width=0, overlay=True)
    yt = y_new + r
    P = pymupdf.Point
    _strokes(page, [('l', P(x0, y_cover_to), P(x0, yt)),
                    ('c', P(x0, yt), P(x0, yt - k), P(x0 + r - k, y_new), P(x0 + r, y_new)),
                    ('l', P(x0 + r, y_new), P(x1 - r, y_new)),
                    ('c', P(x1 - r, y_new), P(x1 - r + k, y_new), P(x1, yt - k), P(x1, yt)),
                    ('l', P(x1, yt), P(x1, y_cover_to))], CYAN, FRAME_W, FRAME_DASH)


def chunks(doc, pno, y0, y1, xcover, items):
    """satrdagi so'z bo'laklarini (asl sahifadan) siljitish. items: (xa, xb, dx, dy)"""
    import patchlib as L
    page = doc[pno]
    src = L.orig(doc, pno)
    page.draw_rect(pymupdf.Rect(xcover[0], y0, xcover[1], y1), color=None, fill=WHITE, width=0, overlay=True)
    for xa, xb, dx, dy in items:
        r = pymupdf.Rect(xa, y0, xb, y1)
        page.show_pdf_page(r + (dx, dy, dx, dy), src, pno, clip=r, overlay=True)


def fix_raised_dashes(page, dashes, dy=4.3, size=12.0):
    """ustki indeks bo'lib ko'tarilgan bog' chizig'i: eskisini yopib, satr balandligida '–' yozadi.
    dashes: (x0, x1, origin_y) ro'yxati. Fon rangi dash ostidan namuna olinadi."""
    import patchlib as L
    for x0, x1, oy in dashes:
        cx = (x0 + x1) / 2
        pm = page.get_pixmap(dpi=288, clip=pymupdf.Rect(cx - 0.3, oy - 1.0, cx + 0.3, oy - 0.6))
        px = pm.pixel(pm.width // 2, pm.height // 2)
        bg = tuple(c / 255 for c in px[:3])
        page.draw_rect(pymupdf.Rect(x0 - 0.3, oy - 4.4, x1 + 0.3, oy - 1.3), color=None, fill=bg, width=0, overlay=True)
        L.text(page, (x0 + 0.1, oy + dy), '\u2013', font='lmroman12-regular.otf', size=size, color=(0, 0, 0))


def apply(doc, L):
    # ------------------------------------------------------------------ 133-bet
    p = doc[132]
    # bo'sh 9.2-§ tasmasi: sarlavha matni
    title = '9.2-\u00a7 Spirtlar va ularning turlari'
    f = _font('lmroman12-bold.otf')
    w = f.text_length(title, fontsize=21.9)
    L.text(p, (297.6 - w / 2, 494.3), title, font='lmroman12-bold.otf', size=21.9, color=(0, 0, 0))
    # 1-ramka: jadval ramka chizig'iga tegib turardi (pastki chiziq ham uzilgan) -> pastki chiziqni pastroqqa chizish
    frame_bottom(p, 453.6, 463.5, 463.6)

    # ------------------------------------------------------------------ 134-bet
    p = doc[133]
    # tepadagi ramka chizig'i jadval chizig'iga tegib turardi -> ramka tepasini yuqoriroqqa ko'tarish
    p.draw_rect(pymupdf.Rect(49.3, 55.0, 545.7, 63.05), color=None, fill=WHITE, width=0, overlay=True)
    frame_top(p, 55.5, 69.0, 56.6)
    # jadval davomining tepa chizig'i (kulrang)
    p.draw_line((65.5, 63.0), (529.5, 63.0), color=(0.5, 0.5, 0.5), width=0.5, overlay=True)

    # ------------------------------------------------------------------ 136-bet
    p = doc[135]
    # matn: C doirasi binafsha emas, feruza (havorang)
    p.draw_rect(pymupdf.Rect(65.0, 468.8, 262.0, 482.0), color=None, fill=WHITE, width=0, overlay=True)
    L.text(p, (65.5, 478.6), '(feruza doira \u2014 C, sariq doira \u2014 O).', font='lmroman12-regular.otf', size=11.5)
    # metanol sxemasi: O-H bog'i chizig'i s-sp3 yozuvi tagida yashirinib qolgan -> yozuvni chiziqdan chetga surish
    box = pymupdf.Rect(363.2, 562.4, 391.8, 576.4)
    p.draw_rect(box, color=None, fill=WHITE, width=0, overlay=True)
    src = L.orig(doc, 135)
    sh = (-21.0, 4.5)
    p.show_pdf_page(box + (sh[0], sh[1], sh[0], sh[1]), src, 135, clip=box, overlay=True)
    p.draw_line((368.57, 559.145), (386.38, 579.69), color=(0, 0, 0), width=0.8966, overlay=True)
    # ko'chirilgan bo'lakning chekkasidagi mayda qoldiqlarni tozalash
    for rr in (pymupdf.Rect(348.5, 566.2, 353.0, 567.4), pymupdf.Rect(360.5, 580.0, 365.0, 581.4)):
        p.draw_rect(rr, color=None, fill=WHITE, width=0, overlay=True)

    # ------------------------------------------------------------------ 137-bet
    p = doc[136]
    # 'elektrmanfiyligi' -> 'elektromanfiyligi' (satr kengligi saqlanadi: bo'shliqlar biroz siqiladi)
    fb = _font('lmroman12-bold.otf')
    new = 'elektromanfiyligi'
    e = fb.text_length(new, fontsize=11.5) - (273.5 - 185.7)
    bounds = [275.35, 304.95, 347.65, 380.65, 406.85, 421.5, 448.0, 488.85, 526.0]
    n = len(bounds) - 1
    items = []
    for i in range(n):
        dx = e - (i + 1) * e / n
        items.append((bounds[i], bounds[i + 1], dx, 0))
    chunks(doc, 136, 241.0, 253.8, (183.6, 526.5), items)
    L.text(p, (185.7, 250.5), new, font='lmroman12-bold.otf', size=11.5, color=(19 / 255, 143 / 255, 148 / 255))

    # etanol sxemasida ham xuddi shu nuqson: O-H bog'i s-sp3 yozuvi ostida yashirinib qolgan
    ox, oy = 45.92, -411.275
    box = pymupdf.Rect(363.2 + ox, 562.4 + oy, 391.8 + ox, 576.4 + oy)
    p.draw_rect(box, color=None, fill=WHITE, width=0, overlay=True)
    src = L.orig(doc, 136)
    p.show_pdf_page(box + (-21.0, 4.5, -21.0, 4.5), src, 136, clip=box, overlay=True)
    p.draw_line((368.57 + ox, 559.145 + oy), (386.38 + ox, 579.69 + oy), color=(0, 0, 0), width=0.8966, overlay=True)
    for rr in (pymupdf.Rect(348.5 + ox, 566.2 + oy, 353.0 + ox, 567.4 + oy), pymupdf.Rect(360.5 + ox, 580.0 + oy, 365.0 + ox, 581.4 + oy)):
        p.draw_rect(rr, color=None, fill=WHITE, width=0, overlay=True)

    # ------------------------------------------------------------------ 138-bet
    p = doc[137]
    # propil: 'CH2–' dagi oxirgi bog' chizig'i ustki indeks bo'lib ko'tarilgan
    fix_raised_dashes(p, [(282.4, 287.8, 469.8)])
    # 'C3H8O dan' -> 'C2H6O dan' (sinflararo izomeriya C2H6O dan boshlanadi)
    cy = (19 / 255, 143 / 255, 148 / 255)
    for (x, old, new) in ((186.8, '3', '2'), (203.3, '8', '6')):
        p.draw_rect(pymupdf.Rect(x - 0.1, 416.3, x + 5.9, 426.4), color=None, fill=WHITE, width=0, overlay=True)
        L.text(p, (x, 423.1), new, font='lmroman10-bold.otf', size=10.4, color=cy)
    # oxirgi ramka (C4H9OH jadvali) pastki chizig'i jadvalga juda yaqin -> pastroqqa
    frame_bottom(p, 687.5, 699.4, 702.0, old_bottom=698.25)

    # ------------------------------------------------------------------ 139-bet
    p = doc[138]
    LINE = CYAN
    # C5H11OH jadvali: 1-ustundagi qator ajratgichlar boshqa ustunlardan ~1.8 pt pastda (ikkilangan/siljigan)
    # chizilgan, hujayra oq fonlari esa to'g'ri ajratgichlarni yopib qo'ygan; pastki chegara ham uzilgan.
    old_y = (118.7, 136.2, 153.1, 170.5, 187.5, 204.9, 221.8)
    true_y = (116.9, 134.2, 151.4, 168.6, 185.8, 203.0, 220.2)
    for yo, yt in zip(old_y, true_y):
        p.draw_rect(pymupdf.Rect(66.0, yo - 0.45, 250.3, yo + 0.45), color=None, fill=WHITE, width=0, overlay=True)
        _strokes(p, [('l', pymupdf.Point(76.475, yt), pymupdf.Point(250.1, yt))], CYAN, 0.49814, '[1.99255 1.99255] 0')
    p.draw_line((77.0, 237.4), (250.3, 237.4), color=CYAN, width=0.3985, overlay=True)
    # sinflararo izomeriya: brutto formulalar juftlikka bog'lanmagan -> juftlik yoniga (chap), qator balandligida
    for (r, dy) in ((pymupdf.Rect(65.0, 295.5, 102.0, 309.5), -28.6), (pymupdf.Rect(65.0, 345.7, 102.0, 359.7), -28.6)):
        L.move(doc, 138, r, 104.0, dy, clear=True, bg=WHITE)

    # ------------------------------------------------------------------ 140-bet
    p = doc[139]
    fix_raised_dashes(p, [(178.2, 183.6, 111.5), (360.8, 366.0, 111.5),
                          (197.5, 202.9, 157.0), (353.5, 358.7, 157.0),
                          (197.0, 202.4, 202.6), (385.0, 390.2, 202.6),
                          (192.4, 197.8, 294.2), (390.0, 395.2, 294.2),
                          (197.7, 203.1, 340.2), (416.5, 421.7, 340.2)])
    # '3) Aldegid va ketonlarni qaytarish' bandi birinchi qatori: so'zlar orasi juda keng edi
    chunks(doc, 139, 371.0, 384.8, (332.1, 531.5),
           [(340.2, 408.8, -13.9, 0), (425.0, 482.4, -27.8, 0), (502.1, 530.7, -45.2, 0)])
