"""q05: kitob 64-77 betlari tuzatishlari (0-based indeks = bet-1)."""
import pymupdf

W = (1, 1, 1)
CYAN = (0.0, 0.8, 1.0)


def _frame_bottom(page, x0, x1, y_start, yb, r, width, dashes):
    """ramka tagini qayta chizadi: yon chiziqlar y_start dan, yumaloq burchaklar, pastki chiziq"""
    sh = page.new_shape()
    sh.draw_line((x0, y_start), (x0, yb - r))
    sh.draw_bezier((x0, yb - r), (x0, yb - r * 0.45), (x0 + r * 0.45, yb), (x0 + r, yb))
    sh.draw_line((x0 + r, yb), (x1 - r, yb))
    sh.draw_bezier((x1 - r, yb), (x1 - r * 0.45, yb), (x1, yb - r * 0.45), (x1, yb - r))
    sh.draw_line((x1, yb - r), (x1, y_start))
    sh.finish(color=CYAN, width=width, dashes=dashes, closePath=False)
    sh.commit(overlay=True)


def apply(doc, L):
    src = L.orig(doc, 0)

    # ===== 67 / 68: propen + H2 -> propan reaksiyasining nomlari 68-betga o'tib qolgan =====
    p67, p68 = doc[66], doc[67]
    # 68-betdan 'propen' / 'propan' yozuvlari olib tashlanadi
    L.cover(p68, (150.0, 64.0, 185.0, 80.0), W)
    L.cover(p68, (408.5, 64.0, 443.0, 80.0), W)
    # 67-bet: ramka tagi pastga uzaytiriladi, nomlar reaksiya tagiga qo'yiladi
    L.cover(p67, (49.3, 747.5, 53.2, 759.0), W)
    L.cover(p67, (541.3, 747.5, 545.2, 759.0), W)
    L.cover(p67, (53.0, 751.0, 541.5, 759.0), W)
    dy = 762.0 - 75.7
    for (a, b) in ((151.0, 183.0), (409.4, 441.4)):
        p67.show_pdf_page(pymupdf.Rect(a, 65.0 + dy, b, 79.0 + dy), src, 67,
                          clip=pymupdf.Rect(a, 65.0, b, 79.0), overlay=True)
    _frame_bottom(p67, 51.25, 543.25, 747.5, 769.5, 5.5, 0.75, '[2.25 1.8] 0')

    # ===== 72 / 73: 'birikadi.' yetim so'zi 73-bet tepasida yolg'iz qolgan =====
    p72, p73 = doc[71], doc[72]
    D = 8.0                      # b) ramkasi yuqoriga siljiydi
    # C ramka (Vagner telefoni) tagi 8 pt yuqoriga ko'tariladi
    L.cover(p72, (49.0, 591.0, 546.5, 605.8), W)
    # b) ramkasi (610 dan pastki qismi) D pt yuqoriga
    L.move(doc, 71, (40.0, 610.0, 556.0, 770.0), 0, -D, bg=W)
    # eski ramka tagi (siljigan) olib tashlanadi, yangisi pastroqda chiziladi
    yb = 766.5 - D + 13.4 + 0.2
    L.cover(p72, (49.0, 745.5, 53.4, 760.0), W)
    L.cover(p72, (541.3, 745.5, 546.0, 760.0), W)
    L.cover(p72, (53.3, 758.0, 541.5, 759.6), W)
    L.cover(p72, (49.0, 745.5, 61.0, 760.0), W)
    L.cover(p72, (532.0, 745.5, 546.0, 760.0), W)
    # 'birikadi.' ni 73-betdan olib kelib, abzasning 3-qatori qilib qo'yamiz
    base3 = 763.3 - D + 13.4
    p72.show_pdf_page(pymupdf.Rect(65.0, 63.2 + (base3 - 71.9), 110.0, 76.0 + (base3 - 71.9)), src, 72,
                      clip=pymupdf.Rect(65.0, 63.2, 110.0, 76.0), overlay=True)
    _frame_bottom(p72, 51.0, 543.75, 745.6, yb, 6.0, 0.75, '[2.25 1.8] 0')
    # C ramkasining yangi tagi
    _frame_bottom(p72, 51.35, 543.7, 591.0, 598.6, 6.8, 0.72, '[3.59 2.39] 0')
    # 73-bet: yetim so'z o'chiriladi
    p73.add_redact_annot(pymupdf.Rect(62.0, 58.0, 112.0, 77.0), fill=False)
    p73.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
