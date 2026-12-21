"""p16: 16-band 'Parchalanish reaksiyalari' sxemasi 12/13-betga bo'linib qolgan edi.
Sxema to'liq 12-betga (ikki ustunli) qayta chizildi, 13-betdagi davomi olib tashlandi va
13-bet mazmuni 60 pt yuqoriga ko'tarildi."""
import pymupdf

BLUE = (0.0, 0.8, 1.0)
BOX = (0.80392, 0.92549, 0.92549)
K10 = 'lmroman10-bold.otf'
K8 = 'lmroman8-bold.otf'


def seg_width(L, segs):
    w = 0
    for t, k, s, dy in segs:
        w += pymupdf.Font(fontfile=L.FILES[k]).text_length(t, s)
    return w


def box(L, page, x0, y0, w, h, segs):
    page.draw_rect(pymupdf.Rect(x0, y0, x0 + w, y0 + h), color=BLUE, fill=BOX, width=0.6,
                   dashes='[2 1.5] 0', radius=0.2, overlay=True)
    tw = seg_width(L, segs)
    x = x0 + (w - tw) / 2
    base = y0 + h - 5.0
    for t, k, s, dy in segs:
        L.text(page, (x, base + dy), t, font=k, size=s, color=(0, 0, 0))
        x += pymupdf.Font(fontfile=L.FILES[k]).text_length(t, s)


def apply(doc, L):
    p = doc[11]
    W = (1, 1, 1)
    # --- 12-bet: eski (qirqilgan) sxema va yopuvchi chiziq olib tashlanadi
    L.cover(p, (40.5, 659.0, 541.0, 770.0), W)
    # yangi ramka tagi (yon chiziqlar + yumaloq burchaklar + pastki chiziq)
    yb = 748.0
    x0, x1, r = 42.5, 538.6, 8.0
    sh = p.new_shape()
    sh.draw_line((x0, 659.0), (x0, yb - r))
    sh.draw_bezier((x0, yb - r), (x0, yb - r / 2), (x0 + r / 2, yb), (x0 + r, yb))
    sh.draw_line((x0 + r, yb), (x1 - r, yb))
    sh.draw_bezier((x1 - r, yb), (x1 - r / 2, yb), (x1, yb - r / 2), (x1, yb - r))
    sh.draw_line((x1, yb - r), (x1, 659.0))
    sh.finish(color=BLUE, width=0.6, dashes='[3 2] 0', closePath=False)
    sh.commit(overlay=True)
    # yangi sxema: 6 quti, 2 ustun
    bw, bh, pitch = 178.6, 18.2, 21.4
    cx = [96.0, 305.0]
    y = 673.0
    H2 = [('Degidrogenlash (', K10, 10.9, 0), ('\u2212H', K10, 10.9, 0), ('2', K8, 8.0, 3.6), (')', K10, 10.9, 0)]
    H2O = [('Degidratlash (', K10, 10.9, 0), ('\u2212H', K10, 10.9, 0), ('2', K8, 8.0, 3.6), ('O)', K10, 10.9, 0)]
    HAL = [('Degalogenlash (', K10, 10.9, 0), ('\u2212Hal', K10, 10.9, 0), ('2', K8, 8.0, 3.6), (')', K10, 10.9, 0)]
    HHAL = [('Degidrogalogenlash (\u2212HHal)', K10, 10.9, 0)]
    KR = [('Kreking', K10, 10.9, 0)]
    CO2 = [('Dekarboksillash (\u2212CO', K10, 10.9, 0), ('2', K8, 8.0, 3.6), (')', K10, 10.9, 0)]
    for i, segs in enumerate([H2, H2O, HAL]):
        box(L, p, cx[0], y + i * pitch, bw, bh, segs)
    for i, segs in enumerate([HHAL, KR, CO2]):
        box(L, p, cx[1], y + i * pitch, bw, bh, segs)

    # --- 13-bet: davom olib tashlanadi, mazmun 60 pt yuqoriga
    q = doc[12]
    L.cover(q, (100.0, 54.3, 510.0, 59.3), W)
    L.cover(q, (58.5, 63.6, 551.0, 134.0), W)
    L.cover(q, (62.0, 57.0, 548.0, 63.6), W)
    q.draw_line((63.0, 62.4), (547.0, 62.4), color=BLUE, width=0.6, dashes='[3 2] 0')
    L.move(doc, 12, (40.0, 134.0, 556.0, 775.0), 0, -60.0, bg=W)
