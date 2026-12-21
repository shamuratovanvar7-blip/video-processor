"""q01: kitob 1-16 betlari (fx2 in01).

14-bet: 18-band jadvali ("Organik moddalar tarkibini aniqlash"). "Reaksiya" ustuni torligidan
tenglamalar noqulay uzilgan edi ("... + / H2O", "CuSO4 + / 5 H2O -> ..."). Kuzatish/Reaksiya chegarasi
9 pt chapga surildi, tenglamalar bir qatorga yig'ildi (1-2-qatorlar 3 qatordan 2 qatorga qisqardi),
jadval va ramka tagi 25 pt yuqoriga ko'tarildi (ramka dash fazasi saqlangan: 25 = 5*5).

4-bet (sp2/sp ramkasi sig'maydi: 220 pt bo'sh joy, ramka ~390 pt, uni bo'lish zanjirsimon
5..15-betlarni qayta taqsimlashni talab qiladi) va 15-bet (bob oxiri, II-bob 16-betdan boshlanadi)
ataylab tegilmadi.
"""
import pymupdf

CYAN = (0.0, 0.800000011920929, 1.0)
HDR = (0.7099999785423279, 0.9019999504089355, 0.9019999504089355)
W = (1, 1, 1)


def apply(doc, L):
    pno = 13
    p = doc[pno]
    src = L.orig(doc, pno)

    def paste(rect, dx=0.0, dy=0.0):
        r = pymupdf.Rect(rect)
        p.show_pdf_page(r + (dx, dy, dx, dy), src, pno, clip=r, overlay=True)

    SHIFT = 25.0           # ramka tagi uchun (5 ning karralisi)
    BORD = -9.0            # Kuzatish | Reaksiya chegarasi siljishi
    # jadval qatorlari (yangi chegaralar)
    y_hdr0, y_hdr1 = 457.2, 476.7
    y_r1, y_r2, y_r3 = 510.7, 544.8, 577.8
    xl, xa, xb, xr = 87.7, 145.3, 310.9 + BORD, 493.4

    # ---- 1) eski jadval, bandlar va ramka tagi tozalanadi
    L.cover(p, (44.0, 455.5, 537.2, 640.0), W)
    L.cover(p, (40.5, 640.0, 541.0, 680.0), W)

    # ---- 2) sarlavha foni (chiziqlar eng oxirida, matn ustidan chiziladi)
    for (a, b) in ((xl, xa), (xa, xb), (xb, xr)):
        p.draw_rect(pymupdf.Rect(a + 0.3, y_hdr0 + 0.2, b - 0.3, y_hdr1 - 0.3), color=None, fill=HDR,
                    width=0, overlay=True)

    # ---- 3) sarlavha matnlari
    paste((90.0, 459.0, 143.0, 475.0))                 # Element
    paste((148.0, 459.0, 210.0, 475.0))                # Kuzatish
    paste((314.0, 459.0, 372.0, 475.0), BORD, 0)       # Reaksiya

    # ---- 4) 1-qator (C): ikkinchi qatorga "H2O" ulanadi
    paste((89.0, 477.5, 144.8, 522.5))                 # Element
    paste((146.0, 477.5, 310.0, 522.5))                # Kuzatish
    paste((312.0, 477.5, 490.0, 494.4), BORD, 0)       # C + 2 CuO -> CO2 + 2 Cu;
    paste((312.0, 494.4, 490.0, 508.9), BORD, 0)       # CO2 + Ca(OH)2 -> CaCO3 +
    sp = 3.64
    x_end = 467.7 + BORD
    paste((316.0, 508.9, 342.0, 522.5), (x_end + sp) - 317.1, 503.7 - 517.3)   # H2O

    # ---- 5) 2-qator (H): "5 H2O -> CuSO4 . 5 H2O" oldingi qatorga ulanadi
    d2 = y_r1 - 523.2
    paste((89.0, 523.8, 144.8, 569.2), 0, d2)
    paste((146.0, 523.8, 310.0, 569.2), 0, d2)
    paste((312.0, 523.8, 490.0, 541.2), BORD, d2)
    paste((312.0, 541.2, 370.0, 554.4), BORD, d2)
    x_end2 = 361.2 + BORD
    paste((316.0, 554.4, 446.0, 569.2), (x_end2 + sp) - 317.1, (550.3 + d2) - 563.8)

    # ---- 6) 3-qator (Hal (Cl))
    d3 = -SHIFT
    paste((89.0, 570.4, 144.8, 602.2), 0, d3)
    paste((146.0, 570.4, 310.0, 602.2), 0, d3)
    paste((312.0, 570.4, 490.0, 602.2), BORD, d3)

    # ---- 7) jadval ostidagi bandlar va ramka tagi 25 pt yuqoriga
    paste((44.0, 604.0, 537.2, 665.0), 0, -SHIFT)
    paste((40.5, 665.0, 541.0, 676.0), 0, -SHIFT)

    # ---- 8) jadval to'ri (eng oxirida)
    for y in (y_hdr0, y_hdr1, y_r1, y_r2, y_r3):
        p.draw_line((87.5, y), (493.6, y), color=CYAN, width=0.49810001254081726, overlay=True)
    for x in (xl, xa, xb, xr):
        p.draw_line((x, y_hdr0 - 0.3), (x, y_r3 + 0.3), color=CYAN, width=0.49810001254081726, overlay=True)
