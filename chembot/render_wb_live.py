"""Doska uslubi, "jonli" sahnalar: matn va jadval ovoz bilan birga yoziladi, rasmlar slayd oxirigacha
harakatda turadi (atom aylanadi, alanga yonadi, qizdirish, elektroliz)."""
import math
import random

from PIL import Image, ImageDraw

import render as R
from render import H, W
import render_whiteboard as WB
from render_whiteboard import GRAY, INK, WbSlide, new, rich, rwidth, text, write_layer
import render_wb_electro as EL

RED = (222, 40, 40)
BLUE = (44, 90, 220)
GRN = (22, 150, 96)
ORG = (240, 140, 20)
YEL = (250, 200, 30)
PUR = (140, 70, 220)


# ---------------------------------------------------------------- umumiy slayd: matn ketma-ket yoziladi, sahna to'xtamaydi
class LiveSlide(WbSlide):
    """scene(t) -> RGBA kadr (oq fon). layers: [(RGBA qatlam, boshlanish_ulushi, tugash_ulushi)] — ovoz bo'ylab yoziladi."""

    def __init__(self, scene, layers, say, dur=14.0, hold=0.8):
        super().__init__([(new(), dur)], say=say, hold=hold)
        self.scene = scene
        self.wlayers = layers

    def frames(self):
        fps = R.FPS
        D = max(self.reveal[0], 1.0)
        n = int((D + self.hold) * fps)
        for j in range(n):
            t = j / fps
            u = min(t / D, 1.0)
            fr = self.scene(t).convert("RGBA")
            for lay, a, b in self.wlayers:
                if u >= a:
                    part = write_layer(lay, min((u - a) / max(b - a, 1e-3), 1.0))
                    fr.paste(part, (0, 0), part)
            yield fr.convert("RGB")


def canvas():
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))


def lay(fn):
    im = new()
    fn(ImageDraw.Draw(im))
    return im


def head(d, s, col=RED):
    rich(d, 60, 40, s, 46, col, "title")
    w = rwidth(s, 46, "title")
    d.line([(60, 104), (60 + w, 104)], fill=YEL, width=6)


# ---------------------------------------------------------------- alanga
def flame(d, x, y, sc, t, seed=0):
    """(x, y) — alanga asosi (pastki markaz). sc — o'lcham."""
    for k, (col, f, wd) in enumerate(((ORG + (230,), 1.0, 1.0), (YEL + (240,), 0.72, 0.68), ((255, 250, 200, 250), 0.42, 0.38))):
        h = 150 * sc * f * (1 + 0.10 * math.sin(t * 9 + seed + k) + 0.05 * math.sin(t * 17 + k * 2))
        w = 62 * sc * wd * (1 + 0.08 * math.sin(t * 11 + k + seed))
        sway = math.sin(t * 6 + seed) * 8 * sc * (1 + k * 0.2)
        pts = []
        for i in range(0, 41):
            a = math.pi * i / 40  # 0..pi (o'ng pastdan chapga)
            # tomchi: asosi keng, uchi ingichka
            for_ = a
            u = i / 40
            px = x + math.cos(for_) * w * (1 - 0) * (1 - 0.0)
            pts.append((px, y))
        # tomchi shaklini parametrik tuzamiz
        pts = []
        for i in range(0, 61):
            th = 2 * math.pi * i / 60
            yy = (1 - math.cos(th)) / 2  # 0..1 balandlik
            half = w * math.sin(th * 0.5) ** 1.0 * (1 - yy) ** 0.7 * 1.2
            side = 1 if th <= math.pi else -1
            px = x + sway * yy * yy + (half if th <= math.pi else -half)
            pts.append((px, y - h * yy))
        pts2 = [(px, py) for px, py in pts]
        d.polygon(pts2, fill=col)


def sparks(d, x, y, t, n=7, spread=80, seed=1):
    rnd = random.Random(seed)
    for i in range(n):
        ph = (t * (0.6 + rnd.random() * 0.5) + rnd.random()) % 1.0
        sx = x + (rnd.random() - 0.5) * spread + math.sin(t * 3 + i) * 12
        sy = y - ph * 200
        r = 4 * (1 - ph)
        d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 190, 60, int(255 * (1 - ph))))


