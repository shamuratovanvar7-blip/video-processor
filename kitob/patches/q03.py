"""q03: kitob 36-50 betlari sahifa-joylashuv tuzatishlari (0-based indeks = bet-1)."""
import pymupdf

W = (1, 1, 1)
BAR = (0.8666666746139526, 0.9450980424880981, 0.9490196108818054)
BLUE = (0.0, 0.8, 1.0)


def clip_to(doc, L, src_pno, dst_pno, rect, dx, dy):
    """src betdan rect bo'lagini (asl nusxadan) dst betga (dx,dy) siljitib qo'yadi"""
    r = pymupdf.Rect(rect)
    doc[dst_pno].show_pdf_page(r + (dx, dy, dx, dy), L.orig(doc, 0), src_pno, clip=r, overlay=True)


def fix_muhim(doc, L):
    """49/50: 'Muhim' bloki jumla o'rtasida bo'linib ketgan -> to'liq 49-betga"""
    p49, p50 = doc[48], doc[49]
    dy = 648.7
    # 49: 1-qator tagidagi bo'shliqni bar rangi bilan to'ldirib, 50-betdagi 2 qatorni ko'chirish
    p49.draw_rect(pymupdf.Rect(51.0, 707.0, 544.3, 710.8), color=None, fill=BAR, width=0, overlay=True)
    clip_to(doc, L, 49, 48, (51.0, 61.5, 544.3, 86.0), 0, dy)
    # 50: blok olib tashlanadi, mazmun yuqoriga ko'tariladi
    L.cover(p50, (40.0, 56.0, 556.0, 90.0), W)
    L.move(doc, 49, (40.0, 90.0, 556.0, 700.0), 0, -34.0, bg=W)


FR_STYLE = dict(color=BLUE, width=0.75, dashes='[ 2.25 1.8 ] 0')


def frame(page, x0, y0, x1, y1, r=7.0):
    """asl ramka uslubi: yumaloq to'rtburchak (r=7), dashed [2.25 1.8], 0.75; chap tomondan pastga yo'nalish"""
    k = r * 0.5523
    sh = page.new_shape()
    sh.draw_line((x0, y0 + r), (x0, y1 - r))
    sh.draw_bezier((x0, y1 - r), (x0, y1 - r + k), (x0 + r - k, y1), (x0 + r, y1))
    sh.draw_line((x0 + r, y1), (x1 - r, y1))
    sh.draw_bezier((x1 - r, y1), (x1 - r + k, y1), (x1, y1 - r + k), (x1, y1 - r))
    sh.draw_line((x1, y1 - r), (x1, y0 + r))
    sh.draw_bezier((x1, y0 + r), (x1, y0 + r - k), (x1 - r + k, y0), (x1 - r, y0))
    sh.draw_line((x1 - r, y0), (x0 + r, y0))
    sh.draw_bezier((x0 + r, y0), (x0 + r - k, y0), (x0, y0 + r - k), (x0, y0 + r))
    sh.finish(closePath=False, **FR_STYLE)
    sh.commit(overlay=True)


def wipe_frame(page, x0, y0, x1, y1, pad=1.6, ex=5.0):
    """eski ramka chiziqlarini (4 chet) oq bilan o'chiradi"""
    for rc in ((x0 - pad, y0 - pad, x0 + pad + ex, y1 + pad), (x1 - pad - ex, y0 - pad, x1 + pad, y1 + pad),
               (x0 - pad, y0 - pad, x1 + pad, y0 + pad + ex), (x0 - pad, y1 - pad - ex, x1 + pad, y1 + pad)):
        page.draw_rect(pymupdf.Rect(rc), color=None, fill=W, width=0, overlay=True)


def fix_olinishi(doc, L):
    """44/45: 'Reaksiyalar tuzilish formulalari bilan...' jumlasi 45-bet tepasiga"""
    p44, p45 = doc[43], doc[44]
    # 44: jumlani olib tashlash, ramka tagini yuqoriga
    L.cover(p44, (40.0, 710.3, 556.0, 782.0), W)
    wipe_frame(p44, 51.125, 636.75, 543.9, 717.6)
    frame(p44, 51.125, 636.75, 543.9, 717.6)
    # 45: mazmunni 16 pt pastga, tepaga jumla; 2-band 46-betga o'tadi (fix_aromatik)
    L.cover(p45, (40.0, 706.0, 556.0, 741.0), W)
    L.move(doc, 44, (58.3, 66.0, 537.0, 706.0), 0, 16.0, bg=W)
    clip_to(doc, L, 43, 44, (52.0, 711.0, 543.0, 728.0), 0, -641.5)
    wipe_frame(p45, 51.0, 62.5, 544.125, 742.0)
    frame(p45, 51.0, 62.5, 544.125, 727.0, r=7.0)


def fix_aromatik(doc, L):
    """45/46: '2. Aromatik uglevodorodlarni gidrogenlash' bandi 46-bet tepasiga"""
    p46 = doc[45]
    X0, X1 = 51.125, 543.875
    for (y0, y1) in ((62.5, 549.5), (560.25, 631.25), (642.25, 753.5)):
        wipe_frame(p46, X0, y0, X1, y1)
    L.move(doc, 45, (58.3, 645.0, 537.0, 749.5), 0, 16.6, bg=W)
    L.move(doc, 45, (58.3, 563.5, 537.0, 628.5), 0, 24.3, bg=W)
    L.move(doc, 45, (58.3, 66.0, 537.0, 541.0), 0, 31.0, bg=W)
    clip_to(doc, L, 44, 45, (58.3, 707.5, 537.0, 741.0), 0, -639.0)
    frame(p46, X0, 62.5, X1, 576.0, r=6.5)
    frame(p46, X0, 584.5, X1, 650.3, r=6.5)
    frame(p46, X0, 658.8, X1, 770.1, r=6.5)


def apply(doc, L):
    fix_muhim(doc, L)
    fix_olinishi(doc, L)
    fix_aromatik(doc, L)
