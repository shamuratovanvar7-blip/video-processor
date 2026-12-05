"""Konspekt (infografika) uslubi: yashil sarlavha, raqamli doirachali sariq bo'lim yorliqlari,
ko'k markerda belgilangan atamalar, yashil raqamli bandlar, "Xulosa" ramkasi. Hammasi qo'lyozma (Kalam) shriftida,
harf-harf terilib chiqadi.

JSON: title, steps[] = bo'limlar:
  {"title": "Ta'rif", "lines": [{"text": "Atama — izoh", "style": "item|note|result|box"}]}
  item: "Atama — izoh" (atama ko'k markerda), yashil raqamli doirachada
  note: oddiy qator (indent bilan);  result/box: pastdagi "Xulosa" ramkasi
answers[]: oxirida "Javob" ramkasi.
"""
import os

from PIL import Image, ImageDraw

import render as R
import render_cognito as C
from render import H, W, fix_text
from render_cognito import Act, CogSlide, TypedText

NOTES_FONT = os.getenv("NOTES_FONT", "cmu").lower()   # cmu = kitobdagidek bosma shrift (sukut), hand = qo'lyozma
C.STYLE = "hand" if NOTES_FONT == "hand" else "cmu"
TERM_BLUE = (30, 40, 200)                              # kitobdagi atama rangi

PALETTE = os.getenv("NOTES_PALETTE", "book").lower()
if PALETTE == "book":  # sizning kitobingiz ranglari (rasmdan o'lchangan)
    INK = (22, 26, 70)
    TITLE_FILL = (191, 232, 229)           # sarlavha qutisi: och yashil-ko'k
    PINK_FILL, PINK_EDGE, NUM_TEXT = (116, 20, 35), (116, 20, 35), (255, 255, 255)  # to'q qizil doira, oq raqam
    YELLOW = (255, 255, 126)               # sariq marker
    BLUE_MARK = (217, 232, 246)            # och ko'k yorliq (atama)
    GREEN_FILL, GREEN_EDGE = (191, 232, 229), (86, 183, 173)
    FRAME = (88, 196, 232)                 # uzuq ramka
    CONCL_FILL = (242, 250, 249)
    TEAL = (86, 183, 173)                  # pastki polosa
    LAV = (230, 222, 245)
else:  # oldingi pastel palitra
    INK = (24, 30, 92)
    TITLE_FILL = (216, 238, 206)
    PINK_FILL, PINK_EDGE, NUM_TEXT = (252, 214, 228), (236, 150, 186), (24, 30, 92)
    YELLOW = (255, 230, 122)
    BLUE_MARK = (206, 230, 250)
    GREEN_FILL, GREEN_EDGE = (216, 238, 206), (86, 168, 84)
    FRAME = None
    CONCL_FILL = (252, 255, 250)
    TEAL = None
    LAV = (230, 222, 245)
CARD_EDGE = (150, 206, 236)

NOTES_CPS = float(os.getenv("NOTES_CPS", "26"))


def _tdur(n):
    return max(0.4, n / NOTES_CPS) / max(R.SPEED, 0.1)


def _blank():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def _rrect(draw, box, r, fill=None, edge=None, width=3):
    draw.rounded_rectangle(box, r, fill=fill, outline=edge, width=width)


def dashed_rrect(draw, box, r, color, width=3, dash=11, gap=8):
    """Yumaloq burchakli uzuq (punktir) ramka."""
    import math
    x0, y0, x1, y1 = box
    pts = []
    def arc(cx, cy, a0, a1):
        steps = max(int(abs(a1 - a0) / 6), 3)
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / steps)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]
    pts += [(x0 + r, y0), (x1 - r, y0)] + arc(x1 - r, y0 + r, -90, 0) + [(x1, y1 - r)] + arc(x1 - r, y1 - r, 0, 90)
    pts += [(x0 + r, y1)] + arc(x0 + r, y1 - r, 90, 180) + [(x0, y0 + r)] + arc(x0 + r, y0 + r, 180, 270)
    pts.append(pts[0])
    acc, on = 0.0, True
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        seg = math.hypot(bx - ax, by - ay)
        if seg == 0:
            continue
        t = 0.0
        while t < seg:
            need = (dash if on else gap) - acc
            step = min(need, seg - t)
            if on:
                p1 = (ax + (bx - ax) * t / seg, ay + (by - ay) * t / seg)
                p2 = (ax + (bx - ax) * (t + step) / seg, ay + (by - ay) * (t + step) / seg)
                draw.line((p1, p2), fill=color, width=width)
            t += step
            acc += step
            if acc >= (dash if on else gap) - 1e-6:
                on, acc = not on, 0.0


