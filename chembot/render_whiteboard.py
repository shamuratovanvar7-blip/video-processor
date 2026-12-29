"""Doska (whiteboard) uslubi: oq fon, pushti qo'lyozma sarlavha, rangli diagramma va orbital rasmlari.
Elementlar qalam ushlagan qo'l bilan chapdan o'ngga chizilib chiqadi.

Hozircha tayyor mavzu: gibridlanish (sp3, sp2, sp). data["wb_topic"] = "hybridization".
"""
import math
import os
import re

from PIL import Image, ImageDraw, ImageFont

import render as R
from render import H, W
from render_cognito import Act, CogSlide

HERE = os.path.dirname(os.path.abspath(__file__))
_FD = "/usr/share/fonts/truetype/dejavu/"
_FONTS = {
    "title": os.path.join(HERE, "assets", "fonts", "Inter-ExtraBold.otf"),
    "sans": os.path.join(HERE, "assets", "fonts", "Inter-Medium.otf"),
    "sans_b": os.path.join(HERE, "assets", "fonts", "Inter-Bold.otf"),
}
_fc = {}

PINK = (228, 48, 104)
BLUE = (38, 92, 214)
LBLUE = (126, 196, 244)
ORANGE = (236, 132, 40)
GREEN = (62, 172, 96)
PURPLE = (132, 84, 196)
YELLOW = (250, 196, 30)
INK = (52, 56, 78)
GRAY = (150, 156, 172)
SKIN = (233, 178, 142)
RED = (214, 52, 52)


def F(kind, size):
    k = (kind, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(_FONTS[kind], int(size))
    return _fc[k]


def new():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


# ---------------------------------------------------------------- matn: ^3 (daraja), _2 (indeks) belgilari
def rich(d, x, y, s, size, color, kind="sans_b", draw=True):
    """s dagi ^3 va _2 ni kichik, siljitilgan harflar bilan yozadi. Oxirgi x ni qaytaradi."""
    f = F(kind, size)
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in "^_":
            m = re.match(r"[0-9+\-−]+", s[i + 1:])
            run = m.group(0) if m else ""
            i += 1 + len(run)
            fs = F(kind, size * 0.62)
            dy = -size * 0.28 if ch == "^" else size * 0.22
            if draw:
                d.text((x, y + dy), run, font=fs, fill=color)
            x += fs.getlength(run)
            continue
        if draw:
            d.text((x, y), ch, font=f, fill=color)
        x += f.getlength(ch)
        i += 1
    return x


def rwidth(s, size, kind="sans_b"):
    return rich(None, 0, 0, s, size, None, kind, draw=False)


def text(d, xy, s, size, color=INK, kind="sans_b", center=False):
    x, y = xy
    if center:
        x -= rwidth(s, size, kind) / 2
    rich(d, x, y, s, size, color, kind)


def wrap(s, size, maxw, kind="sans"):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if rwidth(t, size, kind) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def title(d, s, x=56, y=26, size=46):
    rich(d, x, y, s, size, PINK, "title")
    w_ = rwidth(s, size, "title")
    d.line([(x, y + size * 1.55), (x + w_ + 10, y + size * 1.55)], fill=PINK, width=3)


def box(d, xy, color, fill=None, r=10, width=3):
    d.rounded_rectangle(xy, r, fill=fill, outline=color, width=width)


# ---------------------------------------------------------------- shakllar
def lobe(d, cx, cy, ang, length, width, color, outline=None, alpha=235):
    """Orbital bargi: markazdan `ang` yo'nalishda cho'zilgan tomchi shakl."""
    a = math.radians(ang)
    pts = []
    for k in range(0, 61):
        t = math.pi * 2 * k / 60
        # tomchi: asosi (markaz) ingichka, uchi yumaloq
        u = (1 - math.cos(t)) / 2          # 0..1 uzunlik bo'ylab
        v = math.sin(t) * (0.35 + 0.65 * u) * width / 2
        px, py = u * length, v
        pts.append((cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a)))
    d.polygon(pts, fill=color + (alpha,), outline=outline or tuple(max(c - 60, 0) for c in color))


def atom(d, cx, cy, r, s, fill, color=INK, size=None, edge=None):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=edge or tuple(max(c - 70, 0) for c in fill), width=2)
    size = size or int(r * 1.1)
    text(d, (cx, cy - size * 0.68), s, size, color, "sans_b", center=True)


