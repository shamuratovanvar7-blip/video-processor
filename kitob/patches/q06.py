"""q06: kitob 78-95 betlari (faqat 83, 84, 85 tuzatildi; 91 tegilmadi).

83: bet boshidagi yetim umumiy tenglama (2-usul davomi) -> chapga '2) davomi' yorlig'i qo'yildi.
84: bet oxirida yolg'iz qolgan 'Divinilga (butadien-1,3)' yorlig'i olib tashlandi, ramka tagi
    yuqoriga ko'tarib qayta chizildi.
85: shu yorliq bet tepasiga (o'z reaksiyalari oldiga) ko'chirildi; mazmun 15 pt pastga surildi,
    3-reaksiya oldidagi ortiqcha bo'shliq (12,5 pt) qisqartirildi (qolgan qismi +2,5 pt), ramka
    yon/ust/past chiziqlari mavjud uslubda (dashed (0,0.8,1), width 0.6, dashes [3 2]) qayta chizildi.
"""
import pymupdf

BLUE = (0.0, 0.8, 1.0)
WHITE = (1, 1, 1)
YEL = (1.0, 1.0, 0.4)
FX0, FX1 = 51.2, 543.8        # ramka chap/o'ng yon chiziqlari
R = 9.0                       # burchak radiusi
DASH = '[3 2] 0'


def snap3(doc):
    """83-85 betlarining joriy holati (src sahifa indekslari: 0=83, 1=84, 2=85)"""
    s = pymupdf.open()
    s.insert_pdf(doc, from_page=82, to_page=84)
    return s


def vside(page, x, ya, yb):
    page.draw_line((x, ya), (x, yb), color=BLUE, width=0.6, dashes=DASH, overlay=True)


def bottom_piece(page, y):
    """ramka tagi: yumaloq burchaklar + pastki chiziq (y = chiziq balandligi)"""
    sh = page.new_shape()
    sh.draw_bezier((FX0, y - R), (FX0, y - R + 5.0), (FX0 + 4.1, y), (FX0 + R, y))
    sh.draw_line((FX0 + R, y), (FX1 - R, y))
    sh.draw_bezier((FX1 - R, y), (FX1 - R + 4.9, y), (FX1, y - R + 5.0), (FX1, y - R))
    sh.finish(color=BLUE, width=0.6, dashes=DASH, closePath=False)
    sh.commit(overlay=True)


def top_piece(page, y):
    """ramka tepasi: yumaloq burchaklar + yuqori chiziq (y = chiziq balandligi)"""
    sh = page.new_shape()
    sh.draw_bezier((FX0, y + R), (FX0, y + R - 5.0), (FX0 + 4.1, y), (FX0 + R, y))
    sh.draw_line((FX0 + R, y), (FX1 - R, y))
    sh.draw_bezier((FX1 - R, y), (FX1 - R + 4.9, y), (FX1, y + R - 5.0), (FX1, y + R))
    sh.finish(color=BLUE, width=0.6, dashes=DASH, closePath=False)
    sh.commit(overlay=True)


def paste(page, src, sp, x0, y0, x1, y1, dy):
    """src sahifasining (x0,y0,x1,y1) bo'lagini dy ga siljitib qo'yadi"""
    r = pymupdf.Rect(x0, y0, x1, y1)
    page.show_pdf_page(r + (0, dy, 0, dy), src, sp, clip=r, overlay=True)


def apply(doc, L):
    src = snap3(doc)

    # ================================================================== 83
    # bet tepasidagi umumiy tenglama 2) 'Alkanlarni degidrogenlash' usuliga tegishli (82-bet
    # oxiri). Yetim qolmasligi uchun tenglama qatoriga chapdan '2) davomi' yorlig'i qo'yildi.
    p = doc[82]
    txt = '2) davomi'
    k = 'lmroman10-bold.otf'
    tw = pymupdf.Font(fontfile=L.FILES[k]).text_length(txt, fontsize=10.9589)
    x0, y0 = 65.51, 83.7
    p.draw_rect(pymupdf.Rect(x0, y0, x0 + tw + 5.0, y0 + 15.93), color=None, fill=YEL, width=0,
                radius=0.25, overlay=True)
    L.text(p, (x0 + 2.5, y0 + 10.71), txt, font=k, size=10.9589, color=(0, 0, 0))

    # ================================================================== 84
    # yolg'iz 'Divinilga (butadien-1,3)' yorlig'i (721.5-737.5) olib tashlanadi, ramka tagi
    # 745.0 dan 724.5 ga ko'tariladi.
    p = doc[83]
    L.cover(p, (49.0, 715.6, 546.5, 748.0), WHITE)
    bottom_piece(p, 724.5)

    # ================================================================== 85
    p = doc[84]
    DY_A = 15.0           # tepadagi 2 ta reaksiya (yorliq uchun joy)
    DY_B = 2.5            # qolgan qism (3-reaksiya oldidagi 12,5 pt qisqartirilgan)
    L.cover(p, (53.0, 71.0, 542.0, 763.0), WHITE)    # ichki qism (eski 1-reaksiya yorlig'i tepa qirrasi ham)
    L.cover(p, (49.0, 76.5, 546.5, 763.0), WHITE)    # yon chiziqlar bilan (ustma-ust tushadi: chok qolmaydi)
    # 1-2-reaksiyalar
    paste(p, src, 2, 53.0, 72.0, 542.0, 186.0, DY_A)
    # 3-reaksiya ... 10-ramka tagigacha
    paste(p, src, 2, 53.0, 198.5, 542.0, 449.0, DY_B)
    # 11-ramka ichi (tepa chiziqdan keyin) ... bet tagigacha
    paste(p, src, 2, 53.0, 478.0, 542.0, 752.0, DY_B)
    # yorliq: 84-betdan aynan nusxa (matn/uslub saqlanadi); eng oxirida (ustiga) qo'yiladi
    lab = pymupdf.Rect(62.0, 719.5, 216.0, 739.0)
    p.show_pdf_page(lab + (0, 75.0 - 721.5, 0, 75.0 - 721.5), src, 1, clip=lab, overlay=True)
    # ramka chiziqlari (qayta chizildi)
    f10b = 457.0 + DY_B
    f11t = 468.0 + DY_B
    f11b = 756.5 + DY_B
    for x in (FX0, FX1):
        vside(p, x, 75.5, f10b - R)
        vside(p, x, f11t + R, f11b - R)
    bottom_piece(p, f10b)
    top_piece(p, f11t)
    bottom_piece(p, f11b)