def _bg():
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))


def _num_circle(draw, cx, cy, r, num, fill, edge, size, color=None):
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=edge, width=3)
    t = str(num)
    w = C.rt_width(t, size, True)
    C.rt_draw(draw, cx - w / 2, cy - C.F(size, True).getmetrics()[0] * 0.62, t, size, color or INK, True)


# ---------------------------------------------------------------- kitob sahifasi elementlari
MINT = (228, 244, 242)       # kichik kartochka sarlavhasi
MINT2 = (222, 240, 240)      # yakuniy qator foni
TEAL_TEXT = (40, 130, 125)


def _icon(kind, size=84):
    """Oddiy chizilgan belgilar (fotosurat emas). Qaytaradi: RGBA rasm size x size."""
    S4 = 4
    im = Image.new("RGBA", (size * S4, size * S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = size * S4 / 100.0
    def P(*pts):
        return [(x * u, y * u) for x, y in pts]
    def E(x0, y0, x1, y1, **kw):
        d.ellipse((x0 * u, y0 * u, x1 * u, y1 * u), **kw)
    def R_(x0, y0, x1, y1, r=0, **kw):
        d.rounded_rectangle((x0 * u, y0 * u, x1 * u, y1 * u), r * u, **kw)
    if kind == "daraxt":
        R_(44, 62, 56, 96, 3, fill=(120, 84, 48))
        for (a, b, c) in ((50, 30, 28), (32, 48, 22), (68, 48, 22), (50, 52, 24)):
            E(a - c, b - c, a + c, b + c, fill=(70, 130, 48))
    elif kind == "quyon":
        E(26, 46, 76, 92, fill=(150, 130, 108))
        E(48, 28, 84, 64, fill=(160, 140, 118))
        R_(54, 4, 64, 40, 5, fill=(150, 130, 108))
        R_(68, 8, 78, 42, 5, fill=(150, 130, 108))
        E(70, 40, 74, 44, fill=(30, 30, 30))
    elif kind == "tog":
        d.polygon(P((8, 86), (30, 34), (46, 52), (62, 22), (92, 86)), fill=(110, 112, 118), outline=(70, 72, 78))
        d.polygon(P((62, 22), (54, 40), (62, 36), (70, 42)), fill=(240, 240, 245))
    elif kind == "suv":
        d.polygon(P((50, 6), (24, 56), (76, 56)), fill=(120, 190, 240))
        E(22, 38, 78, 94, fill=(120, 190, 240))
        E(34, 54, 44, 72, fill=(220, 240, 255))
    elif kind == "piyola":
        d.polygon(P((24, 14), (76, 14), (68, 92), (32, 92)), fill=(226, 238, 246), outline=(130, 150, 170))
        d.polygon(P((28, 44), (72, 44), (68, 92), (32, 92)), fill=(190, 218, 238))
    elif kind == "qoshiq":
        E(36, 6, 66, 44, fill=(190, 194, 200), outline=(120, 124, 130))
        d.line(P((51, 42), (50, 96)), fill=(150, 154, 160), width=int(6 * u))
    elif kind == "shar":
        E(10, 10, 90, 90, fill=(250, 250, 250), outline=(30, 30, 30), width=int(3 * u))
        d.polygon(P((50, 36), (64, 46), (59, 62), (41, 62), (36, 46)), fill=(30, 30, 30))
    elif kind == "ruchka":
        d.line(P((18, 86), (78, 14)), fill=(40, 70, 190), width=int(13 * u))
        d.polygon(P((10, 96), (16, 80), (26, 88)), fill=(60, 60, 60))
    else:  # nuqta
        E(30, 30, 70, 70, fill=(120, 190, 240))
    return im.resize((size, size), Image.LANCZOS)


def _dashed_box(draw, box, r=16, color=None):
    dashed_rrect(draw, box, r, color or FRAME or (150, 206, 236), 2, 9, 7)


class Board:
    """Ikki ustunli taxta; elementlar ketma-ket joylashadi, sig'masa yangi sahifa."""

    def __init__(self, title, teachers, pageno=1, series="", problem=""):
        self.title, self.teachers, self.pageno, self.series, self.problem = title, teachers, pageno, series, problem
        self.k = 1.0  # yozuv masshtabi (bo'lim sig'masa kichrayadi)
        self.base_k = float(os.getenv("NOTES_PROBLEM_SCALE", "0.8")) if (problem or "").strip() else 1.0  # masalada ixchamroq
        self.base = _bg()
        self.acts = []
        self.narr = []  # shu sahifadagi bo'limlarning og'zaki tushuntirishi
        self.cols = [{"x": 46, "w": 556}, {"x": 676, "w": 560}] if FRAME else [{"x": 40, "w": 572}, {"x": 664, "w": 580}]
        self.ci, self.y0, self.y1 = 0, 128, (640 if TEAL else 684)
        self.y = self.y0
        self._header()

    # --- sarlavha va imzo
    def _header(self):
        d = ImageDraw.Draw(self.base)
        if TEAL:  # pastki teal polosa: ustoz nomi, fan va sahifa raqami
            _rrect(d, (6, H - 50, W - 86, H - 10), 20, TEAL)
            names = "  ".join(t.upper() for t in (self.teachers or []))
            txt = (names + "   \u2022   " + self.series.upper()).strip(" \u2022")
            f = R.font("sans", 24)
            tr = 4
            tw = sum(f.getlength(ch) + tr for ch in txt)
            x = (W - 86 - tw) / 2 + 6
            for ch in txt:
                d.text((x, H - 44), ch, font=f, fill=(255, 255, 255))
                x += f.getlength(ch) + tr
            d.ellipse((W - 74, H - 56, W - 14, H - 4), fill=YELLOW, outline=(120, 190, 60), width=2)
            pn = str(self.pageno)
            pw = C.rt_width(pn, 34, True)
            C.rt_draw(d, W - 44 - pw / 2, H - 52, pn, 34, INK, True)
        elif self.teachers:
            txt = ("Ustoz: " if len(self.teachers) == 1 else "Ustozlar: ") + ", ".join(self.teachers)
            w = C.rt_width(txt, 22, False)
            C.rt_draw(d, W - 30 - w, H - 34, txt, 22, (160, 160, 170), False)
        if not self.title:
            self.y0 = self.y = 30
            return
        size = 76
        while C.rt_width(fix_text(self.title), size, True) > W - 300 and size > 30:
            size -= 2
        tt = TypedText(W / 2, 14, self.title, size, INK, W - 280, True, False)
        pw = max(tt.widths) + 90
        pill = _blank()
        _rrect(ImageDraw.Draw(pill), (W / 2 - pw / 2, 8, W / 2 + pw / 2, 14 + tt.height + 10), 36, TITLE_FILL)
        self.acts += [Act("fade", layer=pill, dur=0.3), Act("type", typed=tt, dur=_tdur(tt.total))]
        if self.problem:
            self._problem_banner(14 + tt.height + 22)

    def _problem_banner(self, top):
        """Masala sharti: tepada keng ixcham ramka (faqat 1-sahifada)."""
        size = 34
        while True:
            pt = TypedText(60, top + 14, self.problem, size, INK, W - 150, False, False, align="left")
            if pt.height <= 150 or size <= 22:
                break
            size -= 2
        lay = _blank()
        d = ImageDraw.Draw(lay)
        _rrect(d, (40, top, W - 40, top + pt.height + 30), 22, (250, 252, 255))
        if FRAME:
            dashed_rrect(d, (40, top, W - 40, top + pt.height + 30), 22, FRAME)
        self.acts += [Act("fade", layer=lay, dur=0.3), Act("type", typed=pt, dur=_tdur(pt.total) * 0.7)]
        self.y0 = self.y = int(top + pt.height + 52)
        self.cols = [{"x": 46, "w": 556}, {"x": 676, "w": 560}] if FRAME else [{"x": 40, "w": 572}, {"x": 664, "w": 580}]

    def sz(self, v):
        return max(int(round(v * self.k)), 14)

    def remaining(self):
        return self.y1 - self.y

    def next_col(self):
        if self.ci + 1 < len(self.cols):
            self.ci += 1
            self.y = self.y0
            return True
        return False

    @property
    def col(self):
        return self.cols[self.ci]

    # --- elementlar
    def measure_section(self, num, st):
        h = 0 if fix_text(st.get("title", "")).strip().lower() == "xulosa" else 74
        for ln in st.get("lines", []):
            h += self._item_height(ln)
        return h + 14

    def _item_height(self, ln):
        style = ln.get("style", "item")
        text = fix_text(ln.get("text", ""))
        w = self.col["w"]
        if style == "box":
            return TypedText(0, 0, text, 38, INK, w - 60, False, False, align="left").height + 80
        if style in ("equation", "result"):
            return TypedText(0, 0, text, 40, INK, w - 20, style == "result", False, align="left").height + 14
        indent = 58 if style == "item" else 22
        return TypedText(0, 0, text, 36, INK, w - indent, False, False, align="left").height + 12

    def add_section(self, num, st):
        """Bo'limni haqiqiy joylashtirib ko'radi; sig'masa orqaga qaytarib: avval yozuvni kichraytiradi,
        keyin keyingi ustun/sahifaga o'tadi."""
        lines = st.get("lines", [])
        for _ in range(4):  # ustun/sahifa almashtirish
            mark = (len(self.acts), self.y, self.ci)
            # sahifada boshqa bo'lim bo'lsa, juda kichraytirmay keyingi sahifaga o'tadi
            for k in ((1.0, 0.9, 0.8, 0.72, 0.64) if self.y == self.y0 else (1.0, 0.92, 0.85)):
                self.k = k * self.base_k
                self._place(num, st, lines)
                if self.y - 14 <= self.y1:
                    self.k = 1.0
                    if st.get("narration"):
                        self.narr.append(st["narration"])
                    return True
                del self.acts[mark[0]:]
                self.y, self.ci = mark[1], mark[2]
            self.k = 1.0
            if self.y == self.y0 and self.ci == len(self.cols) - 1:  # bo'sh ustunga ham sig'madi: eng kichigini qabul qilamiz
                self.k = 0.64 * self.base_k
                self._place(num, st, lines)
                self.k = 1.0
                if st.get("narration"):
                    self.narr.append(st["narration"])
                return True
            if not self.next_col():
                return False
        return False

    def _place(self, num, st, lines):
        y_start, mark = self.y, len(self.acts)
        self._place_inner(num, st, lines)
        if FRAME and self.y > y_start:
            x, w = self.col["x"], self.col["w"]
            lay = _blank()
            dashed_rrect(ImageDraw.Draw(lay), (x - 16, y_start - 8, x + w + 14, self.y - 4), 22, FRAME)
            self.acts.insert(mark, Act("fade", layer=lay, dur=0.3))
            self.y += 24  # ramkalar orasidagi bo'shliq

    def _place_inner(self, num, st, lines):
        x, w = self.col["x"], self.col["w"]
        if fix_text(st.get("title", "")).strip().lower() == "xulosa" and all(l.get("style") == "box" for l in lines):
            for ln in lines:  # sarlavha takrorlanmasin: to'g'ridan-to'g'ri "Xulosa:" ramkasi
                self._add_line(1, ln)
            self.y += 14
            return
        # bo'lim yorlig'i: pushti doira + sariq marker
        title = fix_text(st.get("title", ""))
        tt = TypedText(x + 90, self.y + 6, title, self.sz(52), INK, w - 110, True, False, align="left")
        lay = _blank()
        d = ImageDraw.Draw(lay)
        _num_circle(d, x + self.sz(34), self.y + self.sz(36), self.sz(32), f"{num}.", PINK_FILL, PINK_EDGE, self.sz(40), NUM_TEXT)
        _rrect(d, (x + 76, self.y + 4, x + 76 + max(tt.widths) + 44, self.y + 4 + tt.height + 14), 20, YELLOW)
        self.acts += [Act("fade", layer=lay, dur=0.3), Act("type", typed=tt, dur=_tdur(tt.total))]
        self.y += tt.height + 30
        for k, ln in enumerate(lines, 1):
            self._add_line(k, ln)
        self.y += 14

    def _add_bar(self, ln):
        """Keng sariq lenta (markazlashgan matn)."""
        x, w = self.col["x"], self.col["w"]
        tt = TypedText(x + w / 2, self.y + 6, fix_text(ln.get("text", "")), self.sz(38), INK, w - 40, False, False)
        lay = _blank()
        _rrect(ImageDraw.Draw(lay), (x, self.y, x + w, self.y + tt.height + 14), 16, YELLOW)
        self.acts += [Act("fade", layer=lay, dur=0.25), Act("type", typed=tt, dur=_tdur(tt.total))]
        self.y += tt.height + 28

    def _add_ybox(self, ln):
        """Sariq quti: ▶ belgili qatorlar (bir nechta)."""
        x, w = self.col["x"], self.col["w"]
        rows = [fix_text(t) for t in ln.get("rows", [ln.get("text", "")])]
        tts = []
        y = self.y + 12
        for r in rows:
            tt = TypedText(x + 24, y, r, self.sz(36), INK, w - 48, False, False, align="left")
            tts.append(tt)
            y += tt.height + 4
        lay = _blank()
        _rrect(ImageDraw.Draw(lay), (x, self.y, x + w, y + 10), 18, YELLOW)
        self.acts.append(Act("fade", layer=lay, dur=0.25))
        for tt in tts:
            self.acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
        self.y = y + 28

    def _add_mint(self, ln):
        x, w = self.col["x"], self.col["w"]
        tt = TypedText(x + 24, self.y + 8, fix_text(ln.get("text", "")), self.sz(36), INK, w - 48, False, False, align="left")
        lay = _blank()
        _rrect(ImageDraw.Draw(lay), (x, self.y, x + w, self.y + tt.height + 18), 16, MINT2)
        self.acts += [Act("fade", layer=lay, dur=0.25), Act("type", typed=tt, dur=_tdur(tt.total))]
        self.y += tt.height + 34

    def _add_cards(self, ln):
        """Ichma-ich kartochkalar: [{"title": "Jonli tabiat", "items": [["daraxt","Daraxt"], ["quyon","Quyon"]]}, ...]"""
        x, w = self.col["x"], self.col["w"]
        cards = ln.get("cards", [])
        n = max(len(cards), 1)
        gap = 18
        cw = (w - gap * (n - 1)) / n
        isz = self.sz(104)
        top = self.y
        lay = _blank()
        d = ImageDraw.Draw(lay)
        h = self.sz(52) + isz + self.sz(44) + 18
        acts_after = []
        for i, c in enumerate(cards):
            cx0 = x + i * (cw + gap)
            _dashed_box(d, (cx0, top, cx0 + cw, top + h), 18)
            items = c.get("items", [])
            m = max(len(items), 1)
            slot = cw / m
            for j, it in enumerate(items):
                ic = _icon(it[0], isz)
                icx = cx0 + slot * (j + 0.5)
                lay.alpha_composite(ic, (int(icx - isz / 2), int(top + self.sz(50))))
                lt = TypedText(icx, top + self.sz(50) + isz + 4, it[1], self.sz(30), (36, 40, 130), slot - 8, False, False)
                acts_after.append(Act("type", typed=lt, dur=_tdur(lt.total)))
            tt = TypedText(cx0 + cw / 2, top + 8, c.get("title", ""), self.sz(34), (40, 50, 130), cw - 40, False, False)
            pw = max(tt.widths) + 36
            _rrect(d, (cx0 + cw / 2 - pw / 2, top + 6, cx0 + cw / 2 + pw / 2, top + 6 + tt.height + 6), 14, MINT)
            acts_after.insert(0, Act("type", typed=tt, dur=_tdur(tt.total)))
        self.acts.append(Act("fade", layer=lay, dur=0.35))
        self.acts += acts_after
        self.y = top + h + 14

    def _add_image(self, ln):
        """Tayyor rasm (masalan, kitobdagi chizma): bo'sh joyga sig'adigan o'lchamda, markazda, asta paydo bo'ladi."""
        x, w = self.col["x"], self.col["w"]
        path = ln.get("path", "")
        if not os.path.isabs(path):
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), path)
        im = Image.open(path).convert("RGBA")
        maxh = max(self.y1 - self.y - 10, 120)
        k = min((w - 20) / im.width, maxh / im.height, 1.6)
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        lay = _blank()
        lay.alpha_composite(im, (int(x + (w - im.width) / 2), int(self.y)))
        self.acts.append(Act("fade", layer=lay, dur=0.8))
        self.y += im.height + 16

    def _add_arrow(self, ln):
        """Teal ▶ belgili band."""
        x, w = self.col["x"], self.col["w"]
        tt = TypedText(x + self.sz(46), self.y, fix_text(ln.get("text", "")), self.sz(36), INK, w - self.sz(56), False, False, align="left")
        lay = _blank()
        cy = self.y + tt.lh * 0.55
        ImageDraw.Draw(lay).polygon([(x + 14, cy - 12), (x + 14, cy + 12), (x + 36, cy)], fill=TEAL or (60, 170, 160))
        self.acts += [Act("fade", layer=lay, dur=0.2), Act("type", typed=tt, dur=_tdur(tt.total))]
        self.y += tt.height + 12

    def _add_line(self, k, ln):
        style = ln.get("style", "item")
        if style in ("bar", "ybox", "mint", "cards", "image", "arrow"):
            return getattr(self, "_add_" + style)(ln)

        text = fix_text(ln.get("text", ""))
        x, w = self.col["x"], self.col["w"]
        if style == "box":
            return self._add_conclusion(text, ln.get("label", "Xulosa:"))
        if style in ("equation", "result"):
            res = style == "result"
            tt = TypedText(x + self.sz(18), self.y, text, self.sz(40), INK, w - self.sz(18) - 16, res, False, align="left")
            if res:  # natija: sariq markerda
                lay = _blank()
                _rrect(ImageDraw.Draw(lay), (x + 6, self.y + 2, x + self.sz(18) + max(tt.widths) + 20, self.y + tt.height), 14, YELLOW)
                self.acts.append(Act("fade", layer=lay, dur=0.25))
            self.acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
            self.y += tt.height + 14
            return None
        if style == "note":
            tt = TypedText(x + 22, self.y, text, self.sz(36), INK, w - 22, False, False, align="left")
            self.acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
            self.y += tt.height + 12
            return None
        # item: yashil raqam + atama (ko'k marker) + izoh
        term, sep, rest = text.partition(" — ")
        if not sep:
            term, sep, rest = text.partition(" - ")
        lay = _blank()
        d = ImageDraw.Draw(lay)
        _num_circle(d, x + self.sz(28), self.y + self.sz(27), self.sz(25), k, GREEN_FILL, GREEN_EDGE, self.sz(32))
        if sep:
            book = C.STYLE != "hand"   # kitob uslubi: atama ko'k rangda, markersiz
            probe = TypedText(x + 72, self.y, term, self.sz(36), INK, w - 92, True, False, align="left")
            if not book:
                _rrect(d, (x + 62, self.y + 2, x + 62 + max(probe.widths) + 28, self.y + 4 + probe.lh), 14, BLUE_MARK)
            self.acts.append(Act("fade", layer=lay, dur=0.25))
            tt = TypedText(x + 72, self.y, term, self.sz(36), TERM_BLUE if book else INK, w - 92, True, False, align="left")
            self.acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
            tx = x + 72 + max(tt.widths) + 26
            if x + w - tx < 300:  # izoh uchun joy tor bo'lsa, keyingi qatorga
                rt = TypedText(x + 72, self.y + tt.height + 2, rest, self.sz(36), INK, w - 72, False, False, align="left")
                self.acts.append(Act("type", typed=rt, dur=_tdur(rt.total)))
                self.y += tt.height + rt.height + 16
            else:
                rt = TypedText(tx, self.y, "— " + rest, self.sz(36), INK, x + w - tx, False, False, align="left")
                self.acts.append(Act("type", typed=rt, dur=_tdur(rt.total)))
                self.y += max(tt.height, rt.height) + 12
        else:
            self.acts.append(Act("fade", layer=lay, dur=0.25))
            tt = TypedText(x + 66, self.y, text, self.sz(36), INK, w - 66, False, False, align="left")
            self.acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
            self.y += tt.height + 14
        return None

    def _add_conclusion(self, text, label="Xulosa:"):
        x, w = self.col["x"], self.col["w"]
        lt = TypedText(x + 18, self.y + 6, label, self.sz(54), INK, 280, True, False, align="left")
        tt = TypedText(x + 24, self.y + lt.height + 24, text, self.sz(38), INK, w - 60, False, False, align="left")
        lay = _blank()
        d = ImageDraw.Draw(lay)
        _rrect(d, (x, self.y + lt.height + 10, x + w, self.y + lt.height + 22 + tt.height + 22), 22, CONCL_FILL, GREEN_EDGE, 3)
        _rrect(d, (x, self.y, x + max(lt.widths) + 36, self.y + lt.height + 14), 20, YELLOW)
        self.acts += [Act("fade", layer=lay, dur=0.3), Act("type", typed=lt, dur=_tdur(lt.total)),
                      Act("type", typed=tt, dur=_tdur(tt.total))]
        self.y += lt.height + tt.height + 60

    def finish(self):
        say = " ".join(x.strip() for x in self.narr if x and x.strip()) or None
        return CogSlide(self.base, self.acts, hold=1.5, say=say)


