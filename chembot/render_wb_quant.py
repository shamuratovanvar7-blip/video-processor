"""Doska uslubi: kvant sonlari, orbitallar, elektron konfiguratsiya + masala (Fe va Ni oxirgi elektroni)."""
import math

from PIL import ImageDraw

from render import H, W
import render_whiteboard as WB
from render_whiteboard import GRAY, INK, WbSlide, lobe, new, rich, rwidth, text

RED = (222, 30, 36)
BLUE = (44, 90, 220)
YEL = (255, 226, 40)
GRN = (22, 140, 96)
PUR = (140, 70, 220)
ORG = (240, 140, 20)
PINK_BG = (252, 236, 224)


def runs(d, x, y, parts, size=30, kind="sans_b"):
    """parts: [(matn, rang)] — rangli bo'laklar ketma-ket."""
    for s, c in parts:
        x = rich(d, x, y, s, size, c, kind)
    return x


def task_line(d, z="26 va 28"):
    runs(d, 40, 26, [("Atom raqami ", INK), ("26 va 28", RED), (" bo'lgan elementlarning ", INK)], 30)
    runs(d, 40, 70, [("oxirgi elektroni", BLUE), (" ning ", INK), ("kvant sonlarini", RED), (" toping", INK)], 30)


def tag(d, x, y, s, fill, fg=INK, size=24):
    w = rwidth(s, size) + 28
    d.rounded_rectangle((x, y, x + w, y + size + 22), 8, fill=fill)
    text(d, (x + 14, y + 8), s, size, fg, "sans_b")
    return w


def lay(fn, t=1.6):
    im = new()
    d = ImageDraw.Draw(im)
    fn(d)
    return (im, t)


def cells(d, x0, y, n, ups, downs, labels=None, step=100, col=INK, hl=None):
    for i in range(n):
        x = x0 + i * step
        d.line([(x - 28, y + 46), (x + 28, y + 46)], fill=INK, width=3)
        cx = x
        if i < ups:
            d.line([(cx - 8 if i < downs else cx, y + 40), (cx - 8 if i < downs else cx, y + 4)], fill=INK, width=4)
            ax = cx - 8 if i < downs else cx
            d.polygon([(ax, y), (ax - 7, y + 10), (ax + 7, y + 10)], fill=INK)
        if i < downs:
            d.line([(cx + 8, y + 6), (cx + 8, y + 42)], fill=ORG if hl == i else INK, width=4)
            d.polygon([(cx + 8, y + 46), (cx + 1, y + 36), (cx + 15, y + 36)], fill=ORG if hl == i else INK)
        if labels:
            text(d, (x, y + 54), str(labels[i]), 24, INK, "sans", center=True)


def sublevel_rows(d, y0, dstate=None, show_ml=False, hl=None):
    """s, p, d, f qatorlari. dstate=(ups, downs) d uchun."""
    rows = (("s", 1, (-0,)), ("p", 3, (-1, 0, 1)), ("d", 5, (-2, -1, 0, 1, 2)), ("f", 7, (-3, -2, -1, 0, 1, 2, 3)))
    for k, (nm, n, lab) in enumerate(rows):
        y = y0 + k * 120
        text(d, (40, y + 14), nm, 28, INK, "sans_b")
        d.line([(0, y - 14), (W, y - 14)], fill=(60, 60, 60), width=2)
        cx0 = 640 - (n - 1) * 50
        u, dn = (0, 0)
        if dstate and nm == "d":
            u, dn = dstate
        cells(d, cx0, y, n, u, dn, [("0" if l == 0 else l) for l in lab] if show_ml else None, hl=hl if nm == "d" else None)