def arrow_v(d, x, y0, y1, color):
    d.line([(x, y0), (x, y1)], fill=color, width=3)
    s = 1 if y1 < y0 else -1
    d.polygon([(x, y1), (x - 5, y1 + 9 * s), (x + 5, y1 + 9 * s)], fill=color)


def cell(d, x, y, up, down, fill=None, edge=GRAY, size=38):
    d.rectangle((x, y, x + size, y + size), fill=fill, outline=edge, width=2)
    if up:
        arrow_v(d, x + size * 0.32, y + size - 6, y + 6, BLUE)
    if down:
        arrow_v(d, x + size * 0.68, y + 6, y + size - 6, BLUE)


def orbital_state(d, x0, y0, kind, label):
    """Uglerod elektron katakchalari: 1s, 2s, 2p va gibrid holatlar."""
    S, G = 38, 5
    ROW = 54

    def row(rowi, name, cells, fill=None, edge=GRAY, nm_color=INK):
        y = y0 + rowi * ROW
        text(d, (x0 - 8 - rwidth(name, 20), y + 7), name, 20, nm_color, "sans")
        for k, (u, dn) in enumerate(cells):
            cell(d, x0 + k * (S + G), y, u, dn, fill, edge)

    two, one, none_ = (1, 1), (1, 0), (0, 0)
    if kind in ("ground", "excited"):
        for k, nm in enumerate("xyz"):
            text(d, (x0 + k * (S + G) + S / 2, y0 - 22), nm, 16, GRAY, "sans", center=True)
        p = [one, one, none_] if kind == "ground" else [one, one, one]
        row(0, "2p", p)
        row(1, "2s", [two if kind == "ground" else one])
        row(2, "1s", [two])
    else:
        n = {"sp3": 4, "sp2": 3, "sp": 2}[kind]
        yel = (255, 244, 200)
        row(0, kind.replace("sp", "sp^") if kind != "sp" else "sp", [one] * n, yel, ORANGE, ORANGE)
        if kind != "sp3":
            m = {"sp2": 1, "sp": 2}[kind]
            ymid = y0 + ROW
            text(d, (x0 - 8 - rwidth("2p", 20), ymid + 7), "2p", 20, INK, "sans")
            for k in range(m):
                cell(d, x0 + k * (S + G), ymid, 1, 0)
            text(d, (x0, ymid + S + 4), "gibridlanmagan", 15, GRAY, "sans")
        row(2, "1s", [two])
    yy = y0 + 3 * ROW + 18
    atom(d, x0 + 58, yy, 16, "C", (110, 200, 120), (255, 255, 255), 18)
    text(d, (x0 + 58, yy + 24), label, 16, ORANGE if kind not in ("ground", "excited") else GRAY, "sans_b", center=True)


# ---------------------------------------------------------------- qo'l va qalam
def hand_pen(img, x, y):
    """Qalam ushlagan qo'l (soddalashtirilgan): uchi (x, y) da."""
    d = ImageDraw.Draw(img)
    k = 0.6

    def P(px, py):
        return (x + px * k, y + py * k)

    # kaft va barmoqlar
    palm = [P(70, -30), P(150, -95), P(215, -70), P(250, 10), P(240, 120), P(190, 175), P(100, 185), P(55, 110)]
    d.polygon(palm, fill=SKIN, outline=(150, 100, 80))
    for fx, fy, ex, ey in ((120, -70, 95, 20), (160, -80, 140, 30), (200, -62, 185, 40)):  # barmoqlar
        d.line([P(fx, fy), P(ex, ey)], fill=(205, 150, 118), width=3)
    d.ellipse((P(50, 20)[0], P(50, 20)[1], P(110, 90)[0], P(110, 90)[1]), fill=SKIN, outline=(150, 100, 80))  # bosh barmoq
    # qalam
    d.line([P(0, 0), P(135, -135)], fill=(70, 74, 92), width=8)
    d.line([P(60, -60), P(74, -74)], fill=(255, 255, 255), width=8)
    d.polygon([P(-8, 8), P(0, 0), P(6, 10)], fill=PINK)



_bands_cache = {}


