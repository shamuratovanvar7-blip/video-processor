"""Cognito uslubi: oq fon, rasmli laboratoriya chizmalari, QO'LYOZMA shrift, yozuvlar harf-harf terilib chiqadi.

Qadamda ixtiyoriy "diagram" maydoni (chap -> o'ng qatorda):
  {"icon": "atom|beaker|flask|tube|drop|salt|box|none", "text": "Mg", "label": "magniy 24 g",
   "color": "orange|blue|green|gray", "op": "÷ 62"}   # op: shu elementdan keyingi o'q ustidagi yozuv, "+", "=", "−"
"lines" -> tushuntirish qutisida (equation/result/note).

Sozlamalar (muhit o'zgaruvchilari):
  FONT_STYLE = hand (sukut, qo'lyozma) | cmu (kitob shrifti, bosh harfli yorliqlar)
  TYPING = 1 (sukut, harf-harf terish) | 0 (yozuv birdan paydo bo'ladi)
  TYPE_CPS = 24 (terish tezligi, belgi/soniya)
"""
import os
import re

from PIL import Image, ImageDraw, ImageFont

import render as R
from render import H, W, Slide, fix_text

S = 3  # supersampling (ikonkalar uchun)
K = 1.0  # ikonka masshtabi

_HERE = os.path.dirname(os.path.abspath(__file__))
_AF = os.path.join(_HERE, "assets", "fonts")
_FD = "/usr/share/fonts/truetype/dejavu/"
STYLE = os.getenv("FONT_STYLE", "hand").lower()
TYPING = os.getenv("TYPING", "1") == "1"
CPS = float(os.getenv("TYPE_CPS", "30"))

HAND_R = os.path.join(_AF, "PlaywriteHR-Regular.ttf")  # Playwrite HR Lijeva (ulangan o'quv kursivi), siz tanlagan 6-variant
HAND_B = os.path.join(_AF, "PlaywriteHR-Bold.ttf")
HAND = HAND_R
CMU_R, CMU_B = os.path.join(_AF, "cmunrm.ttf"), os.path.join(_AF, "cmunbx.ttf")
DJ_R, DJ_B = _FD + "DejaVuSans.ttf", _FD + "DejaVuSans-Bold.ttf"
TNR_R = os.path.join(_AF, "EduFormula-Regular.ttf")  # formulalar uchun: ulanmagan aniq qo'lyozma (Edu NSW)
TNR_B = os.path.join(_AF, "EduFormula-Bold.ttf")
_SCALE = {HAND_R: 0.88, HAND_B: 0.88, TNR_R: 0.98, TNR_B: 0.98, CMU_R: 1.16, CMU_B: 1.16, DJ_R: 1.0, DJ_B: 1.0}

COL = {
    "orange": {"edge": (247, 167, 62), "fill": (253, 236, 196), "text": (232, 138, 28)},
    "blue": {"edge": (46, 111, 191), "fill": (176, 226, 255), "text": (34, 92, 176)},
    "green": {"edge": (92, 176, 84), "fill": (212, 240, 204), "text": (58, 140, 52)},
    "gray": {"edge": (150, 150, 150), "fill": (238, 238, 238), "text": (120, 120, 120)},
    "callout": {"edge": (34, 64, 120), "fill": (225, 232, 245), "text": (34, 64, 120)},
}
COL["pink"] = COL["blue"]  # pushti ishlatilmaydi
GLASS = (160, 160, 160)
ARROW = (168, 168, 168)
DARK = (60, 60, 66)


# ---------------------------------------------------------------- shriftlar
_FONTS, _CMAPS = {}, {}


def _font(path, size):
    key = (path, int(size))
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, max(int(round(size * _SCALE.get(path, 1.0))), 6))
    return _FONTS[key]


