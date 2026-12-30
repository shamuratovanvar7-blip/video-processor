"""Albom videolar uchun harakatdagi (jonli) sahnalar: yonish, qizdirish, elektroliz, atom, reaksiya.
Har biri: fn(img, d, x0, y0, x1, y1, t, acc, spec) — RGB kadrning to'rtburchagida t (sekund) paytidagi tasvirni chizadi."""
import math
import random

from PIL import Image, ImageDraw

import render_reels as RR

ORG, YEL = (255, 140, 30), (255, 205, 50)
RED, WHT, GRY, BLU = (230, 70, 70), (245, 245, 250), (120, 126, 140), (80, 150, 255)


def flame(d, x, y, sc, t, seed=0):
    for k, (col, f, wd) in enumerate(((ORG + (235,), 1.0, 1.0), (YEL + (240,), 0.72, 0.68), ((255, 250, 210, 250), 0.42, 0.38))):
        h = 150 * sc * f * (1 + 0.10 * math.sin(t * 9 + seed + k) + 0.05 * math.sin(t * 17 + k * 2))
        w = 62 * sc * wd * (1 + 0.08 * math.sin(t * 11 + k + seed))
        sway = math.sin(t * 6 + seed) * 8 * sc * (1 + k * 0.2)
        pts = []
        for i in range(61):
            th = 2 * math.pi * i / 60
            yy = (1 - math.cos(th)) / 2
            half = w * math.sin(th * 0.5) * (1 - yy) ** 0.7 * 1.2
            pts.append((x + sway * yy * yy + (half if th <= math.pi else -half), y - h * yy))
        d.polygon(pts, fill=col)


def sparks(d, x, y, t, n=8, spread=90, seed=1, rise=190):
    rnd = random.Random(seed)
    for i in range(n):
        ph = (t * (0.6 + rnd.random() * 0.5) + rnd.random()) % 1.0
        sx = x + (rnd.random() - 0.5) * spread + math.sin(t * 3 + i) * 12
        sy = y - ph * rise
        r = 4.5 * (1 - ph)
        d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 190, 60, int(255 * (1 - ph))))


def molecule(img, d, kind, cx, cy, s, rot=0.0):
    """kind: O2, CH4, CO2, H2O, H2, N2. s — atom radiusi."""
    def rp(dx, dy):
        c, sn = math.cos(rot), math.sin(rot)
        return cx + dx * c - dy * sn, cy + dx * sn + dy * c
    if kind in ("O2", "H2", "N2"):
        col = {"O2": RED, "H2": WHT, "N2": (110, 130, 255)}[kind]
        a, b = rp(-s * 0.9, 0), rp(s * 0.9, 0)
        RR.stick(img, a[0], a[1], b[0], b[1], max(int(s * 0.5), 6))
        RR.ball(img, d, a[0], a[1], s, col, gl=False)
        RR.ball(img, d, b[0], b[1], s, col, gl=False)
    elif kind == "H2O":
        o = (cx, cy)
        h1, h2 = rp(-s * 1.15, s * 0.95), rp(s * 1.15, s * 0.95)
        for h in (h1, h2):
            RR.stick(img, o[0], o[1], h[0], h[1], max(int(s * 0.4), 5))
        RR.ball(img, d, o[0], o[1], s, RED, gl=False)
        for h in (h1, h2):
            RR.ball(img, d, h[0], h[1], s * 0.62, WHT, gl=False)
    elif kind == "CO2":
        a, b = rp(-s * 1.9, 0), rp(s * 1.9, 0)
        for p in (a, b):
            RR.stick(img, cx, cy, p[0], p[1], max(int(s * 0.45), 6))
        RR.ball(img, d, cx, cy, s * 0.95, (70, 74, 88), gl=False)
        for p in (a, b):
            RR.ball(img, d, p[0], p[1], s * 0.9, RED, gl=False)
    elif kind == "CH4":
        hs = [rp(-s * 1.3, -s * 1.1), rp(s * 1.3, -s * 1.1), rp(-s * 1.3, s * 1.1), rp(s * 1.3, s * 1.1)]
        for h in hs:
            RR.stick(img, cx, cy, h[0], h[1], max(int(s * 0.35), 5))
        RR.ball(img, d, cx, cy, s * 0.95, (70, 74, 88), gl=False)
        for h in hs:
            RR.ball(img, d, h[0], h[1], s * 0.6, WHT, gl=False)


