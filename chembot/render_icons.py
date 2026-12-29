"""Kod bilan chizilgan 3D ko'rinishli piktogrammalar (stikerlar): daraxt, quyon, tosh, tomchi, stakan, probirka, qoshiq, shar, ruchka."""
import math
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import render_reels as RR


def _canvas(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def _ball(cv, cx, cy, r, col):
    sp = RR.sphere_img(int(r), tuple(col))
    cv.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))


def _gradient_poly(cv, pts, c_light, c_dark, axis=0):
    """Ko'pburchakni bir tomonlama gradient bilan to'ldiradi (axis=0: x bo'ylab)."""
    m = Image.new("L", cv.size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    bb = m.getbbox()
    if not bb:
        return
    w, h = cv.size
    g = np.zeros((h, w, 4), np.uint8)
    t = (np.arange(w)[None, :] if axis == 0 else np.arange(h)[:, None]).astype(np.float32)
    lo, hi = (bb[0], bb[2]) if axis == 0 else (bb[1], bb[3])
    t = np.clip((t - lo) / max(hi - lo, 1), 0, 1)
    t = np.broadcast_to(t, (h, w))
    for i in range(3):
        g[:, :, i] = (c_light[i] + (c_dark[i] - c_light[i]) * t).astype(np.uint8)
    g[:, :, 3] = 255
    layer = Image.fromarray(g, "RGBA")
    cv.paste(layer, (0, 0), m)


def tree():
    cv = _canvas(420, 480)
    _gradient_poly(cv, [(180, 250), (240, 250), (252, 450), (170, 450)], (150, 98, 56), (84, 52, 28))
    ImageDraw.Draw(cv).polygon([(252, 450), (170, 450), (150, 462), (272, 462)], fill=(70, 44, 24, 255))
    for cx, cy, r, c in ((130, 250, 78, (40, 130, 50)), (292, 250, 78, (40, 130, 50)), (210, 280, 88, (46, 142, 56)),
                         (150, 160, 82, (52, 156, 62)), (270, 160, 82, (52, 156, 62)), (210, 110, 92, (66, 176, 76)),
                         (210, 200, 96, (58, 164, 68))):
        _ball(cv, cx, cy, r, c)
    return cv


def rabbit():
    cv = _canvas(420, 480)
    fur, inner = (176, 134, 92), (238, 160, 176)
    # quloqlar
    for sx, rot in ((-1, 10), (1, -10)):
        ear = _canvas(120, 260)
        ed = ImageDraw.Draw(ear)
        ed.ellipse((20, 10, 100, 250), fill=fur + (255,))
        ed.ellipse((38, 40, 82, 225), fill=inner + (255,))
        ear = ear.filter(ImageFilter.GaussianBlur(1.2)).rotate(rot * sx + (8 * sx), expand=True, resample=Image.BICUBIC)
        cv.alpha_composite(ear, (int(210 + sx * 52 - ear.width / 2), 10))
    _ball(cv, 300, 420, 34, (248, 248, 252))  # dum
    _ball(cv, 210, 380, 100, fur)          # tana
    _ball(cv, 210, 255, 92, (186, 144, 100))  # bosh
    for sx in (-1, 1):
        _ball(cv, 210 + sx * 38, 255, 15, (30, 24, 28))
        d = ImageDraw.Draw(cv)
        d.ellipse((210 + sx * 38 - 8, 255 - 10, 210 + sx * 38 - 1, 255 - 3), fill=(255, 255, 255, 230))
    _ball(cv, 210, 290, 12, (236, 120, 140))
    d = ImageDraw.Draw(cv)
    d.arc((190, 285, 210, 312), 20, 160, fill=(90, 50, 40, 255), width=3)
    d.arc((210, 285, 230, 312), 20, 160, fill=(90, 50, 40, 255), width=3)
    for sx in (-1, 1):
        _ball(cv, 210 + sx * 52, 455, 26, (196, 154, 110))
    return cv


def rock():
    cv = _canvas(460, 360)
    rnd = random.Random(4)
    cx, cy = 230, 200
    pts = []
    for i in range(11):
        a = 2 * math.pi * i / 11 + rnd.uniform(-0.12, 0.12)
        rx = rnd.uniform(150, 205)
        ry = rx * 0.66
        pts.append((cx + math.cos(a) * rx, cy + math.sin(a) * ry * (0.9 if math.sin(a) > 0 else 1.15)))
    L = np.array([-0.5, -0.7])
    L /= np.linalg.norm(L)
    d = ImageDraw.Draw(cv)
    top = (cx - 20, cy - 70)
    for i in range(len(pts)):
        p1, p2 = pts[i], pts[(i + 1) % len(pts)]
        mid = ((p1[0] + p2[0]) / 2 - cx, (p1[1] + p2[1]) / 2 - cy)
        nl = math.hypot(*mid) or 1
        lit = max(0.0, -(mid[0] * L[0] + mid[1] * L[1]) / nl)
        base = 105 + 125 * lit
        d.polygon([p1, p2, top], fill=(int(base), int(base * 1.0), int(base * 1.05), 255))
        k = (i * 37) % 5
        d.polygon([p1, p2, (cx + (top[0] - cx) * 0.2, cy + (top[1] - cy) * 0.2 + 30)],
                  fill=(int(base * 0.82), int(base * 0.82), int(base * 0.88), 255))
    d.line(pts + [pts[0]], fill=(46, 46, 54, 200), width=3)
    cv = cv.filter(ImageFilter.GaussianBlur(0.7))
    noise = Image.effect_noise(cv.size, 24).convert("L")
    tex = Image.merge("RGBA", (noise, noise, noise, cv.getchannel("A").point(lambda v: 22 if v > 0 else 0)))
    cv.alpha_composite(tex)
    return cv


def drop():
    cv = _canvas(300, 420)
    m = Image.new("L", cv.size, 0)
    md = ImageDraw.Draw(m)
    pts = []
    for i in range(0, 181):
        t = math.pi * i / 180
        # tomchi: yuqorida uchi, pastda yumaloq
        pts.append((150 + 100 * math.sin(t) * (0.15 + 0.85 * (1 - math.cos(t)) / 2) ** 0.55 * 1.0, 40 + 340 * (1 - math.cos(t)) / 2))
    pts += [(150 - (x - 150), y) for x, y in reversed(pts)]
    md.polygon(pts, fill=255)
    h, w = cv.size[1], cv.size[0]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    mm = np.array(m) > 0
    lx = (xx - 118) / 120
    ly = (yy - 240) / 140
    spot = np.clip(1 - np.sqrt(lx ** 2 + ly ** 2), 0, 1)
    depth = np.clip((yy - 40) / 340, 0, 1)
    r = 70 + 40 * (1 - depth) + 140 * spot ** 1.2
    g = 160 + 40 * (1 - depth) + 80 * spot ** 1.2
    b = 245 + 10 * (1 - depth)
    edge = np.array(m.filter(ImageFilter.MinFilter(9)))
    rim = (np.array(m) > 0) & (edge == 0)
    r = np.where(rim, r * 0.55, r)
    g = np.where(rim, g * 0.72, g)
    arr = np.dstack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255), np.array(m)]).astype(np.uint8)
    cv = Image.fromarray(arr, "RGBA")
    hl = _canvas(cv.size[0], cv.size[1])
    hd = ImageDraw.Draw(hl)
    hd.ellipse((100, 230, 134, 330), fill=(255, 255, 255, 200))
    hd.ellipse((168, 330, 198, 350), fill=(255, 255, 255, 120))
    hl = hl.filter(ImageFilter.GaussianBlur(3))
    hl.putalpha(ImageChops.multiply(hl.getchannel("A"), cv.getchannel("A")))
    cv.alpha_composite(hl)
    return cv.filter(ImageFilter.GaussianBlur(0.8))


