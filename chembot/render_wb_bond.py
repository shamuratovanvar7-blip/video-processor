"""Doska uslubi: kimyoviy bog'lanish (ionli va kovalent) — atomlar animatsiyasi bilan."""
import math

from PIL import Image, ImageDraw

from render import H, W
import render_whiteboard as WB
from render_whiteboard import (BLUE, GRAY, GREEN, INK, ORANGE, PINK, PURPLE, RED, YELLOW, WbSlide,
                               box, new, rich, rwidth, text, title, wrap)
from render_wb_electro import AnimSlide, _ease

NA = (236, 150, 24)
CL = (46, 178, 70)
HC = (64, 132, 232)
DARKRED = (176, 14, 14)
BG = (255, 255, 255, 255)


def _canvas():
    return Image.new("RGBA", (W, H), BG)


def _atom(d, cx, cy, sym, col, rr=46, ring=None, e_ring=0, ring_col=None, alpha=255):
    """Yadro (doira + belgisi) va tashqi qavat halqasi."""
    if ring:
        d.ellipse((cx - ring, cy - ring, cx + ring, cy + ring), outline=(ring_col or col) + (150,), width=3)
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=col + (alpha,))
    text(d, (cx, cy - 18), sym, 34, (255, 255, 255), "sans_b", center=True)


def _ering(cx, cy, r, k, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * i / 8), cy + r * math.sin(rot + 2 * math.pi * i / 8)) for i in range(k)]


def _dot(d, x, y, col=BLUE, r=8):
    d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,), outline=(255, 255, 255, 255), width=2)