# ---------------------------------------------------------------- yonish
def combustion(img, d, x0, y0, x1, y1, t, acc, sp):
    cx, h = (x0 + x1) / 2, y1 - y0
    base = y1 - 34
    # gorelka
    d.rounded_rectangle((cx - 46, base, cx + 46, base + 22), 8, fill=(70, 76, 92, 255))
    d.rectangle((cx - 12, base - 70, cx + 12, base), fill=(110, 116, 132, 255))
    d.rectangle((cx - 12, base - 70, cx - 2, base), fill=(160, 166, 182, 255))
    RR.glow(img, cx, base - 120, 150, ORG, 0.55 + 0.1 * math.sin(t * 9))
    flame(d, cx, base - 66, 1.35, t)
    sparks(d, cx, base - 150, t, 9, 110, 3, 220)
    # chap: reagentlar oqib keladi
    rnd = random.Random(7)
    s = max(h * 0.075, 12)
    for i, kind in enumerate(sp.get("reagents", ["CH4", "O2", "O2"])):
        ph = (t * 0.35 + i / 3.0) % 1.0
        sx = x0 + 70 + ph * (cx - x0 - 220)
        sy = base - 110 - 60 * math.sin(ph * math.pi) + (i - 1) * 55
        molecule(img, d, kind, sx, sy, s, rot=t * 1.5 + i)
    # o'ng: mahsulotlar ko'tariladi
    for i, kind in enumerate(sp.get("products", ["CO2", "H2O", "H2O"])):
        ph = (t * 0.3 + i / 3.0) % 1.0
        sx = cx + 150 + ph * (x1 - cx - 230)
        sy = base - 100 - ph * 90 + (i - 1) * 50
        molecule(img, d, kind, sx, sy, s, rot=-t * 1.2 + i)
    if sp.get("left"):
        RR.chip(img, d, x0 + 150, y0 + 28, sp["left"], (60, 90, 190), 26)
    if sp.get("right"):
        RR.chip(img, d, x1 - 150, y0 + 28, sp["right"], (30, 150, 100), 26)
    d.text((cx, y0 + 28), "→", font=RR.F("xb", 44), fill=(255, 255, 255, 235), anchor="mm")


# ---------------------------------------------------------------- qizdirish
def heating(img, d, x0, y0, x1, y1, t, acc, sp):
    cx = (x0 + x1) / 2
    base = y1 - 20
    # shtativ
    d.rounded_rectangle((cx - 120, base, cx + 120, base + 14), 6, fill=(70, 76, 92, 255))
    d.rectangle((cx - 100, base - 150, cx - 92, base), fill=(110, 116, 132, 255))
    d.rectangle((cx - 104, base - 154, cx + 104, base - 144), fill=(150, 156, 172, 255))
    # kolba
    top, bot = base - 150, base - 150
    fx0, fx1, fy0, fy1 = cx - 78, cx + 78, base - 300, base - 154
    RR.glass(img, d, fx0, fy0, fx1, fy1, 26, fy0 + 55, (110, 190, 250), 170)
    # qaynash pufaklari
    heat = min(1.0, 0.25 + t * 0.12)
    for i in range(int(6 + 12 * heat)):
        ph = (t * (0.5 + 0.9 * heat) + i * 0.37) % 1.0
        bx = fx0 + 22 + ((i * 53) % 100) / 100 * (fx1 - fx0 - 44) + math.sin(t * 4 + i) * 3
        by = fy1 - 8 - ph * (fy1 - fy0 - 60)
        r = 3 + (i % 3) * 1.6
        d.ellipse((bx - r, by - r, bx + r, by + r), outline=(255, 255, 255, 190), width=2)
    # bug'
    for i in range(5):
        ph = (t * 0.45 + i * 0.2) % 1.0
        bx = cx + math.sin(t * 2 + i * 1.7) * 16 + (i - 2) * 10
        by = fy0 - 10 - ph * 70
        r = 10 + ph * 16
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=(235, 240, 255, int(90 * (1 - ph) * heat)))
    # alanga
    RR.glow(img, cx, base - 50, 130, ORG, 0.5)
    d.rectangle((cx - 12, base - 40, cx + 12, base), fill=(110, 116, 132, 255))
    flame(d, cx, base - 36, 0.8, t, 2)
    # termometr
    tx = x1 - 90
    d.rounded_rectangle((tx - 10, y0 + 30, tx + 10, y1 - 60), 10, fill=(255, 255, 255, 60), outline=(255, 255, 255, 190), width=3)
    d.ellipse((tx - 22, y1 - 76, tx + 22, y1 - 32), fill=(230, 60, 60, 255))
    lvl = (y1 - 60) - heat * (y1 - 60 - (y0 + 50))
    d.rounded_rectangle((tx - 5, lvl, tx + 5, y1 - 50), 4, fill=(230, 60, 60, 255))
    if sp.get("label"):
        RR.chip(img, d, x0 + 170, y0 + 30, sp["label"], (200, 90, 40), 26)