def _vessel(w, h, rad, liq=None, tube=False):
    cv = _canvas(w + 80, h + 90)
    img = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    RR.glass(img, None, 40, 40, 40 + w, 40 + h, rad, (40 + h * 0.45) if liq else None, liq, 215)
    return img


def stakan():
    return _vessel(250, 330, 36, (170, 215, 250))


def probirka():
    return _vessel(120, 420, 60, (140, 230, 190))


def qoshiq():
    cv = _canvas(520, 520)
    bowl = _canvas(520, 520)
    bd = ImageDraw.Draw(bowl)
    for i in range(20):
        k = i / 19
        c = int(150 + 100 * (1 - abs(k - 0.35) * 1.5))
        bd.ellipse((90 + i * 3, 120 + i * 2, 250 - i * 3, 330 - i * 2), fill=(c, c, min(c + 12, 255), 255))
    bd.ellipse((130, 150, 190, 230), fill=(255, 255, 255, 120))
    handle = _canvas(520, 520)
    hd = ImageDraw.Draw(handle)
    for j in range(14):
        k = j / 13
        c = int(120 + 130 * (1 - abs(k - 0.35) * 1.5))
        hd.polygon([(168 + j * 0.5, 320), (172 + j * 0.5 + 2, 320), (186 + j * 0.2, 480), (172 + j * 1.2 - 2, 480)], fill=(c, c, min(c + 10, 255), 255))
    for j in range(24):
        k = j / 23
        c = int(110 + 140 * (1 - abs(k - 0.35) * 1.5))
        hd.line((155 + j * 0.9, 322, 170 + j * 0.2, 482), fill=(c, c, min(c + 10, 255), 255), width=2)
    cv.alpha_composite(handle)
    cv.alpha_composite(bowl)
    return cv.rotate(-35, expand=True, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.5))