def _bands(lay):
    """Qatlamdagi matn qatorlari (gorizontal bo'laklar): [(y0, y1, x0, x1)]."""
    key = id(lay)
    if key in _bands_cache:
        return _bands_cache[key][1]
    al = lay.getchannel("A").point(lambda v: 255 if v > 12 else 0)
    w, h = al.size
    rows = al.resize((1, h), Image.BOX)  # o'rtacha: >0 bo'lsa qator band
    px = list(rows.getdata())
    bands, y, gap = [], 0, 0
    start = None
    for y in range(h):
        on = px[y] > 0
        if on and start is None:
            start = y
        if on:
            last = y
            gap = 0
        elif start is not None:
            gap += 1
            if gap > 8:
                bands.append((start, last + 1))
                start = None
    if start is not None:
        bands.append((start, last + 1))
    out = []
    for y0, y1 in bands:
        bb = al.crop((0, y0, w, y1)).getbbox()
        if bb:
            out.append((y0, y1, bb[0], bb[2]))
    _bands_cache[key] = (lay, out)
    return out


def write_layer(lay, p):
    """Qatlamni qator-qator, harfma-harf yozilgandek ochadi (p: 0..1)."""
    bands = _bands(lay)
    res = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    if not bands:
        return res
    wts = [max(b[3] - b[2], 30) for b in bands]
    tot = float(sum(wts))
    pos = p * tot
    for (y0, y1, x0, x1), wt in zip(bands, wts):
        if pos <= 0:
            break
        q = min(pos / wt, 1.0)
        pos -= wt
        step = max((y1 - y0) * 0.55, 14)
        wid = x1 - x0
        x = x0 + (wid if q >= 1 else int(int(wid * q / step) * step))
        if q > 0 and x > x0:
            res.paste(lay.crop((0, y0, min(x + 2, lay.size[0]), y1)), (0, y0))
    return res


class WbSlide(CogSlide):
    """layers: [(RGBA qatlam, davomiylik)] ketma-ket chapdan o'ngga chizilib chiqadi."""

    def __init__(self, layers, say=None, hold=1.6):
        acts = [Act("fade", layer=l, dur=dur) for l, dur in layers]
        base = Image.new("RGBA", (W, H), (255, 255, 255, 255))
        super().__init__(base, acts, hold=hold, say=say)

    def frames(self):
        fps = R.FPS
        cur = self.base.convert("RGB")
        for _ in range(int(0.4 * fps)):
            yield cur
        for k, a in enumerate(self.acts):
            lay = a.layer
            bb = lay.getchannel("A").getbbox()
            if not bb:
                continue
            dur = max(self.reveal[k] if k < len(self.reveal) else a.dur, 0.2)
            n = max(int(round(dur * fps)), 2)
            for j in range(n):
                part = write_layer(lay, (j + 1) / n)
                f = cur.copy()
                f.paste(part, (0, 0), part)
                yield f
            cur.paste(lay, (0, 0), lay)
            for _ in range(int(0.15 * fps)):
                yield cur
        for _ in range(int(self.hold * fps)):
            yield cur