def _cmap(path):
    if path not in _CMAPS:
        try:
            from fontTools.ttLib import TTFont
            _CMAPS[path] = set(TTFont(path, lazy=True).getBestCmap().keys())
        except Exception:  # noqa: BLE001
            _CMAPS[path] = None
    return _CMAPS[path]


def _chain(bold):
    main = (HAND_R, HAND_B) if STYLE == "hand" else (CMU_R, CMU_B)
    return [main[1] if bold else main[0], CMU_B if bold else CMU_R, DJ_B if bold else DJ_R]


def _pick(ch, bold):
    if ch == " ":
        return _chain(bold)[0]
    for p in _chain(bold):
        cm = _cmap(p)
        if cm is None or ord(ch) in cm:
            return p
    return _chain(bold)[-1]


def F(size, bold=True):
    """Asosiy shrift (metrika uchun)."""
    return _font(_chain(bold)[0], size)


def _print_chain(bold):
    # formulalar va raqamlar: qo'lyozma (Edu NSW, harflari ulanmagan va aniq); yo'q belgilar uchun zaxira CMU, DejaVu
    return [TNR_B if bold else TNR_R, CMU_B if bold else CMU_R, DJ_B if bold else DJ_R]


def _pick_in(ch, chain):
    for p in chain:
        cm = _cmap(p)
        if cm is None or ord(ch) in cm:
            return p
    return chain[-1]


def _is_print_token(tok):
    """Qo'lyozmada o'qilishi qiyin so'zlar: raqamlar, kimyoviy formulalar va o'zgaruvchilar (E, A, Mg, NO...)."""
    core = tok.strip("()[]{}.,:;=+-—−·/%<>")
    if not core:
        return False
    if any(c.isdigit() for c in core):
        return True
    letters = re.sub(r"[^A-Za-z]", "", core)
    if not letters or not any(c.isupper() for c in letters):
        return False
    parts = re.findall(r"[A-Z][a-z]?", letters)
    if "".join(parts) != letters:   # "Metall", "Javob" kabi oddiy so'zlar emas
        return False
    return all(p in _ELS or len(p) == 1 for p in parts)


def _segments(chunk, bold):
    out = []
    use_print = STYLE == "hand"
    for tok in re.split(r"(\s+)", chunk):
        if not tok:
            continue
        chain = _print_chain(bold) if (use_print and not tok.isspace() and _is_print_token(tok)) else None
        for ch in tok:
            p = _pick_in(ch, chain) if chain else _pick(ch, bold)
            if out and out[-1][1] == p:
                out[-1][0] += ch
            else:
                out.append([ch, p])
    return out


def hand_map(text):
    """Qo'lyozma shriftida yo'q belgilarni oddiy yozuvga almashtiradi."""
    text = re.sub(r"[ʻ’‘ʼ`´]", "'", text)
    if STYLE == "hand":
        text = text.replace("→", "->")  # Kalam'da "→" yo'q; "—", "−", "×", "÷" bor
    return text


# ---------------------------------------------------------------- matn (indekslar bilan)
_ELS = set("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Ti Cr Mn Fe Co Ni Cu Zn Br Ag Sn I Ba W Pt Au Hg Pb U Se As Sr Rb Cs Me".split())
_TOK = re.compile(r"[A-Za-z0-9₀-₉⁰-⁹⁺⁻'’ʻ‘]+")


def _is_formula(tok):
    core = re.sub(r"[0-9₀-₉⁰-⁹⁺⁻()]", "", tok)
    if not core:
        return True
    parts = re.findall(r"[A-Z][a-z]?", core)
    return "".join(parts) == core and all(p in _ELS for p in parts)


def caps(text):
    """So'zlarni bosh harfga o'tkazadi; kimyoviy formulalar va w(...) kabi belgilar o'zgarmaydi."""
    def rep(m):
        tok = m.group(0)
        nxt = text[m.end(): m.end() + 1]
        if nxt == "(" and len(tok) <= 2:
            return tok
        if _is_formula(tok) and any(c.isupper() or c.isdigit() or c in "₀₁₂₃₄₅₆₇₈₉⁺⁻" for c in tok):
            return tok
        return tok.upper()

    return _TOK.sub(rep, text)


