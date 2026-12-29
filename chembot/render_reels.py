"""Reels uslubi (vertikal 720x1280): rangli gradient fon, yorug'lik nuri, zarrachalar, katta harakatli sarlavha,
pastda so'zlari rangli ajratilgan subtitr paneli va jonli kimyoviy sahnalar."""
import math
import os
import random
import re

import numpy as np
import io

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

import render as R
from render_whiteboard import WbSlide, new

RW, RH = 720, 1280
HERE = os.path.dirname(os.path.abspath(__file__))
_FP = {
    "xb": os.path.join(HERE, "assets", "fonts", "Inter-ExtraBold.otf"),
    "b": os.path.join(HERE, "assets", "fonts", "Inter-Bold.otf"),
    "m": os.path.join(HERE, "assets", "fonts", "Inter-Medium.otf"),
}
_fc = {}


def F(k, size):
    key = (k, int(size))
    if key not in _fc:
        _fc[key] = ImageFont.truetype(_FP[k], int(size))
    return _fc[key]


WHITE = (255, 255, 255)
# (yuqori rang, pastki rang, urg'u rangi)
PALS = {
    "teal": ((8, 80, 92), (4, 22, 40), (120, 255, 214)),
    "blue": ((30, 40, 150), (10, 12, 60), (255, 226, 90)),
    "red": ((150, 44, 70), (50, 10, 30), (255, 210, 120)),
    "amber": ((176, 108, 20), (50, 24, 10), (255, 240, 170)),
    "purple": ((96, 52, 170), (22, 14, 70), (140, 240, 255)),
    "green": ((16, 112, 80), (4, 32, 30), (255, 238, 120)),
}


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def lerp(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


# ---------------------------------------------------------------- fon
_YY = np.linspace(0, 1, RH, dtype=np.float32)[:, None]
_XX = np.arange(RW, dtype=np.float32)[None, :]
_YP = np.arange(RH, dtype=np.float32)[:, None]
_VIG = (1 - 0.35 * (((_XX - RW / 2) / (RW / 2)) ** 2 + ((_YP - RH / 2) / (RH / 2)) ** 2) / 2)[:, :, None]
_grad = {}


def background(pal, t):
    c1, c2, _ = PALS[pal]
    if pal not in _grad:
        a = np.array(c1, np.float32)[None, None, :]
        b = np.array(c2, np.float32)[None, None, :]
        _grad[pal] = np.broadcast_to(a + (b - a) * _YY[:, :, None], (RH, RW, 3)).copy()
    arr = _grad[pal].copy()
    cx = RW / 2 + math.sin(t * 0.7) * 70
    half = 30 + _YP * 0.45
    beam = np.clip(1 - np.abs(_XX - cx) / half, 0, 1) * np.clip(1 - _YP / (RH * 0.8), 0, 1) * 0.30
    arr += beam[:, :, None] * 255
    arr *= _VIG
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


_PART = [(random.Random(5).random(), random.Random(i).random(), 0.02 + random.Random(i + 9).random() * 0.05,
          2 + random.Random(i + 4).random() * 4) for i in range(26)]


def particles(d, t, col):
    for i, (px, py, sp, r) in enumerate(_PART):
        x = (random.Random(i + 100).random() * RW + math.sin(t * 0.8 + i) * 22) % RW
        y = (py * RH - t * sp * RH * 0.6) % RH
        a = int(90 + 80 * math.sin(t * 2 + i))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (max(a, 20),))


# ---------------------------------------------------------------- yorug'lik (glow)
_gl = {}


def glow(img, cx, cy, r, color, strength=1.0):
    key = (int(r), color)
    if key not in _gl:
        pad = int(r * 2.2)
        patch = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
        ImageDraw.Draw(patch).ellipse((pad - r, pad - r, pad + r, pad + r), fill=color + (200,))
        _gl[key] = (patch.filter(ImageFilter.GaussianBlur(r * 0.6)), pad)
    patch, pad = _gl[key]
    if strength < 1:
        patch = patch.copy()
        patch.putalpha(patch.getchannel("A").point(lambda v: int(v * strength)))
    img.paste(patch, (int(cx - pad), int(cy - pad)), patch)


_sp = {}


