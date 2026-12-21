"""q04: kitob 51-63 betlari (0-based indeks = bet-1).
59/60: sis-/trans- jadvali 59-betda 2 qatordan keyin uzilib, ramka tagiga yopishib qolgan edi,
60-betda esa davomi sarlavha qatorisiz ramka tepasiga tegib turardi.
 - 59-bet: jadval tagiga yopuvchi (qattiq) chiziq chizildi, ramka tagi 7 pt pastga tushirildi
   (mavjud uslub: dashed (0,0.8,1), width 0.6, dashes [3 2]).
 - 60-bet: butun mazmun 30 pt pastga siljitildi, jadval davomi tepasiga sarlavha qatori
   (Alken / 1-uglerodda / 2-uglerodda / Sis-trans) 59-betdan nusxalandi, ramka tepasi qayta chizildi."""
import math
import pymupdf

BLUE = (0.0, 0.8, 1.0)
WHITE = (1, 1, 1)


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
    """x da vertikal punktir chiziq (dash fazasi ys ga mos)"""
    k = math.floor((y0 - ys) / per)
    y = ys + k * per
    while y < y1:
        a, b = max(y, y0), min(y + on, y1)
        if b > a:
            page.draw_line((x, a), (x, b), color=BLUE, width=0.6, overlay=True)
        y += per


def frame_top(page, y0=62.4, r=6.0, x0=51.3, x1=543.8):
    k = 0.5523 * r
    sh = page.new_shape()
    sh.draw_bezier((x0, y0 + r), (x0, y0 + r - k), (x0 + r - k, y0), (x0 + r, y0))
    sh.draw_line((x0 + r, y0), (x1 - r, y0))
    sh.draw_bezier((x1 - r, y0), (x1 - r + k, y0), (x1, y0 + r - k), (x1, y0 + r))
    sh.finish(color=BLUE, width=0.6, dashes='[3 2] 0', closePath=False)
    sh.commit(overlay=True)


def frame_bottom(page, yb, y_side, r=6.0, x0=51.3, x1=543.8):
    k = 0.5523 * r
    sh = page.new_shape()
    sh.draw_bezier((x0, yb - r), (x0, yb - r + k), (x0 + r - k, yb), (x0 + r, yb))
    sh.draw_line((x0 + r, yb), (x1 - r, yb))
    sh.draw_bezier((x1 - r, yb), (x1 - r + k, yb), (x1, yb - r + k), (x1, yb - r))
    sh.finish(color=BLUE, width=0.6, dashes='[3 2] 0', closePath=False)
    sh.commit(overlay=True)


def fix56(doc, L):
    """56-bet, '3) Sistematik nomenklatura' 4-band: 'Radikallar (o'rinbosarlar) ... yoziladi:' qatori
    tekislash uchun haddan tashqari cho'zilgan edi (so'z oralig'i ~11 pt). Qator ikki so'zli
    'misol' qatoridan oldin turgani uchun (ikki nuqta), tabiiy oraliqda qayta teriladi."""
    p = doc[55]
    p.add_redact_annot(pymupdf.Rect(73.0, 178.4, 531.5, 191.0), fill=False)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    kb, kr = 'texgyretermes-bold.otf', 'texgyretermes-regular.otf'
    teal = (0x13 / 255, 0x8f / 255, 0x94 / 255)
    words = [('Radikallar', kb, teal), ('(o\u2018rinbosarlar)', kr, (0, 0, 0)), ('alfavit', kr, (0, 0, 0)),
             ('tartibida,', kr, (0, 0, 0)), ('raqami', kr, (0, 0, 0)), ('bilan', kr, (0, 0, 0)),
             ('nom', kr, (0, 0, 0)), ('boshida', kr, (0, 0, 0)), ('yoziladi:', kr, (0, 0, 0))]
    size, gap, track = 11.8, 3.5, 0.1
    x, y = 73.7, 190.6
    for t, k, col in words:
        f = pymupdf.Font(fontfile=L.FILES[k])
        for ch in t:
            L.text(p, (x, y), ch, font=k, size=size, color=col)
            x += f.text_length(ch, size) + track
        x += gap - track


def apply(doc, L):
    fix56(doc, L)
    # ------------------------------------------------------------ 59-bet
    p = doc[58]
    phL = phase_of(p, 51.3, 640, 700)
    phR = phase_of(p, 543.8, 640, 700)
    # eski ramka tagi (burchaklar + pastki chiziq) olib tashlanadi
    p.draw_rect(pymupdf.Rect(49.5, 761.0, 59.6, 769.8), color=None, fill=WHITE, width=0, overlay=True)
    p.draw_rect(pymupdf.Rect(535.8, 761.0, 546.0, 769.8), color=None, fill=WHITE, width=0, overlay=True)
    p.draw_rect(pymupdf.Rect(59.5, 765.9, 535.9, 769.8), color=None, fill=WHITE, width=0, overlay=True)
    # jadvalning yopuvchi (pastki) chizig'i
    p.draw_line((66.0, 765.5), (529.0, 765.5), color=BLUE, width=0.498, overlay=True)
    # yangi ramka tagi (7 pt pastroq)
    YB = 774.6
    vdash(p, 51.3, 761.0, YB - 6.0, phL)
    vdash(p, 543.8, 761.0, YB - 6.0, phR)
    frame_bottom(p, YB, YB - 6.0)

    # ------------------------------------------------------------ 60-bet
    q = doc[59]
    qL = phase_of(q, 51.3, 100, 200)
    qR = phase_of(q, 543.8, 100, 200)
    D = 30.0                      # 5 ning karralisi: ramka yon chiziqlari dash fazasi saqlanadi
    L.move(doc, 59, (40.0, 63.6, 556.0, 735.0), 0, D, bg=WHITE)
    # ko'chirilgan eski burchak bo'laklari olib tashlanadi
    q.draw_rect(pymupdf.Rect(49.0, 92.5, 58.5, 100.5), color=None, fill=WHITE, width=0, overlay=True)
    q.draw_rect(pymupdf.Rect(536.5, 92.5, 546.0, 100.5), color=None, fill=WHITE, width=0, overlay=True)
    # ramka tepasi qayta chiziladi, yon chiziqlar ulanadi
    q.draw_rect(pymupdf.Rect(49.0, 61.4, 546.0, 63.7), color=None, fill=WHITE, width=0, overlay=True)
    frame_top(q)
    vdash(q, 51.3, 68.4, qL + 5 * math.ceil((100.5 - qL) / 5) + 3.0, qL)
    vdash(q, 543.8, 68.4, qR + 5 * math.ceil((100.5 - qR) / 5) + 3.0, qR)
    # jadval sarlavha qatori (59-betdan nusxa; 727.5 -> 89.5)
    src = L.orig(doc, 0)
    s = -638.0
    clip = pymupdf.Rect(65.5, 707.9, 529.6, 727.9)
    q.show_pdf_page(clip + (0, s, 0, s), src, 58, clip=clip, overlay=True, keep_proportion=False)
    # sarlavha ostidagi jadval yon/ustun chiziqlari (ko'chirilgan qismgacha)
    for x in (66.0, 529.0):
        q.draw_line((x, 89.4), (x, 94.5), color=BLUE, width=0.498, overlay=True)
    for x in (196.0, 310.0, 424.0):
        q.draw_line((x, 89.4), (x, 94.5), color=BLUE, width=0.498, dashes='[0.49814 1.99255] 0', overlay=True)
