"""Daftar uslubi: katakli qog'oz, masala sharti chap tepada, yechim qo'lda (qo'lyozma shriftida) yoziladi.

Qora, ko'k va yashil siyoh, yozilayotgan joyda "+" belgisi, pastda ustoz nomi (va ixtiyoriy kanal nomi).
Oddiy JSON sxemasi bilan ishlaydi: problem_text, steps[].title / lines / diagram / flow, answers.
Yozuv ustunlarga ketma-ket joylashadi (avval o'ng, keyin chap-pastki), sig'masa yangi sahifa ochiladi.
"""
import os

from PIL import Image, ImageDraw

import render as R
import render_cognito as C
from render import H, W, fix_text
from render_cognito import Act, CogSlide, TypedText

PAPER = (254, 254, 255)
GRID = (196, 222, 246)
CELL = 24
BLUE = (28, 48, 158)
GREEN = (30, 150, 64)
BLACK = (24, 24, 30)
SIGN = (64, 128, 64)

NB_CPS = float(os.getenv("NB_CPS", "14"))  # yozish tezligi (belgi/soniya): ustoz yozgandek sekin
NB_PAUSE = float(os.getenv("NB_PAUSE", "0.45"))  # qatorlar orasidagi to'xtash (soniya)
_page_bg = None


def paper():
    global _page_bg
    if _page_bg is None:
        im = Image.new("RGB", (W, H), PAPER)
        d = ImageDraw.Draw(im)
        for x in range(0, W, CELL):
            d.line((x, 0, x, H), fill=GRID, width=1)
        for y in range(0, H, CELL):
            d.line((0, y, W, y), fill=GRID, width=1)
        _page_bg = im
    return _page_bg.copy()


def problem_box(im, text):
    """Masala sharti: oq to'rtburchak ichida bosma shriftda (CMU Serif)."""
    if not text:
        return 20, 20  # chap ustun boshlanish y
    d = ImageDraw.Draw(im)
    size, maxw = 27, 440
    while True:
        lines = R.wrap(fix_text(text), "sans", size, maxw)
        lh = int(size * 1.38)
        if len(lines) * lh <= 330 or size <= 19:
            break
        size -= 1
    bh = len(lines) * lh + 24
    d.rectangle((14, 12, 14 + maxw + 40, 12 + bh), fill=(255, 255, 255))
    for i, ln in enumerate(lines):
        R.rich_draw(d, 30, 22 + i * lh, ln, "sans", size, (20, 20, 24))
    return 20, 12 + bh + 22


def signature(im, teachers):
    d = ImageDraw.Draw(im)
    if teachers:
        txt = "  ·  ".join(t.upper() for t in teachers)
        w = R.rich_width(txt, "serif_b", 26)
        d.rectangle((W - 40 - w - 14, H - 44, W - 26, H - 8), fill=(255, 255, 255))
        R.rich_draw(d, W - 40 - w, H - 42, txt, "serif_b", 26, SIGN)
    handle = os.getenv("BRAND_HANDLE", "").strip()
    if handle:
        w = R.rich_width(handle.upper(), "serif_b", 26)
        d.rectangle((14, H - 44, 40 + w + 14, H - 8), fill=(255, 255, 255))
        R.rich_draw(d, 26, H - 42, handle.upper(), "serif_b", 26, SIGN)


class Underline:
    """Chiziladigan tagchiziq (n/total nisbatida uzayadi)."""

    def __init__(self, x, y, w, color=BLACK, thick=3):
        self.total, self.color, self.thick = 18, color, thick
        self.bx, self.by, self.bw, self.bh = int(x), int(y), int(w) + 6, 12

    def layer(self, n=None, cursor=False):
        n = self.total if n is None else n
        im = Image.new("RGBA", (self.bw, self.bh), (0, 0, 0, 0))
        w = int((self.bw - 6) * n / self.total)
        ImageDraw.Draw(im).line((0, 6, w, 6), fill=self.color, width=self.thick)
        return im

    def paste_on(self, canvas, n=None, cursor=False):
        lay = self.layer(n, cursor)
        canvas.paste(lay, (self.bx, self.by), lay)


# ---------------------------------------------------------------- chizmani matn zanjiriga aylantirish
def _node_text(nd):
    text, label = nd.get("text", ""), nd.get("label", "")
    if text and label:
        return f"{text} ({label})"
    return text or label


def chain_text(nodes):
    parts = []
    for i, nd in enumerate(nodes):
        parts.append(_node_text(nd))
        if i < len(nodes) - 1:
            op = nd.get("op", "")
            if op in ("+", "="):
                parts.append(op)
            elif op in ("−", "-"):
                parts.append("−")
            elif op and op not in ("→", "->"):
                parts.append(f"→({op})")
            else:
                parts.append("→")
    return " ".join(p for p in parts if p)


