"""Doska uslubi, minimal dars: elektron konfiguratsiyalar (H dan Kr gacha)."""
from PIL import Image, ImageDraw

from render import H, W
import render_whiteboard as WB
from render_whiteboard import GRAY, INK, WbSlide, box, new, rich, rwidth, text

YEL = (250, 190, 40)
BLUE = (40, 100, 220)
ORG = (232, 128, 30)
GRN = (22, 140, 96)
RED = (214, 62, 52)
CARD = (254, 243, 214)


def head(d, ttl):
    text(d, (40, 22), "KIMYO · ELEKTRON KONFIGURATSIYA", 14, GRAY, "sans")
    text(d, (W - 40 - 190, 22), "Anvar domla Kimyo", 15, BLUE, "sans_b")
    rich(d, 64, 62, ttl, 44, INK, "title")
    w = rwidth(ttl, 44, "title")
    d.line([(64, 122), (64 + w, 122)], fill=YEL, width=6)


def boxes(d, x, y, n, e, size=44, col=BLUE):
    """n ta katak, e ta elektron (Xund qoidasi). Qaytaradi: oxirgi x."""
    ups = min(e, n)
    downs = max(e - n, 0)
    for i in range(n):
        x0 = x + i * (size + 2)
        d.rectangle((x0, y, x0 + size, y + size), outline=INK, width=3, fill=(255, 255, 255))
        cx = x0 + size // 2
        if i < ups:
            d.line([(cx - 8, y + size - 8), (cx - 8, y + 8)], fill=col, width=4)
            d.polygon([(cx - 8, y + 5), (cx - 15, y + 15), (cx - 1, y + 15)], fill=col)
        if i < downs:
            d.line([(cx + 8, y + 8), (cx + 8, y + size - 8)], fill=RED, width=4)
            d.polygon([(cx + 8, y + size - 5), (cx + 1, y + size - 15), (cx + 15, y + size - 15)], fill=RED)
    return x + n * (size + 2)


def card(d, xy, label, col=ORG):
    d.rounded_rectangle(xy, 18, fill=CARD, outline=(226, 196, 120), width=3)
    d.ellipse((xy[0] + 24, xy[1] + 24, xy[0] + 72, xy[1] + 72), fill=INK)
    d.rectangle((xy[0] + 38, xy[1] + 38, xy[0] + 42, xy[1] + 58), fill=(255, 255, 255))
    d.rectangle((xy[0] + 52, xy[1] + 38, xy[0] + 56, xy[1] + 58), fill=(255, 255, 255))
    text(d, (xy[0] + 92, xy[1] + 32), label, 28, INK, "sans_b")


def slide(layers, say, hold=1.6):
    s = WbSlide(layers, say=say, hold=hold)
    return s


def L(fn, t=1.4):
    im = new()
    d = ImageDraw.Draw(im)
    fn(d)
    return (im, t)