def sphere_img(r, color):
    """3D ko'rinishli yaltiroq shar (Fong yoritilishi, aks, chekka nuri)."""
    key = (int(r), color)
    if key in _sp:
        return _sp[key]
    n = int(r * 2 + 6)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x = (xx - n / 2) / r
    y = (yy - n / 2) / r
    rr = x * x + y * y
    inside = rr <= 1.0
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    L = np.array([-0.45, -0.6, 0.66], np.float32)
    L /= np.linalg.norm(L)
    diff = np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1)
    H = L + np.array([0, 0, 1], np.float32)
    H /= np.linalg.norm(H)
    spec = np.clip(x * H[0] + y * H[1] + z * H[2], 0, 1) ** 60
    rim = (1 - z) ** 2.2
    base = np.array(color, np.float32)[None, None, :]
    amb = 0.30
    col = base * (amb + 0.85 * diff[:, :, None] ** 1.1)
    # pastdan qaytgan ikkilamchi yorug'lik
    bounce = np.clip(y * 0.9 + 0.2, 0, 1) * np.clip(1 - z, 0, 1)
    col += base * 0.35 * bounce[:, :, None] + 60 * bounce[:, :, None] * 0.5
    col += 255 * spec[:, :, None] * 0.95
    col += np.array([200, 225, 255], np.float32)[None, None, :] * rim[:, :, None] * 0.22
    edge = np.clip((1.0 - np.sqrt(rr)) * r * 0.9, 0, 1)
    alpha = np.where(inside, edge, 0) * 255
    arr = np.dstack([np.clip(col, 0, 255), alpha]).astype(np.uint8)
    im = Image.fromarray(arr, "RGBA")
    _sp[key] = im
    return im


def ball(img, d, cx, cy, r, color, label=None, lsize=None, gl=True):
    if gl:
        glow(img, cx, cy, r * 1.25, color, 0.55)
    # yerga tushgan yumshoq soya
    sh = Image.new("RGBA", (int(r * 3), int(r * 1.2)), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((r * 0.3, r * 0.3, r * 2.7, r * 0.9), fill=(0, 0, 0, 55))
    sh = sh.filter(ImageFilter.GaussianBlur(r * 0.18))
    img.paste(sh, (int(cx - r * 1.5), int(cy + r * 0.95)), sh)
    sp = sphere_img(r, tuple(color))
    img.paste(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)), sp)
    if label:
        f = F("xb", lsize or r * 0.8)
        d.text((cx + 1, cy + 3), label, font=f, fill=(0, 0, 0, 90), anchor="mm")
        d.text((cx, cy), label, font=f, fill=WHITE + (255,), anchor="mm")


def stick(img, x0, y0, x1, y1, w=16):
    """Silindr ko'rinishidagi bog' (ball-and-stick)."""
    ang = math.atan2(y1 - y0, x1 - x0)
    L = int(math.hypot(x1 - x0, y1 - y0))
    cyl = Image.new("RGBA", (L, int(w)), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cyl)
    for j in range(int(w)):
        k = (j / (w - 1)) * 2 - 1
        b = int(130 + 125 * (1 - abs(k + 0.35) ** 1.5))
        cd.line((0, j, L, j), fill=(b, b, min(b + 8, 255), 255))
    cyl = cyl.rotate(-math.degrees(ang), expand=True, resample=Image.BICUBIC)
    img.paste(cyl, (int((x0 + x1) / 2 - cyl.width / 2), int((y0 + y1) / 2 - cyl.height / 2)), cyl)


def glass(img, d, x0, y0, x1, y1, rad, liq_top=None, liq_color=None, k_alpha=170):
    """Shisha idish: suyuqlik (gradient), yaltiroq chiziqlar, yuqori halqa."""
    w, h = int(x1 - x0), int(y1 - y0)
    layer = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    body = Image.new("L", layer.size, 0)
    ImageDraw.Draw(body).rounded_rectangle((20, 20, 20 + w, 20 + h), rad, fill=255)
    ld.rounded_rectangle((20, 20, 20 + w, 20 + h), rad, fill=(255, 255, 255, 28))
    if liq_top is not None and liq_color is not None:
        ly = int(liq_top - y0) + 20
        gr = np.zeros((layer.size[1], layer.size[0], 4), np.uint8)
        t = np.clip((np.arange(layer.size[1])[:, None] - ly) / max(h - (ly - 20), 1), 0, 1)
        shade = 1 - 0.38 * t
        for c in range(3):
            gr[:, :, c] = np.clip(liq_color[c] * shade, 0, 255).astype(np.uint8)[:, 0][:, None]
        gr[:, :, 3] = k_alpha
        liq = Image.fromarray(gr, "RGBA")
        lm = Image.new("L", layer.size, 0)
        ImageDraw.Draw(lm).rectangle((0, ly, layer.size[0], layer.size[1]), fill=255)
        lm = ImageChops.multiply(lm, body)
        layer.paste(liq, (0, 0), lm)
        ld.ellipse((22, ly - 9, 18 + w, ly + 9), fill=tuple(min(c + 50, 255) for c in liq_color) + (120,))
    # chekka va yaltiroq chiziqlar
    ld.rounded_rectangle((20, 20, 20 + w, 20 + h), rad, outline=(255, 255, 255, 215), width=5)
    ld.rounded_rectangle((20 + 14, 20 + 24, 20 + 28, 20 + h - rad - 10), 7, fill=(255, 255, 255, 120))
    ld.rounded_rectangle((20 + w - 26, 20 + 40, 20 + w - 18, 20 + h - rad - 40), 4, fill=(255, 255, 255, 70))
    ld.ellipse((20, 8, 20 + w, 36), outline=(255, 255, 255, 190), width=4)
    img.paste(layer, (int(x0 - 20), int(y0 - 20)), layer)