def shar():
    r = 150
    sp = RR.sphere_img(r, (246, 246, 250)).copy()
    w, h = sp.size
    pm = Image.new("L", (w, h), 0)
    pd = ImageDraw.Draw(pm)
    c0 = (w / 2 + 12, h / 2 + 6)

    def pentagon(cx, cy, rad, rot, squash=1.0, ang=0.0):
        pts = []
        for i in range(5):
            a = rot + 2 * math.pi * i / 5
            x, y = math.cos(a) * rad * squash, math.sin(a) * rad
            pts.append((cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang)))
        pd.polygon(pts, fill=255)
    pentagon(c0[0], c0[1], 44, -math.pi / 2)
    for i in range(5):
        a = -math.pi / 2 + 2 * math.pi * i / 5
        pentagon(c0[0] + math.cos(a) * 118, c0[1] + math.sin(a) * 118, 32, a + math.pi, squash=0.6, ang=a)
    pm = pm.filter(ImageFilter.GaussianBlur(1.2))
    arr = np.array(sp).astype(np.float32)
    k = (np.array(pm).astype(np.float32) / 255)[:, :, None]
    arr[:, :, :3] = arr[:, :, :3] * (1 - k) + arr[:, :, :3] * 0.13 * k + 30 * k * (arr[:, :, :3] > 235)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def ruchka():
    cv = _canvas(560, 180)
    d = ImageDraw.Draw(cv)
    # tanasi (silindr)
    for j in range(46):
        k = j / 45
        b = 1 - abs(k - 0.32) * 1.6
        col = (int(30 + 60 * b), int(70 + 90 * b), int(190 + 55 * b), 255)
        d.rounded_rectangle((120, 40 + j, 470, 40 + j + 2), 6, fill=col)
    # old qism (grip)
    for j in range(40):
        k = j / 39
        b = 1 - abs(k - 0.32) * 1.6
        c = int(20 + 70 * b)
        d.rounded_rectangle((70, 45 + j, 128, 45 + j + 2), 4, fill=(c, c + 4, c + 24, 255))
    # uchi (metall konus)
    for j in range(26):
        k = j / 25
        c = int(130 + 120 * (1 - abs(k - 0.3) * 1.5))
        d.polygon([(70, 58 + j * 0.5), (16, 82 + (j - 12) * 0.12), (70, 58 + j * 0.5 + 18 - j * 0.5)], fill=(c, c, c + 6, 255)) if False else None
    d.polygon([(72, 52), (72, 92), (14, 74)], fill=(205, 208, 216, 255))
    d.polygon([(72, 52), (72, 70), (14, 74)], fill=(238, 240, 246, 255))
    d.polygon([(26, 71), (14, 74), (26, 77)], fill=(30, 30, 40, 255))
    # klip
    d.rounded_rectangle((330, 24, 500, 40), 6, fill=(212, 214, 222, 255))
    d.rounded_rectangle((330, 28, 500, 32), 2, fill=(250, 250, 255, 255))
    # tugma
    d.rounded_rectangle((466, 44, 520, 84), 14, fill=(40, 90, 210, 255))
    d.rounded_rectangle((470, 48, 516, 58), 8, fill=(140, 190, 255, 255))
    d.line((130, 54, 460, 54), fill=(190, 220, 255, 170), width=4)
    cv = cv.filter(ImageFilter.GaussianBlur(0.6))
    return cv.rotate(28, expand=True, resample=Image.BICUBIC)


def kolba():
    w, h = 380, 440
    cv = _canvas(w + 60, h + 60)
    m = Image.new("L", cv.size, 0)
    pts = [(190 - 40, 30), (190 + 40, 30), (190 + 40, 180), (190 + 165, 420), (190 - 165, 420), (190 - 40, 180)]
    pts = [(x + 30, y + 10) for x, y in pts]
    ImageDraw.Draw(m).polygon(pts, fill=255)
    body = Image.new("RGBA", cv.size, (255, 255, 255, 36))
    cv.paste(body, (0, 0), m)
    # suyuqlik
    ly = 300
    lm = Image.new("L", cv.size, 0)
    ImageDraw.Draw(lm).rectangle((0, ly, cv.size[0], cv.size[1]), fill=255)
    lm = ImageChops.multiply(lm, m)
    g = np.zeros((cv.size[1], cv.size[0], 4), np.uint8)
    tt = np.clip((np.arange(cv.size[1])[:, None] - ly) / 140.0, 0, 1)
    for i, c in enumerate((90, 200, 150)):
        g[:, :, i] = np.clip(c * (1 - 0.35 * tt), 0, 255).astype(np.uint8)[:, 0][:, None]
    g[:, :, 3] = 215
    cv.paste(Image.fromarray(g, "RGBA"), (0, 0), lm)
    d = ImageDraw.Draw(cv)
    d.line(pts + [pts[0]], fill=(255, 255, 255, 220), width=5, joint="curve")
    d.ellipse((pts[0][0] - 6, 22, pts[1][0] + 6, 48), outline=(255, 255, 255, 220), width=5)
    d.line((pts[0][0] + 14, 70, pts[0][0] + 14, 190), fill=(255, 255, 255, 120), width=7)
    d.line((pts[5][0] - 80, 260, pts[4][0] + 60, 380), fill=(255, 255, 255, 80), width=8)
    d.ellipse((pts[0][0] + 6, ly - 8, pts[3][0] - 6 - 20, ly + 12), fill=(200, 250, 225, 120)) if False else None
    return cv.filter(ImageFilter.GaussianBlur(0.5))