# ---------------------------------------------------------------- slaydlar
def s_intro():
    L = []
    d_img = new()
    d = ImageDraw.Draw(d_img)
    title(d, "GIBRIDLANISH NIMA?")
    text(d, (60, 112), "Gibridlanish — aralashma, ya'ni orbitallarning aralashishi", 26, BLUE, "sans")
    L.append((d_img, 1.4))
    for y, a, b in ((190, "TUZ", "SUV"), (320, "SHAKAR", "SUV")):
        im = new()
        d = ImageDraw.Draw(im)
        d.pieslice((70, y, 190, y + 90), 0, 180, fill=(250, 250, 250), outline=GRAY, width=3)
        d.polygon([(95, y + 44), (130, y + 8), (165, y + 44)], fill=(238, 232, 220) if a == "SHAKAR" else (230, 230, 236), outline=GRAY)
        text(d, (130, y + 100), a, 20, INK, "sans", center=True)
        text(d, (224, y + 20), "+", 44, INK, "sans_b")
        d.rectangle((290, y + 14, 350, y + 84), fill=(214, 236, 250), outline=BLUE, width=3)
        d.arc((340, y + 28, 376, y + 66), -80, 90, fill=BLUE, width=4)
        text(d, (320, y + 100), b, 20, INK, "sans", center=True)
        text(d, (404, y + 20), "=", 44, INK, "sans_b")
        text(d, (462, y + 22), "ARALASHMA", 34, PURPLE, "sans_b")
        L.append((im, 1.6))
    im = new()
    d = ImageDraw.Draw(im)
    atom(d, 790, 250, 36, "", (253, 200, 140), edge=ORANGE)
    text(d, (790, 296), "s-orbital", 18, INK, "sans", center=True)
    text(d, (846, 226), "+", 44, INK, "sans_b")
    lobe(d, 930, 250, 180, 80, 60, LBLUE, BLUE, 255)
    lobe(d, 930, 250, 0, 80, 60, LBLUE, BLUE, 255)
    text(d, (930, 296), "p-orbital", 18, INK, "sans", center=True)
    text(d, (1036, 226), "=", 44, INK, "sans_b")
    lobe(d, 1090, 250, 0, 130, 70, LBLUE, BLUE, 255)
    lobe(d, 1090, 250, 180, 52, 44, (253, 200, 140), ORANGE, 255)
    text(d, (1110, 300), "gibrid orbital", 18, INK, "sans", center=True)
    L.append((im, 2.0))
    im = new()
    d = ImageDraw.Draw(im)
    lines = wrap("Energiyasi bir xil yoki yaqin bo'lgan turli atom orbitallari bir-biri bilan aralashib, yangi — gibrid orbitallarni hosil qiladi.", 32, W - 180, "sans")
    box(d, (60, 470, W - 60, 490 + len(lines) * 46 + 14), ORANGE)
    for i, ln in enumerate(lines):
        text(d, (96, 490 + i * 46), ln, 32, INK, "sans")
    L.append((im, 2.8))
    return WbSlide(L, say="Gibridlanish so'zi aralashma degan ma'noni bildiradi. Tuz va suv aralashma hosil qilgani kabi, s va p orbitallar aralashib, yangi gibrid orbital hosil qiladi. Energiyasi yaqin bo'lgan orbitallarning aralashishi gibridlanish deyiladi.")


def s_why():
    L = []
    im = new()
    d = ImageDraw.Draw(im)
    title(d, "NEGA ORBITALLAR GIBRIDLANADI?")
    L.append((im, 1.8))
    im = new()
    d = ImageDraw.Draw(im)
    orbital_state(d, 130, 250, "ground", "ASOSIY HOLAT")
    text(d, (96, 175), "Uglerod atomi: 1s^2 2s^2 2p^2", 28, BLUE, "sans_b")
    L.append((im, 2.2))
    im = new()
    d = ImageDraw.Draw(im)
    pts = [("Juft bo'lmagan elektron: 2 ta", INK), ("Demak, 2 ta bog' hosil qilishi kerak", INK),
           ("Lekin CH_4 da 4 ta BIR XIL bog' bor!", RED), ("Javob: gibridlanish", GREEN)]
    for i, (t, c) in enumerate(pts):
        text(d, (610, 230 + i * 78), t, 31, c, "sans_b" if i >= 2 else "sans")
    L.append((im, 3.6))
    return WbSlide(L, say="Uglerod atomining tashqi qavatida ikkita juft bo'lmagan elektron bor. Shuning uchun u faqat ikkita bog' hosil qilishi kerak edi. Ammo metanda to'rtta bir xil bog' bor. Buni gibridlanish tushuntiradi.")


def _formula(d, parts, y, size=36):
    """parts: [(matn, rang)] — o'rtaga joylaydi, har bir qismning x o'rnini qaytaradi."""
    total = sum(rwidth(t, size) for t, _ in parts)
    x = 330 - total / 2
    pos = []
    for t, c in parts:
        text(d, (x, y), t, size, c, "sans_b")
        pos.append((x, rwidth(t, size)))
        x += rwidth(t, size)
    return pos


