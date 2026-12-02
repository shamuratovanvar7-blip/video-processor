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

NAVY = (24, 30, 92)
PINK_FILL, PINK_EDGE = (252, 214, 228), (236, 150, 186)
YELLOW = (255, 230, 122)
BLUE_MARK = (206, 230, 250)
GREEN_FILL, GREEN_EDGE = (216, 238, 206), (86, 168, 84)
CARD_EDGE = (150, 206, 236)
INK = (22, 28, 84)

NOTES_CPS = float(os.getenv("NOTES_CPS", "26"))


def _tdur(n):
    return max(0.4, n / NOTES_CPS) / max(R.SPEED, 0.1)


def _blank():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def _rrect(draw, box, r, fill=None, edge=None, width=3):
    draw.rounded_rectangle(box, r, fill=fill, outline=edge, width=width)


def _bg():
    return Image.new("RGBA", (W, H), (255, 255, 255, 255))


def _num_circle(draw, cx, cy, r, num, fill, edge, size):
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=edge, width=3)
    t = str(num)
    w = C.rt_width(t, size, True)
    C.rt_draw(draw, cx - w / 2, cy - C.F(size, True).getmetrics()[0] * 0.62, t, size, INK, True)


class Board:
    """Ikki ustunli taxta; elementlar ketma-ket joylashadi, sig'masa yangi sahifa."""

    def __init__(self, title, teachers):
        self.title, self.teachers = title, teachers
        self.base = _bg()
        self.acts = []
        self.cols = [{"x": 46, "w": 560}, {"x": 664, "w": 570}]
        self.ci, self.y0, self.y1 = 0, 118, 676
        self.y = self.y0
        self._header()

    # --- sarlavha va imzo
    def _header(self):
        d = ImageDraw.Draw(self.base)
        if self.teachers:
            txt = ("Ustoz: " if len(self.teachers) == 1 else "Ustozlar: ") + ", ".join(self.teachers)
            w = C.rt_width(txt, 22, False)
            C.rt_draw(d, W - 30 - w, H - 34, txt, 22, (160, 160, 170), False)
        if not self.title:
            self.y0 = self.y = 30
            return
        size = 60
        while C.rt_width(fix_text(self.title), size, True) > W - 300 and size > 30:
            size -= 2
        tt = TypedText(W / 2, 26, self.title, size, INK, W - 280, True, False)
        pw = max(tt.widths) + 90
        pill = _blank()
        _rrect(ImageDraw.Draw(pill), (W / 2 - pw / 2, 18, W / 2 + pw / 2, 26 + tt.height + 18), 34, GREEN_FILL)
        self.acts += [Act("fade", layer=pill, dur=0.3), Act("type", typed=tt, dur=_tdur(tt.total))]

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
        h = 0 if fix_text(st.get("title", "")).strip().lower() == "xulosa" else 66
        for ln in st.get("lines", []):
            h += self._item_height(ln)
        return h + 14

    def _item_height(self, ln):
        style = ln.get("style", "item")
        text = fix_text(ln.get("text", ""))
        w = self.col["w"]
        if style in ("result", "box"):
            return TypedText(0, 0, text, 34, INK, w - 150, False, False, align="left").height + 56
        indent = 58 if style == "item" else 22
        return TypedText(0, 0, text, 32, INK, w - indent, False, False, align="left").height + 14

    def add_section(self, num, st):
        lines = st.get("lines", [])
        if self.measure_section(num, st) > self.remaining():
            if not self.next_col():
                return False
        x, w = self.col["x"], self.col["w"]
        if fix_text(st.get("title", "")).strip().lower() == "xulosa" and all(l.get("style") in ("box", "result") for l in lines):
            for ln in lines:  # sarlavha takrorlanmasin: to'g'ridan-to'g'ri "Xulosa:" ramkasi
                self._add_line(1, ln)
            self.y += 14
            return True
        # bo'lim yorlig'i: pushti doira + sariq marker
        title = fix_text(st.get("title", ""))
        tt = TypedText(x + 84, self.y + 4, title, 44, INK, w - 100, True, False, align="left")
        lay = _blank()
        d = ImageDraw.Draw(lay)
        _num_circle(d, x + 30, self.y + 30, 28, f"{num}.", PINK_FILL, PINK_EDGE, 34)
        _rrect(d, (x + 64, self.y + 2, x + 64 + max(tt.widths) + 40, self.y + 2 + tt.height + 14), 18, YELLOW)
        self.acts += [Act("fade", layer=lay, dur=0.3), Act("type", typed=tt, dur=_tdur(tt.total))]
        self.y += tt.height + 28
        for k, ln in enumerate(lines, 1):
            self._add_line(k, ln)
        self.y += 14
        return True

    def _add_line(self, k, ln):
        style = ln.get("style", "item")
        text = fix_text(ln.get("text", ""))
        x, w = self.col["x"], self.col["w"]
        if style in ("result", "box"):
            return self._add_conclusion(text)
        if style == "note":
            tt = TypedText(x + 22, self.y, text, 32, INK, w - 22, False, False, align="left")
            self.acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
            self.y += tt.height + 14
            return None
        # item: yashil raqam + atama (ko'k marker) + izoh
        term, sep, rest = text.partition(" — ")
        if not sep:
            term, sep, rest = text.partition(" - ")
        lay = _blank()
        d = ImageDraw.Draw(lay)
        _num_circle(d, x + 26, self.y + 24, 22, k, GREEN_FILL, GREEN_EDGE, 28)
        if sep:
            probe = TypedText(x + 70, self.y, term, 32, INK, w - 90, True, False, align="left")
            _rrect(d, (x + 58, self.y + 2, x + 58 + max(probe.widths) + 28, self.y + 2 + probe.lh), 12, BLUE_MARK)
            self.acts.append(Act("fade", layer=lay, dur=0.25))
            tt = TypedText(x + 70, self.y, term, 32, INK, w - 90, True, False, align="left")
            self.acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
            tx = x + 70 + max(tt.widths) + 20
            if x + w - tx < 330:  # izoh uchun joy tor bo'lsa, keyingi qatorga
                rt = TypedText(x + 70, self.y + tt.height + 2, rest, 32, INK, w - 70, False, False, align="left")
                self.acts.append(Act("type", typed=rt, dur=_tdur(rt.total)))
                self.y += tt.height + rt.height + 16
            else:
                rt = TypedText(tx, self.y, "— " + rest, 32, INK, x + w - tx, False, False, align="left")
                self.acts.append(Act("type", typed=rt, dur=_tdur(rt.total)))
                self.y += max(tt.height, rt.height) + 14
        else:
            self.acts.append(Act("fade", layer=lay, dur=0.25))
            tt = TypedText(x + 62, self.y, text, 32, INK, w - 62, False, False, align="left")
            self.acts.append(Act("type", typed=tt, dur=_tdur(tt.total)))
            self.y += tt.height + 14
        return None

    def _add_conclusion(self, text):
        x, w = self.col["x"], self.col["w"]
        label = "Xulosa:"
        lt = TypedText(x + 16, self.y + 6, label, 40, INK, 200, True, False, align="left")
        tt = TypedText(x + 22, self.y + lt.height + 22, text, 34, INK, w - 60, False, False, align="left")
        lay = _blank()
        d = ImageDraw.Draw(lay)
        _rrect(d, (x, self.y + lt.height + 10, x + w, self.y + lt.height + 22 + tt.height + 22), 22, (252, 255, 250), GREEN_EDGE, 3)
        _rrect(d, (x, self.y, x + max(lt.widths) + 36, self.y + lt.height + 14), 20, PINK_FILL)
        self.acts += [Act("fade", layer=lay, dur=0.3), Act("type", typed=lt, dur=_tdur(lt.total)),
                      Act("type", typed=tt, dur=_tdur(tt.total))]
        self.y += lt.height + tt.height + 60

    def finish(self):
        return CogSlide(self.base, self.acts, hold=1.5)


def build_slides(data):
    teachers = R.teachers_for(data.get("subject"))
    title = fix_text(data.get("title", ""))
    pages, board = [], Board(title, teachers)
    for i, st in enumerate(data.get("steps", []), 1):
        if not board.add_section(i, st):
            pages.append(board.finish())
            board = Board(title, teachers)
            board.add_section(i, st)
    for a in (data.get("answers") or [])[:3]:
        st = {"title": a.get("label", "Javob"), "lines": [{"text": a.get("value", ""), "style": "box"}]}
        if not board.add_section(len(data.get("steps", [])) + 1, st):
            pages.append(board.finish())
            board = Board(title, teachers)
            board.add_section(len(data.get("steps", [])) + 1, st)
    pages.append(board.finish())
    return pages
