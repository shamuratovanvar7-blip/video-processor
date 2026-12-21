"""q09: kitob 128-140 betlari tuzatishlari (0-based indeks = bet-1).

133/134/135: jadval sarlavha qatori 133-betda yolg'iz qolgan ('1) Gidroksil guruhlar soniga ko'ra'
sarlavhasi + Tur/Misol/Nomi qatori) -> butun jadval 134-betga o'tkazildi; 134-betdagi yolg'iz
'Gomologik qator' sarlavhasi jadvali bilan birga 135-betga o'tkazildi.
139: etilen+suv (gidratlash) reaksiyalari guruhi ikki ramkaga bo'lingan edi -> bitta ramka."""
import pymupdf

W = (1, 1, 1)
CYAN = (0.0, 0.8, 1.0)
DASH = '[3 2] 0'
XL, XR = 51.3, 543.8          # ramkaning chap/o'ng chizig'i


def vside(page, y0, y1):
    """ramkaning ikkala yon chizig'i (punktir)"""
    sh = page.new_shape()
    sh.draw_line((XL, y0), (XL, y1))
    sh.draw_line((XR, y0), (XR, y1))
    sh.finish(color=CYAN, width=0.6, dashes=DASH, closePath=False)
    sh.commit(overlay=True)


def frame_bottom(page, y_start, yb, r=6.0):
    """ramka tagi: yon chiziqlar y_start dan, yumaloq burchaklar, pastki chiziq (yb)"""
    sh = page.new_shape()
    sh.draw_line((XL, y_start), (XL, yb - r))
    sh.draw_bezier((XL, yb - r), (XL, yb - r * 0.45), (XL + r * 0.45, yb), (XL + r, yb))
    sh.draw_line((XL + r, yb), (XR - r, yb))
    sh.draw_bezier((XR - r, yb), (XR - r * 0.45, yb), (XR, yb - r * 0.45), (XR, yb - r))
    sh.draw_line((XR, yb - r), (XR, y_start))
    sh.finish(color=CYAN, width=0.6, dashes=DASH, closePath=False)
    sh.commit(overlay=True)


def top_edge(page, y=62.4):
    """ramka tepa chizig'i (burchak yoylari orasida) - siljitishdan keyin qayta chiziladi"""
    page.draw_rect(pymupdf.Rect(60.0, y - 0.7, 536.0, y + 0.32), color=None, fill=W, width=0, overlay=True)
    page.draw_line((59.3, y), (535.8, y), color=CYAN, width=0.6, dashes=DASH, overlay=True)


def shift_down(doc, L, pno, ytop, ystrip, ybot, d):
    """sahifa mazmunini ytop..ybot oralig'ida d pt pastga suradi (ramka tepasidagi burchaklar o'z joyida
    qoladi): ichki tasma [ystrip, ytop] faqat x 60..536 da, qolgani to'liq kenglikda"""
    L.move(doc, pno, (40.0, ytop, 556.0, ybot), 0, d, bg=W)
    L.move(doc, pno, (60.0, ystrip, 536.0, ytop), 0, d, bg=W)


def apply(doc, L):
    src = L.orig(doc, 0)

    # ================================================================== 133 / 134 / 135
    p133, p134, p135 = doc[132], doc[133], doc[134]

    # ---- 133: '1) Gidroksil guruhlar soniga ko'ra' + jadval sarlavha qatori olib tashlanadi,
    #      3-ramka ('Spirtlarning klassifikatsiyasi') matn qatoridan keyin yopiladi
    L.cover(p133, (47.0, 652.5, 551.0, 788.0), W)
    frame_bottom(p133, 652.0, 662.0)

    # ---- 134
    D = 43.0
    # eski 'Gomologik qator' yorlig'i va ramka tagi (4b-ramka) - siljitishdan oldin tozalanadi
    L.cover(p134, (47.0, 719.8, 551.0, 750.0), W)
    shift_down(doc, L, 133, 69.5, 62.72, 719.8, D)
    # yon chiziqlardagi bo'shliq (sarlavha va jadval sarlavha qatori uchun)
    vside(p134, 68.0, 69.5 + D + 0.6)
    L.cover(p134, (60.0, 61.8, 536.0, 62.72), W)      # eski (qisman yopilgan) tepa chiziq qoldig'i
    # 133-betdan sarlavha + jadval sarlavha qatori ko'chiriladi
    clip = pymupdf.Rect(64.0, 654.6, 531.0, 692.3)
    dy = 106.0 - 692.3
    p134.show_pdf_page(clip + (0, dy, 0, dy), src, 132, clip=clip, overlay=True)
    # 4b-ramka (reaksiya bloki) - yangi tagi
    frame_bottom(p134, 719.8 + D - 1.0, 768.5)

    # ---- 135: 'Gomologik qator' yorlig'i jadval tepasiga qo'yiladi
    D2 = 22.5
    shift_down(doc, L, 134, 69.5, 63.0, 700.0, D2)
    vside(p135, 68.0, 69.5 + D2 + 0.6)
    lab = pymupdf.Rect(64.0, 720.0, 166.0, 737.5)
    p135.show_pdf_page(lab + (0, 68.0 - 720.0 + 1.3, 0, 68.0 - 720.0 + 1.3), src, 133, clip=lab, overlay=True)

    # ================================================================== 139
    # etilen+suv va buten-1/2-metilpropen+suv reaksiyalari bitta guruh: ikki ramka -> bitta ramka
    p139 = doc[138]
    L.cover(p139, (47.0, 606.0, 62.0, 635.5), W)          # chap burchak yoylari
    L.cover(p139, (530.0, 606.0, 551.0, 635.5), W)        # o'ng burchak yoylari
    L.cover(p139, (60.0, 616.3, 532.0, 617.8), W)         # 1-ramka pastki chizig'i
    L.cover(p139, (60.0, 624.3, 532.0, 625.8), W)         # 2-ramka tepa chizig'i
    vside(p139, 606.0, 635.5)
