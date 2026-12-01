"""Cognito uslubi: oq fon, rasmli laboratoriya chizmalari, rangli bosh harfli yozuvlar, kulrang o'qlar.

Qadamda ixtiyoriy "diagram" maydoni (chap -> o'ng qatorda):
  {"icon": "atom|beaker|flask|tube|drop|salt|box|none", "text": "Mg", "label": "magniy 24 g",
   "color": "orange|blue|pink|green|gray", "op": "÷ 62"}   # op: shu elementdan keyingi o'q ustidagi yozuv, "+" yoki "="
"lines" -> pushti ramkali tushuntirish qutisida (equation/result/note).
"""
import math
import os
import re

from PIL import Image, ImageDraw, ImageFont

import render as R
from render import H, W, Slide, fix_text

S = 3  # supersampling
_FONTS = {}
K = 1.0  # ikonka masshtabi (diagrammadagi elementlar soniga qarab)
_HERE = os.path.dirname(os.path.abspath(__file__))
_FD = "/usr/share/fonts/truetype/dejavu/"
# CMU Serif Roman / Bold (loyiha ichida), yo'q belgilar (✓ ≈ ≠ ...) uchun DejaVu zaxira
_BOLD = os.path.join(_HERE, "assets", "fonts", "cmunbx.ttf")
_REG = os.path.join(_HERE, "assets", "fonts", "cmunrm.ttf")
_FB_BOLD = _FD + "DejaVuSans-Bold.ttf"
_FB_REG = _FD + "DejaVuSans.ttf"
FS = 1.16  # CMU belgilari kichikroq, shuning uchun biroz kattalashtiramiz

COL = {
    "orange": {"edge": (247, 167, 62), "fill": (253, 236, 196), "text": (238, 148, 36)},
    "blue": {"edge": (46, 111, 191), "fill": (176, 226, 255), "text": (38, 98, 178)},
    "callout": {"edge": (34, 64, 120), "fill": (225, 232, 245), "text": (34, 64, 120)},  # tushuntirish qutisi: to'q ko'k
    "green": {"edge": (92, 176, 84), "fill": (212, 240, 204), "text": (66, 148, 60)},
    "gray": {"edge": (150, 150, 150), "fill": (238, 238, 238), "text": (128, 128, 128)},
}
COL["pink"] = COL["blue"]  # pushti ishlatilmaydi: "pink" so'ralsa, ko'k chiqadi
GLASS = (160, 160, 160)
ARROW = (168, 168, 168)
DARK = (70, 70, 74)


def F(size, bold=True, fb=False):
    key = (int(size), bold, fb)
    if key not in _FONTS:
        if fb:
            _FONTS[key] = ImageFont.truetype(_FB_BOLD if bold else _FB_REG, int(size))
        else:
            _FONTS[key] = ImageFont.truetype(_BOLD if bold else _REG, int(round(size * FS)))
    return _FONTS[key]


# ---------------------------------------------------------------- matn (indekslar bilan)
_ELS = set(R.fix_text.__globals__.get("_ELEMENTS_KEYS", [])) or set(
    "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Ti Cr Mn Fe Co Ni Cu Zn Br Ag Sn I Ba W Pt Au Hg Pb U Se As Sr Rb Cs Me".split())
_TOK = re.compile(r"[A-Za-z0-9₀-₉⁰-⁹⁺⁻'’ʻ‘]+")


def _is_formula(tok):
    core = re.sub(r"[0-9₀-₉⁰-⁹⁺⁻()]", "", tok)
    if not core:
        return True
    parts = re.findall(r"[A-Z][a-z]?", core)
    return "".join(parts) == core and all(p in _ELS for p in parts)


def caps(text):
    """So'zlarni bosh harfga o'tkazadi; kimyoviy formulalar (Mg, NO₃⁻, Fe2) va w(...) kabi belgilar o'zgarmaydi."""
    def rep(m):
        tok = m.group(0)
        nxt = text[m.end(): m.end() + 1]
        if nxt == "(" and len(tok) <= 2:      # w(...), m(...), n(...) belgilari
            return tok
        if _is_formula(tok) and any(c.isupper() or c.isdigit() or c in "₀₁₂₃₄₅₆₇₈₉⁺⁻" for c in tok):
            return tok
        return tok.upper()

    return _TOK.sub(rep, text)


def rt_width(text, size, bold=True, tracking=0):
    w = 0
    for chunk, mode, fb in R.to_runs(text):
        sz = size if mode == "n" else max(int(size * 0.66), 8)
        w += F(sz, bold, fb).getlength(chunk) + tracking * len(chunk)
    return w