def s_hybrid(kind):
    cfg = {
        "sp3": dict(t="SP^3 GIBRIDLANISH (C)", f=[("s", ORANGE), (" + ", INK), ("p", BLUE), (" + ", INK), ("p", BLUE), (" + ", INK), ("p", BLUE), (" = 4", INK)],
                    pc=("25%", "75%"), ang="BOG'LAR ORASIDAGI BURCHAK = 109,5°", shape="SHAKLI = TETRAEDR",
                    say="Birinchi holatda uglerod asosiy holatda turadi. Keyin ikkita elektron qo'zg'alib, to'rtta juft bo'lmagan elektron hosil bo'ladi. So'ngra bitta s va uchta p orbital aralashib, to'rtta bir xil sp uch orbital hosil qiladi. Ular tetraedr shaklida joylashadi, burchak yuz to'qqiz yarim gradus."),
        "sp2": dict(t="SP^2 GIBRIDLANISH (C)", f=[("s", ORANGE), (" + ", INK), ("p", BLUE), (" + ", INK), ("p", BLUE), (" = 3", INK)],
                    pc=("33%", "67%"), ang="BOG'LAR ORASIDAGI BURCHAK = 120°", shape="SHAKLI = TEKIS UCHBURCHAK",
                    say="Bu holatda bitta s va ikkita p orbital aralashadi. Uchta sp ikki orbital hosil bo'ladi, bitta p orbital gibridlanmay qoladi. Gibrid orbitallar bir tekislikda, yuz yigirma gradus burchak ostida joylashadi."),
        "sp": dict(t="SP GIBRIDLANISH (C)", f=[("s", ORANGE), (" + ", INK), ("p", BLUE), (" = 2", INK)],
                   pc=("50%", "50%"), ang="BOG'LAR ORASIDAGI BURCHAK = 180°", shape="SHAKLI = CHIZIQLI",
                   say="Bunda bitta s va bitta p orbital aralashadi. Ikkita sp orbital hosil bo'ladi, ikkita p orbital gibridlanmay qoladi. Gibrid orbitallar bir to'g'ri chiziqda, yuz sakson gradus burchak ostida joylashadi."),
    }[kind]
    L = []
    im = new()
    d = ImageDraw.Draw(im)
    title(d, cfg["t"])
    L.append((im, 1.3))
    im = new()
    d = ImageDraw.Draw(im)
    pos = _formula(d, cfg["f"], 112)
    # foizlar: s ostida birinchisi, p lar ostida ikkinchisi
    sx, sw = pos[0]
    px = pos[2][0]
    pe = pos[-2][0] + pos[-2][1]
    text(d, (sx + sw / 2, 160), cfg["pc"][0], 18, GRAY, "sans", center=True)
    text(d, ((px + pe) / 2, 160), cfg["pc"][1], 18, GRAY, "sans", center=True)
    L.append((im, 1.5))
    for i, (st, lab) in enumerate((("ground", "ASOSIY HOLAT"), ("excited", "QO'ZG'ONGAN HOLAT"), (kind, "GIBRID HOLAT"))):
        im = new()
        d = ImageDraw.Draw(im)
        orbital_state(d, 78 + i * 210, 250, st, lab)
        L.append((im, 1.5))
    im = new()
    d = ImageDraw.Draw(im)
    cx, cy = 960, 410
    if kind == "sp3":
        for ang, ln, col in ((-90, 150, LBLUE), (160, 150, LBLUE), (20, 150, LBLUE), (90, 100, (96, 170, 224))):
            lobe(d, cx, cy, ang, ln, 62, col, BLUE)
            ex, ey = cx + ln * 0.5 * math.cos(math.radians(ang)), cy + ln * 0.5 * math.sin(math.radians(ang))
            text(d, (ex - 4, ey - 12), "1", 16, RED, "sans_b")
        for ang, ln in ((-90, 150), (160, 150), (20, 150), (90, 100)):
            ex, ey = cx + (ln + 24) * math.cos(math.radians(ang)), cy + (ln + 24) * math.sin(math.radians(ang))
            text(d, (ex, ey - 10), "sp^3", 20, INK, "sans_b", center=True)
    elif kind == "sp2":
        for ang in (180, 60, -60):
            lobe(d, cx, cy, ang, 150, 62, LBLUE, BLUE)
            ex, ey = cx + 174 * math.cos(math.radians(ang)), cy + 174 * math.sin(math.radians(ang))
            text(d, (ex, ey - 10), "sp^2", 20, INK, "sans_b", center=True)
        for ang in (-90, 90):
            lobe(d, cx, cy, ang, 118, 34, (150, 220, 150), GREEN, 215)
        text(d, (cx + 14, cy - 168), "p", 20, GREEN, "sans_b")
        text(d, (cx + 14, cy + 138), "p", 20, GREEN, "sans_b")
    else:
        for ang in (180, 0):
            lobe(d, cx, cy, ang, 170, 66, LBLUE, BLUE)
            text(d, (cx + 196 * math.cos(math.radians(ang)), cy - 38), "sp", 20, INK, "sans_b", center=True)
        for ang, col in ((-90, (150, 220, 150)), (90, (150, 220, 150)), (-40, (200, 176, 236)), (140, (200, 176, 236))):
            lobe(d, cx, cy, ang, 112, 34, col, GREEN if col[1] > 200 else PURPLE, 215)
    atom(d, cx, cy, 24, "C", YELLOW, INK, 24)
    L.append((im, 2.4))
    im = new()
    d = ImageDraw.Draw(im)
    bw = rwidth(cfg["ang"], 22) / 2 + 22
    box(d, (965 - bw, 150, 965 + bw, 196), ORANGE)
    text(d, (965, 158), cfg["ang"], 22, ORANGE, "sans_b", center=True)
    L.append((im, 1.0))
    im = new()
    d = ImageDraw.Draw(im)
    bw = rwidth(cfg["shape"], 22) / 2 + 22
    box(d, (965 - bw, 640, 965 + bw, 686), BLUE)
    text(d, (965, 648), cfg["shape"], 22, BLUE, "sans_b", center=True)
    L.append((im, 1.0))
    return WbSlide(L, say=cfg["say"])


