"""q08: kitob 117-127 betlari sahifa-joylashuv tuzatishlari (0-based indeks = bet-1).

121: 'b) Polimerlanish' sarlavhasi yolg'iz qolgan edi -> 122-bet tepasidagi polistirol reaksiyasi
     121-betga (sarlavha ostiga) ko'tarildi, 2-ramka qayta chizildi.
122: reaksiya olib tashlangach mazmun 40 pt yuqoriga siljidi; 'Mahsulot / Qo'llanilishi' jadvali
     123-betdan qolgan 2 qator bilan to'liq 122-betga sig'dirildi, ramka tagi qayta chizildi.
123: jadval davomi 122-betga o'tdi, bet bo'sh qoldi (faqat kolontitul).
124: 'Fizik xususiyatlari' bo'limi rasm yoniga ko'tarildi, 125-bet boshidagi 2 ta yetim band
     (suyultirilganda..., Havo bilan munosabati) 124-betga qaytarildi.
125: yuqoriga 50 pt siljish, ramka tagi qayta chizildi.
126: matn/jadval orasidagi bo'shliqlar qisqartirildi, 'butadien' qatori qayta yozildi,
     'Neftni qayta ishlash' sarlavhasi 127-betdagi birinchi xatboshi bilan birga qoldirildi.
127: birinchi xatboshi 126-betga o'tdi, qolgan mazmun 50 pt yuqoriga ko'tarildi.

Hamma siljishlar 5 pt ga karrali (punktir [3 2] fazasi saqlansin)."""
import math
import pymupdf

BLUE = (0.0, 0.8, 1.0)
WHITE = (1, 1, 1)
R = 7.57


# ------------------------------------------------------------------ yordamchilar
def snap(doc, pno):
    s = pymupdf.open()
    s.insert_pdf(doc, from_page=pno, to_page=pno)
    return s


def cov(page, x0, y0, x1, y1):
    page.draw_rect(pymupdf.Rect(x0, y0, x1, y1), color=None, fill=WHITE, width=0, overlay=True)


def show(page, src, x0, y0, x1, y1, dy, dx=0.0):
    r = pymupdf.Rect(x0, y0, x1, y1)
    page.show_pdf_page(r + (dx, dy, dx, dy), src, 0, clip=r, overlay=True, keep_proportion=False)


def edge(src, x, ya, yb):
    """x ustunidagi punktir chiziqning (ya..yb) dagi birinchi 'yoqilgan' bo'lagi boshi"""
    pm = src[0].get_pixmap(dpi=288, clip=pymupdf.Rect(x - 1, ya, x + 1, yb))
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
    raise ValueError('punktir boshi topilmadi x=%s' % x)


def vdash(page, x, y0, y1, e, on=3.0, per=5.0):
    k = math.floor((y0 - e) / per)
    y = e + k * per
    while y < y1:
        a, b = max(y, y0), min(y + on, y1)
        if b > a + 0.05:
            page.draw_line((x, a), (x, b), color=BLUE, width=0.6, overlay=True)
        y += per


def hdash_row(page, x0, x1, y, w=0.3985):
    """jadval qator ajratgichi: 2 pt yoqiq / 2 pt o'chiq"""
    page.draw_line((x0, y), (x0 + 1.0, y), color=BLUE, width=w, overlay=True)
    x = x0 + 3.0
    while x < x1:
        page.draw_line((x, y), (min(x + 2.0, x1), y), color=BLUE, width=w, overlay=True)
        x += 4.0


def bottom_frame(page, x0, x1, yb):
    """ramka tagi: yumaloq burchaklar + pastki chiziq (dashed [3 2], 0.6, (0,0.8,1))"""
    k = R * 0.4477
    sh = page.new_shape()
    sh.draw_bezier((x0, yb - R), (x0, yb - k), (x0 + k, yb), (x0 + R, yb))
    sh.draw_line((x0 + R, yb), (x1 - R, yb))
    sh.draw_bezier((x1 - R, yb), (x1 - k, yb), (x1, yb - k), (x1, yb - R))
    sh.finish(color=BLUE, width=0.6, dashes='[3 2] 0', closePath=False)
    sh.commit(overlay=True)


def full_frame(page, x0, y0, x1, y1):
    k = R * 0.4477
    sh = page.new_shape()
    sh.draw_line((x0, y1 - R), (x0, y0 + R))
    sh.draw_bezier((x0, y0 + R), (x0, y0 + k), (x0 + k, y0), (x0 + R, y0))
    sh.draw_line((x0 + R, y0), (x1 - R, y0))
    sh.draw_bezier((x1 - R, y0), (x1 - k, y0), (x1, y0 + k), (x1, y0 + R))
    sh.draw_line((x1, y0 + R), (x1, y1 - R))
    sh.draw_bezier((x1, y1 - R), (x1, y1 - k), (x1 - k, y1), (x1 - R, y1))
    sh.draw_line((x1 - R, y1), (x0 + R, y1))
    sh.draw_bezier((x0 + R, y1), (x0 + k, y1), (x0, y1 - k), (x0, y1 - R))
    sh.finish(color=BLUE, width=0.6, dashes='[3 2] 0', closePath=False)
    sh.commit(overlay=True)


def sides(page, src, xl, xr, ysamp, dy, y0, y1):
    """yon chiziqlar (y0..y1): faza src dagi (ysamp) namunadan olinadi, dy siljishi hisobga olinadi"""
    for x in (xl, xr):
        e = edge(src, x, ysamp[0], ysamp[1]) + dy
        vdash(page, x, y0, y1, e)