def rt_draw(d, x, top, text, size, fill, bold=True, tracking=0):
    asc = F(size, bold).getmetrics()[0]
    base = top + asc
    for chunk, mode, fb in R.to_runs(text):
        sz = size if mode == "n" else max(int(size * 0.66), 8)
        dy = 0 if mode == "n" else (int(size * 0.18) if mode == "sub" else -int(size * 0.36))
        f = F(sz, bold, fb)
        if tracking:
            for ch in chunk:
                d.text((x, base + dy), ch, font=f, fill=fill, anchor="ls")
                x += f.getlength(ch) + tracking
        else:
            d.text((x, base + dy), chunk, font=f, fill=fill, anchor="ls")
            x += f.getlength(chunk)
    return x


def wrap_rt(text, size, maxw, bold=True, tracking=0):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if rt_width(t, size, bold, tracking) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def text_block(img, cx, top, text, size, fill, maxw, bold=True, tracking=1.2, to_caps=True, line_gap=1.25):
    """Matnni markazda yozadi, balandlikni qaytaradi."""
    d = ImageDraw.Draw(img)
    text = fix_text(text)
    if to_caps:
        text = caps(text)
    lines = wrap_rt(text, size, maxw, bold, tracking)
    lh = int(size * line_gap)
    for i, ln in enumerate(lines):
        w = rt_width(ln, size, bold, tracking)
        rt_draw(d, cx - w / 2, top + i * lh, ln, size, fill, bold, tracking)
    return lh * len(lines)


# ---------------------------------------------------------------- belgilar (ikonkalar)
def _canvas(w, h):
    return Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))


def _down(img, w, h):
    return img.resize((max(int(w * K), 1), max(int(h * K), 1)), Image.LANCZOS)


def _s(v):
    return int(round(v * S))


def icon_atom(sym, color):
    c = COL[color]
    im = _canvas(130, 130)
    d = ImageDraw.Draw(im)
    d.ellipse((_s(6), _s(6), _s(124), _s(124)), fill=c["fill"], outline=c["edge"], width=_s(6))
    d.ellipse((_s(22), _s(18), _s(52), _s(44)), fill=(255, 255, 255, 120))
    sym = fix_text(sym)
    size = 52 if len(sym) <= 2 else (38 if len(sym) <= 4 else 28)
    w = rt_width(sym, size * S)
    rt_draw(d, _s(65) - w / 2, _s(65) - F(size * S).getmetrics()[0] * 0.62, sym, size * S, c["text"])
    return _down(im, 130, 130)


def icon_beaker(color):
    c = COL[color]
    im = _canvas(140, 170)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((_s(26), _s(72), _s(114), _s(146)), _s(16), fill=c["fill"])
    d.rectangle((_s(26), _s(72), _s(114), _s(100)), fill=c["fill"])
    d.line((_s(26), _s(72), _s(114), _s(72)), fill=c["edge"], width=_s(4))
    for bx, by, r in ((52, 112, 6), (78, 96, 5), (94, 126, 7), (64, 132, 4)):
        d.ellipse((_s(bx - r), _s(by - r), _s(bx + r), _s(by + r)), outline=(255, 255, 255, 230), width=_s(3))
    w = _s(6)
    d.line((_s(20), _s(10), _s(20), _s(132)), fill=GLASS, width=w)
    d.line((_s(120), _s(10), _s(120), _s(132)), fill=GLASS, width=w)
    d.arc((_s(20), _s(122), _s(56), _s(158)), 90, 180, fill=GLASS, width=w)
    d.arc((_s(84), _s(122), _s(120), _s(158)), 0, 90, fill=GLASS, width=w)
    d.line((_s(38), _s(158), _s(102), _s(158)), fill=GLASS, width=w)
    d.line((_s(10), _s(10), _s(30), _s(10)), fill=GLASS, width=w)
    d.line((_s(110), _s(10), _s(130), _s(10)), fill=GLASS, width=w)
    return _down(im, 140, 170)