def s_task():
    def a(d):
        task_line(d)
    def b(d):
        tag(d, 40, 150, "N (bosh kvant son)", YEL)
        text(d, (80, 260), "↑", 40, PUR, "sans_b")
        text(d, (60, 330), "elektronning asosiy", 28, INK, "sans_b")
        text(d, (60, 370), "energiya sathi", 28, INK, "sans_b")
    def c(d):
        cx, cy = 900, 400
        for r in (60, 110, 160):
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(190, 190, 200), width=3)
        for (px, py, c_) in ((-12, -8, RED), (10, 6, BLUE), (-4, 14, RED), (12, -14, BLUE)):
            d.ellipse((cx + px - 14, cy + py - 14, cx + px + 14, cy + py + 14), fill=c_)
        for r, k in ((60, 2), (110, 8), (160, 8)):
            for i in range(k):
                a_ = 2 * math.pi * i / k
                x, y = cx + r * math.cos(a_), cy + r * math.sin(a_)
                d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=RED)
    return WbSlide([lay(a, 3.0), lay(b, 3.4), lay(c, 2.0)],
                   say="Masala: atom raqami yigirma olti va yigirma sakkiz bo'lgan elementlarning oxirgi elektronining kvant sonlarini toping. Avval kvant sonlarini eslaymiz. Birinchisi bosh kvant son, en. U elektronning asosiy energiya sathini bildiradi.", hold=1.4)


def s_n():
    def a(d):
        task_line(d)
        tag(d, 40, 150, "N (bosh kvant son)", YEL)
    rows = (("1", "1s"), ("2", "2s, 2p"), ("3", "3s, 3p, 3d"), ("4", "4s, 4p, 4d, 4f"))
    def row(i):
        def f(d):
            y = 250 + i * 80
            runs(d, 70, y, [(f"N = {rows[i][0]}", INK)], 34)
            d.line([(240, y + 20), (340, y + 20)], fill=RED, width=4)
            d.polygon([(350, y + 20), (332, y + 10), (332, y + 30)], fill=RED)
            text(d, (370, y), rows[i][1], 34, INK, "sans_b")
        return f
    return WbSlide([lay(a, 1.6)] + [lay(row(i), 1.8) for i in range(4)],
                   say="Bosh kvant son sathdagi qavatchalar sonini ham ko'rsatadi. Birinchi sathda faqat bir es. Ikkinchi sathda es va pe. Uchinchi sathda es, pe, de. To'rtinchi sathda es, pe, de va ef qavatchalari bor.", hold=1.4)


def s_l():
    def a(d):
        tag(d, 40, 30, "L (orbital kvant son)", (255, 205, 210), size=26)
        text(d, (40, 110), "orbitalning shaklini ko'rsatadi", 28, INK, "sans_b")
    def shapes(d):
        d.rectangle((60, 190, W - 60, 660), fill=PINK_BG)
        # s
        d.ellipse((120, 230, 300, 410), outline=INK, width=5, fill=(255, 255, 255))
        # p
        for sx in (-1, 1):
            d.ellipse((600 + sx * 90 - 70, 280, 600 + sx * 90 + 70, 360), outline=INK, width=5, fill=(255, 255, 255))
        d.rectangle((600 - 60, 303, 600 + 60, 337), fill=(255, 255, 255), outline=INK, width=0)
        d.line([(540, 302), (660, 302)], fill=INK, width=5)
        d.line([(540, 338), (660, 338)], fill=INK, width=5)
        # d
        for ang in (45, 135, 225, 315):
            lobe(d, 450, 540, ang, 100, 66, (255, 255, 255), INK, 255)
        # f
        for ang in range(0, 360, 45):
            lobe(d, 960, 470, ang, 120, 60, (255, 255, 255), INK, 255)
    def labels(d):
        for x, s in ((210, "s:  L = 0"), (600, "p:  L = 1"), (450, "d:  L = 2"), (960, "f:  L = 3")):
            pass
        text(d, (210, 430), "s: L = 0", 30, BLUE, "sans_b", center=True)
        text(d, (600, 400), "p: L = 1", 30, BLUE, "sans_b", center=True)
        text(d, (450, 645), "d: L = 2", 30, BLUE, "sans_b", center=True)
        text(d, (960, 645), "f: L = 3", 30, BLUE, "sans_b", center=True)
    return WbSlide([lay(a, 2.6), lay(shapes, 2.4), lay(labels, 3.0)],
                   say="Ikkinchisi orbital kvant son, el. U orbitalning shaklini ko'rsatadi. Es orbitali shar shaklida, el nolga teng. Pe orbitali hantel shaklida, el bir. De orbitali to'rt yaproqli, el ikki. Ef orbitali murakkab, el uch.", hold=1.4)