class Page:
    def __init__(self, data, teachers):
        self.data, self.teachers = data, teachers
        if os.getenv("SHOW_PROBLEM", "0") != "1" and not os.getenv("NOTEBOOK_SHOW_PROBLEM"):
            self.data = dict(data, problem_text="")  # masala sharti ko'rsatilmaydi
        self.base = paper()
        self.left_y0 = problem_box(self.base, (self.data.get("problem_text") or "").strip())[1]
        signature(self.base, teachers)
        has_problem = bool((self.data.get("problem_text") or "").strip())
        left = {"x": 40, "w": 470, "y0": self.left_y0 if has_problem else 30, "y1": 640}
        right = {"x": 545, "w": 690, "y0": 26, "y1": 640}
        self.cols = [right, left] if has_problem else [left, right]
        self.ci, self.y = 0, self.cols[0]["y0"]
        self.acts = []

    def fits(self, h):
        return self.y + h <= self.cols[self.ci]["y1"]

    def remaining(self):
        return self.cols[self.ci]["y1"] - self.y

    def col_height(self):
        c = self.cols[self.ci]
        return c["y1"] - c["y0"]

    def next_col(self):
        if self.ci + 1 < len(self.cols):
            self.ci += 1
            self.y = self.cols[self.ci]["y0"]
            return True
        return False

    def add(self, text, size, color, bold, underline=False, gap=14, indent=0):
        col = self.cols[self.ci]
        probe = TypedText(col["x"] + indent, 0, text, size, color, col["w"] - indent, bold, False, align="left")
        need = probe.height + gap + (8 if underline else 0)
        if not self.fits(need):
            if not self.next_col():
                return False
            col = self.cols[self.ci]
        tt = TypedText(col["x"] + indent, self.y, text, size, color, col["w"] - indent, bold, False, align="left")
        tt.plus = True
        speed = max(R.SPEED, 0.1)
        self.acts.append(Act("type", typed=tt, dur=max(0.6, tt.total / NB_CPS) / speed, pause=NB_PAUSE / speed))
        if underline:
            ul = Underline(col["x"] + indent, self.y + tt.height - 4, max(tt.widths), color)
            self.acts.append(Act("type", typed=ul, dur=0.35))
        self.y += tt.height + gap + (8 if underline else 0)
        return True

    def finish(self):
        return CogSlide(self.base, self.acts, hold=1.0)


def _items_for_step(st, idx):
    """Qadamni (matn, o'lcham, rang, qalin, tagchiziq) qatorlariga aylantiradi."""
    out = []
    title = fix_text(st.get("title", ""))
    if title:
        out.append((f"{idx}) {title}", 34, BLACK, True, False, 12))
    nodes = st.get("diagram") or (C._flow_to_nodes(st["flow"]) if st.get("flow") else None)
    if nodes:
        out.append((chain_text(nodes), 36, BLUE, False, False, 8))
    for ln in st.get("lines", []):
        style, text = ln.get("style", "note"), ln.get("text", "")
        if style == "equation":
            out.append((text, 37, BLUE, False, False, 8))
        elif style == "result":
            out.append((text, 40, BLACK, True, True, 8))
        else:
            out.append((text, 33, GREEN, False, False, 8))
    return out


def build_slides(data):
    teachers = R.teachers_for(data.get("subject"))
    pages = []
    page = Page(data, teachers)
    first = True

    def put(item):
        nonlocal page
        text, size, color, bold, ul, gap = item
        if not page.add(text, size, color, bold, ul, gap):
            pages.append(page.finish())
            page = Page(data, teachers)
            page.add(text, size, color, bold, ul, gap)

    def step_height(items, width):
        total = 0
        for text, size, color, bold, ul, gap in items:
            probe = TypedText(0, 0, text, size, color, width, bold, False, align="left")
            total += probe.height + gap + (8 if ul else 0)
        return total

    def place_step(items):
        """Qadamni (ustun kengligiga qarab) sig'adigan ustun yoki sahifaga butunligicha joylaydi."""
        nonlocal page
        for _ in range(6):
            col = page.cols[page.ci]
            if step_height(items, col["w"]) <= page.remaining():
                break
            if page.next_col():
                continue
            pages.append(page.finish())
            page = Page(data, teachers)
        for item in items:
            put(item)
        page.y += 8  # qadamlar orasida bo'sh joy

    for i, st in enumerate(data.get("steps", []), 1):
        place_step(_items_for_step(st, i))
    answers = data.get("answers") or []
    for a in answers[:4]:
        put((f"Javob: {a.get('value', '')}", 42, BLACK, True, True, 10))
    pages.append(page.finish())
    return pages