def icon_flask(color):
    c = COL[color]
    im = _canvas(140, 170)
    d = ImageDraw.Draw(im)

    def xl(y):
        return 52 - 38 * (y - 60) / 90

    def xr(y):
        return 88 + 38 * (y - 60) / 90

    liquid = [(xl(104), 104), (xr(104), 104), (xr(150), 150), (xl(150), 150)]
    d.polygon([(_s(x), _s(y)) for x, y in liquid], fill=c["fill"])
    d.line((_s(xl(104)), _s(104), _s(xr(104)), _s(104)), fill=c["edge"], width=_s(4))
    for bx, by, r in ((62, 126, 5), (82, 118, 4), (74, 138, 6), (96, 138, 4)):
        d.ellipse((_s(bx - r), _s(by - r), _s(bx + r), _s(by + r)), outline=(255, 255, 255, 230), width=_s(3))
    w = _s(6)
    d.line((_s(52), _s(10), _s(52), _s(60)), fill=GLASS, width=w)
    d.line((_s(88), _s(10), _s(88), _s(60)), fill=GLASS, width=w)
    d.line((_s(52), _s(60), _s(16), _s(146)), fill=GLASS, width=w)
    d.line((_s(88), _s(60), _s(124), _s(146)), fill=GLASS, width=w)
    d.line((_s(26), _s(156), _s(114), _s(156)), fill=GLASS, width=w)
    d.line((_s(16), _s(146), _s(26), _s(156)), fill=GLASS, width=w)
    d.line((_s(124), _s(146), _s(114), _s(156)), fill=GLASS, width=w)
    d.line((_s(42), _s(10), _s(98), _s(10)), fill=GLASS, width=w)
    return _down(im, 140, 170)


def icon_tube(color):
    c = COL[color]
    im = _canvas(70, 170)
    d = ImageDraw.Draw(im)
    d.rectangle((_s(11), _s(80), _s(51), _s(140)), fill=c["fill"])
    d.ellipse((_s(11), _s(122), _s(51), _s(162)), fill=c["fill"])
    d.line((_s(11), _s(80), _s(51), _s(80)), fill=c["edge"], width=_s(4))
    w = _s(6)
    d.line((_s(8), _s(10), _s(8), _s(140)), fill=GLASS, width=w)
    d.line((_s(54), _s(10), _s(54), _s(140)), fill=GLASS, width=w)
    d.arc((_s(8), _s(122), _s(54), _s(168)), 0, 180, fill=GLASS, width=w)
    d.line((_s(0), _s(10), _s(16), _s(10)), fill=GLASS, width=w)
    d.line((_s(46), _s(10), _s(62), _s(10)), fill=GLASS, width=w)
    return _down(im, 70, 170)


def icon_drop(color):
    c = COL[color]
    im = _canvas(90, 120)
    d = ImageDraw.Draw(im)
    for grow, fill in ((6, c["edge"]), (0, c["fill"])):
        d.polygon([(_s(45), _s(6 - grow)), (_s(45 - 30 - grow), _s(70)), (_s(45 + 30 + grow), _s(70))], fill=fill)
        d.ellipse((_s(45 - 33 - grow), _s(54 - grow), _s(45 + 33 + grow), _s(54 + 66 + grow)), fill=fill)
    d.ellipse((_s(28), _s(66), _s(40), _s(86)), fill=(255, 255, 255, 170))
    return _down(im, 90, 120)


def icon_salt(color):
    c = COL[color]
    im = _canvas(150, 120)
    d = ImageDraw.Draw(im)
    pts = [(75, 96), (48, 98), (102, 98), (24, 100), (126, 100), (62, 74), (88, 74), (75, 52), (40, 80), (110, 80)]
    for x, y in pts:
        r = 17
        poly = [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]
        d.polygon([(_s(px), _s(py)) for px, py in poly], fill=c["fill"], outline=c["edge"], width=_s(4))
    return _down(im, 150, 120)


def icon_box(text, color, size=44):
    c = COL[color]
    text = fix_text(text)
    w = int(rt_width(text, size) + 64)
    w = max(w, 130)
    h = 104
    im = _canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((_s(4), _s(4), _s(w - 4), _s(h - 4)), _s(22), fill=c["fill"], outline=c["edge"], width=_s(6))
    tw = rt_width(text, size * S)
    rt_draw(d, _s(w) / 2 - tw / 2, _s(h) / 2 - F(size * S).getmetrics()[0] * 0.62, text, size * S, c["text"])
    return _down(im, w, h)


def make_icon(node):
    kind = node.get("icon", "box")
    color = node.get("color", "orange") if node.get("color", "orange") in COL else "orange"
    text = node.get("text", "")
    if kind == "atom":
        return icon_atom(text, color)
    if kind == "beaker":
        return icon_beaker(color)
    if kind == "flask":
        return icon_flask(color)
    if kind == "tube":
        return icon_tube(color)
    if kind == "drop":
        return icon_drop(color if node.get("color") else "blue")
    if kind == "salt":
        return icon_salt(color if node.get("color") else "blue")
    if kind == "none":
        return None
    return icon_box(text, color)