def yer():
    r = 150
    sp = RR.sphere_img(r, (40, 110, 220)).copy()
    w, h = sp.size
    land = Image.new("L", (w, h), 0)
    ld = ImageDraw.Draw(land)
    for pts in (((60, 90), (120, 60), (170, 90), (150, 140), (110, 170), (80, 140)),
                ((190, 150), (240, 130), (270, 190), (240, 250), (200, 220)),
                ((90, 210), (140, 200), (160, 250), (120, 280), (80, 250))):
        ld.polygon(pts, fill=255)
    land = land.filter(ImageFilter.GaussianBlur(2))
    arr = np.array(sp).astype(np.float32)
    shade = (arr[:, :, :3].mean(axis=2) / 255.0)[:, :, None]
    green = np.array([70, 170, 80], np.float32)[None, None, :] * (0.35 + 0.9 * shade)
    k = (np.array(land).astype(np.float32) / 255)[:, :, None] * (arr[:, :, 3:4] / 255)
    arr[:, :, :3] = arr[:, :, :3] * (1 - k) + green * k
    cloud = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(cloud)
    for x, y, rx, ry in ((100, 70, 50, 14), (220, 110, 40, 12), (150, 240, 60, 14), (60, 180, 40, 10)):
        cd.ellipse((x - rx, y - ry, x + rx, y + ry), fill=170)
    cloud = cloud.filter(ImageFilter.GaussianBlur(5))
    kc = (np.array(cloud).astype(np.float32) / 255)[:, :, None] * (arr[:, :, 3:4] / 255)
    arr[:, :, :3] = arr[:, :, :3] * (1 - kc) + 250 * kc
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def quyosh():
    cv = _canvas(420, 420)
    d = ImageDraw.Draw(cv)
    c = (210, 210)
    for i in range(16):
        a = 2 * math.pi * i / 16
        r0, r1 = 120, 190 if i % 2 == 0 else 160
        d.line((c[0] + math.cos(a) * r0, c[1] + math.sin(a) * r0, c[0] + math.cos(a) * r1, c[1] + math.sin(a) * r1), fill=(255, 200, 40, 255), width=14)
    cv = cv.filter(ImageFilter.GaussianBlur(1.5))
    glo = _canvas(420, 420)
    ImageDraw.Draw(glo).ellipse((60, 60, 360, 360), fill=(255, 190, 40, 120))
    cv.alpha_composite(glo.filter(ImageFilter.GaussianBlur(28)))
    _ball(cv, 210, 210, 112, (255, 196, 40))
    return cv


def havo():
    cv = _canvas(520, 320)
    for cx, cy, r, c in ((150, 190, 70, (225, 236, 250)), (250, 150, 90, (236, 244, 255)), (350, 190, 72, (225, 236, 250)),
                         (210, 215, 64, (214, 228, 246)), (300, 220, 60, (214, 228, 246))):
        _ball(cv, cx, cy, r, c)
    d = ImageDraw.Draw(cv)
    for y, x0, x1 in ((270, 60, 300), (300, 120, 360)):
        d.line((x0, y, x1, y), fill=(200, 225, 255, 230), width=7)
        d.arc((x1 - 6, y - 24, x1 + 36, y + 8), -90, 120, fill=(200, 225, 255, 230), width=7)
    return cv


ICONS = {"daraxt": tree, "quyon": rabbit, "tog": rock, "tosh": rock, "suv": drop, "tomchi": drop,
         "stakan": stakan, "kolba": kolba, "yer": yer, "quyosh": quyosh, "havo": havo, "piyola": stakan, "probirka": probirka, "qoshiq": qoshiq, "shar": shar, "ruchka": ruchka}
_cache = {}


def icon(name):
    k = str(name).lower().strip()
    if k not in ICONS:
        return None
    if k not in _cache:
        im = ICONS[k]()
        bb = im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
        _cache[k] = im.crop(bb) if bb else im
    return _cache[k]