def s_example(kind):
    cfg = {
        "sp3": ("MISOL: CH_4 (METAN)", ["4 ta σ-bog' (C–H)", "Hammasi sp^3–s bog'i", "Burchak: 109,5°"],
                "Metan molekulasida uglerodning to'rtta sp uch orbitali vodorodning s orbitallari bilan qoplanib, to'rtta sigma bog' hosil qiladi. Molekula tetraedr shaklida."),
        "sp2": ("MISOL: C_2H_4 (ETILEN)", ["5 ta σ-bog' (4 ta C–H, 1 ta C–C)", "1 ta π-bog' (p–p)", "Tekis molekula, 120°"],
                "Etilenda har bir uglerod uchta sigma bog' hosil qiladi. Gibridlanmagan p orbitallar yon tomondan qoplanib, bitta pi bog' hosil qiladi. Shuning uchun uglerod orasidagi bog' ikkilangan."),
        "sp": ("MISOL: C_2H_2 (ASETILEN)", ["3 ta σ-bog' (2 ta C–H, 1 ta C–C)", "2 ta π-bog'", "Chiziqli molekula, 180°"],
               "Asetilenda uglerodlar orasida bitta sigma va ikkita pi bog' bor, ya'ni uchlangan bog'. Molekula chiziqli, burchak yuz sakson gradus."),
    }[kind]
    L = []
    im = new()
    d = ImageDraw.Draw(im)
    box(d, (50, 30, 50 + rwidth(cfg[0], 30) + 32, 98), ORANGE, None, 8, 3)
    text(d, (66, 42), cfg[0], 30, ORANGE, "sans_b")
    L.append((im, 1.2))
    im = new()
    d = ImageDraw.Draw(im)
    cx, cy = 400, 400
    hfill = (214, 196, 244)
    if kind == "sp3":
        for ang, ln in ((-90, 165), (160, 165), (20, 165), (90, 110)):
            lobe(d, cx, cy, ang, ln - 24, 58, LBLUE, BLUE)
            hx, hy = cx + ln * math.cos(math.radians(ang)), cy + ln * math.sin(math.radians(ang))
            atom(d, hx, hy, 24, "H", hfill, INK, 22, PURPLE)
        atom(d, cx, cy, 26, "C", YELLOW, INK, 26)
    elif kind == "sp2":
        cxl, cxr = cx - 90, cx + 90
        for xx in (cxl, cxr):
            side = -1 if xx == cxl else 1
            lobe(d, xx, cy, 0 if xx == cxl else 180, 160, 46, LBLUE, BLUE, 170)
            for ang in (side * 0 + (150 if side < 0 else 30), (210 if side < 0 else -30)):
                lobe(d, xx, cy, ang, 112, 50, LBLUE, BLUE)
                atom(d, xx + 132 * math.cos(math.radians(ang)), cy + 132 * math.sin(math.radians(ang)), 22, "H", hfill, INK, 20, PURPLE)
        for sgn in (-1, 1):
            d.ellipse((cx - 150, cy + sgn * 72 - 24, cx + 150, cy + sgn * 72 + 24), fill=(150, 220, 150, 150), outline=GREEN, width=3)
        for xx in (cxl, cxr):
            atom(d, xx, cy, 24, "C", YELLOW, INK, 24)
        text(d, (cx, cy - 12), "σ", 26, BLUE, "sans_b", center=True)
        text(d, (cx + 156, cy - 100), "π", 26, GREEN, "sans_b")
    else:
        cxl, cxr = cx - 70, cx + 70
        lobe(d, cxl, cy, 0, 140, 52, LBLUE, BLUE, 190)
        lobe(d, cxl, cy, 180, 130, 52, LBLUE, BLUE)
        lobe(d, cxr, cy, 180, 140, 52, LBLUE, BLUE, 190)
        lobe(d, cxr, cy, 0, 130, 52, LBLUE, BLUE)
        atom(d, cxl - 160, cy, 24, "H", hfill, INK, 22, PURPLE)
        atom(d, cxr + 160, cy, 24, "H", hfill, INK, 22, PURPLE)
        for sgn in (-1, 1):
            d.ellipse((cx - 130, cy + sgn * 54 - 20, cx + 130, cy + sgn * 54 + 20), fill=(150, 220, 150, 140), outline=GREEN, width=3)
        d.ellipse((cx - 130, cy - 20, cx + 130, cy + 20), fill=(200, 176, 236, 110), outline=PURPLE, width=3)
        for xx in (cxl, cxr):
            atom(d, xx, cy, 24, "C", YELLOW, INK, 24)
    L.append((im, 2.6))
    im = new()
    d = ImageDraw.Draw(im)
    for i, t in enumerate(cfg[1]):
        c = [BLUE, GREEN, INK][i]
        text(d, (780, 230 + i * 92), t, 28, c, "sans_b")
    L.append((im, 3.0))
    return WbSlide(L, say=cfg[2])