# ---------------------------------------------------------------- elektroliz
def electrolysis(img, d, x0, y0, x1, y1, t, acc, sp):
    cx = (x0 + x1) / 2
    gx0, gx1, gy0, gy1 = cx - 190, cx + 190, y0 + 110, y1 - 14
    RR.glass(img, d, gx0, gy0, gx1, gy1, 30, gy0 + 40, (110, 185, 245), 170)
    # elektrodlar
    for ex, sign, col in ((cx - 90, "−", BLU), (cx + 90, "+", RED)):
        d.rounded_rectangle((ex - 9, gy0 - 40, ex + 9, gy1 - 30), 4, fill=(180, 186, 200, 255))
        d.line((ex, gy0 - 40, ex, y0 + 40), fill=(180, 186, 200, 255), width=5)
        RR.chip(img, d, ex, y0 + 30, sign, col, 30)
    d.line((cx - 90, y0 + 40, cx + 90, y0 + 40), fill=(180, 186, 200, 255), width=5)
    # pufakchalar: katodda 2x, anodda 1x
    for side, n, lab, col in ((-1, 12, "H₂", WHT), (1, 6, "O₂", RED)):
        ex = cx + side * 90
        for i in range(n):
            ph = (t * 0.55 + i / n) % 1.0
            bx = ex + math.sin(t * 3 + i * 2.1) * 14 + (i % 3 - 1) * 8
            by = gy1 - 34 - ph * (gy1 - gy0 - 80)
            r = 5 + (i % 3) * 2.2
            d.ellipse((bx - r, by - r, bx + r, by + r), outline=(255, 255, 255, 220), width=2, fill=col + (110,))
        d.text((ex + side * 46, gy0 - 14), lab, font=RR.F("xb", 30), fill=col + (255,), anchor="mm")
    if sp.get("label"):
        RR.chip(img, d, x0 + 150, y0 + 28, sp["label"], (60, 100, 190), 26)


# ---------------------------------------------------------------- atom
def atom(img, d, x0, y0, x1, y1, t, acc, sp):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    R0 = min(y1 - y0, x1 - x0) * 0.46
    RR.glow(img, cx, cy, R0 * 0.55, acc, 0.5)
    for k in range(3):
        ang = k * math.pi / 3
        pts = []
        for i in range(121):
            a = 2 * math.pi * i / 120
            px, py = math.cos(a) * R0, math.sin(a) * R0 * 0.34
            pts.append((cx + px * math.cos(ang) - py * math.sin(ang), cy + px * math.sin(ang) + py * math.cos(ang)))
        d.line(pts, fill=(255, 255, 255, 70), width=3)
        for e in range(2):
            a = t * (1.6 + k * 0.3) + e * math.pi
            px, py = math.cos(a) * R0, math.sin(a) * R0 * 0.34
            ex, ey = cx + px * math.cos(ang) - py * math.sin(ang), cy + px * math.sin(ang) + py * math.cos(ang)
            RR.ball(img, d, ex, ey, 13, BLU, gl=True)
    for i, (dx, dy, col) in enumerate(((-9, -6, RED), (9, -4, (150, 150, 170)), (0, 10, RED), (-4, 2, (150, 150, 170)))):
        RR.ball(img, d, cx + dx, cy + dy, 14, col, gl=False)
    if sp.get("label"):
        RR.chip(img, d, x0 + 130, y0 + 28, sp["label"], (90, 110, 220), 26)