def s_title():
    def a(d):
        text(d, (W // 2, 150), "KIMYO · 8-SINF · ATOM TUZILISHI", 18, GRAY, "sans", center=True)
        rich(d, 130, 210, "Elektron konfiguratsiyalar", 62, INK, "title")
        w = rwidth("Elektron konfiguratsiyalar", 62, "title")
        d.line([(130, 292), (130 + w, 292)], fill=YEL, width=7)
    def b(d):
        s = "1s^2 2s^2 2p^6 3s^2 3p^6 4s^2 3d^10 4p^6"
        w = rwidth(s, 44)
        rich(d, (W - w) // 2, 380, s, 44, INK, "sans_b")
        text(d, (W // 2, 470), "vodoroddan kriptongacha", 24, GRAY, "sans", center=True)
    return slide([L(a, 1.6), L(b, 2.6)], "Bugun elektron konfiguratsiyalarni o'rganamiz: vodoroddan kriptongacha atomlarda elektronlar qaysi tartibda joylashadi.")


def s_order():
    def a(d):
        head(d, "To'lish tartibi")
        s = "1s 2s 2p 3s 3p 4s 3d 4p"
        rich(d, 380, 150, s, 34, INK, "sans_b")
    def b(d):
        levels = [("1s", 1, 560), ("2s", 1, 500), ("2p", 3, 440), ("3s", 1, 380), ("3p", 3, 320), ("4s", 1, 260), ("3d", 5, 190), ("4p", 3, 130)]
        d.line([(120, 600), (120, 170)], fill=GRAY, width=3)
        text(d, (90, 150), "energiya", 18, GRAY, "sans")
        for nm, n, y in levels:
            col = ORG if nm == "4s" else INK
            text(d, (180, y + 6), nm, 26, col, "sans_b")
            boxes(d, 250, y, n, 0, 40)
        d.ellipse((236, 240, 306, 310), outline=ORG, width=4)
    def c(d):
        text(d, (700, 256), "4s energiyasi 3d dan past,", 28, ORG, "sans_b")
        text(d, (700, 296), "shuning uchun avval 4s to'ladi", 28, ORG, "sans_b")
    return slide([L(a, 1.8), L(b, 2.6), L(c, 2.4)], "Elektronlar avval energiyasi eng past orbitalga joylashadi. To'lish tartibi: bir es, ikki es, ikki pe, uch es, uch pe, to'rt es, uch de, to'rt pe. Diqqat: to'rt es orbitali uch de dan pastroq, shuning uchun u oldin to'ladi.")


def s_cl():
    def a(d):
        head(d, "Xlor: Z = 17")
        rich(d, 640, 170, "1s^2 2s^2 2p^6 3s^2 3p^5", 44, INK, "sans_b")
        text(d, (640, 240), "joylashgan elektronlar: 17", 26, ORG, "sans_b")
    def rows(d):
        for nm, n, e, y in (("1s", 1, 2, 560), ("2s", 1, 2, 490), ("2p", 3, 6, 420), ("3s", 1, 2, 350), ("3p", 3, 5, 280)):
            text(d, (110, y + 6), nm, 26, INK, "sans_b")
            boxes(d, 190, y, n, e, 50)
    def r2(d):
        pass
    return slide([L(a, 2.2), L(rows, 3.4)], "Xlorning tartib raqami o'n yetti, demak unda o'n yettita elektron bor. Ularni tartib bilan joylaymiz: bir es ikkita, ikki es ikkita, ikki pe oltita, uch es ikkita, va uch pe beshta elektron.")


def s_short():
    def a(d):
        head(d, "Qisqa yozuv")
        text(d, (80, 170), "Ichki elektronlar o'rniga inert gaz belgisi yoziladi:", 28, INK, "sans")
    def b(d):
        rich(d, 80, 260, "Cl:  1s^2 2s^2 2p^6 3s^2 3p^5", 40, INK, "sans_b")
    def c(d):
        rich(d, 80, 340, "Cl:  [Ne] 3s^2 3p^5", 40, GRN, "sans_b")
        text(d, (80, 420), "[Ne] = 1s² 2s² 2p⁶", 26, GRAY, "sans")
    return slide([L(a, 2.2), L(b, 2.4), L(c, 2.4)], "Konfiguratsiyani qisqa yozish mumkin. Ichki elektronlar o'rniga eng yaqin inert gaz belgisini qavs ichida yozamiz. Xlor uchun: neon qavs ichida, uch es ikki, uch pe besh.")


def s_exc():
    def a(d):
        head(d, "Ikki istisno")
        text(d, (80, 170), "Yarim yoki to'la d-qavat barqarorroq: elektron 4s dan 3d ga o'tadi.", 26, INK, "sans")
    def b(d):
        text(d, (80, 260), "Cr", 40, INK, "sans_b")
        text(d, (160, 268), "[Ar]", 28, BLUE, "sans_b")
        x = boxes(d, 250, 255, 5, 5, 50)
        boxes(d, x + 30, 255, 1, 1, 50)
        text(d, (400, 320), "3d", 22, INK, "sans")
        text(d, (x + 45, 320), "4s", 22, INK, "sans")
        rich(d, 640, 262, "[Ar] 3d^5 4s^1", 34, GRN, "sans_b")
    def c(d):
        text(d, (80, 420), "Cu", 40, INK, "sans_b")
        text(d, (160, 428), "[Ar]", 28, BLUE, "sans_b")
        x = boxes(d, 250, 415, 5, 10, 50)
        boxes(d, x + 30, 415, 1, 1, 50)
        rich(d, 640, 422, "[Ar] 3d^10 4s^1", 34, GRN, "sans_b")
    return slide([L(a, 2.6), L(b, 2.6), L(c, 2.6)], "Ikkita istisno bor: xrom va mis. Yarim to'lgan yoki to'la d-qavat barqarorroq bo'lgani uchun, bitta elektron to'rt es dan uch de ga o'tadi. Xrom: uch de besh, to'rt es bir. Mis: uch de o'n, to'rt es bir.")


def s_ions():
    def a(d):
        head(d, "Ionlar konfiguratsiyasi")
        text(d, (80, 170), "Musbat ion: elektron avval eng tashqi qavatdan ketadi", 28, INK, "sans")
        text(d, (80, 220), "d-metallarda: avval 4s dan ketadi", 28, ORG, "sans_b")
    def b(d):
        text(d, (80, 330), "Fe", 40, INK, "sans_b")
        rich(d, 170, 336, "[Ar] 3d^6 4s^2", 34, INK, "sans_b")
    def c(d):
        text(d, (80, 420), "Fe", 40, INK, "sans_b")
        rich(d, 170, 426, "Fe^2+: [Ar] 3d^6", 34, GRN, "sans_b")
        text(d, (560, 436), "← 4s dagi 2 elektron ketdi", 24, RED, "sans")
    return slide([L(a, 3.0), L(b, 2.0), L(c, 2.6)], "Ion hosil bo'lganda elektronlar avval eng tashqi qavatdan ketadi. O'tish metallarida avval to'rt es dagi elektronlar ketadi. Masalan, temir ikki zaryadli ion hosil qilganda to'rt es dagi ikkita elektronini yo'qotadi va uch de olti qoladi.")


def s_turn():
    def a(d):
        head(d, "Sizning navbat")
        card(d, (140, 200, 1140, 330), "Kaliyning (Z = 19) to'liq konfiguratsiyasini yozing")
    def b(d):
        rich(d, 150, 430, "1s^2 2s^2 2p^6 3s^2 3p^6 4s^1", 46, INK, "sans_b")
    return slide([L(a, 2.4), L(b, 3.2)], "Sizning navbatingiz. Kaliyning to'liq konfiguratsiyasini yozing. Tartib raqami o'n to'qqiz. Javob: bir es ikki, ikki es ikki, ikki pe olti, uch es ikki, uch pe olti, to'rt es bir.", hold=2.2)


def s_tip():
    def a(d):
        head(d, "Imtihon maslahati")
        d.rounded_rectangle((260, 170, 1020, 560), 18, fill=CARD, outline=(226, 196, 120), width=3)
        text(d, (310, 200), "Maslahat", 34, INK, "sans_b")
    def row(y, s, col=INK):
        def f(d):
            d.line([(320, y + 20), (332, y + 32), (352, y + 8)], fill=GRN, width=5)
            text(d, (376, y), s, 28, INK, "sans_b")
        return f
    return slide([L(a, 1.4), L(row(290, "har bir qavatchani navbat bilan yozing"), 2.0), L(row(370, "yig'indini tekshiring: elektronlar = Z"), 2.0),
                  L(row(450, "istisnolarni yodlang: Cr va Cu"), 2.0)],
                 "Imtihon uchun maslahat. Har bir qavatchani tartib bilan yozing. Elektronlar yig'indisi tartib raqamiga teng bo'lishini tekshiring. Va ikkita istisnoni yodlab oling: xrom va mis.", hold=2.0)


def s_recap():
    def a(d):
        head(d, "Xulosa")
    def row(y, key, col, val):
        def f(d):
            d.ellipse((90, y + 8, 110, y + 28), fill=col)
            text(d, (130, y), key, 32, col, "sans_b")
            rich(d, 330, y + 4, val, 28, INK, "sans")
        return f
    return slide([L(a, 1.0), L(row(190, "Tartib", BLUE, "1s 2s 2p 3s 3p 4s 3d 4p"), 2.4),
                  L(row(280, "Qisqa yozuv", GRN, "[Ne], [Ar] — ichki elektronlar uchun"), 2.4),
                  L(row(370, "Istisnolar", ORG, "Cr: 3d^5 4s^1,  Cu: 3d^10 4s^1"), 2.4)],
                 "Xulosa. Elektronlar belgilangan tartibda to'ladi. Qisqa yozuvda ichki elektronlar o'rniga inert gaz belgisi yoziladi. Va ikkita istisno bor: xrom va mis.", hold=2.0)


def build_slides(data):
    return [s_title(), s_order(), s_cl(), s_short(), s_exc(), s_ions(), s_turn(), s_tip(), s_recap()]