def s_ml():
    def a(d):
        sublevel_rows_hdr(d)
    def sublevel_rows_hdr(d):
        tag(d, W - 360, 20, "ml  (magnit kvant son)", (255, 200, 200), size=22)
    def b(d):
        sublevel_rows(d, 110, show_ml=True)
    def c(d):
        text(d, (40, 690), "ml: −L dan +L gacha (0 ni ham qo'shib)", 24, RED, "sans_b")
    return WbSlide([lay(a, 1.4), lay(b, 4.0), lay(c, 2.4)],
                   say="Uchinchisi magnit kvant son, em el. U orbitalning fazodagi joylashishini bildiradi va minus eldan plyus elgacha qiymat oladi. Es qavatchada bitta orbital, em el nol. Pe da uchta: minus bir, nol, bir. De da beshta: minus ikkidan ikkigacha. Ef da yettita.", hold=1.4)


def s_ms():
    def a(d):
        tag(d, 40, 30, "ms (spin kvant son)", (255, 200, 200), size=26)
    def b(d):
        text(d, (60, 130), "Spin: elektronning o'z o'qi atrofida aylanishi", 28, INK, "sans_b")
        cells(d, 300, 250, 1, 1, 0, None)
        text(d, (400, 262), "ms = +½", 38, BLUE, "sans_b")
        cells(d, 300, 380, 1, 0, 1, None)
        text(d, (400, 392), "ms = −½", 38, RED, "sans_b")
    def c(d):
        d.rounded_rectangle((60, 500, 760, 620), 14, outline=ORG, width=4)
        text(d, (90, 510), "Xund qoidasi:", 30, ORG, "sans_b")
        text(d, (90, 556), "orbitallar avval bittadan, so'ng juftlashib to'ladi", 24, INK, "sans_b")
    return WbSlide([lay(a, 1.4), lay(b, 4.0), lay(c, 3.6)],
                   say="To'rtinchisi spin kvant son, em es. Elektron o'z o'qi atrofida aylanadi, shuning uchun ikki qiymat oladi: plyus yarim va minus yarim. Yuqoriga strelka plyus yarim, pastga strelka minus yarim. Xund qoidasiga ko'ra orbitallar avval bittadan elektron bilan to'ladi, keyin juftlashadi.", hold=1.4)


def s_aufbau():
    def a(d):
        text(d, (960, 270), "Aufbau", 52, PUR, "sans_b", center=True)
        text(d, (960, 340), "tamoyili", 52, PUR, "sans_b", center=True)
    def grid(d):
        rows = ["1s", "2s 2p", "3s 3p 3d", "4s 4p 4d 4f", "5s 5p 5d 5f"]
        for i, r in enumerate(rows):
            for j, t in enumerate(r.split()):
                text(d, (140 + j * 100, 90 + i * 110), t, 40, INK, "sans_b")
    def arrows(d):
        rows = [1, 2, 3, 4, 5]
        cap = [1, 2, 3, 4, 4]
        def ctr(r, c):
            return 140 + c * 100 + 24, 90 + r * 110 + 24
        for sm in range(0, 7):
            cs = [(r, sm - r) for r in range(5) if 0 <= sm - r < cap[r]]
            if not cs:
                continue
            (r0, c0), (r1, c1) = cs[0], cs[-1]  # tepa-o'ng -> past-chap
            x0, y0 = ctr(r0, c0)
            x1, y1 = ctr(r1, c1)
            x0, y0, x1, y1 = x0 + 42, y0 - 30, x1 - 42, y1 + 34
            d.line([(x0, y0), (x1, y1)], fill=RED, width=6)
            ang = math.atan2(y1 - y0, x1 - x0)
            for da in (0.45, -0.45):
                d.line([(x1, y1), (x1 - 24 * math.cos(ang - da), y1 - 24 * math.sin(ang - da))], fill=RED, width=6)
    return WbSlide([lay(grid, 3.0), lay(arrows, 3.0), lay(a, 2.0)],
                   say="Elektronlar orbitallarni Aufbau tamoyili bo'yicha to'ldiradi: energiyasi past orbitaldan boshlab. Diagonal strelkalar bo'ylab o'tamiz: bir es, ikki es, ikki pe, uch es, uch pe, to'rt es, uch de, to'rt pe va hokazo.", hold=1.4)