# ---------------------------------------------------------------- matn (harakatli so'zlar)
_wl = {}


def word_layer(s, size, color):
    key = (s, int(size), color)
    if key not in _wl:
        f = F("xb", size)
        w = int(f.getlength(s)) + 90
        h = int(size * 1.5) + 90
        lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((w // 2, h // 2 + 6), s, font=f, fill=(0, 0, 0, 150), anchor="mm")
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
        ImageDraw.Draw(lay).text((w // 2, h // 2), s, font=f, fill=color + (255,), anchor="mm")
        _wl[key] = lay
    return _wl[key]


def title_block(img, lines, t, y0=130):
    """lines: [(matn, o'lcham, rang)]; so'zlar ketma-ket paydo bo'ladi."""
    y = y0
    k = 0
    for text, size, color in lines:
        f = F("xb", size)
        words = text.split(" ")
        sp = size * 0.28
        widths = [f.getlength(w) for w in words]
        total = sum(widths) + sp * (len(words) - 1)
        # sig'masa bo'lsa, kichraytirish
        scale_fit = min(1.0, (RW - 60) / max(total, 1))
        x = (RW - total * scale_fit) / 2
        for w, wd in zip(words, widths):
            lay = word_layer(w, size, color)
            p = ease((t - 0.15 - k * 0.2) / 0.45)
            if p > 0:
                sc = (1.35 - 0.35 * p) * scale_fit
                l2 = lay.resize((max(int(lay.width * sc), 1), max(int(lay.height * sc), 1)), Image.BILINEAR)
                if p < 0.98:
                    l2 = l2.filter(ImageFilter.GaussianBlur((1 - p) * 9))
                    l2.putalpha(l2.getchannel("A").point(lambda v: int(v * p)))
                cxw = x + wd * scale_fit / 2
                img.paste(l2, (int(cxw - l2.width / 2), int(y + size * 0.75 - l2.height / 2 + (1 - p) * 22)), l2)
            x += (wd + sp) * scale_fit
            k += 1
        y += size * 1.12


# ---------------------------------------------------------------- subtitr paneli
def subtitle(img, d, chunks, u, accent):
    """chunks: [[(so'z, kalit_mi), ...], ...] — ovoz bo'ylab ketma-ket almashadi."""
    n = len(chunks)
    wts = [sum(len(w) + 1 for w, _ in c) for c in chunks]
    tot = float(sum(wts))
    acc = 0.0
    idx = n - 1
    for i, wt in enumerate(wts):
        acc += wt / tot
        if u <= acc:
            idx = i
            break
    ch = chunks[idx]
    f = F("b", 34)
    sp = f.getlength(" ")
    total = sum(f.getlength(w) for w, _ in ch) + sp * (len(ch) - 1)
    x0 = (RW - total) / 2
    cy = 1040
    pw, ph = total + 56, 74
    pill = Image.new("RGBA", (int(pw) + 40, ph + 40), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((20, 20, 20 + pw, 20 + ph), 37, fill=(10, 10, 24, 175), outline=(255, 255, 255, 70), width=2)
    pill = pill.filter(ImageFilter.GaussianBlur(0.6))
    img.paste(pill, (int((RW - pw) / 2 - 20), int(cy - ph / 2 - 20)), pill)
    x = x0
    for w, key in ch:
        d.text((x, cy), w, font=f, fill=(accent if key else WHITE) + (255,), anchor="lm")
        x += f.getlength(w) + sp


def parse_subs(s, per=4):
    words = []
    inside = False
    for tok in s.split():
        key = inside or "*" in tok
        for _ in range(tok.count("*")):
            inside = not inside
        if tok.count("*") == 1 and tok.startswith("*") is False and inside is False:
            key = True  # "so'z*" — kalit gap oxiri
        words.append((tok.replace("*", ""), key))
    chunks, cur = [], []
    for w in words:
        if cur and sum(len(x[0]) + 1 for x in cur) + len(w[0]) > 27:
            chunks.append(cur)
            cur = []
        cur.append(w)
        if len(cur) >= per or w[0][-1:] in ".,?!":
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


# ---------------------------------------------------------------- grafikalar (markaz y ~ 560)
CX, CY = RW // 2, 590


def g_hcl(img, d, t, u, acc):
    bob = math.sin(t * 2.2) * 14
    rot = t * 0.9
    hx, hy = CX - 86 * math.cos(rot) * 0 - 95, CY + bob
    cx = CX
    for k in range(3):
        d.ellipse((cx - 250 - k * 18, CY + bob - 70 - k * 8, cx + 250 + k * 18, CY + bob + 70 + k * 8), outline=acc + (90 - k * 25,), width=2)
    ang = math.sin(t * 0.8) * 0.35
    ox, oy = math.cos(ang) * 105, math.sin(ang) * 105
    stick(img, cx - ox, CY + bob - oy, cx + ox, CY + bob + oy, 18)
    ball(img, d, cx - ox, CY + bob - oy, 62, (236, 238, 250), None)
    d.text((cx - ox, CY + bob - oy), "H", font=F("xb", 56), fill=(60, 60, 90, 255), anchor="mm")
    ball(img, d, cx + ox, CY + bob + oy, 98, (46, 180, 90), "Cl", 70)
    d.text((CX, CY + 190 + bob), "HCl", font=F("xb", 64), fill=WHITE + (255,), anchor="mm")
    d.text((CX, CY + 250 + bob), "xlorid kislota", font=F("m", 28), fill=acc + (255,), anchor="mm")


def g_dissoc(img, d, t, u, acc):
    p = ease((u - 0.25) / 0.4)
    cy = CY - 20
    gap = 105 + p * 120
    for k in range(14):  # suv zarrachalari
        px = (k * 97 + t * 30) % RW
        py = 400 + (k * 61) % 380 + math.sin(t * 2 + k) * 10
        d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(150, 200, 255, 90))
    wob = math.sin(t * 5) * 4 * p
    if p < 0.9:
        stick(img, CX - gap, cy, CX + gap * 0.9, cy, 18)
    ball(img, d, CX - gap, cy + wob, 56, (240, 240, 250), None)
    d.text((CX - gap, cy + wob), "H", font=F("xb", 52), fill=(60, 60, 90, 255), anchor="mm")
    ball(img, d, CX + gap * 0.9, cy - wob, 92, (46, 180, 90), "Cl", 64)
    if p > 0.4:
        a = int(255 * ease((p - 0.4) / 0.6))
        d.text((CX - gap, cy - 100), "H⁺", font=F("xb", 70), fill=(255, 120, 120, a), anchor="mm")
        d.text((CX + gap * 0.9, cy - 150), "Cl⁻", font=F("xb", 70), fill=(130, 220, 255, a), anchor="mm")
    d.text((CX, CY + 230), "HCl → H⁺ + Cl⁻", font=F("xb", 56), fill=WHITE + (255,), anchor="mm")


def g_litmus(img, d, t, u, acc):
    k = ease((u - 0.3) / 0.45)
    liq = lerp((110, 160, 255), (255, 60, 60), k)
    x0, x1, yt, yb = CX - 150, CX + 150, 480, 820
    sh = Image.new("RGBA", (420, 90), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((30, 20, 390, 70), fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    img.paste(sh, (CX - 210, yb - 30), sh)
    dip = ease(u / 0.3)
    top = 470 + dip * 150
    pc = lerp((110, 140, 255), (255, 60, 60), k)
    # qog'oz idish orqasida
    d.rounded_rectangle((CX - 26, top - 170, CX + 26, top + 110), 6, fill=(238, 240, 250, 255))
    glass(img, d, x0, yt, x1, yb, 44, 600, liq, 190)
    d2 = ImageDraw.Draw(img, "RGBA")
    if top + 108 > 606:
        d2.rectangle((CX - 24, 604, CX + 24, top + 108), fill=pc + (200,))
    for i in range(7):
        bx = x0 + 40 + (i * 43) % 220
        by = yb - 20 - ((t * 60 + i * 50) % 200)
        if by > 620:
            ball(img, d2, bx, by, 8, (230, 240, 255), None, gl=False)
    d2.text((CX, 900), "kislota → qizil", font=F("xb", 52), fill=(255, 130, 130, 255), anchor="mm")


def g_zn(img, d, t, u, acc):
    x0, x1, yt, yb = CX - 110, CX + 110, 440, 900
    sh = Image.new("RGBA", (360, 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((30, 15, 330, 60), fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    img.paste(sh, (CX - 180, yb - 25), sh)
    glass(img, d, x0, yt, x1, yb, 70, 620, (150, 215, 255), 150)
    d2 = ImageDraw.Draw(img, "RGBA")
    # rux bo'lagi (metall sharcha va plastinka)
    d2.polygon([(CX - 55, 856), (CX + 55, 856), (CX + 62, 893), (CX - 62, 893)], fill=(168, 174, 190, 255), outline=(235, 238, 248, 255))
    d2.line((CX - 50, 862, CX + 40, 862), fill=(255, 255, 255, 170), width=4)
    d2.text((CX, 878), "Zn", font=F("xb", 30), fill=(40, 40, 60, 255), anchor="mm")
    rate = 0.3 + 0.7 * ease(u / 0.5)
    for i in range(22):
        ph = (t * rate * 0.7 + i * 0.173) % 1.0
        bx = CX - 70 + (i * 37) % 140 + math.sin(t * 3 + i) * 6
        by = 840 - ph * 330
        r = 6 + 8 * ph
        ball(img, d2, bx, by, r, (225, 240, 255), None, gl=False)
    d2.text((CX, 395), "H₂ ↑", font=F("xb", 70), fill=acc + (255,), anchor="mm")
    d2.text((CX, 965), "Zn + 2HCl → ZnCl₂ + H₂↑", font=F("xb", 38), fill=WHITE + (255,), anchor="mm")


def g_ph(img, d, t, u, acc):
    x0, x1, y0, y1 = 50, RW - 50, 560, 640
    n = x1 - x0
    for i in range(n):
        k = i / n
        if k < 0.5:
            col = lerp((255, 40, 40), (70, 210, 90), k / 0.5)
        else:
            col = lerp((70, 210, 90), (120, 70, 230), (k - 0.5) / 0.5)
        d.line((x0 + i, y0, x0 + i, y1), fill=col + (255,))
    d.rounded_rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), 8, outline=(255, 255, 255, 200), width=3)
    for v in range(0, 15, 2):
        xx = x0 + n * v / 14
        d.text((xx, y1 + 30), str(v), font=F("b", 26), fill=WHITE + (255,), anchor="mm")
    val = 7 - 6 * ease((u - 0.25) / 0.5)
    mx = x0 + n * val / 14
    d.polygon([(mx, y0 - 8), (mx - 22, y0 - 52), (mx + 22, y0 - 52)], fill=WHITE + (255,))
    d.text((min(max(mx, 150), RW - 150), y0 - 110), f"pH = {val:.1f}".replace(".0", ".0"), font=F("xb", 54), fill=acc + (255,), anchor="mm")
    d.text((x0 + 60, y1 + 100), "KISLOTA", font=F("xb", 30), fill=(255, 120, 120, 255), anchor="mm")
    d.text((CX, y1 + 100), "NEYTRAL", font=F("xb", 30), fill=(150, 240, 150, 255), anchor="mm")
    d.text((x1 - 60, y1 + 100), "ISHQOR", font=F("xb", 30), fill=(190, 150, 255, 255), anchor="mm")


def g_warn(img, d, t, u, acc):
    pulse = 1 + 0.06 * math.sin(t * 5)
    s = 150 * pulse
    glow(img, CX, 470, 150, (255, 190, 30), 0.8)
    d.polygon([(CX, 470 - s), (CX - s * 1.1, 470 + s * 0.8), (CX + s * 1.1, 470 + s * 0.8)], fill=(255, 205, 40, 255), outline=WHITE + (255,))
    d.text((CX, 500), "!", font=F("xb", 170), fill=(40, 30, 10, 255), anchor="mm")
    # kislota -> suvga
    d.text((CX, 770), "KISLOTA  →  SUV", font=F("xb", 52), fill=(120, 255, 160, 255), anchor="mm")
    d.text((CX, 850), "SUV  →  KISLOTA", font=F("xb", 52), fill=(255, 120, 120, 255), anchor="mm")
    cx2 = CX + 270
    d.line((60, 850 - 3, RW - 60, 850 - 3), fill=(255, 90, 90, 255), width=0)
    k = ease((u - 0.55) / 0.2)
    if k > 0:
        d.line((CX - 250, 850, CX + 250, 850), fill=(255, 60, 60, int(255 * k)), width=8)


# ---------------------------------------------------------------- slayd
class ReelSlide(WbSlide):
    size = (RW, RH)
    fps = 24

    def __init__(self, pal, title, subs, g, say, dur):
        super().__init__([(new(), dur)], say=say, hold=0.5)
        self.size = (RW, RH)
        self.pal, self.title, self.g = pal, title, g
        self.chunks = parse_subs(subs)

    def frames(self):
        fps = self.fps
        D = max(self.reveal[0], 1.0)
        acc = PALS[self.pal][2]
        n = int((D + self.hold) * fps)
        for j in range(n):
            t = j / fps
            u = min(t / D, 1.0)
            img = background(self.pal, t)
            d = ImageDraw.Draw(img, "RGBA")
            particles(d, t, acc)
            title_block(img, self.title, t)
            self.g(img, d, t, u, acc)
            subtitle(img, d, self.chunks, u, acc)
            d.text((36, 36), "ANVAR DOMLA KIMYO", font=F("b", 20), fill=(255, 255, 255, 150), anchor="lm")
            if t < 0.3:  # kirish yaltirashi
                fl = Image.new("RGB", (RW, RH), WHITE)
                img = Image.blend(img, fl, 0.55 * (1 - t / 0.3))
            yield img


def S(pal, title, subs, g, say, dur):
    return ReelSlide(pal, title, subs, g, say, dur)


# ---------------------------------------------------------------- foydalanuvchi rasmi / formula
CARD_W, CARD_H, CARD_Y = 640, 580, 390


def make_photo_graphic(raw):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB")
    k = 1.12
    cw, ch = int(CARD_W * k), int(CARD_H * k)
    light = sum(ImageOps.grayscale(im.resize((32, 32))).getdata()) / 1024 > 190
    if light:  # darslik sahifasi: oq karta
        bg = Image.new("RGB", (cw, ch), (255, 255, 255))
    else:
        bg = ImageOps.fit(im, (cw, ch), Image.BILINEAR).filter(ImageFilter.GaussianBlur(22))
        bg = Image.blend(bg, Image.new("RGB", (cw, ch), (0, 0, 0)), 0.35)
    fg = ImageOps.contain(im, (int(cw * 0.95), int(ch * 0.95)), Image.LANCZOS)
    bg.paste(fg, ((cw - fg.width) // 2, (ch - fg.height) // 2))
    mask = Image.new("L", (CARD_W, CARD_H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, CARD_W - 1, CARD_H - 1), 34, fill=255)

    def g(img, d, t, u, acc):
        zoom = 1.0 + 0.10 * u
        w, h = cw / zoom, ch / zoom
        fx = (cw - w) / 2 + math.sin(t * 0.6) * (cw - w) * 0.3
        fy = (ch - h) / 2
        crop = bg.crop((int(fx), int(fy), int(fx + w), int(fy + h))).resize((CARD_W, CARD_H), Image.BILINEAR)
        bob = math.sin(t * 1.6) * 8
        x0, y0 = (RW - CARD_W) // 2, int(CARD_Y + bob)
        glow(img, RW // 2, y0 + CARD_H // 2, 300, acc, 0.35)
        img.paste(crop, (x0, y0), mask)
        d.rounded_rectangle((x0, y0, x0 + CARD_W, y0 + CARD_H), 34, outline=(255, 255, 255, 190), width=4)
    return g


def make_orb_graphic(formula):
    def g(img, d, t, u, acc):
        cy = 650 + math.sin(t * 1.8) * 14
        for k in range(4):
            r = 120 + k * 55 + 10 * math.sin(t * 2 + k)
            d.ellipse((CX - r, cy - r, CX + r, cy + r), outline=acc + (110 - k * 22,), width=3)
        glow(img, CX, cy, 130, acc, 0.9)
        d.ellipse((CX - 110, cy - 110, CX + 110, cy + 110), fill=acc + (60,), outline=WHITE + (200,), width=4)
        if formula:
            size = 80 if len(formula) <= 5 else 56 if len(formula) <= 9 else 40
            d.text((CX, cy), formula, font=F("xb", size), fill=WHITE + (255,), anchor="mm")
    return g


# ---------------------------------------------------------------- stikerlar (rasmdan kesilgan chizmalar)
def cutout(raw):
    """Oq fonli chizmani shaffof stikerga aylantiradi."""
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB")
    im.thumbnail((420, 420))
    w, h = im.size
    work = im.copy()
    for pt in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)):
        try:
            if sum(work.getpixel(pt)) > 690:
                ImageDraw.floodfill(work, pt, (255, 0, 255), thresh=38)
        except Exception:  # noqa: BLE001
            pass
    arr = np.array(work)
    bgm = (arr[:, :, 0] > 240) & (arr[:, :, 1] < 20) & (arr[:, :, 2] > 240)
    alpha = Image.fromarray(np.where(bgm, 0, 255).astype(np.uint8), "L")
    opened = alpha.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MaxFilter(7))
    alpha = ImageChops.multiply(alpha, opened).filter(ImageFilter.GaussianBlur(0.8))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    bb = alpha.point(lambda v: 255 if v > 40 else 0).getbbox()
    return out.crop(bb) if bb else out


def back_out(p):
    p = max(0.0, min(1.0, p))
    c = 1.9
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def chip(img, d, cx, cy, text, color, size=30, alpha=255):
    f = F("xb", size)
    w = f.getlength(text) + 44
    d.rounded_rectangle((cx - w / 2, cy - size * 0.85, cx + w / 2, cy + size * 0.85), size * 0.85,
                        fill=color + (int(210 * alpha / 255),), outline=(255, 255, 255, int(160 * alpha / 255)), width=2)
    d.text((cx, cy), text, font=f, fill=(255, 255, 255, alpha), anchor="mm")


def make_groups_graphic(groups, imgs):
    """groups: [{"name", "items": [{"label", "photo", "crop"} ...]}] — chizmalar birin-ketin sakrab chiqadi."""
    prepared = []
    for gr in groups[:2]:
        row = []
        for it in gr.get("items", [])[:4]:
            st = None
            ph = it.get("img")
            if it.get("icon"):
                try:
                    import render_icons
                    st = render_icons.icon(it["icon"])
                except Exception:  # noqa: BLE001
                    st = None
            if st is None and ph is not None and ph < len(imgs):
                try:
                    st = cutout(imgs[ph])
                except Exception:  # noqa: BLE001
                    st = None
            row.append((str(it.get("label", "")), st))
        prepared.append((str(gr.get("name", "")), row))
    total = sum(len(r) for _, r in prepared) or 1

    def g(img, d, t, u, acc):
        ng = len(prepared)
        band = 322 if ng > 1 else 560
        k = 0
        for gi, (name, row) in enumerate(prepared):
            top = (372 if ng > 1 else 380) + gi * band
            ph = ease((t - 0.3 - gi * 0.2) / 0.5) if ng else 1
            if name:
                chip(img, d, RW // 2, top + 20 + (1 - ph) * -20, name, acc if gi % 2 == 0 else (255, 150, 150), 32, int(255 * ph))
            n = len(row)
            grid = ng == 1 and n >= 3
            ih = 175 if grid else (215 if ng == 1 else 140)
            cw = RW - 80
            cols = (n + 1) // 2 if grid else n
            slot = cw / max(cols, 1)
            for i, (label, st) in enumerate(row):
                t0 = 0.6 + k * 0.7
                k += 1
                p = back_out((t - t0) / 0.55)
                if p <= 0:
                    continue
                rr_, cc_ = (i // cols, i % cols) if grid else (0, i)
                cx = 40 + slot * (cc_ + 0.5)
                cy = top + 62 + ih / 2 + rr_ * 300 + math.sin(t * 2 + k) * 6
                glow(img, cx, cy, ih * 0.55, acc, 0.35 * min(p, 1))
                if st is not None:
                    sc = ih / max(st.height, 1)
                    wmax = slot * 0.92
                    sc = min(sc, wmax / max(st.width, 1)) * p
                    if sc > 0.02:
                        stk = st.resize((max(int(st.width * sc), 1), max(int(st.height * sc), 1)), Image.LANCZOS)
                        sh = Image.new("RGBA", stk.size, (0, 0, 0, 0))
                        sh.putalpha(stk.getchannel("A").point(lambda v: int(v * 0.35)))
                        shb = sh.filter(ImageFilter.GaussianBlur(6))
                        img.paste(shb, (int(cx - stk.width / 2), int(cy - stk.height / 2 + 10)), shb)
                        img.paste(stk, (int(cx - stk.width / 2), int(cy - stk.height / 2)), stk)
                else:
                    d.ellipse((cx - 50 * p, cy - 50 * p, cx + 50 * p, cy + 50 * p), fill=acc + (120,))
                if label and p > 0.6:
                    chip(img, d, cx, cy + ih / 2 + 38, label, (30, 30, 60), 24, int(255 * min((p - 0.6) / 0.4, 1)))
    return g


def make_def_graphic(term, definition):
    words = str(definition).split()

    def g(img, d, t, u, acc):
        x0, x1, y0, y1 = 50, RW - 50, 420, 900
        pan = Image.new("RGBA", (RW, RH), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pan)
        pd.rounded_rectangle((x0, y0, x1, y1), 40, fill=(255, 255, 255, 34), outline=(255, 255, 255, 120), width=3)
        img.paste(pan, (0, 0), pan)
        p = ease((t - 0.2) / 0.5)
        f = F("xb", 78 if len(term) <= 9 else 58)
        d.text((RW // 2, y0 + 90 - (1 - p) * 20), str(term).upper(), font=f, fill=acc + (int(255 * p),), anchor="mm")
        d.line((RW // 2 - 90, y0 + 150, RW // 2 + 90, y0 + 150), fill=acc + (int(220 * p),), width=5)
        fd = F("b", 40)
        shown = int(len(words) * ease((u - 0.12) / 0.7)) + (1 if u > 0.12 else 0)
        lines, cur = [], ""
        for w in words:
            tst = (cur + " " + w).strip()
            if fd.getlength(tst) > x1 - x0 - 70 and cur:
                lines.append(cur)
                cur = w
            else:
                cur = tst
        lines.append(cur)
        cnt = 0
        for li, ln in enumerate(lines[:8]):
            xx = x0 + 35
            for w in ln.split():
                cnt += 1
                if cnt <= shown:
                    d.text((xx, y0 + 215 + li * 62), w, font=fd, fill=WHITE + (255,), anchor="lm")
                xx += fd.getlength(w + " ")
    return g


def make_steps_graphic(items):
    items = [str(x) for x in items][:4]

    def g(img, d, t, u, acc):
        n = len(items)
        hh = min(200, 560 // max(n, 1) - 24)
        for i, tx in enumerate(items):
            p = back_out((t - 0.5 - i * 0.9) / 0.6)
            if p <= 0:
                continue
            y = 420 + i * (hh + 22)
            off = (1 - min(p, 1)) * 400
            d.rounded_rectangle((50 + off, y, RW - 50 + off, y + hh), 30, fill=(255, 255, 255, 38), outline=(255, 255, 255, 130), width=3)
            d.ellipse((75 + off, y + hh / 2 - 36, 147 + off, y + hh / 2 + 36), fill=acc + (255,))
            d.text((111 + off, y + hh / 2), str(i + 1), font=F("xb", 46), fill=(20, 20, 40, 255), anchor="mm")
            fs = 46 if len(tx) <= 14 else 36 if len(tx) <= 24 else 28
            d.text((180 + off, y + hh / 2), tx, font=F("xb", fs), fill=WHITE + (255,), anchor="lm")
    return g


def _head_lines(head, pal):
    acc = PALS[pal][2]
    lines = [str(x).strip().upper() for x in head if str(x).strip()][:3] or [""]
    out = []
    n = len(lines)
    for i, ln in enumerate(lines):
        small = n > 1 and i == 0 and len(ln) <= 18 and n == 3
        if small:
            out.append((ln, 40, (200, 230, 235)))
            continue
        sz = 104 if len(ln) <= 8 else 88 if len(ln) <= 11 else 72 if len(ln) <= 15 else 58
        if n == 3:
            sz = int(sz * 0.82)
        out.append((ln, sz, WHITE if i % 2 == 0 or n == 1 else acc))
    return out


def user_slides(data):
    imgs = data.get("_images") or []
    pals = ["teal", "blue", "red", "green", "purple", "amber"]
    slides = []
    for i, sc in enumerate(data["scenes"]):
        pal = sc.get("pal") if sc.get("pal") in PALS else pals[i % len(pals)]
        kind = sc.get("kind") or ("items" if sc.get("groups") else "def" if sc.get("term") else "steps" if sc.get("steps") else "photo")
        g = None
        if kind == "items" and sc.get("groups"):
            g = make_groups_graphic(sc["groups"], imgs)
        elif kind == "def" and sc.get("term"):
            g = make_def_graphic(sc["term"], sc.get("definition", ""))
        elif kind == "steps" and sc.get("steps"):
            g = make_steps_graphic(sc["steps"])
        else:
            ph = sc.get("photo")
            if isinstance(ph, int) and 0 <= ph < len(imgs):
                try:
                    g = make_photo_graphic(imgs[ph])
                except Exception:  # noqa: BLE001
                    g = None
        if g is None:
            g = make_orb_graphic(str(sc.get("formula") or "")[:14])
        subs = str(sc.get("subs") or sc.get("say") or "")
        say = str(sc.get("say") or re.sub(r"\*", "", subs))
        dur = max(4.0, min(14.0, len(say) * 0.075))
        slides.append(S(pal, _head_lines(sc.get("head") or [sc.get("title", "")], pal), subs, g, say, dur))
    return slides


def build_slides(data):
    if data.get("scenes"):
        return user_slides(data)
    return [
        S("teal", [("BUGUNGI MAVZU", 34, (190, 230, 230)), ("KISLOTALAR", 104, WHITE)],
          "Bugun *kislotalar* haqida bilib olamiz.", g_hcl, "Bugun kislotalar haqida bilib olamiz.", 4.0),
        S("blue", [("KISLOTA", 100, WHITE), ("NIMA?", 100, (255, 226, 90))],
          "Kislota suvda *vodorod ioni* hosil qiladi.", g_dissoc,
          "Kislota suvda vodorod ioni hosil qiladigan moddadir. Masalan, xlorid kislota parchalanib, vodorod ioni va xlorid ioni hosil qiladi.", 8.0),
        S("red", [("LAKMUS", 100, WHITE), ("QIZARADI", 86, (255, 210, 120))],
          "Lakmus kislotada *qizil rangga* o'tadi.", g_litmus,
          "Kislotani aniqlash oson. Ko'k lakmus qog'ozi kislotada qizil rangga o'tadi.", 6.5),
        S("green", [("METALL +", 80, WHITE), ("KISLOTA", 96, (255, 238, 120))],
          "Faol metall kislotadan *vodorod gazi* siqib chiqaradi.", g_zn,
          "Faol metall kislota bilan reaksiyaga kirishib, vodorod gazini siqib chiqaradi. Masalan, rux xlorid kislotada eriydi, va pufakchalar ko'rinadi.", 8.0),
        S("purple", [("pH SHKALASI", 84, WHITE)],
          "pH yettidan past bo'lsa, muhit *kislotali.*", g_ph,
          "Muhitni pe-ash shkalasi ko'rsatadi. Pe-ash yettidan past bo'lsa, muhit kislotali. Kislota kuchliroq bo'lsa, pe-ash kichikroq.", 8.0),
        S("amber", [("OXIRGI", 60, (255, 240, 170)), ("QOIDA!", 110, WHITE)],
          "Kislotani *suvga* quying, aksincha emas!", g_warn,
          "Va eng muhim qoida: doim kislotani suvga quying. Suvni kislotaga hech qachon quymang!", 6.5),
    ]