def rt_width(text, size, bold=True, tracking=0):
    w = 0
    for chunk, mode, _fb in R.to_runs(text):
        sz = size if mode == "n" else max(int(size * 0.66), 8)
        for seg, path in _segments(chunk, bold):
            w += _font(path, sz).getlength(seg) + tracking * len(seg)
    return w


def _stroke(size, bold):
    """Playwrite'ning eng qalin varianti 400, shuning uchun sarlavha/atamalar qalinlashtiriladi."""
    if STYLE == "hand" and bold:
        return 1 if size < 56 else 2
    return 0


def rt_draw(d, x, top, text, size, fill, bold=True, tracking=0):
    asc = F(size, bold).getmetrics()[0]
    base = top + asc
    sw = _stroke(size, bold)
    for chunk, mode, _fb in R.to_runs(text):
        sz = size if mode == "n" else max(int(size * 0.66), 8)
        dy = 0 if mode == "n" else (int(size * 0.18) if mode == "sub" else -int(size * 0.36))
        for seg, path in _segments(chunk, bold):
            f = _font(path, sz)
            if tracking:
                for ch in seg:
                    d.text((x, base + dy), ch, font=f, fill=fill, anchor="ls", stroke_width=sw, stroke_fill=fill)
                    x += f.getlength(ch) + tracking
            else:
                d.text((x, base + dy), seg, font=f, fill=fill, anchor="ls", stroke_width=sw, stroke_fill=fill)
                x += f.getlength(seg)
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


def prep(text, to_caps):
    text = hand_map(fix_text(text))
    return caps(text) if (to_caps and STYLE != "hand") else text


class TypedText:
    """Markazlashtirilgan, bir necha qatorli matn; birinchi n ta belgisini chizadi (terish animatsiyasi)."""

    def __init__(self, cx, top, text, size, fill, maxw, bold=True, to_caps=True, vcenter=None, align="center"):
        track = 1.2 if (STYLE != "hand" and to_caps) else 0
        self.size, self.fill, self.bold, self.track = size, fill, bold, track
        self.lines = wrap_rt(prep(text, to_caps), size, maxw, bold, track)
        self.lh = int(size * 1.28)
        self.widths = [rt_width(l, size, bold, track) for l in self.lines]
        self.total = sum(len(l) for l in self.lines)
        if vcenter is not None:
            top = vcenter - self.lh * len(self.lines) / 2
        self.top = top
        self.plus = False
        self.x0 = [cx - w / 2 for w in self.widths] if align == "center" else [cx] * len(self.widths)
        pad = 14
        self.bx = int(min(self.x0) - pad)
        self.by = int(top - pad)
        self.bw = int(max(self.widths) + 2 * pad)
        self.bh = int(self.lh * len(self.lines) + 2 * pad)
        self.height = self.lh * len(self.lines)

    def layer(self, n=None, cursor=False):
        n = self.total if n is None else n
        im = Image.new("RGBA", (self.bw, self.bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        left, last = n, None
        for i, line in enumerate(self.lines):
            take = line[: max(min(left, len(line)), 0)]
            x = self.x0[i] - self.bx
            y = self.top + i * self.lh - self.by
            if take:
                x = rt_draw(d, x, y, take, self.size, self.fill, self.bold, self.track)
            if left > 0:
                last = (x, y)
            left -= len(line)
            if left <= 0:
                break
        if cursor and last and n < self.total:
            cx_, cy_ = last
            if self.plus:  # qalam uchi: kichik "+" belgisi (daftar uslubi)
                px, py = cx_ + 12, cy_ + self.lh * 0.55
                d.line((px - 9, py, px + 9, py), fill=(40, 40, 46), width=2)
                d.line((px, py - 9, px, py + 9), fill=(40, 40, 46), width=2)
            else:
                d.rectangle((cx_ + 3, cy_ + self.lh * 0.12, cx_ + 5, cy_ + self.lh * 0.92), fill=self.fill)
        return im

    def paste_on(self, canvas, n=None, cursor=False):
        lay = self.layer(n, cursor)
        canvas.paste(lay, (self.bx, self.by), lay)


# ---------------------------------------------------------------- belgilar (ikonkalar)
def _canvas(w, h):
    return Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))