# ---------------------------------------------------------------- atom
def scene_atom(t):
    fr = canvas()
    d = ImageDraw.Draw(fr, "RGBA")
    cx, cy = 900, 400
    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(210, 60, 60, 60))
    for (dx, dy, c) in ((-10, -8, RED), (10, -4, BLUE), (-6, 12, BLUE), (12, 10, RED), (0, 0, RED)):
        d.ellipse((cx + dx - 11, cy + dy - 11, cx + dx + 11, cy + dy + 11), fill=c + (255,))
    for r, k, sp in ((80, 2, 1.8), (140, 8, 1.1), (200, 4, 0.7)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(190, 194, 210, 255), width=3)
        for i in range(k):
            a = t * sp + 2 * math.pi * i / k
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=BLUE + (255,), outline=(255, 255, 255, 255), width=2)
            text(d, (x, y - 8), "−", 16, (255, 255, 255), "sans_b", center=True)
    return fr


def s_atom():
    a = lay(lambda d: (head(d, "ATOM TUZILISHI", BLUE)))
    b = lay(lambda d: [
        text(d, (60, 150), "Atom — kimyoviy elementning eng kichik zarrachasi", 28, INK, "sans_b"),
        text(d, (60, 240), "Yadro:", 32, RED, "sans_b"), text(d, (230, 240), "protonlar (+) va neytronlar", 28, INK, "sans"),
        text(d, (60, 310), "Qobiq:", 32, BLUE, "sans_b"), text(d, (230, 310), "elektronlar (−) aylanadi", 28, INK, "sans"),
        text(d, (60, 400), "Protonlar soni = elektronlar soni", 30, GRN, "sans_b"),
        text(d, (60, 450), "(atom elektroneytral)", 24, GRAY, "sans"),
    ])
    return LiveSlide(scene_atom, [(a, 0.0, 0.08), (b, 0.1, 0.85)], dur=22.0,
                     say="Atom kimyoviy elementning eng kichik zarrachasidir. Uning markazida yadro joylashgan. Yadro musbat zaryadli protonlar va neytronlardan iborat. Yadro atrofida elektronlar aylanib turadi. Atomda protonlar soni elektronlar soniga teng, shuning uchun atom elektroneytral.")


# ---------------------------------------------------------------- yonish reaksiyasi
def scene_burn(t):
    fr = canvas()
    d = ImageDraw.Draw(fr, "RGBA")
    # gorelka
    d.rectangle((880, 520, 940, 640), fill=(120, 124, 132, 255))
    d.rectangle((860, 640, 960, 660), fill=(90, 94, 100, 255))
    flame(d, 910, 520, 1.5, t)
    sparks(d, 910, 380, t)
    # reagentlar chapdan (CH4: kulrang+4 oq; O2: qizil juft) alangaga uchib keladi
    rnd = random.Random(3)
    for i in range(6):
        ph = (t * 0.22 + i / 6) % 1.0
        x = 560 + ph * 300
        y = 560 + math.sin(t * 2 + i) * 20 - ph * 60
        if i % 2 == 0:
            d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(110, 110, 120, 230))
            text(d, (x, y - 10), "C", 18, (255, 255, 255), "sans_b", center=True)
            for (ax, ay) in ((-26, -14), (26, -14), (-24, 18), (24, 18)):
                d.ellipse((x + ax - 8, y + ay - 8, x + ax + 8, y + ay + 8), fill=(230, 232, 240, 255), outline=GRAY + (255,))
        else:
            for ax in (-14, 14):
                d.ellipse((x + ax - 15, y - 15, x + ax + 15, y + 15), fill=RED + (240,))
    # mahsulotlar yuqoriga: CO2 va H2O
    for i in range(6):
        ph = (t * 0.2 + i / 6) % 1.0
        x = 930 + (i - 3) * 70 + math.sin(t * 2 + i) * 18
        y = 400 - ph * 300
        al = int(255 * (1 - ph * 0.8))
        if i % 2 == 0:
            d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(110, 110, 120, al))
            for ax in (-30, 30):
                d.ellipse((x + ax - 14, y - 14, x + ax + 14, y + 14), fill=RED + (al,))
            text(d, (x, y - 40), "CO₂", 18, INK, "sans_b", center=True)
        else:
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=RED + (al,))
            for ax in (-22, 22):
                d.ellipse((x + ax - 9, y + 4 - 9, x + ax + 9, y + 4 + 9), fill=(150, 190, 250, al))
            text(d, (x, y - 36), "H₂O", 18, INK, "sans_b", center=True)
    return fr