# ---------------------------------------------------------------- reaksiya (molekulalar to'qnashadi)
def reaction(img, d, x0, y0, x1, y1, t, acc, sp):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    s = max((y1 - y0) * 0.085, 12)
    cyc = 6.0
    ph = (t % cyc) / cyc
    reag, prod = sp.get("reagents", ["H2", "O2"]), sp.get("products", ["H2O"])
    if ph < 0.45:
        k = ph / 0.45
        for i, kind in enumerate(reag):
            side = -1 if i % 2 == 0 else 1
            sx = cx + side * ((1 - RR.ease(k)) * (x1 - x0) * 0.34 + 34)
            sy = cy + (i - (len(reag) - 1) / 2) * 62 + math.sin(t * 3 + i) * 8
            molecule(img, d, kind, sx, sy, s, rot=t * 1.2 + i)
    elif ph < 0.55:
        k = (ph - 0.45) / 0.10
        RR.glow(img, cx, cy, 160 * (0.5 + k), (255, 220, 120), 0.9 * (1 - abs(k - 0.5) * 1.2))
        d.text((cx, cy), "⚡", font=RR.F("xb", 60), fill=(255, 235, 140, 255), anchor="mm")
    else:
        k = (ph - 0.55) / 0.45
        for i, kind in enumerate(prod * 2 if len(prod) < 2 else prod):
            ang = (i / max(len(prod) * 2 if len(prod) < 2 else len(prod), 1)) * math.tau + 0.6
            dist = (1 - math.exp(-k * 3.5)) * (x1 - x0) * 0.22 + 10
            molecule(img, d, kind, cx + math.cos(ang) * dist * 1.2, cy + math.sin(ang) * dist * 0.6, s, rot=t + i)
    if sp.get("left"):
        RR.chip(img, d, x0 + 150, y0 + 28, sp["left"], (60, 90, 190), 26)
    if sp.get("right"):
        RR.chip(img, d, x1 - 150, y0 + 28, sp["right"], (30, 150, 100), 26)


ANIMS = {"combustion": combustion, "yonish": combustion, "heating": heating, "qizdirish": heating,
         "electrolysis": electrolysis, "elektroliz": electrolysis, "atom": atom, "reaction": reaction, "reaksiya": reaction}


# ---------------------------------------------------------------- qizdirib parchalanish (probirka)
def decomposition(img, d, x0, y0, x1, y1, t, acc, sp):
    cx = (x0 + x1) / 2
    base = y1 - 22
    tx0, tx1, ty0, ty1 = cx - 52, cx + 52, y0 + 80, base - 120
    RR.glass(img, d, tx0, ty0, tx1, ty1, 50, None, None, 170)
    # qattiq modda (kukun) — qizdirilgach asta rangi o'zgaradi
    k = min(1.0, (t % 14) / 10.0)
    col = (int(235 - 90 * k), int(235 - 20 * k), int(240 - 120 * k))
    rnd = random.Random(5)
    for i in range(46):
        px = tx0 + 14 + rnd.random() * (tx1 - tx0 - 28)
        py = ty1 - 14 - rnd.random() * 42
        r = 5 + rnd.random() * 4
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (255,))
    # gaz ko'tariladi
    for i in range(7):
        ph = (t * 0.32 + i / 7.0) % 1.0
        gx = cx + math.sin(t * 2 + i * 2.3) * 22
        gy = ty1 - 50 - ph * (ty1 - y0 + 10)
        if ph * k > 0.02:
            molecule(img, d, sp.get("gas", "CO2"), gx + (i % 2) * 90 - 45, gy, max((y1 - y0) * 0.045, 9), rot=t + i)
    # tutqich va gorelka
    d.rectangle((tx1 + 4, ty1 - 40, tx1 + 86, ty1 - 30), fill=(150, 156, 172, 255))
    RR.glow(img, cx, base - 40, 120, ORG, 0.5)
    d.rectangle((cx - 12, base - 36, cx + 12, base), fill=(110, 116, 132, 255))
    flame(d, cx, base - 34, 0.85, t, 5)
    d.rounded_rectangle((cx - 60, base, cx + 60, base + 12), 6, fill=(70, 76, 92, 255))
    if sp.get("left"):
        RR.chip(img, d, x0 + 150, y0 + 28, sp["left"], (60, 90, 190), 26)
    if sp.get("right"):
        RR.chip(img, d, x1 - 150, y0 + 28, sp["right"], (30, 150, 100), 26)
    d.text((cx, y0 + 28), "t° →", font=RR.F("xb", 38), fill=(255, 190, 120, 240), anchor="mm")


