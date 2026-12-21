"""q02: kitob 17-35 betlari sahifa-joylashuv tuzatishlari (0-based indeks = bet-1).

 - 29/30: Kolbe sintezi tenglamasining (natriy propionat) '+ 2NaOH + H2' qatori 30-betga
   o'tib ketgan edi: 29-betda qatorlar oralig'i biroz siqilib, qator 29-betga qaytarildi,
   30-betdagi mazmun yuqoriga ko'tarildi.
"""
import pymupdf

CYAN = (0.0, 0.8, 1.0)
W = (1, 1, 1)
FX0, FX1 = 51.0, 544.3      # ramka chap/o'ng chizig'i (x)
FR = 9.6                    # ramka burchak radiusi


# ------------------------------------------------------------------ yordamchilar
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


def vdash(page, x, y0, y1, ys, on=3.0, per=5.0):
    import math
    k = math.floor((y0 - ys) / per)
    y = ys + k * per
    while y < y1:
        a, b = max(y, y0), min(y + on, y1)
        if b > a:
            page.draw_line((x, a), (x, b), color=CYAN, width=0.6, overlay=True)
        y += per


def white(page, rect):
    page.draw_rect(pymupdf.Rect(rect), color=None, fill=W, width=0, overlay=True)


def band(doc, L, pno, y0, y1, dy, x0=56.0, x1=540.0):
    """asl sahifaning (y0..y1, x0..x1) bo'lagini dy ga siljitib ko'rsatadi (oldindan tozalash yo'q)"""
    page = doc[pno]
    src = L.orig(doc, pno)
    c = pymupdf.Rect(x0, y0, x1, y1)
    page.show_pdf_page(c + (0, dy, 0, dy), src, pno, clip=c, overlay=True)


def frame_bottom(page, yb, yside, ph_x0, ph_x1):
    """ramka pastki qismi: yon chiziqlar yside dan yb-FR gacha davom etadi, so'ng
    yumaloq burchaklar va pastki chiziq (dashed (0,0.8,1), width 0.6, [3 2])"""
    vdash(page, FX0, yside, yb - FR, ph_x0)
    vdash(page, FX1, yside, yb - FR, ph_x1)
    k = FR * 0.555
    sh = page.new_shape()
    sh.draw_bezier((FX0, yb - FR), (FX0, yb - FR + k), (FX0 + FR - k, yb), (FX0 + FR, yb))
    sh.draw_line((FX0 + FR, yb), (FX1 - FR, yb))
    sh.draw_bezier((FX1 - FR, yb), (FX1 - FR + k, yb), (FX1, yb - FR + k), (FX1, yb - FR))
    sh.finish(color=CYAN, width=0.6, dashes='[3 2] 0', closePath=False)
    sh.commit(overlay=True)