def _ionic(u):
    fr = _canvas()
    d = ImageDraw.Draw(fr, "RGBA")
    R = 118
    t_xfer = _ease((u - 0.25) / 0.25)
    t_join = _ease((u - 0.62) / 0.3)
    xn = 330 + (520 - 330) * t_join
    xc = 950 + (760 - 950) * t_join
    y = 470
    ionic = u > 0.5
    _atom(d, xn, y, "Na⁺" if ionic else "Na", NA if not ionic else (232, 92, 60), ring=None if ionic else R)
    _atom(d, xc, y, "Cl⁻" if ionic else "Cl", CL, ring=R)
    # Cl halqasi: 7 elektron, 8-chisi Na dan keladi
    pos = _ering(xc, y, R, 8, -math.pi / 2)
    for i in range(7):
        _dot(d, pos[i + 1][0], pos[i + 1][1])
    na_e = (xn + R * 0.0, y - R)
    tgt = pos[0]
    ex = na_e[0] + (tgt[0] - na_e[0]) * t_xfer
    ey = na_e[1] + (tgt[1] - na_e[1]) * t_xfer - math.sin(t_xfer * math.pi) * 90
    _dot(d, ex, ey, RED if t_xfer in (0.0, 1.0) else RED)
    if ionic:
        text(d, (xn, y + 80), "+", 44, RED, "sans_b", center=True)
        text(d, (xc, y + 80), "−", 44, BLUE, "sans_b", center=True)
    if t_join > 0.95:
        d.line([(xn + 56, y), (xc - 56, y)], fill=PINK + (255,), width=0)
        text(d, ((xn + xc) // 2, y - 150), "tortishish", 26, PINK, "sans_b", center=True)
        d.line([(xn + 60, y - 100), (xc - 60, y - 100)], fill=PINK + (255,), width=4)
        d.polygon([(xn + 60, y - 100), (xn + 80, y - 110), (xn + 80, y - 90)], fill=PINK + (255,))
        d.polygon([(xc - 60, y - 100), (xc - 80, y - 110), (xc - 80, y - 90)], fill=PINK + (255,))
    return fr


def _covalent(u):
    fr = _canvas()
    d = ImageDraw.Draw(fr, "RGBA")
    t = _ease((u - 0.2) / 0.4)
    x1 = 330 + (545) * 0 + (560 - 330) * t - 0
    x2 = 950 + (720 - 950) * t
    y = 470
    r = 100
    for x, col in ((x1, HC), (x2, HC)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (40,), outline=col + (200,), width=4)
        d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=col + (255,))
        text(d, (x, y - 14), "H", 26, (255, 255, 255), "sans_b", center=True)
    if t < 0.98:
        _dot(d, x1 + 62, y - 6)
        _dot(d, x2 - 62, y + 6, RED)
    else:
        a = u * 14
        for k, c in ((0, BLUE), (math.pi, RED)):
            ex = (x1 + x2) / 2 + 36 * math.cos(a + k)
            ey = y + 52 * math.sin(a + k)
            _dot(d, ex, ey, c)
        d.line([(x1 + 40, y - 130), (x2 - 40, y - 130)], fill=PINK + (255,), width=0)
        text(d, ((x1 + x2) // 2, y - 175), "umumiy elektron juft", 26, PINK, "sans_b", center=True)
    return fr


def _cover(u):
    fr = _canvas()
    d = ImageDraw.Draw(fr, "RGBA")
    for i, (cx, cy, c, rr) in enumerate(((220, 560, NA, 70), (1020, 540, CL, 90), (640, 650, HC, 50), (1130, 190, PURPLE, 56), (150, 190, PINK, 60))):
        bob = math.sin(u * 8 + i) * 10
        d.ellipse((cx - rr, cy - rr + bob, cx + rr, cy + rr + bob), fill=c + (70,), outline=c + (230,), width=5)
    return fr


def s_cover():
    im = new()
    d = ImageDraw.Draw(im)
    rich(d, 0, 0, "", 10, INK, "sans_b", draw=False)
    cx = W // 2
    text(d, (cx, 230), "KIMYOVIY", 84, PINK, "title", center=True)
    text(d, (cx, 330), "BOG'LANISH", 84, PINK, "title", center=True)
    d.line([(cx - 360, 440), (cx + 360, 440)], fill=PINK, width=5)
    im2 = new()
    d = ImageDraw.Draw(im2)
    text(d, (cx, 470), "Atomlar nega bir-biriga birikadi?", 36, BLUE, "sans_b", center=True)
    return AnimSlide([(im, 0.0), (im2, 0.5)], dur=8.0, hold=1.0, draw=_cover,
                     say="Bugun kimyoviy bog'lanishni o'rganamiz. Atomlar nega bir-biriga birikadi va ular qanday usullar bilan bog'lanadi?")


def s_ionic():
    L = []
    im = new()
    d = ImageDraw.Draw(im)
    title(d, "1. IONLI BOG'LANISH")
    L.append((im, 0.0))
    im = new()
    d = ImageDraw.Draw(im)
    text(d, (60, 120), "Metall + metallmas: elektron o'tadi", 30, BLUE, "sans_b")
    L.append((im, 0.12))
    im = new()
    d = ImageDraw.Draw(im)
    rich(d, 60, 180, "Na  +  Cl  →  Na^+  +  Cl^−", 38, INK, "sans_b")
    L.append((im, 0.62))
    im = new()
    d = ImageDraw.Draw(im)
    box(d, (60, 250, 760, 320), ORANGE, fill=(255, 250, 236))
    rich(d, 80, 262, "Na^+Cl^−  —  natriy xlorid (osh tuzi)", 30, INK, "sans_b")
    L.append((im, 0.88))
    return AnimSlide(L, dur=20.0, draw=_ionic,
                     say="Birinchi tur: ionli bog'lanish. U metall va metallmas orasida hosil bo'ladi. Natriy tashqi qavatida bitta elektron bor. Xlorda esa yetti elektron bor, va unga bitta elektron yetishmaydi. Natriy o'z elektronini xlorga beradi. Natriy musbat ionga, xlor manfiy ionga aylanadi. Qarama-qarshi zaryadli ionlar bir-biriga tortiladi va natriy xlorid hosil bo'ladi.")


def s_cov():
    L = []
    im = new()
    d = ImageDraw.Draw(im)
    title(d, "2. KOVALENT BOG'LANISH")
    L.append((im, 0.0))
    im = new()
    d = ImageDraw.Draw(im)
    text(d, (60, 120), "Metallmas + metallmas: elektron juft umumlashadi", 30, BLUE, "sans_b")
    L.append((im, 0.12))
    im = new()
    d = ImageDraw.Draw(im)
    rich(d, 60, 180, "H  +  H  →  H–H  (H_2)", 38, INK, "sans_b")
    L.append((im, 0.65))
    return AnimSlide(L, dur=18.0, draw=_covalent,
                     say="Ikkinchi tur: kovalent bog'lanish. U ikkita metallmas atomi orasida hosil bo'ladi. Masalan, ikkita vodorod atomi. Har birida bittadan elektron bor. Atomlar bir-biriga yaqinlashadi va elektronlarini umumlashtiradi. Hosil bo'lgan umumiy elektron juft ikkala yadroni ushlab turadi. Shunday qilib vodorod molekulasi hosil bo'ladi.")


def s_summary():
    im = new()
    d = ImageDraw.Draw(im)
    title(d, "XULOSA", size=52)
    cols = (("IONLI", ORANGE, "metall + metallmas", "elektron O'TADI", "NaCl"),
            ("KOVALENT", HC, "metallmas + metallmas", "elektron UMUMLASHADI", "H_2, Cl_2, H_2O"))
    L = [(im, 1.0)]
    for i, (a, c, b, e, ex) in enumerate(cols):
        im = new()
        d = ImageDraw.Draw(im)
        x = 70 + i * 600
        box(d, (x, 170, x + 540, 560), c, width=5)
        text(d, (x + 30, 196), a, 44, c, "title")
        text(d, (x + 30, 290), b, 28, INK, "sans_b")
        text(d, (x + 30, 350), e, 28, c, "sans_b")
        text(d, (x + 30, 440), "Masalan:", 24, GRAY, "sans")
        rich(d, x + 30, 480, ex, 36, INK, "sans_b")
        L.append((im, 2.6))
    return WbSlide(L, hold=2.0, say="Xulosa. Ionli bog'lanishda elektron bir atomdan boshqasiga o'tadi, masalan, natriy xloridda. Kovalent bog'lanishda esa elektronlar umumlashadi, masalan, vodorod, xlor va suv molekulalarida.")


def build_slides(data):
    return [s_cover(), s_ionic(), s_cov(), s_summary()]