def draw_arrow(img, x1, x2, y, op=""):
    s = S
    ln = Image.new("RGBA", ((x2 - x1 + 30) * s, 60 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ln)
    cy = 30 * s
    d.line((8 * s, cy, (x2 - x1 + 4) * s, cy), fill=ARROW, width=4 * s)
    tip = (x2 - x1 + 8) * s
    d.line((tip - 20 * s, cy - 14 * s, tip, cy), fill=ARROW, width=4 * s)
    d.line((tip - 20 * s, cy + 14 * s, tip, cy), fill=ARROW, width=4 * s)
    ln = ln.resize((x2 - x1 + 30, 60), Image.LANCZOS)
    img.alpha_composite(ln, (x1 - 8, y - 30))
    if op:
        d2 = ImageDraw.Draw(img)
        op = caps(fix_text(op))
        size = 21
        while rt_width(op, size, True, 1) > (x2 - x1) + 20 and size > 14:
            size -= 1
        w = rt_width(op, size, True, 1)
        rt_draw(d2, (x1 + x2) / 2 - w / 2, y - 18 - F(size).getmetrics()[0], op, size, (150, 150, 150), True, 1)


def draw_sign(img, cx, y, sign):
    d = ImageDraw.Draw(img)
    if sign == "+":
        d.line((cx - 16, y, cx + 16, y), fill=ARROW, width=5)
        d.line((cx, y - 16, cx, y + 16), fill=ARROW, width=5)
    elif sign in ("−", "-"):
        d.line((cx - 16, y, cx + 16, y), fill=ARROW, width=5)
    else:  # "="
        d.line((cx - 16, y - 8, cx + 16, y - 8), fill=ARROW, width=5)
        d.line((cx - 16, y + 8, cx + 16, y + 8), fill=ARROW, width=5)


# ---------------------------------------------------------------- slayd tarkibi
def base_frame(title, teachers, atoms=None):
    im = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    if title:
        d = ImageDraw.Draw(im)
        t = caps(fix_text(title))
        size = 40
        while rt_width(t, size, True, 3) > W - 330 and size > 24:
            size -= 2
        tw = rt_width(t, size, True, 3)
        x0 = (W - tw) / 2
        rt_draw(d, x0, 30, t, size, COL["orange"]["text"], True, 3)
        # sarlavha yonidagi juft doiralar
        c = COL["orange"]
        for base_x in (x0 - 100, x0 + tw + 22):
            for k in range(2):
                cx, cy = base_x + 24 + k * 32, 30 + size * 0.6
                d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=c["fill"], outline=c["edge"], width=3)
                if atoms:
                    sw = rt_width(atoms, 20)
                    rt_draw(d, cx - sw / 2, cy - 12, atoms, 20, c["text"])
    if teachers:
        d = ImageDraw.Draw(im)
        txt = ("Ustoz: " if len(teachers) == 1 else "Ustozlar: ") + ", ".join(teachers)
        w = rt_width(txt, 19, False)
        rt_draw(d, W - 36 - w, H - 38, txt, 19, (170, 170, 170), False)
    return im