def stack(page, src, xl, xr, ysamp, strips, x0=40, x1=555):
    """to'liq kenglikdagi bo'laklarni siljitib ko'rsatadi; oraliqlardagi yon chiziqlarni punktir bilan to'ldiradi"""
    for a, b, dy in strips:
        show(page, src, x0, a, x1, b, dy)
    for (a, b, dy), (a2, b2, dy2) in zip(strips, strips[1:]):
        if a2 + dy2 > b + dy + 0.05:
            sides(page, src, xl, xr, ysamp, dy, b + dy, a2 + dy2)


def tl(L, key, size, s):
    return pymupdf.Font(fontfile=L.FILES[key]).text_length(s, fontsize=size)


# ------------------------------------------------------------------ asosiy
def apply(doc, L):
    # ---- 126: 'butadien' qatorini oldindan tuzatish (keyin suratga olinadi)
    p6 = doc[125]
    org = None
    for b in p6.get_text('dict', clip=pymupdf.Rect(54, 432.5, 200, 445.5))['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].startswith('propilen,') and abs(s['bbox'][1] - 433.4) < 1.0:
                    org = s['origin']
    if org is None:
        raise ValueError('126: propilen qatori topilmadi')
    cov(p6, 54.0, 431.8, 534.0, 446.5)
    L.text(p6, (org[0], org[1]),
           'propilen, butilen, butadien olinadi; ulardan kauchuk va plastmassalar sintez qilinadi.',
           font='lmroman10-regular.otf', size=10.91)

    S121, S122, S123 = snap(doc, 120), snap(doc, 121), snap(doc, 122)
    S124, S125, S126, S127 = snap(doc, 123), snap(doc, 124), snap(doc, 125), snap(doc, 126)

    # ===================================================== 121
    p = doc[120]
    cov(p, 40, 619.0, 555, 776)
    # 1-ramka tagi chizig'i (p13 dagi oq to'rtburchak bilan o'chib ketgan edi)
    p.draw_line((61.0, 615.9), (524.0, 615.9), color=BLUE, width=0.6, dashes='[3 2] 0', overlay=True)
    show(p, S121, 60, 641.5, 535.5, 729.0, -14.0)                  # Markovnikov + umumiy + b) sarlavha
    show(p, S122, 60, 64.4, 535.5, 105.0, 652.5)                   # polistirol reaksiyasi (122 dan)
    full_frame(p, 51.0, 625.0, 544.3, 763.5)

    # ===================================================== 122
    p = doc[121]
    X0, X1 = 51.0, 544.3
    cov(p, 40, 64.0, 555, 776)
    show(p, S122, 40, 104.0, 555, 754.0, -40.0)
    show(p, S122, 54, 754.0, 541, 761.0, -40.0)
    # 123-betdan 2 qator
    DYR = 658.7
    show(p, S123, 64.5, 62.8, 531.0, 95.4, DYR)
    hdash_row(p, 65.5, 529.8, 760.9 - 40.0)
    YB = 94.6 + DYR + 9.6
    sides(p, S122, X0, X1, (722.0, 752.0), -40.0, 714.0, YB - R)
    bottom_frame(p, X0, X1, YB)

    # ===================================================== 123
    p = doc[122]
    cov(p, 40, 55, 555, 110)

    # ===================================================== 124
    p = doc[123]
    cov(p, 50, 690.0, 428, 768.0)
    show(p, S124, 50, 691.0, 428, 765.0, -50.0)                    # 'Fizik xususiyatlari' blokini ko'tarish
    DX = -14.6
    show(p, S125, 62, 78.0, 550, 126.5, 638.0, DX)                 # 125 dan 2 ta band

    # ===================================================== 125
    p = doc[124]
    XL, XR = 56.9, 553.0
    cov(p, 40, 76.0, 555, 776)
    stack(p, S125, XL, XR, (300.0, 340.0),
          [(126.0, 240.0, -50.0), (240.0, 410.0, -40.0), (410.0, 556.0, -30.0),
           (556.0, 717.0, -20.0), (717.0, 754.0, -10.0)])
    show(p, S125, 50, 754.0, 548, 765.0, -10.0)
    YB = 762.0 - 10.0 + 9.0
    sides(p, S125, XL, XR, (300.0, 340.0), -10.0, 744.0, YB - R)
    bottom_frame(p, XL, XR, YB)

    # ===================================================== 126
    p = doc[125]
    XL, XR = 42.293, 538.362
    cov(p, 36, 358.0, 555, 776)
    show(p, S126, 36, 403.0, 555, 600.0, -45.0)
    show(p, S126, 36, 615.0, 555, 748.0, -60.0)
    show(p, S126, 50, 748.0, 530, 762.0, -60.0)
    show(p, S127, 62, 78.5, 548, 121.0, 626.5, DX)                 # 127 dagi birinchi xatboshi
    YB = 118.0 + 626.5 + 9.0
    sides(p, S126, XL, XR, (700.0, 745.0), -60.0, 688.0, YB - R)
    bottom_frame(p, XL, XR, YB)

    # ===================================================== 127
    p = doc[126]
    cov(p, 40, 76.0, 555, 776)
    stack(p, S127, 56.9, 553.0, (200.0, 260.0),
          [(125.0, 312.0, -50.0), (312.0, 552.0, -40.0), (552.0, 602.0, -30.0), (602.0, 774.0, -20.0)])
