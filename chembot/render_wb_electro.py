"""Doska uslubi: elektroliz (NaCl eritmasi) — chapda yozuvlar, o'ngda ionlar harakati animatsiyasi."""
import math
import random

from PIL import Image, ImageDraw

import render as R
from render import H, W
from render_cognito import Act
import render_whiteboard as WB
from render_whiteboard import (BLUE, GRAY, GREEN, INK, ORANGE, PINK, PURPLE, RED, YELLOW, F, WbSlide,
                               box, new, rich, rwidth, text, title, wrap)

DARKRED = (176, 14, 14)
CAT_X = (757, 817)
AN_X = (1041, 1101)
EL_Y = (170, 462)
LIQ = (644, 172, 1216, 684)
NA_C = (236, 150, 24)
CL_C = (46, 178, 70)


def _beaker_base():
    im = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((644, 172, 1216, 684), 60, fill=(206, 236, 242), outline=(170, 184, 196), width=8)
    d.rectangle((640, 160, 1220, 176), fill=(255, 255, 255))
    # batareya
    d.rounded_rectangle((873, 62, 985, 118), 6, fill=(240, 240, 240), outline=INK, width=3)
    d.rectangle((985, 78, 993, 102), fill=INK)
    text(d, (901, 76), "−", 28, RED, "sans_b", center=False)
    text(d, (944, 76), "+", 28, INK, "sans_b")
    # elektrodlar
    for (x0, x1), c, nm, sg in ((CAT_X, (70, 74, 80), "KATOD", "−"), (AN_X, (92, 96, 102), "ANOD", "+")):
        d.rectangle((x0, EL_Y[0], x1, EL_Y[1]), fill=c)
        col = (60, 150, 230) if sg == "−" else (230, 60, 60)
        for yy in (232, 408):
            text(d, ((x0 + x1) // 2, yy), sg, 30, col, "sans_b", center=True)
        tmp = Image.new("RGBA", (150, 40), (0, 0, 0, 0))
        text(ImageDraw.Draw(tmp), (75, 4), nm, 26, (255, 255, 255), "sans_b", center=True)
        tmp = tmp.rotate(90, expand=True)
        im.paste(tmp, ((x0 + x1) // 2 - 20, 316 - 75), tmp)
    return im


_BASE = None
_WIRE = [(787, 170), (787, 118), (1073, 118), (1073, 170)]


def _wire_pt(s):
    segs = [(_WIRE[i], _WIRE[i + 1]) for i in range(3)]
    ls = [math.dist(a, b) for a, b in segs]
    s = (s % 1.0) * sum(ls)
    for (a, b), l in zip(segs, ls):
        if s <= l:
            k = s / l
            return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        s -= l
    return _WIRE[-1]


def _ion(d, x, y, label, col, r=21, alpha=255):
    d.ellipse((x - r, y - r, x + r, y + r), fill=col + (alpha,))
    text(d, (x, y - 11), label, 18, (255, 255, 255), "sans_b", center=True)


def _ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def _make_ions():
    rnd = random.Random(7)
    na, cl = [], []
    for i in range(7):
        na.append(dict(x=rnd.uniform(850, 1000), y=rnd.uniform(215, 600), ty=rnd.uniform(205, 445),
                       tx=rnd.uniform(832, 848), s=rnd.uniform(0.02, 0.30), ph=rnd.uniform(0, 6)))
    for i in range(7):
        cl.append(dict(x=rnd.uniform(870, 1010), y=rnd.uniform(215, 600), ty=rnd.uniform(205, 445),
                       tx=rnd.uniform(1008, 1024), s=rnd.uniform(0.02, 0.30), ph=rnd.uniform(0, 6)))
    return na, cl


_NA, _CL = _make_ions()


def draw_cell(u, mode="anim"):
    """u in [0,1]: animatsiya jarayoni. Qaytaradi: RGBA kadr (oq fon ustida)."""
    global _BASE
    if _BASE is None:
        _BASE = _beaker_base()
    fr = _BASE.copy()
    d = ImageDraw.Draw(fr, "RGBA")
    # elektronlar (anoddan katodga)
    if mode == "anim":
        for k in range(8):
            x, y = _wire_pt(k / 8 - u * 6)
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=YELLOW + (255,))
    else:
        for k in range(4):
            x, y = _wire_pt(k / 4)
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=YELLOW + (255,))
    # Na+
    for i, n in enumerate(_NA):
        p = _ease((u - n["s"]) / 0.45) if mode == "anim" else 0
        x = n["x"] + (n["tx"] - n["x"]) * p + (math.sin(u * 40 + n["ph"]) * 4 * (1 - p))
        y = n["y"] + (n["ty"] - n["y"]) * p + (math.cos(u * 36 + n["ph"]) * 4 * (1 - p))
        if p >= 1:
            _ion(d, n["tx"] - 6, n["ty"], "Na", (150, 154, 160), r=19)
        else:
            _ion(d, x, y, "Na+", NA_C)
    # Cl-
    for i, n in enumerate(_CL):
        p = _ease((u - n["s"]) / 0.45) if mode == "anim" else 0
        x = n["x"] + (n["tx"] - n["x"]) * p + (math.sin(u * 40 + n["ph"]) * 4 * (1 - p))
        y = n["y"] + (n["ty"] - n["y"]) * p + (math.cos(u * 36 + n["ph"]) * 4 * (1 - p))
        if p < 1:
            _ion(d, x, y, "Cl−", CL_C)
        else:
            q = (u - n["s"] - 0.45) / 0.22  # pufakka aylanib ko'tariladi
            if q < 1:
                yy = n["ty"] - (n["ty"] - 150) * _ease(q)
                _ion(d, n["tx"], yy, "Cl₂" if False else "Cl", (120, 200, 90), r=19, alpha=int(255 * (1 - 0.7 * q)))
    return fr


def _formula_line(d, x, y, parts, size=38):
    for s, c in parts:
        x = rich(d, x, y, s, size, c, "sans_b")
    return x


class AnimSlide(WbSlide):
    """O'ng tomonda ionlar harakati; chap qatlamlar belgilangan paytda paydo bo'ladi."""

    def __init__(self, left_layers, say, dur=16.0, hold=1.2):
        # left_layers: [(RGBA qatlam, u_boshlanish)]
        super().__init__([(new(), dur)], say=say, hold=hold)
        self.left = left_layers

    def frames(self):
        fps = R.FPS
        D = max(self.reveal[0], 1.0)
        n = int(D * fps)
        for j in range(n + int(self.hold * fps)):
            u = min(j / max(n - 1, 1), 1.0)
            fr = draw_cell(u)
            for lay, u0 in self.left:
                if u >= u0:
                    a = min((u - u0) / 0.04, 1.0)
                    if a < 1:
                        l2 = lay.copy()
                        l2.putalpha(l2.getchannel("A").point(lambda v: int(v * a)))
                        fr.paste(l2, (0, 0), l2)
                    else:
                        fr.paste(lay, (0, 0), lay)
            yield fr.convert("RGB")


def _static_cell_layer():
    return draw_cell(0, "static")


def _with_cell(layers):
    """WbSlide ga o'ng tomonda statik idish bilan."""
    s = WbSlide(layers, say=None)
    s.base = draw_cell(0, "static")
    return s


def s_intro():
    im = new()
    d = ImageDraw.Draw(im)
    title(d, "ELEKTROLIZ")
    t = wrap("Elektr toki ta'sirida moddaning parchalanishiga elektroliz deyiladi.", 32, 520, "sans")
    box(d, (40, 150, 580, 170 + len(t) * 46 + 12), ORANGE)
    for i, ln in enumerate(t):
        text(d, (62, 168 + i * 46), ln, 32, INK, "sans")
    im2 = new()
    d = ImageDraw.Draw(im2)
    text(d, (60, 440), "Misol:", 34, PINK, "sans_b")
    _formula_line(d, 60, 500, [("2NaCl", BLUE), ("  →  ", INK), ("2Na", ORANGE), (" + ", INK), ("Cl_2", GREEN)], 40)
    text(d, (60, 580), "natriy xlorid eritmasi (suyuqlanmasi)", 24, GRAY, "sans")
    s = WbSlide([(im, 2.5), (im2, 3.0)],
                say="Elektr toki ta'sirida modda parchalanishiga elektroliz deyiladi. Misol uchun, natriy xlorid suyuqlanmasi elektr toki ta'sirida natriy metali va xlor gaziga ajraladi.")
    s.base = draw_cell(0, "static")
    return s


def s_ions():
    L = []
    im = new()
    d = ImageDraw.Draw(im)
    title(d, "IONLAR HOSIL BO'LISHI", size=38)
    L.append((im, 1.2))
    for y, a, b, col, name, nm_y in ((250, "Na", "Na^+", PURPLE, "KATIONLAR", 160), (470, "Cl", "Cl^−", DARKRED, "ANIONLAR", 580)):
        im = new()
        d = ImageDraw.Draw(im)
        text(d, (110, y - 22), a, 56, INK, "sans_b")
        d.line([(210, y), (290, y)], fill=col, width=5)
        d.polygon([(292, y), (272, y - 12), (272, y + 12)], fill=col)
        rich(d, 322, y - 28, b, 56, INK, "sans_b")
        wd = rwidth(b, 56)
        d.ellipse((300, y - 52, 322 + wd + 22, y + 48), outline=col, width=5)
        text(d, (360, nm_y), name, 40, col, "sans_b", center=True)
        L.append((im, 1.6))
    s = WbSlide(L, say="Natriy atomi bitta elektron berib, musbat zaryadli natriy ioniga aylanadi. Musbat ionlar kationlar deyiladi. Xlor atomi esa bitta elektron biriktirib, manfiy zaryadli xlorid ioniga aylanadi. Manfiy ionlar anionlar deyiladi.")
    s.base = draw_cell(0, "static")
    return s


def s_process():
    L = []
    im = new()
    d = ImageDraw.Draw(im)
    title(d, "KATODDA", size=38, y=24)
    text(d, (60, 110), "Katod (−) — manfiy elektrod", 26, BLUE, "sans")
    _formula_line(d, 60, 160, [("Na^+", ORANGE), (" + e^−", INK), (" → ", INK), ("Na", INK)], 42)
    text(d, (60, 232), "qaytarilish: kationlar elektron oladi", 24, PURPLE, "sans")
    L.append((im, 0.45))
    im = new()
    d = ImageDraw.Draw(im)
    title(d, "ANODDA", size=38, y=300)
    text(d, (60, 386), "Anod (+) — musbat elektrod", 26, DARKRED, "sans")
    _formula_line(d, 60, 436, [("2Cl^−", GREEN), (" − 2e^−", INK), (" → ", INK), ("Cl_2", INK)], 42)
    text(d, (60, 508), "oksidlanish: anionlar elektron beradi", 24, DARKRED, "sans")
    L.append((im, 0.62))
    im = new()
    d = ImageDraw.Draw(im)
    box(d, (40, 580, 600, 660), ORANGE, fill=(255, 250, 236))
    _formula_line(d, 62, 594, [("2NaCl", BLUE), (" → ", INK), ("2Na", ORANGE), (" + ", INK), ("Cl_2", GREEN)], 38)
    L.append((im, 0.82))
    return AnimSlide(L, dur=22.0,
                     say="Elektr toki ulanganda ionlar harakatlana boshlaydi. Musbat natriy ionlari manfiy elektrod, ya'ni katod tomon yuguradi. Katodda natriy ioni bitta elektron oladi va natriy metaliga aylanadi. Bu qaytarilish jarayoni. Manfiy xlorid ionlari esa musbat elektrod, ya'ni anod tomon harakatlanadi. Anodda xlorid ioni elektron beradi va xlor gazi pufakchalari ajraladi. Bu oksidlanish jarayoni. Umumiy tenglama: ikki natriy xlorid parchalanib, ikki natriy va bir xlor hosil qiladi.")


def s_summary():
    im = new()
    d = ImageDraw.Draw(im)
    title(d, "XULOSA", size=44)
    rows = [("KATOD (−)", "kationlar keladi", "QAYTARILISH", PURPLE),
            ("ANOD (+)", "anionlar keladi", "OKSIDLANISH", DARKRED)]
    for i, (a, b, c, col) in enumerate(rows):
        y = 190 + i * 150
        box(d, (50, y, 590, y + 120), col)
        text(d, (76, y + 14), a, 36, col, "sans_b")
        text(d, (76, y + 62), b + " — " + c, 24, INK, "sans")
    text(d, (50, 520), "Katod — qaytarilish, anod — oksidlanish", 26, BLUE, "sans_b")
    s = WbSlide([(im, 4.0)],
                say="Xulosa. Katodda kationlar elektron oladi, ya'ni qaytariladi. Anodda anionlar elektron beradi, ya'ni oksidlanadi.", hold=2.0)
    s.base = draw_cell(0, "static")
    return s


def build_slides(data):
    return [s_intro(), s_ions(), s_process(), s_summary()]