def s_burn():
    a = lay(lambda d: head(d, "YONISH REAKSIYASI", RED))
    def eq(d):
        rich(d, 60, 150, "CH_4 + 2O_2 → CO_2 + 2H_2O + Q", 34, INK, "sans_b")
    def tbl(d):
        rows = (("Reagentlar", "metan CH_4, kislorod O_2", BLUE), ("Mahsulotlar", "CO_2 va H_2O", GRN), ("Issiqlik", "ajraladi (ekzotermik)", ORG), ("Shart", "alanga, yuqori harorat", RED))
        for i, (k, v, c) in enumerate(rows):
            y = 270 + i * 90
            d.line([(60, y - 14), (520, y - 14)], fill=GRAY + (255,), width=2)
            text(d, (70, y), k, 26, c, "sans_b")
            rich(d, 70, y + 36, v, 24, INK, "sans")
        d.line([(60, 270 + 4 * 90 - 14), (520, 270 + 4 * 90 - 14)], fill=GRAY + (255,), width=2)
    return LiveSlide(scene_burn, [(a, 0.0, 0.06), (lay(eq), 0.08, 0.3), (lay(tbl), 0.34, 0.9)], dur=22.0,
                     say="Yonish reaksiyasi: modda kislorod bilan birikadi, bunda issiqlik va yorug'lik ajraladi. Masalan, metan kislorodda yonib, karbonat angidrid va suv hosil qiladi. Reagentlar: metan va kislorod. Mahsulotlar: karbonat angidrid va suv bug'i. Reaksiya issiqlik ajralishi bilan boradi, shuning uchun u ekzotermik. Yonish uchun alanga yoki yuqori harorat kerak.")


# ---------------------------------------------------------------- qizdirish
def scene_heat(t):
    fr = canvas()
    d = ImageDraw.Draw(fr, "RGBA")
    temp = 20 + min(t * 7, 80)
    boil = temp >= 99
    # shtativ
    d.rectangle((760, 560, 1040, 576), fill=(90, 94, 100, 255))
    d.line([(780, 560), (760, 640)], fill=(90, 94, 100, 255), width=8)
    d.line([(1020, 560), (1040, 640)], fill=(90, 94, 100, 255), width=8)
    # kolba (stakan)
    d.rounded_rectangle((800, 300, 1000, 560), 24, outline=(150, 160, 175, 255), width=6, fill=(255, 255, 255, 255))
    lvl = 380
    wt = (150, 205, 245)
    d.rounded_rectangle((806, lvl, 994, 554), 18, fill=wt + (170,))
    # pufakchalar
    for i in range(9):
        ph = (t * (0.35 + 0.35 * (temp - 20) / 80) * (0.7 + 0.1 * i) + i * 0.37) % 1.0
        if temp > 45 or i < 2:
            bx = 830 + (i * 37) % 140 + math.sin(t * 3 + i) * 4
            by = 545 - ph * (545 - lvl)
            r = 4 + 5 * ph * (temp / 100)
            if temp > 40 + i * 6:
                d.ellipse((bx - r, by - r, bx + r, by + r), outline=(255, 255, 255, 255), width=2)
    # bug'
    if temp > 70:
        for i in range(3):
            for k in range(30):
                yy = 290 - k * 8
                xx = 840 + i * 60 + math.sin(t * 2 + k * 0.4 + i) * (6 + k * 0.5)
                d.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), fill=(190, 196, 206, int(190 * (1 - k / 30) * min((temp - 70) / 30, 1))))
    # alanga
    flame(d, 900, 640, 1.1, t)
    # termometr
    d.rounded_rectangle((1100, 220, 1130, 560), 14, outline=INK + (255,), width=4, fill=(255, 255, 255, 255))
    d.ellipse((1088, 540, 1142, 594), fill=RED + (255,), outline=INK + (255,), width=4)
    hgt = 8 + (temp - 20) / 80 * 300
    d.rectangle((1109, 560 - hgt, 1121, 560), fill=RED + (255,))
    text(d, (1115, 190), f"{int(temp)}°C", 30, RED, "sans_b", center=True)
    return fr