# ---------------------------------------------------------------- reaksiya tezligi (sovuq va issiq)
def _tri(x, L):
    x = x % (2 * L)
    return x if x < L else 2 * L - x


def rate(img, d, x0, y0, x1, y1, t, acc, sp):
    w = (x1 - x0) / 2 - 18
    for side, (n, spd, tag, col) in enumerate(((7, 36.0, sp.get("left", "Past harorat"), (70, 140, 255)),
                                                 (15, 120.0, sp.get("right", "Yuqori harorat"), (255, 110, 70)))):
        bx0 = x0 + 10 + side * (w + 16)
        by0, by1 = y0 + 62, y1 - 12
        d.rounded_rectangle((bx0, by0, bx0 + w, by1), 18, fill=(255, 255, 255, 18), outline=col + (200,), width=3)
        RR.chip(img, d, bx0 + w / 2, y0 + 30, tag, col, 26)
        rnd = random.Random(11 + side)
        P, r = [], 11
        for i in range(n):
            ang = rnd.random() * math.tau
            sx, sy = rnd.random() * (w - 4 * r), rnd.random() * (by1 - by0 - 4 * r)
            vx, vy = math.cos(ang) * spd * (0.7 + rnd.random() * 0.6), math.sin(ang) * spd * (0.7 + rnd.random() * 0.6)
            px = bx0 + 2 * r + _tri(sx + vx * t, w - 4 * r)
            py = by0 + 2 * r + _tri(sy + vy * t, by1 - by0 - 4 * r)
            P.append((px, py, i % 2))
        for i, (px, py, kind) in enumerate(P):
            for j in range(i + 1, len(P)):
                qx, qy, _ = P[j]
                if (px - qx) ** 2 + (py - qy) ** 2 < (2.3 * r) ** 2:
                    RR.glow(img, (px + qx) / 2, (py + qy) / 2, 36, (255, 235, 140), 0.9)
        for px, py, kind in P:
            RR.ball(img, d, px, py, r, (90, 160, 255) if kind == 0 else (255, 120, 90), gl=False)


# ---------------------------------------------------------------- erish (kristall eritmada)
def dissolve(img, d, x0, y0, x1, y1, t, acc, sp):
    cx = (x0 + x1) / 2
    gx0, gx1, gy0, gy1 = cx - 200, cx + 200, y0 + 50, y1 - 14
    RR.glass(img, d, gx0, gy0, gx1, gy1, 30, gy0 + 40, (110, 185, 245), 150)
    cyc = 12.0
    tt = t % cyc
    rows, cols = 4, 6
    s = 16
    ions = []
    for r_ in range(rows):
        for c_ in range(cols):
            ions.append((r_, c_))
    rnd = random.Random(3)
    order = sorted(range(len(ions)), key=lambda i: -ions[i][0] * 10 + rnd.random() * 12)
    for rank, i in enumerate(order):
        r_, c_ = ions[i]
        lx = cx - cols * s + c_ * 2 * s
        ly = gy1 - 30 - r_ * 2 * s
        t_rel = 1.2 + rank * 0.28
        col = (170, 90, 230) if (r_ + c_) % 2 == 0 else (60, 200, 130)
        if tt < t_rel:
            px, py = lx, ly
        else:
            k = tt - t_rel
            px = lx + math.sin(k * 1.3 + i) * (18 + 26 * min(k, 4)) + (i % 5 - 2) * k * 6
            py = ly - min(k * 26, 150) + math.cos(k * 1.7 + i * 0.7) * 14
            px = max(gx0 + 24, min(gx1 - 24, px))
            py = max(gy0 + 54, min(gy1 - 24, py))
        RR.ball(img, d, px, py, s * 0.92, col, gl=False)
    if sp.get("label"):
        RR.chip(img, d, x0 + 150, y0 + 28, sp["label"], (60, 100, 190), 26)
    if sp.get("right"):
        RR.chip(img, d, x1 - 150, y0 + 28, sp["right"], (30, 150, 100), 26)


ANIMS.update({"decomposition": decomposition, "parchalanish": decomposition, "qizdirish_reaksiya": decomposition,
              "rate": rate, "tezlik": rate, "dissolve": dissolve, "eritma": dissolve, "erish": dissolve})