# ------------------------------------------------------------------ 29 / 30
def kolbe(doc, L):
    p = doc[28]
    # yon chiziqlarning dash fazasi (asl sahifadan)
    phL = phase_of(p, FX0, 640.0, 740.0)
    phR = phase_of(p, FX1, 640.0, 740.0)
    # eski pastki qism va ichki mazmunni tozalash (yon chiziqlar 742 gacha qoladi)
    white(p, (55.0, 545.0, 540.0, 743.5))
    white(p, (46.0, 742.0, 550.0, 760.0))
    # qatorlar: (asl y0, y1, yangi siljish)
    #   A eq 548.5-583.5 (0) | B NaOH 595.5-621 (-5) | C eq 630.5-665.5 (-6.5)
    #   D NaOH 677.5-703 (-11.5) | E eq 712.5-747 (-13) | F = D nusxasi (+63.5)
    band(doc, L, 28, 545.0, 589.0, 0.0)
    band(doc, L, 28, 589.0, 626.0, -5.0)
    band(doc, L, 28, 626.0, 671.5, -6.5)
    band(doc, L, 28, 671.5, 708.0, -11.5)
    band(doc, L, 28, 708.0, 750.0, -13.0)
    band(doc, L, 28, 671.5, 708.0, 63.5)       # '+ 2 NaOH + H2' (30-betdan qaytarilgan qator)
    frame_bottom(p, 772.0, 742.0, phL, phR)

    # --- 30-bet: birinchi qator (+2NaOH +H2) olib tashlanadi, mazmun 29 pt yuqoriga
    q = doc[29]
    DY = -29.0
    phLq = phase_of(q, FX0, 540.0, 598.0)
    phRq = phase_of(q, FX1, 540.0, 598.0)
    white(q, (55.0, 68.0, 540.0, 599.5))             # Kolbe ramkasi ichki qismi
    white(q, (46.0, 598.0, 550.0, 645.0))            # Kolbe ramkasi eski pastki chizig'i
    white(q, (46.0, 645.0, 550.0, 776.0))            # Vyurs ramkasi (butunlay ko'chiriladi)
    band(doc, L, 29, 101.0, 624.8, DY)               # Kolbe mazmuni
    src = L.orig(doc, 29)
    c = pymupdf.Rect(46.0, 645.0, 550.0, 776.0)      # Vyurs ramkasi (ramka bilan)
    q.show_pdf_page(c + (0, DY, 0, DY), src, 29, clip=c, overlay=True)
    frame_bottom(q, 639.5 + DY, 598.0, phLq, phRq)


# ------------------------------------------------------------------ 22 / 23: jadval davomiga sarlavha qatori
HDR_FILL = (0.7059, 0.9098, 0.9098)
HDR_H = 16.8
HEAD_H = 21.3            # sarlavha (16.8) + ramka tepasidan ichki bo'shliq (4.5)


def tw(L, key, size, s):
    return pymupdf.Font(fontfile=L.FILES[key]).text_length(s, fontsize=size)


def table_header(page, L, y0, cells, labels):
    """jadval sarlavha qatori (teal), tepa chiziq va yon chiziqlar bilan"""
    for (xa, xb), lab in zip(cells, labels):
        page.draw_rect(pymupdf.Rect(xa, y0, xb, y0 + HDR_H), color=None, fill=HDR_FILL, width=0, overlay=True)
        k = 'texgyretermes-bold.otf'
        w = tw(L, k, 12.15, lab)
        L.text(page, ((xa + xb) / 2 - w / 2, y0 + 11.8), lab, font=k, size=12.15, color=(0, 0, 0))
    page.draw_line((65.5, y0 - 0.2), (529.8, y0 - 0.2), color=CYAN, width=0.4, overlay=True)
    page.draw_line((65.5, y0 - 0.2), (65.5, y0 + HDR_H), color=CYAN, width=0.4, overlay=True)
    page.draw_line((529.5, y0 - 0.2), (529.5, y0 + HDR_H), color=CYAN, width=0.4, overlay=True)


def cont_table(doc, L, pno, cut, clip_end, frame_y, below_y, cells, labels):
    """ramka ichidagi davom jadvalga sarlavha qo'shadi: jadval HEAD_H ga pastga suriladi,
    ramka tagi va undan pastdagi hamma narsa ham"""
    p = doc[pno]
    H = HEAD_H
    phL = phase_of(p, FX0, 100.0, cut - 2)
    phR = phase_of(p, FX1, 100.0, cut - 2)
    # 1) ramkadan pastdagi mazmun (to'liq ramkalar) H ga siljiydi
    src = L.orig(doc, pno)
    white(p, (46.0, below_y, 550.0, 776.0))
    c = pymupdf.Rect(46.0, below_y, 550.0, 776.0 - H)
    p.show_pdf_page(c + (0, H, 0, H), src, pno, clip=c, overlay=True)
    # 2) birinchi ramka: jadval ichki qismi va eski pastki chiziq
    white(p, (55.0, 64.0, 540.0, cut + 1.5))
    white(p, (46.0, cut, 550.0, below_y))
    band(doc, L, pno, 66.0, clip_end, H)
    table_header(p, L, 71.5, cells, labels)
    frame_bottom(p, frame_y + H, cut, phL, phR)


