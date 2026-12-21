"""q07: kitob 96-116 betlari sahifa-joylashuv tuzatishlari (0-based indeks = bet-1).

109/110: 110-bet tepasida yolg'iz qolgan jadval qatori (o-, m-, p- | -C6H4- | fenilen) 109-bet
         jadvalining oxiriga ko'chirildi; 110-betdagi ikkilangan ramka olib tashlandi, mazmun yuqoriga
         ko'tarildi; sahifa oxirida yolg'iz qolgan "1) Alkanlarni degidrotsikllash" sarlavhasi
         111-bet tepasiga o'tkazildi (111 mazmuni pastga siljitildi).
114/115: "10 Yon zanjirda almashinish..." bandi (sarlavha + kirish matni) 114-bet oxiridan 115-bet
         tepasiga (reaksiyalar ramkasi ichiga) ko'chirildi; 115 mazmuni pastga siljitildi,
         ikkilangan/uzilgan ramka chiziqlari qayta chizildi.
115/116: 115-bet oxirida yolg'iz qolgan "Bromlash (FeBr3)" sarlavhasi 116-bet tepasiga o'tkazildi
         (116 mazmuni pastga siljitildi, ikkilangan ramka tepasi olib tashlandi).
"""
import pymupdf

BLUE = (0.0, 0.8, 1.0)
W = (1, 1, 1)
X0, X1 = 51.3, 543.8      # ramka chap/o'ng chiziqlari
R = 9.0                   # ramka burchak radiusi (mavjud ramkalar kabi)


# ------------------------------------------------------------------ yordamchilar
def src(L, doc):
    return L.orig(doc, 0)


def white(page, rect):
    page.draw_rect(pymupdf.Rect(rect), color=None, fill=W, width=0, overlay=True)


def paste(L, doc, pno, spno, clip, dx, dy):
    """asl (o'zgarmagan) spno-sahifadan clip bo'lagini pno-sahifaga (dx,dy) siljitib qo'yadi"""
    c = pymupdf.Rect(clip)
    doc[pno].show_pdf_page(c + (dx, dy, dx, dy), src(L, doc), spno, clip=c, overlay=True)


def dline(page, p1, p2):
    page.draw_line(p1, p2, color=BLUE, width=0.6, dashes='[3 2] 0', overlay=True)


def sides(page, ya, yb):
    """ramkaning to'g'ri yon chiziqlarini (ya..yb) qayta chizadi (eski/uzilgan chiziqlar yopiladi)"""
    white(page, (48.8, ya + 0.6, 54.0, yb - 0.6))
    white(page, (541.1, ya + 0.6, 546.3, yb - 0.6))
    dline(page, (X0, ya), (X0, yb))
    dline(page, (X1, ya), (X1, yb))


def frame_bottom(page, y_from, yb, r=R):
    """ramka tagi: y_from dan yon chiziqlar + yumaloq burchaklar + pastki chiziq (yb)"""
    sh = page.new_shape()
    sh.draw_line((X0, y_from), (X0, yb - r))
    sh.draw_bezier((X0, yb - r), (X0, yb - r * 0.45), (X0 + r * 0.45, yb), (X0 + r, yb))
    sh.draw_line((X0 + r, yb), (X1 - r, yb))
    sh.draw_bezier((X1 - r, yb), (X1 - r * 0.45, yb), (X1, yb - r * 0.45), (X1, yb - r))
    sh.draw_line((X1, yb - r), (X1, y_from))
    sh.finish(color=BLUE, width=0.6, dashes='[3 2] 0', closePath=False)
    sh.commit(overlay=True)


# ------------------------------------------------------------------ asosiy
def apply(doc, L):
    src(L, doc)          # o'zgarmagan sahifalar nusxasini muzlatish (agar hali qilinmagan bo'lsa)

    # ===== 109: 110-betdan jadval qatorini qabul qiladi =====
    ROW_DY = 743.9 - 63.2                   # 110-bet qatori (63.2..82.0) -> 109-bet 743.9..762.7
    p = doc[108]
    white(p, (46.0, 744.0, 550.0, 776.5))
    paste(L, doc, 108, 109, (64.0, 63.2, 531.0, 82.0), 0, ROW_DY)
    yb = 82.0 + ROW_DY + 9.5
    sides(p, 700.0, 745.0)
    frame_bottom(p, 744.5, yb)

    # ===== 110 =====
    p = doc[109]
    DY = -37.6
    # eski (ikkilangan) jadval ramkasi
    white(p, (40.0, 57.0, 556.0, 97.0))
    # qolgan hamma narsa (sarlavhagacha) yuqoriga
    white(p, (40.0, 97.0, 556.0, 776.0))
    paste(L, doc, 109, 109, (40.0, 97.0, 556.0, 720.5), 0, DY)
    y_end = 720.5 + DY
    frame_bottom(p, y_end, y_end + R)

    # ===== 111: yolg'iz sarlavha tepaga =====
    p = doc[110]
    D = 19.0
    white(p, (40.0, 72.0, 556.0, 776.0))
    white(p, (54.0, 70.0, 541.0, 72.0))          # birinchi halqa uchi (y~71.4) ham ko'chadi
    paste(L, doc, 110, 110, (40.0, 70.5, 556.0, 742.0), 0, D)
    sides(p, 71.0, 742.0 + D - R)
    paste(L, doc, 110, 109, (64.6, 722.3, 329.6, 739.3), 0, 73.0 - 722.8)

    # ===== 114: 10-band ketadi =====
    p = doc[113]
    white(p, (46.0, 676.0, 550.0, 776.5))

    # ===== 115: 10-band tepaga, Bromlash sarlavhasi ketadi =====
    p = doc[114]
    D = 32.0
    white(p, (40.0, 72.0, 556.0, 760.0))
    paste(L, doc, 114, 113, (53.0, 684.0, 542.0, 743.5), 0, 62.4 + 10.5 - 691.0)
    paste(L, doc, 114, 114, (40.0, 97.5, 556.0, 705.5), 0, D)
    a_bot = 638.0 + D                       # A ramka tagi (ko'chirilgan)
    # A ramkaning yon chiziqlari (yuqoridan to pastki burchakkacha) bitta uzluksiz chiziq
    sides(p, 68.4, a_bot - R)
    y_end = 705.5 + D
    frame_bottom(p, y_end, y_end + R)

    # ===== 116: Bromlash sarlavhasi tepada =====
    p = doc[115]
    D = 17.0
    white(p, (40.0, 70.0, 556.0, 745.0))
    paste(L, doc, 115, 115, (40.0, 79.0, 556.0, 722.0), 0, D)
    paste(L, doc, 115, 114, (64.5, 707.0, 170.5, 724.8), 0, 72.9 - 707.9)
    sides(p, 68.4, 707.5 + D)