def s_solve(z, name, conf, last, ml, dst, hl):
    def a(d):
        task_line(d)
    def b(d):
        runs(d, 40, 130, [(f"{name} (Z = {z})", RED)], 34)
        rich(d, 40, 190, conf, 34, INK, "sans_b")
    def c(d):
        wd = rwidth(last, 34)
        x = 40 + rwidth(conf.rsplit(" ", 1)[0] + " ", 34)
        d.rounded_rectangle((x - 8, 184, x + wd + 12, 240), 20, outline=ORG, width=4)
    def e(d):
        tag(d, 40, 280, "N", YEL)
        tag(d, 40, 350, "L", YEL)
        tag(d, 40, 420, "ml", (255, 200, 200))
        tag(d, 40, 490, "ms", (255, 200, 200))
        runs(d, 180, 280, [("N = 3", INK)], 34)
        runs(d, 180, 350, [("L = 2", INK)], 34)
    def f(d):
        d.line([(420, 270), (420, 560)], fill=(220, 220, 220), width=2)
        cells(d, 540, 340, 5, dst[0], dst[1], [-2, -1, 0, 1, 2], hl=hl)
        text(d, (470, 350), "3d", 26, GRAY, "sans_b", center=True)
        cx = 540 + hl * 100
        d.ellipse((cx - 44, 330, cx + 44, 400), outline=PUR, width=4)
    def g(d):
        runs(d, 180, 420, [(f"ml = {ml}", INK)], 34)
        runs(d, 180, 490, [("ms = −½", INK)], 34)
    return WbSlide([lay(a, 2.0), lay(b, 2.4), lay(c, 1.2), lay(e, 2.2), lay(f, 2.4), lay(g, 2.4)],
                   say=SOLVE_SAY[z], hold=1.6)


SOLVE_SAY = {
    26: "Birinchi element: temir, tartib raqami yigirma olti. Konfiguratsiyasi: bir es ikki, ikki es ikki, ikki pe olti, uch es ikki, uch pe olti, to'rt es ikki, uch de olti. Oxirgi elektron uch de qavatchada. Demak en uch, el ikki. Uch de da oltita elektron bor: beshtasi yuqoriga, oltinchisi pastga, birinchi katakka tushadi. Shuning uchun em minus ikki, es minus yarim.",
    28: "Ikkinchi element: nikel, tartib raqami yigirma sakkiz. Oxirgi elektron uch de sakkiz da. En uch, el ikki. Sakkizta elektron: beshtasi yuqoriga, qolgan uchtasi pastga joylashadi. Oxirgisi uchinchi katakda, ya'ni em nol. Spin minus yarim.",
}


def s_summary():
    def a(d):
        text(d, (40, 30), "Xulosa", 44, PUR, "sans_b")
    def row(y, tg, fill, s):
        def f(d):
            tag(d, 60, y, tg, fill)
            text(d, (300, y + 10), s, 30, INK, "sans_b")
        return f
    return WbSlide([lay(a, 1.0), lay(row(150, "Fe  (Z = 26)", YEL, "3d⁶:  N = 3,  L = 2,  ml = −2,  ms = −½"), 3.0),
                    lay(row(260, "Ni  (Z = 28)", YEL, "3d⁸:  N = 3,  L = 2,  ml = 0,  ms = −½"), 3.0)],
                   say="Xulosa. Temirning oxirgi elektroni: en uch, el ikki, em minus ikki, es minus yarim. Nikelniki: en uch, el ikki, em nol, es minus yarim.", hold=2.0)


def build_slides(data):
    return [s_task(), s_n(), s_l(), s_ml(), s_ms(), s_aufbau(),
            s_solve(26, "Fe", "1s^2 2s^2 2p^6 3s^2 3p^6 4s^2 3d^6", "3d^6", "−2", (5, 1), 0),
            s_solve(28, "Ni", "1s^2 2s^2 2p^6 3s^2 3p^6 4s^2 3d^8", "3d^8", "0", (5, 3), 2),
            s_summary()]
