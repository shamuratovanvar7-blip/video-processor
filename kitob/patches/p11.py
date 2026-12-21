import pymupdf

CY = (0.0, 0.8, 1.0)          # frame colour
DASH = '[3 2] 0'


def _w(L, fontname, text, size):
    ff = L.fontfile(fontname)
    return pymupdf.Font(fontfile=ff).text_length(text, fontsize=size)


def _frame_path(page, x0, x1, y_top, y_bot, side_top=None, side_bot=None, r=6.0, top=True, bottom=True):
    """dashed rounded frame pieces in the book's frame style"""
    sh = page.new_shape()
    k = 0.5523 * r
    if bottom:
        sb = side_bot if side_bot is not None else y_bot - r
        sh.draw_line((x0, sb), (x0, y_bot - r))
        sh.draw_bezier((x0, y_bot - r), (x0, y_bot - r + k), (x0 + r - k, y_bot), (x0 + r, y_bot))
        sh.draw_line((x0 + r, y_bot), (x1 - r, y_bot))
        sh.draw_bezier((x1 - r, y_bot), (x1 - r + k, y_bot), (x1, y_bot - r + k), (x1, y_bot - r))
        sh.draw_line((x1, y_bot - r), (x1, sb))
    if top:
        st = side_top if side_top is not None else y_top + r
        sh.draw_line((x0, st), (x0, y_top + r))
        sh.draw_bezier((x0, y_top + r), (x0, y_top + r - k), (x0 + r - k, y_top), (x0 + r, y_top))
        sh.draw_line((x0 + r, y_top), (x1 - r, y_top))
        sh.draw_bezier((x1 - r, y_top), (x1 - r + k, y_top), (x1, y_top + r - k), (x1, y_top + r))
        sh.draw_line((x1, y_top + r), (x1, st))
    sh.finish(color=CY, width=0.6, dashes=DASH, closePath=False)
    sh.commit(overlay=True)