def _down(img, w, h):
    return img.resize((max(int(w * K), 1), max(int(h * K), 1)), Image.LANCZOS)


def _s(v):
    return int(round(v * S))


def icon_atom(color):
    c = COL[color]
    im = _canvas(130, 130)
    d = ImageDraw.Draw(im)
    d.ellipse((_s(6), _s(6), _s(124), _s(124)), fill=c["fill"], outline=c["edge"], width=_s(6))
    d.ellipse((_s(22), _s(18), _s(52), _s(44)), fill=(255, 255, 255, 120))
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


BOX_SIZE = 46


def icon_box(text, color):
    c = COL[color]
    w = max(int(rt_width(prep(text, False), BOX_SIZE) + 64), 130)
    h = 104
    im = _canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((_s(4), _s(4), _s(w - 4), _s(h - 4)), _s(22), fill=c["fill"], outline=c["edge"], width=_s(6))
    return _down(im, w, h)


def make_icon(node):
    """Ikonka rasmi (ichidagi yozuvsiz) va ichidagi yozuv parametrlari."""
    kind = node.get("icon", "box")
    color = node.get("color", "orange") if node.get("color", "orange") in COL else "orange"
    text = node.get("text", "")
    if kind == "atom":
        sym = fix_text(text)
        size = 52 if len(sym) <= 2 else (38 if len(sym) <= 4 else 28)
        return icon_atom(color), (sym, size, color)
    if kind == "beaker":
        return icon_beaker(color), None
    if kind == "flask":
        return icon_flask(color), None
    if kind == "tube":
        return icon_tube(color), None
    if kind == "drop":
        return icon_drop(color if node.get("color") else "blue"), None
    if kind == "salt":
        return icon_salt(color if node.get("color") else "blue"), None
    if kind == "none":
        return None, None
    return icon_box(text, color), (fix_text(text), BOX_SIZE, color)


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
        op = prep(op, True)
        size = 26
        while rt_width(op, size, True) > (x2 - x1) + 24 and size > 15:
            size -= 1
        w = rt_width(op, size, True)
        rt_draw(d2, (x1 + x2) / 2 - w / 2, y - 14 - F(size).getmetrics()[0] - 6, op, size, (140, 140, 140), True)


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
class Act:
    """Slayd harakati: 'fade' (qatlam asta paydo bo'ladi) yoki 'type' (yozuv terilib chiqadi)."""

    def __init__(self, kind, layer=None, typed=None, dur=0.5, pause=0.0):
        self.kind, self.layer, self.typed, self.dur, self.pause = kind, layer, typed, dur, pause


def _tdur(n):
    return max(0.45, n / CPS) / max(R.SPEED, 0.1) if TYPING else 0.3


class CogSlide(Slide):
    def __init__(self, base, acts, hold=1.0, say=None):
        super().__init__(base, acts, None, None, hold=hold, reveal=[a.dur for a in acts], say=say)
        self.acts = acts

    def frames(self):
        cur = self.base.convert("RGB")
        fps = R.FPS
        for _ in range(int(0.35 * fps)):
            yield cur
        for k, a in enumerate(self.acts):
            dur = max(self.reveal[k] if k < len(self.reveal) else a.dur, 0.12)
            nfr = max(int(round(dur * fps)), 1)
            if a.kind == "fade":
                full = cur.copy()
                full.paste(a.layer, (0, 0), a.layer)
                for j in range(nfr):
                    yield Image.blend(cur, full, min((j + 1) / max(nfr * 0.6, 1), 1.0))
                cur = full
            else:
                t = a.typed
                for j in range(nfr):
                    n = t.total if not TYPING else int(round(t.total * (j + 1) / nfr))
                    f = cur.copy()
                    t.paste_on(f, n, cursor=TYPING and n < t.total)
                    yield f
                t.paste_on(cur)
            for _ in range(int(round(getattr(a, "pause", 0.0) * fps))):
                yield cur
        for _ in range(int(self.hold * fps)):
            yield cur