def s_summary():
    L = []
    im = new()
    d = ImageDraw.Draw(im)
    title(d, "XULOSA")
    L.append((im, 1.0))
    cols = [("sp^3", BLUE, ["Burchak: 109,5°", "Shakl: tetraedr", "p-orbital: 0 ta", "Bog'lar: faqat σ", "Misol: CH_4"]),
            ("sp^2", GREEN, ["Burchak: 120°", "Shakl: tekis uchburchak", "p-orbital: 1 ta", "Bog'lar: σ va π", "Misol: C_2H_4"]),
            ("sp", PURPLE, ["Burchak: 180°", "Shakl: chiziqli", "p-orbital: 2 ta", "Bog'lar: σ va 2 ta π", "Misol: C_2H_2"])]
    for i, (nm, col, rows) in enumerate(cols):
        im = new()
        d = ImageDraw.Draw(im)
        x0 = 60 + i * 400
        box(d, (x0, 160, x0 + 370, 640), col, None, 22, 4)
        text(d, (x0 + 185, 176), nm, 46, col, "sans_b", center=True)
        for k, r in enumerate(rows):
            text(d, (x0 + 24, 270 + k * 70), r, 25, INK, "sans")
        L.append((im, 1.8))
    return WbSlide(L, say="Xulosa qilib aytganda, sp uch gibridlanishda burchak yuz to'qqiz yarim gradus, molekula tetraedr shaklida. Sp ikki gibridlanishda burchak yuz yigirma gradus, molekula tekis. Sp gibridlanishda burchak yuz sakson gradus, molekula chiziqli.", hold=2.5)


def build_slides(data):
    if data.get("pages"):
        import render_page
        return render_page.build_slides(data)
    if str(data.get("wb_topic", "")).startswith("reels"):
        import render_reels
        return render_reels.build_slides(data)
    if str(data.get("wb_topic", "")).startswith("jonli"):
        import render_wb_live
        return render_wb_live.build_slides(data)
    if str(data.get("wb_topic", "")).startswith("kvant"):
        import render_wb_quant
        return render_wb_quant.build_slides(data)
    if str(data.get("wb_topic", "")).startswith("konf"):
        import render_wb_config
        return render_wb_config.build_slides(data)
    if str(data.get("wb_topic", "")).startswith("bog"):
        import render_wb_bond
        return render_wb_bond.build_slides(data)
    if str(data.get("wb_topic", "")).startswith("elektro"):
        import render_wb_electro
        return render_wb_electro.build_slides(data)
    return [s_intro(), s_why(), s_hybrid("sp3"), s_example("sp3"), s_hybrid("sp2"), s_example("sp2"),
            s_hybrid("sp"), s_example("sp"), s_summary()]