def apply(doc, L):
    # ---------------- 101: keton nomi lokanti ----------------
    pg = doc[100]
    w0 = _w(L, 'LMRoman10-Regular', '3-metilbutanon', 10.96)
    w1 = _w(L, 'LMRoman10-Regular', '3-metilbutanon-2', 10.96)
    L.rt(pg, '3-metilbutanon', '3-metilbutanon-2', dx=-(w1 - w0) / 2)

    # ---------------- 102 ----------------
    pg = doc[101]
    # (1) H2O koeffitsienti 9 -> 4  (mahsulotlar qatori)
    L.cover(pg, (426.7, 585.0, 433.4, 597.6), (1, 1, 1))
    L.text(pg, (426.9, 594.8), '4', font='lmroman12-regular.otf', size=11.96)
    # (2) o'qni ikkinchi qator boshiga ko'chirish
    L.move(doc, 101, (434, 524, 470, 546), -336.7, 50.0)
    # (3) R- COOH: ko'tarilgan "–" ni oddiy tire bilan almashtirish
    L.cover(pg, (313.4, 258.0, 319.6, 271.0), (1, 1, 1))
    L.text(pg, (312.7, 271.8), '–', font='lmroman12-regular.otf', size=11.46)
    L.cover(pg, (388.2, 258.0, 395.6, 271.0), (1, 1, 1))
    L.text(pg, (388.6, 271.8), '–', font='lmroman12-regular.otf', size=11.96)

    # ---------------- 103 ----------------
    pg = doc[102]
    # ramka yuqori chizig'i: ikkilanganini olib tashlab bitta qoldirish
    L.cover(pg, (46.5, 66.0, 549.0, 81.0), (1, 1, 1))
    L.cover(pg, (46.5, 81.0, 57.0, 94.0), (1, 1, 1))
    L.cover(pg, (537.5, 81.0, 549.0, 94.0), (1, 1, 1))
    _frame_path(pg, 51.3, 543.8, 72.0, 0, side_top=94.0, bottom=False)
    # izoh: "reaksiya bormaydi" ostiga markazlash
    L.rt(pg, 'uch bog‘ uchida H yo‘q', 'uch bog‘ uchida H yo‘q', dx=256.3)


    # ---------------- 104: band sarlavhasi ("Ishlatilishi" ikki marta) ----------------
    pg = doc[103]
    YEL = (1.0, 1.0, 0.4)
    L.cover(pg, (160.5, 349.3, 171.5, 367.6), (1, 1, 1))
    sh = pg.new_shape()
    sh.draw_rect(pymupdf.Rect(160.5, 349.6, 168.9, 367.3))
    sh.draw_circle((168.9, 358.45), 8.85)
    sh.finish(color=None, fill=YEL, width=0)
    sh.commit(overlay=True)
    L.rt(pg, 'Ishlatilishi', 'Qo‘llanilishi', occ=0, bg=YEL)

    # ---------------- 105 ----------------
    pg = doc[104]
    # (a) ramka pastki chizig'i matn qatoridan pastroqqa
    L.cover(pg, (46.5, 752.5, 62.5, 765.0), (1, 1, 1))
    L.cover(pg, (536.5, 752.5, 549.5, 765.0), (1, 1, 1))
    L.cover(pg, (62.5, 760.25, 536.5, 762.5), (1, 1, 1))
    _frame_path(pg, 51.3, 543.8, 0, 769.0, side_bot=752.0, top=False)
    # (b) yuqori ikki H atomi halqa ustida bo'lsin
    for cx in (178.6, 293.4):
        cy = 495.05
        sh = pg.new_shape()
        sh.draw_circle((cx, cy), 8.4)
        sh.finish(color=(0.373, 0.706, 0.839), fill=(0.69, 0.875, 0.945), width=0.48)
        sh.draw_circle((cx, cy), 6.9)
        sh.finish(color=None, fill=(0.77, 0.91, 0.957), width=0)
        sh.draw_circle((cx, cy), 4.6)
        sh.finish(color=None, fill=(0.85, 0.94, 0.975), width=0)
        sh.commit(overlay=True)
        L.text(pg, (cx - 3.25, 497.9), 'H', font='texgyretermes-bold.otf', size=8.37)
    # (c) kichik sxema va "ponchik" o'rniga sodda tor
    L.cover(pg, (384.0, 428.0, 488.0, 546.0), (1, 1, 1))
    L.cover(pg, (384.0, 566.0, 488.0, 638.0), (1, 1, 1))
    GR = (0.72, 0.72, 0.72)

    def torus(cx, cy, rx, ry):
        sh = pg.new_shape()
        sh.draw_oval(pymupdf.Rect(cx - rx, cy - ry, cx + rx, cy + ry))
        sh.finish(color=GR, fill=(0.94, 0.94, 0.94), width=1.1)
        sh.draw_oval(pymupdf.Rect(cx - rx * 0.66, cy - ry * 0.62, cx + rx * 0.66, cy + ry * 0.38))
        sh.finish(color=GR, fill=(1, 1, 1), width=0.9)
        sh.commit(overlay=True)

    cx = 434.0
    verts = {'L': (396, 500), 'BL': (415, 491), 'BR': (453, 491), 'R': (472, 500), 'FR': (453, 509), 'FL': (415, 509)}
    # pastki halqa, so'ng orbitallar, so'ng yuqori halqa
    torus(cx, 531.0, 48, 12)

    def lobe(vx, vy, sgn):
        h, w = 16.0 * sgn, 3.6
        sh = pg.new_shape()
        sh.draw_bezier((vx, vy), (vx + 0.4 * w, vy + 0.5 * h), (vx + 1.4 * w, vy + 0.95 * h), (vx, vy + h))
        sh.draw_bezier((vx, vy + h), (vx - 1.4 * w, vy + 0.95 * h), (vx - 0.4 * w, vy + 0.5 * h), (vx, vy))
        sh.finish(color=(0.851, 0.588, 0.165), fill=(0.953, 0.745, 0.306), width=0.5)
        sh.commit(overlay=True)

    for k in ('BL', 'BR'):
        for sgn in (-1, 1):
            lobe(*verts[k], sgn)
    sh = pg.new_shape()
    sh.draw_polyline([verts[k] for k in ('L', 'BL', 'BR', 'R', 'FR', 'FL', 'L')])
    sh.finish(color=(0.35, 0.35, 0.35), width=0.7, closePath=False)
    sh.commit(overlay=True)
    for k in ('L', 'R', 'FL', 'FR'):
        for sgn in (-1, 1):
            lobe(*verts[k], sgn)
    torus(cx, 466.0, 48, 12)
    torus(cx, 602.0, 46, 15)


    # ---------------- 107 ----------------
    pg = doc[106]
    W = (1, 1, 1)
    # (a) ramka ichidagi bo'sh och ko'k "quti"
    L.cover(pg, (66.0, 389.5, 530.0, 396.5), W)
    # (b) 8-struktura (to'g'ri Kekule benzoli) "✗" emas — boshqa 1-7 lar kabi ✓ (8)
    for r in ((373.5, 299.5, 442.5, 308.0), (373.5, 299.5, 377.8, 375.5),
              (438.8, 299.5, 442.8, 375.5), (373.5, 371.0, 442.8, 375.5)):
        L.cover(pg, r, W)
    src = L.orig(doc, 0)
    dx = 80.5
    clip = pymupdf.Rect(303.5, 293.5, 321.0, 312.5)
    pg.show_pdf_page(clip + (dx, 0, dx, 0), src, 106, clip=clip, overlay=True)
    L.cover(pg, (306.7 + dx, 300.4, 313.0 + dx, 309.9), (0.843, 0.894, 0.741))
    pg.insert_text((387.2, 308.7), '8', fontname='hebo', fontsize=10.6, color=(0.408, 0.573, 0.165), overlay=True)

    # ---------------- 108 ----------------
    pg = doc[107]
    TEAL = (0.0823, 0.6274, 0.6392)
    GRY = (0.33, 0.33, 0.33)
    # (a) "0" doirasi o'qi — halqadagi CH3 bog'langan ipso-C ga
    L.cover(pg, (406.8, 553.3, 414.6, 558.7), W)
    import math
    ccx, ccy = 396.0, 558.0
    ex, ey = 413.4, 575.0
    ux, uy = ex - ccx, ey - ccy
    n = math.hypot(ux, uy)
    ux, uy = ux / n, uy / n
    sx, sy = ccx + 10.9 * ux, ccy + 10.9 * uy
    hx, hy = ex - 3.4 * ux, ey - 3.4 * uy
    sh = pg.new_shape()
    sh.draw_line((sx, sy), (hx, hy))
    sh.finish(color=GRY, width=0.8)
    sh.draw_polyline([(ex, ey), (hx - 1.5 * uy, hy + 1.5 * ux), (hx + 1.5 * uy, hy - 1.5 * ux), (ex, ey)])
    sh.finish(color=GRY, fill=GRY, width=0.3)
    sh.commit(overlay=True)

    def circ(cx, cy, label):
        sh = pg.new_shape()
        sh.draw_circle((cx, cy), 10.5)
        sh.finish(color=None, fill=TEAL, width=0)
        sh.commit(overlay=True)
        w = _w(L, 'LMRoman10-Bold', label, 9.5)
        L.text(pg, (cx - w / 2, cy + 3.4), label, font='lmroman10-bold.otf', size=9.5, color=(1, 1, 1))

    # (b) pastki-chap va pastdagi "−1" doiralari: qirrali chekka o'rniga silliq doira
    L.cover(pg, (349.5, 636.5, 373.0, 668.5), W)
    circ(361.9, 649.2, '−1')
    L.cover(pg, (404.0, 672.2, 434.0, 697.0), W)
    circ(420.0, 683.6, '−1')
    sh = pg.new_shape()
    sh.draw_line((420.0, 673.6), (420.0, 671.3))
    sh.finish(color=GRY, width=0.8)
    sh.commit(overlay=True)


    # ---------------- 109 ----------------
    pg = doc[108]
    L.rt(pg, '2-fenilbutan.', '2-fenilgeksan.')
    # ramka pastki chizig'i jadvaldan pastroqqa
    L.cover(pg, (46.5, 733.5, 58.5, 746.0), W)
    L.cover(pg, (536.5, 733.5, 549.0, 746.0), W)
    L.cover(pg, (58.0, 742.6, 537.0, 744.1), W)
    sh = pg.new_shape()
    sh.draw_line((65.4, 743.6), (529.4, 743.6))
    sh.finish(color=(0.55, 0.9, 1.0), width=0.5)
    sh.commit(overlay=True)
    _frame_path(pg, 51.3, 543.8, 0, 753.5, side_bot=733.0, top=False)

    # ---------------- 110 ----------------
    pg = doc[109]
    # (a) jadval yuqori chizig'i ramka bilan ikkilanishi: bitta chiziq qoldirish
    L.cover(pg, (65.0, 62.6, 530.0, 65.3), W)
    sh = pg.new_shape()
    for xv in (65.4, 529.3):
        sh.draw_line((xv, 62.4), (xv, 65.4))
    sh.finish(color=(0.67, 0.93, 1.0), width=0.5)
    sh.commit(overlay=True)
    sh = pg.new_shape()
    for xv in (174.0, 302.4):
        sh.draw_line((xv, 62.4), (xv, 65.4))
    sh.finish(color=CY, width=0.5, dashes=DASH)
    sh.commit(overlay=True)

    # (b) c) bandi: formula mos izomerlar
    L.rt(pg, 'alkinlar, polienlar va sikloalkadienlar bilan izomer.',
         'polienlar, dialkinlar va eninlar bilan izomer.')

    def title(old, new, cx, size=None, dy=0.0, occ=0, pad=0.3):
        r, sp = L.find_span(pg, old, occ)
        fs = size or sp['size']
        w = _w(L, sp['font'], new, fs)
        L.rt(pg, old, new, occ=occ, size=size, dx=(cx - w / 2) - r.x0, dy=dy, pad=pad, bg=False)

    CARD = [(65.5, 175.8), (183.5, 293.8), (301.5, 411.8), (419.5, 529.8)]
    cxs = [(a + b) / 2 for a, b in CARD]
    # (c) 1-qator kartochkalari: p-ksilol sarlavhasi/pastki CH3 chiziqqa tegmasin
    tmp = pymupdf.open('pdf', L.orig(doc, 0).tobytes())
    tp = tmp[109]
    tp.add_redact_annot(pymupdf.Rect(425.0, 324.0, 525.0, 325.4))
    tp.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                        graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,
                        text=pymupdf.PDF_REDACT_TEXT_NONE)
    L.rt(pg, 'p-ksilol', 'p-ksilol', dy=2.2)
    L.rt(pg, '1,4-dimetilbenzol', '1,4-dimetilbenzol', dy=2.2)
    clip = pymupdf.Rect(436.0, 236.2, 513.0, 326.6)
    L.cover(pg, (425.0, 236.0, 525.0, 327.0), W)
    sc = 0.9
    cxm = (clip.x0 + clip.x1) / 2
    dst = pymupdf.Rect(cxm - clip.width * sc / 2, 241.0, cxm + clip.width * sc / 2, 241.0 + clip.height * sc)
    pg.show_pdf_page(dst, tmp, 109, clip=clip, overlay=True)
    Y0, Y1 = 214.1, 324.7
    NY0, NY1 = 210.2, 327.4
    for (x0, x1) in CARD:
        L.cover(pg, (x0 - 1.0, Y0 - 0.9, x1 + 1.0, Y0 + 0.9), W)
        L.cover(pg, (x0 - 1.0, Y1 - 0.9, x1 + 1.0, Y1 + 0.9), W)
        L.cover(pg, (x0 - 0.9, Y0 + 0.9, x0 + 0.9, Y1 - 0.9), W)
        L.cover(pg, (x1 - 0.9, Y0 + 0.9, x1 + 0.9, Y1 - 0.9), W)
        for (a, b) in ((x0 - 1.0, x0 + 7.2), (x1 - 7.2, x1 + 1.0)):
            L.cover(pg, (a, Y0 - 0.9, b, Y0 + 7.0), W)
            L.cover(pg, (a, Y1 - 7.0, b, Y1 + 0.9), W)
        sh = pg.new_shape()
        r_ = 6.0
        k = 0.5523 * r_
        sh.draw_line((x0, NY0 + r_), (x0, NY1 - r_))
        sh.draw_bezier((x0, NY1 - r_), (x0, NY1 - r_ + k), (x0 + r_ - k, NY1), (x0 + r_, NY1))
        sh.draw_line((x0 + r_, NY1), (x1 - r_, NY1))
        sh.draw_bezier((x1 - r_, NY1), (x1 - r_ + k, NY1), (x1, NY1 - r_ + k), (x1, NY1 - r_))
        sh.draw_line((x1, NY1 - r_), (x1, NY0 + r_))
        sh.draw_bezier((x1, NY0 + r_), (x1, NY0 + r_ - k), (x1 - r_ + k, NY0), (x1 - r_, NY0))
        sh.draw_line((x1 - r_, NY0), (x0 + r_, NY0))
        sh.draw_bezier((x0 + r_, NY0), (x0 + r_ - k, NY0), (x0, NY0 + r_ - k), (x0, NY0 + r_))
        sh.finish(color=CY, width=0.6, dashes=DASH, closePath=False)
        sh.commit(overlay=True)

    # (d) 2-qator: nomlar alifbo tartibida (etil < metil) + sarlavhalar sig'sin
    title('o-metiletilbenzol', 'o-etilmetilbenzol', cxs[2], dy=-2.5, pad=-1.6)
    title('m-metiletilbenzol', 'm-etilmetilbenzol', cxs[3], dy=-2.5, pad=-1.6)
    title('p-metiletilbenzol', 'p-etilmetilbenzol', cxs[0])
    title('1,2,3-trimetilbenzol', '1,2,3-trimetilbenzol', cxs[1], size=9.4)
    title('1,2,4-trimetilbenzol', '1,2,4-trimetilbenzol', cxs[2], size=9.4)
    title('1,3,5-trimetilbenzol', '1,3,5-trimetilbenzol', cxs[3], size=9.4)