def base_frame(title, teachers):
    im = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    tt = None
    if title:
        size = 60 if STYLE == "hand" else 40
        t = prep(title, True)
        while rt_width(t, size, True, 0 if STYLE == "hand" else 3) > W - 330 and size > 26:
            size -= 2
        tt = TypedText(W / 2, 22, title, size, COL["orange"]["text"], W - 330, True, True)
        tw = max(tt.widths)
        x0 = (W - tw) / 2
        c = COL["orange"]
        cy = 22 + tt.lh * 0.52
        for base_x in (x0 - 100, x0 + tw + 22):
            for k in range(2):
                cx = base_x + 24 + k * 32
                d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=c["fill"], outline=c["edge"], width=3)
    if teachers:
        txt = ("Ustoz: " if len(teachers) == 1 else "Ustozlar: ") + ", ".join(teachers)
        w = rt_width(txt, 22, False)
        rt_draw(d, W - 36 - w, H - 42, txt, 22, (170, 170, 170), False)
    return im, tt


def diagram_acts(nodes, yc=310, kscale=1.0):
    """Har bir element: ikonka (+o'q/belgi) fade, ichidagi yozuv va tagidagi yorliq terilib chiqadi."""
    global K
    n = len(nodes)
    K = (1.45 if n <= 3 else (1.15 if n == 4 else 0.95)) * kscale
    while True:
        made = [make_icon(nd) for nd in nodes]
        icons = [m[0] for m in made]
        need = sum(ic.width for ic in icons if ic is not None) + 150 * (n - 1)
        if need <= W - 110 or K <= 0.55:
            break
        K *= 0.92
    lab_size = (40 if n <= 3 else (35 if n == 4 else 31)) if STYLE == "hand" else (28 if n <= 3 else (25 if n == 4 else 22))
    widths = [ic.width if ic is not None else 130 for ic in icons]
    gap = min(240, (W - 120 - sum(widths)) / (n - 1)) if n > 1 else 0
    x = (W - (sum(widths) + gap * max(n - 1, 0))) / 2
    centers = []
    for w_ in widths:
        centers.append(int(x + w_ / 2))
        x += w_ + gap
    acts = []
    bottom = yc + max((ic.height // 2 if ic is not None else 0) for ic in icons) + 10
    for i, nd in enumerate(nodes):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ic, inner = made[i]
        cx = centers[i]
        if ic is not None:
            lay.alpha_composite(ic, (cx - ic.width // 2, yc - ic.height // 2))
        if i > 0:
            op = nodes[i - 1].get("op", "")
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
        acts.append(Act("fade", layer=lay, dur=0.4))
        color = nd.get("color", "orange") if nd.get("color", "orange") in COL else "orange"
        if inner:
            txt, size, ccolor = inner
            tt = TypedText(cx, 0, txt, size * K, COL[ccolor]["text"], 600, True, False, vcenter=yc + (2 if STYLE == "hand" else 0))
            acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
        if nd.get("label"):
            top = yc + (ic.height // 2 if ic is not None else 0) + 20
            mw = int(min(max(widths[i] + gap - 30, 150), 2 * (min(cx, W - cx) - 18)))
            tt = TypedText(cx, top, nd["label"], lab_size, COL[color]["text"], mw, True, True)
            acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
            bottom = max(bottom, top + tt.height)
    return acts, bottom


def callout_acts(lines, y_top, maxw=1000):
    """Tushuntirish qutisi: ramka fade, ichidagi qatorlar birin-ketin terilib chiqadi. (acts, quti balandligi)"""
    co = COL["callout"]
    hand = STYLE == "hand"
    rows = []
    for ln in lines:
        style = ln.get("style", "note")
        text = ln.get("text", "")
        if style == "equation":
            rows.append((text, 46 if hand else 38, DARK, False, False))
        elif style == "result":
            rows.append((text, 48 if hand else 42, co["text"], True, False))
        elif style in ("badge", "box"):
            rows.append((text, 42 if hand else 36, COL["blue"]["text"], True, False))
        else:
            rows.append((text, 38 if hand else 28, co["text"], True, True))
    gap = 10
    probes = []
    for text, size, fill, bold, cp in rows:
        probes.append(TypedText(W / 2, 0, text, size, fill, maxw - 60, bold, cp))
    inner_h = sum(p.height for p in probes) + gap * (len(probes) - 1)
    bh = inner_h + 36
    bw = int(min(max(max(max(p.widths) for p in probes) + 90, 520), W - 100))
    x0 = (W - bw) // 2
    box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(box).rectangle((x0, y_top, x0 + bw, y_top + bh), outline=co["edge"], width=5)
    acts = [Act("fade", layer=box, dur=0.3)]
    y = y_top + 18
    for (text, size, fill, bold, cp) in rows:
        tt = TypedText(W / 2, y, text, size, fill, maxw - 60, bold, cp)
        acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
        y += tt.height + gap
    return acts, bh


def _flow_to_nodes(flow):
    nodes = []
    for i, f in enumerate(flow):
        color = "blue" if i == 0 else ("green" if i == len(flow) - 1 else "orange")
        nodes.append({"icon": "box", "text": f.get("text", ""), "color": color, "op": f.get("op", "")})
    return nodes


def build_slides(data):
    teachers = R.teachers_for(data.get("subject"))
    slides = []
    for st in data.get("steps", []):
        base, title_t = base_frame(fix_text(st.get("title", "")), teachers)
        acts = [Act("type", typed=title_t, dur=_tdur(title_t.total))] if title_t else []
        nodes = st.get("diagram") or (_flow_to_nodes(st["flow"]) if st.get("flow") else None)
        lines = st.get("lines", [])
        if nodes:
            tall = len(lines) >= 3
            yc, ks = (270 if tall else 310), (0.82 if tall else 1.0)
            bh0 = callout_acts(lines, 0)[1] if lines else 0
            for attempt in range(4):
                dacts, bottom = diagram_acts(nodes, yc, ks)
                top = max(min(505, 680 - bh0), bottom + 14)
                if not lines or top + bh0 <= 700 or attempt == 3:
                    break
                yc = max(yc - (top + bh0 - 700), 210)
                ks *= 0.92
            acts += dacts
            if lines:
                ca, _bh = callout_acts(lines, top)
                acts += ca
        elif lines:
            ca, _bh = callout_acts(lines, 210)
            acts += ca
        slides.append(CogSlide(base, acts, hold=1.0, say=st.get("narration")))

    answers = data.get("answers") or []
    if answers:
        base, title_t = base_frame("Javob", teachers)
        acts = [Act("type", typed=title_t, dur=_tdur(title_t.total))]
        y = 190
        for a in answers[:4]:
            lines = [{"text": a.get("label", ""), "style": "note"}, {"text": a.get("value", ""), "style": "result"}]
            ca, bh = callout_acts(lines, y)
            acts += ca
            y += bh + 30
        slides.append(CogSlide(base, acts, hold=2.2,
                               say=data.get("answers_narration") if os.getenv("VOICE_SUMMARY", "1") == "1" else None))
    return slides