def s_heat():
    a = lay(lambda d: head(d, "QIZDIRISH", ORG))
    b = lay(lambda d: [
        text(d, (60, 150), "Qizdirilganda moddaning zarrachalari tezroq harakatlanadi", 26, INK, "sans_b"),
        text(d, (60, 250), "20 °C", 34, BLUE, "sans_b"), text(d, (210, 250), "suv sovuq, pufakcha yo'q", 26, INK, "sans"),
        text(d, (60, 330), "60 °C", 34, ORG, "sans_b"), text(d, (210, 330), "pufakchalar paydo bo'ladi", 26, INK, "sans"),
        text(d, (60, 410), "100 °C", 34, RED, "sans_b"), text(d, (210, 410), "qaynash: suv bug'ga aylanadi", 26, INK, "sans"),
        text(d, (60, 520), "Q → harorat ↑ → zarrachalar tezligi ↑", 28, GRN, "sans_b"),
    ])
    return LiveSlide(scene_heat, [(a, 0.0, 0.06), (lay(lambda d: None), 0, 0.01), (b, 0.1, 0.9)], dur=24.0,
                     say="Moddani qizdirsak, uning zarrachalari tezroq harakatlana boshlaydi. Suv yigirma darajada sovuq, pufakchalar yo'q. Olov ostida qizdirilganda harorat ko'tariladi va pufakchalar paydo bo'ladi. Yuz darajaga yetganda suv qaynaydi va bug'ga aylanadi. Issiqlik berilsa, harorat ortadi va zarrachalarning tezligi oshadi.")


# ---------------------------------------------------------------- elektroliz (tsiklik)
def scene_electro(t):
    return EL.draw_cell((t % 9.0) / 7.5 if (t % 9.0) < 7.5 else 1.0)


def s_electro():
    a = lay(lambda d: head(d, "ELEKTROLIZ", PUR))
    b = lay(lambda d: [
        text(d, (60, 150), "Elektr toki ta'sirida modda parchalanadi", 26, INK, "sans_b"),
        text(d, (60, 250), "Katod (−)", 32, BLUE, "sans_b"),
        rich(d, 60, 300, "Na^+ + e^− → Na", 36, INK, "sans_b"),
        text(d, (60, 370), "qaytarilish", 24, PUR, "sans"),
        text(d, (60, 440), "Anod (+)", 32, RED, "sans_b"),
        rich(d, 60, 490, "2Cl^− − 2e^− → Cl_2", 36, INK, "sans_b"),
        text(d, (60, 560), "oksidlanish", 24, RED, "sans"),
    ])
    return LiveSlide(scene_electro, [(a, 0.0, 0.06), (b, 0.1, 0.9)], dur=24.0,
                     say="Elektroliz: elektr toki ta'sirida moddaning parchalanishi. Musbat natriy ionlari manfiy elektrod, ya'ni katod tomon yuradi. Katodda natriy ioni elektron oladi va natriy metaliga aylanadi. Manfiy xlorid ionlari musbat elektrod, ya'ni anod tomon harakatlanadi. Anodda xlorid ioni elektron beradi va xlor gazi ajraladi. Jarayon tok o'tib turguncha davom etadi.")


def build_slides(data):
    return [s_atom(), s_burn(), s_heat(), s_electro()]
