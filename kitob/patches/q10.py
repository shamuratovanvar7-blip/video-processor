"""q10: kitob 141-150 betlari tuzatishlari (0-based indeks = bet-1).

147: 18-band ("Etanolning sifat reaksiyasi — yodoform testi") oxirida yolg'iz qolgan
"Qanday o'tkaziladi" kichik sarlavhasi 147-betdan olib tashlandi (ramka tagi qayta chizildi),
148-bet tepasiga matn bilan birga ko'chirildi (148-bet mazmuni pastga siljitildi)."""
import pymupdf

BLUE = (0.0, 0.8, 1.0)
YEL = (1.0, 1.0, 0.4)
W = (1, 1, 1)
DY = 23.5


def _phase(page, x, ya, yb):
    """x ustunida punktir chiziqning birinchi 'yoqilgan' bo'lagi boshlanishi"""
    pm = page.get_pixmap(dpi=288, clip=pymupdf.Rect(x - 1, ya, x + 1, yb))
    on = []
    for row in range(pm.height):
        on.append(any(pm.pixel(c, row)[0] < 120 and pm.pixel(c, row)[1] > 150 for c in range(pm.width)))
    for i in range(1, len(on)):
        if on[i] and not on[i - 1]:
            return ya + i / 4.0
    return ya


def _vdash(page, x, y0, y1, ys, on=3.0, per=5.0):
    import math
    y = ys + math.floor((y0 - ys) / per) * per
    while y < y1:
        a, b = max(y, y0), min(y + on, y1)
        if b > a:
            page.draw_line((x, a), (x, b), color=BLUE, width=0.6, overlay=True)
        y += per


def apply(doc, L):
    # ===== 147: yolg'iz sarlavhani olib tashlash, ramka tagini qayta chizish =====
    p = doc[146]
    L.cover(p, (44.0, 755.5, 552.0, 778.0), W)
    x0, x1, r, yb = 51.02, 544.3, 6.0, 761.5
    ys = yb - r
    sh = p.new_shape()
    sh.draw_bezier((x0, ys), (x0, ys + r / 2), (x0 + r / 2, yb), (x0 + r, yb))
    sh.draw_line((x0 + r, yb), (x1 - r, yb))
    sh.draw_bezier((x1 - r, yb), (x1 - r / 2, yb), (x1, ys + r / 2), (x1, ys))
    sh.finish(color=BLUE, width=0.6, dashes='[3 2] 0', closePath=False)
    sh.commit(overlay=True)

    # 17-band ramkasi yon chiziqlaridagi ikki joydagi kichik sinishlar (eski yoy qoldiqlari)
    for x in (51.02, 544.3):
        ph = _phase(p, x, 540.0, 575.0)
        import math
        for ya, yb2 in ((574.0, 640.0),):
            ya = ph + math.floor((ya - ph) / 5.0) * 5.0 - 1.0     # boshi/oxiri punktir bo'shlig'iga to'g'rilanadi
            yb2 = ph + math.ceil((yb2 - ph) / 5.0) * 5.0 - 1.0
            L.cover(p, (x - 1.6, ya, x + 1.6, yb2), W)
            _vdash(p, x, ya, yb2, ph)

    # ===== 148: sarlavhaga joy ochish (mazmun DY pastga) va sarlavhani qo'yish =====
    q = doc[147]
    # markaziy qism (yuqori chiziq va burchaklar tegmaydi), keyin yon chiziqlar
    L.move(doc, 147, (59.5, 63.5, 535.5, 700.0), 0, DY, bg=W)
    L.move(doc, 147, (44.0, 68.6, 59.5, 700.0), 0, DY, bg=W)
    L.move(doc, 147, (535.5, 68.6, 552.0, 700.0), 0, DY, bg=W)
    # yon chiziqlarning yuqori bo'shlig'ini to'ldirish
    for x in (51.02, 544.3):
        q.draw_line((x, 68.2), (x, 68.6 + DY + 0.4), color=BLUE, width=0.6, dashes='[3 2] 0', overlay=True)
    # sarlavha
    top, h = 70.0, 14.8
    q.draw_rect(pymupdf.Rect(65.5, top, 173.4, top + h), color=None, fill=YEL, width=0, radius=0.27,
                overlay=True)
    L.text(q, (68.0, top + 10.13), 'Qanday o‘tkaziladi', font='lmroman10-bold.otf', size=10.9589)