def diagram_layers(nodes, yc=310, kscale=1.0):
    """Har bir element (o'q/belgi + ikonka + yozuv) alohida qatlam. Qatlamlar to'liq kadr o'lchamida."""
    global K
    n = len(nodes)
    K = (1.45 if n <= 3 else (1.15 if n == 4 else 0.95)) * kscale
    while True:  # ikonkalar va ular orasidagi o'qlar kenglikka sig'ishi kerak
        icons = [make_icon(nd) for nd in nodes]
        need = sum(ic.width for ic in icons if ic is not None) + 150 * (n - 1)
        if need <= W - 110 or K <= 0.55:
            break
        K *= 0.92
    lab_size = 28 if n <= 3 else (25 if n == 4 else 22)
    widths = [ic.width if ic is not None else 130 for ic in icons]
    gap = min(240, (W - 120 - sum(widths)) / (n - 1)) if n > 1 else 0
    x = (W - (sum(widths) + gap * max(n - 1, 0))) / 2
    centers = []
    for w_ in widths:
        centers.append(int(x + w_ / 2))
        x += w_ + gap
    cell = int(max(widths) + gap * 0.6)
    layers = []
    for i, nd in enumerate(nodes):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ic = icons[i]
        cx = centers[i]
        if ic is not None:
            lay.alpha_composite(ic, (cx - ic.width // 2, yc - ic.height // 2))
        color = nd.get("color", "orange") if nd.get("color", "orange") in COL else "orange"
        if nd.get("label"):
            top = yc + (ic.height // 2 if ic is not None else 0) + 22
            text_block(lay, cx, top, nd["label"], lab_size, COL[color]["text"], int(min(max(widths[i] + gap - 30, 150), 2 * (min(cx, W - cx) - 18))))
        if i > 0:
            prev = nodes[i - 1]
            op = prev.get("op", "")
            pic = icons[i - 1]
            left = centers[i - 1] + (pic.width // 2 if pic is not None else 0)
            right = cx - (ic.width // 2 if ic is not None else 0)
            if op in ("→", "->", "=>"):
                op = ""
            if op in ("+", "=", "−", "-"):
                draw_sign(lay, (left + right) // 2, yc, op)
            else:
                x1, x2 = left + 16, right - 20
                if x2 - x1 > 30:
                    draw_arrow(lay, x1, x2, yc, op)
        layers.append(lay)
    return layers


def callout_layer(lines, y_top, maxw=1000):
    """Pushti ramkali tushuntirish qutisi."""
    pink = COL["callout"]
    rows = []
    for ln in lines:
        style = ln.get("style", "note")
        text = fix_text(ln.get("text", ""))
        if style == "equation":
            rows.append((text, 38, DARK, False, False))
        elif style == "result":
            rows.append((text, 42, pink["text"], True, False))
        elif style in ("badge", "box"):
            rows.append((text, 36, COL["blue"]["text"], True, False))
        else:
            rows.append((text, 28, pink["text"], True, True))
    total, prepared = 0, []
    for text, size, fill, bold, cp in rows:
        t = caps(text) if cp else text
        wl = wrap_rt(t, size, maxw - 60, bold, 1.0 if cp else 0)
        h = int(size * 1.3) * len(wl)
        prepared.append((wl, size, fill, bold, cp, h))
        total += h + 12
    bh = total + 30
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    widths = [max(rt_width(l, s, b, 1.0 if c else 0) for l in wl) for wl, s, _f, b, c, _h in prepared]
    bw = int(min(max(max(widths) + 90, 520), W - 100))
    x0 = (W - bw) // 2
    d.rectangle((x0, y_top, x0 + bw, y_top + bh), outline=pink["edge"], width=5)
    y = y_top + 20
    for wl, size, fill, bold, cp, h in prepared:
        for l in wl:
            w = rt_width(l, size, bold, 1.0 if cp else 0)
            rt_draw(d, W / 2 - w / 2, y, l, size, fill, bold, 1.0 if cp else 0)
            y += int(size * 1.3)
        y += 12
    return lay, bh


def _flow_to_nodes(flow):
    nodes = []
    for i, f in enumerate(flow):
        color = "blue" if i == 0 else ("green" if i == len(flow) - 1 else "orange")
        nodes.append({"icon": "box", "text": f.get("text", ""), "color": color, "op": f.get("op", "")})
    return nodes


def _reveal(text):
    return R.reading_time(fix_text(text or ""), 0.8, 0.02)


def build_slides(data):
    teachers = R.teachers_for(data.get("subject"))
    atoms = data.get("title_atoms")
    slides = []
    for st in data.get("steps", []):
        base = base_frame(fix_text(st.get("title", "")), teachers, atoms)
        nodes = st.get("diagram") or (_flow_to_nodes(st["flow"]) if st.get("flow") else None)
        items, reveals = [], []
        lines = st.get("lines", [])
        if nodes:
            tall = len(lines) >= 3
            for lay in diagram_layers(nodes, 270 if tall else 310, 0.82 if tall else 1.0):
                items.append((lay, 0))
                reveals.append(1.2)
            if lines:
                _dry, bh0 = callout_layer(lines, 0)
                lay, _bh = callout_layer(lines, min(505, 680 - bh0))
                items.append((lay, 0))
                reveals.append(max(1.4, sum(_reveal(l.get("text")) for l in lines) * 0.6))
        elif lines:
            lay, _bh = callout_layer(lines, 210)
            items.append((lay, 0))
            reveals.append(max(1.6, sum(_reveal(l.get("text")) for l in lines)))
        slides.append(Slide(base, items, None, None, hold=1.0, reveal=reveals, say=st.get("narration")))

    answers = data.get("answers") or []
    if answers:
        base = base_frame("Javob", teachers, atoms)
        items, reveals, y = [], [], 190
        for a in answers[:4]:
            lines = [{"text": a.get("label", ""), "style": "note"}, {"text": a.get("value", ""), "style": "result"}]
            lay, bh = callout_layer(lines, y)
            items.append((lay, 0))
            reveals.append(1.3)
            y += bh + 30
        slides.append(Slide(base, items, None, None, hold=2.2, reveal=reveals,
                            say=data.get("answers_narration") if os.getenv("VOICE_SUMMARY", "1") == "1" else None))
    return slides