def build_slides(data):
    teachers = R.teachers_for(data.get("subject"))
    title = fix_text(data.get("title", ""))
    series = os.getenv("NOTES_SERIES", "") or ("UMUMIY BIOLOGIYA" if str(data.get("subject", "")).lower().startswith("bio") else "UMUMIY KIMYO")
    pages, no = [], 1
    ptxt = fix_text((data.get("problem_text") or "").strip()) if os.getenv("SHOW_PROBLEM", "0") == "1" else ""  # masala sharti sukut bo'yicha ko'rsatilmaydi
    board = Board(title, teachers, no, series, ptxt)
    if data.get("mode") != "theory":  # masalada yozuv ixchamroq (shart ko'rsatilmasa ham)
        board.base_k = float(os.getenv("NOTES_PROBLEM_SCALE", "0.8"))
    base_k0 = board.base_k
    wide = data.get("layout") == "wide"
    if wide:
        board.cols = [{"x": 50, "w": 1180}]

    intro = data.get("intro")
    if intro:  # birinchi sahifa: katta bob sarlavhasi va ikki yonma-yon ta'rif ramkasi
        b0 = Board("", teachers, no, series, "")
        b0.k = 1.0
        ch = fix_text(intro.get("chapter", ""))
        tt = TypedText(W / 2, 40, ch, 64, INK, W - 340, False, False)
        lay = _blank()
        _rrect(ImageDraw.Draw(lay), (130, 24, W - 130, 40 + tt.height + 30), 44, TITLE_FILL)
        b0.acts += [Act("fade", layer=lay, dur=0.3), Act("type", typed=tt, dur=_tdur(tt.total))]
        by = 40 + tt.height + 70
        boxes = [intro.get("left", ""), intro.get("right", "")]
        for i, txt in enumerate(b for b in boxes if b):
            x0 = 130 + i * ((W - 260) / 2 + 18)
            bw = (W - 260) / 2 - 9
            bt = TypedText(x0 + 18, by + 14, fix_text(txt), 34, INK, bw - 36, False, False, align="left")
            lay = _blank()
            _dashed_box(ImageDraw.Draw(lay), (x0, by, x0 + bw, by + bt.height + 30), 18)
            b0.acts += [Act("fade", layer=lay, dur=0.3), Act("type", typed=bt, dur=_tdur(bt.total))]
        if intro.get("narration"):
            b0.narr.append(intro["narration"])
        pages.append(b0.finish())
        no += 1
        board = Board(title, teachers, no, series, "")
        board.base_k = base_k0
        if wide:
            board.cols = [{"x": 50, "w": 1180}]

    def new_board():
        nonlocal board, no
        pages.append(board.finish())
        no += 1
        board = Board(title, teachers, no, series, "")
        board.base_k = base_k0
        if wide:
            board.cols = [{"x": 50, "w": 1180}]

    first = 1
    for i, st in enumerate(data.get("steps", []), first):
        if not board.add_section(i, st):
            new_board()
            board.add_section(i, st)
    for a in (data.get("answers") or [])[:3]:
        st = {"title": "Xulosa", "lines": [{"text": a.get("value", ""), "style": "box", "label": (a.get("label") or "Javob") + ":"}]}
        k = len(data.get("steps", [])) + first
        if not board.add_section(k, st):
            new_board()
            board.add_section(k, st)
    if data.get("answers_narration") and os.getenv("VOICE_SUMMARY", "1") == "1":
        board.narr.append(data["answers_narration"])
    pages.append(board.finish())
    return pages