def frame3_pad(doc, L):
    """22-bet: jadval (davomi 23-betda) ramka tagiga yopishib turgan edi -> ramka tagi 7 pt pastga"""
    p = doc[21]
    H = HEAD_H
    ytb = 707.0 + H                    # eski ramka tagi (jadval ham shu yerda tugaydi)
    cutc = ytb - 9.6 - 1.5
    phL = phase_of(p, FX0, 640.0 + H - 40, cutc - 1)
    phR = phase_of(p, FX1, 640.0 + H - 40, cutc - 1)
    white(p, (46.0, cutc, 62.0, ytb + 4.0))
    white(p, (532.0, cutc, 550.0, ytb + 4.0))
    white(p, (62.0, ytb - 0.7, 532.0, ytb + 2.2))
    p.draw_line((65.5, ytb + 0.7), (529.8, ytb + 0.7), color=CYAN, width=0.4, overlay=True)
    frame_bottom(p, ytb + 7.0, cutc, phL, phR)


def tables_head(doc, L):
    cells = [(65.9, 239.6), (240.4, 391.7), (392.5, 529.2)]
    cont_table(doc, L, 21, 221.5, 225.0, 232.9, 236.0, cells, ['Struktura', 'Tarixiy nomi', 'IUPAK nomi'])
    cells = [(65.9, 238.1), (238.5, 414.6), (415.0, 529.4)]
    cont_table(doc, L, 22, 218.5, 223.0, 230.3, 234.0, cells, ['Struktura', 'IUPAK nomi', 'Formula'])
    frame3_pad(doc, L)


# ------------------------------------------------------------------ 33 / 34: harorat jadvali 33-betga
def table_up(doc, L):
    p = doc[32]
    q = doc[33]
    src = L.orig(doc, 33)
    TOP = 638.0                   # jadval yangi o'rni (33-bet, ramka ichida, ikki nuqtadan keyin)
    TH = 36.0
    yb = TOP + TH + 8.0           # yangi ramka tagi
    phL = phase_of(p, FX0, 560.0, 620.0)
    phR = phase_of(p, FX1, 560.0, 620.0)
    white(p, (46.0, 623.0, 62.0, 637.0))
    white(p, (532.0, 623.0, 550.0, 637.0))
    white(p, (62.0, 631.0, 532.0, 637.0))
    c = pymupdf.Rect(62.0, 70.0, 534.0, 112.0)
    p.show_pdf_page(c + (0, TOP - 74.3, 0, TOP - 74.3), src, 33, clip=c, overlay=True)
    frame_bottom(p, yb, 623.0, phL, phR)

    # --- 34-bet: jadval olib tashlanadi, qolgan mazmun yuqoriga
    DY = -41.2
    phL = phase_of(q, FX0, 100.0, 215.0)
    phR = phase_of(q, FX1, 100.0, 215.0)
    white(q, (55.0, 70.0, 540.0, 113.5))            # jadval
    white(q, (46.0, 112.0, 550.0, 776.0))           # qolgani qayta joylanadi
    band(doc, L, 33, 113.0, 271.5, DY)              # 1-ramka ichi (matn + grafik)
    c = pymupdf.Rect(46.0, 276.0, 550.0, 776.0)     # keyingi ramkalar (to'liq)
    q.show_pdf_page(c + (0, DY, 0, DY), src, 33, clip=c, overlay=True)
    # eski ramkaning yon chiziqlari 112..218 oralig'ida qayta chiziladi
    vdash(q, FX0, 112.0, 218.0, phL)
    vdash(q, FX1, 112.0, 218.0, phR)
    frame_bottom(q, 273.5 + DY, 218.0, phL, phR)


def apply(doc, L):
    kolbe(doc, L)
    tables_head(doc, L)
    table_up(doc, L)
