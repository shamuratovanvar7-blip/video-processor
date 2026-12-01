"""Qorong'i tema ("3Blue1Brown" uslubi): to'q ko'k fon, sariq sarlavha, qutilar va o'qlar zanjiri.

JSON sxema render.py dagi bilan bir xil; qadamda ixtiyoriy "flow" maydoni bor:
  "flow": [{"text": "8 g H₂", "op": "÷ molyar massa"}, {"text": "4 mol H₂", "op": "× mol nisbati"}, {"text": "72 g H₂O"}]
(op, shu qutidan keyingi o'q ustida yoziladigan amal.)
"""
import os

from PIL import Image, ImageDraw

import render as R
from render import H, W, Slide, fix_text, rich_draw, rich_width

BG = (9, 22, 49)
TITLE = (236, 200, 110)
WHITE = (238, 242, 250)
MUTED = (96, 114, 152)
HEADER = (134, 153, 192)
ARROW = (84, 106, 150)
BOXFILL = (17, 33, 63)
EDGE_BLUE, TXT_BLUE = (138, 168, 232), (176, 198, 240)
EDGE_YEL, TXT_YEL = (242, 192, 92), (242, 205, 120)
EDGE_GRN, TXT_GRN = (122, 204, 172), (160, 218, 195)

KIND = "sans"  # CMU Serif Roman (videodagidek, yupqa kitob shrifti)


def _lh(kind, size):
    a, d = R.font(kind, size).getmetrics()
    return a + d


def _transparent():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


# ---------------------------------------------------------------- asosiy qismlar
def base_frame(header, title, teachers):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    rich_draw(d, 44, 30, header, KIND, 24, HEADER)
    if title:
        size = 54
        while rich_width(title, KIND, size) > W - 120 and size > 30:
            size -= 2
        rich_draw(d, (W - rich_width(title, KIND, size)) / 2, 84, title, KIND, size, TITLE)
    if teachers:
        txt = ("Ustoz: " if len(teachers) == 1 else "Ustozlar: ") + ", ".join(teachers)
        rich_draw(d, W - 44 - rich_width(txt, KIND, 20), H - 44, txt, KIND, 20, MUTED)
    return im


def text_layer(text, size, fill, maxw=1120):
    return R.text_strip(fix_text(text), KIND, size, fill, "center", maxw=maxw, line_gap=1.3)


def box_layer(text, size, edge, fg, maxw=1000):
    text = fix_text(text)
    lines = R.wrap(text, KIND, size, maxw - 70)
    lh = int(_lh(KIND, size) * 1.05)
    tw = max(rich_width(l, KIND, size) for l in lines)
    bw, bh = int(tw + 70), lh * len(lines) + 34
    im = Image.new("RGBA", (W, bh + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0 = (W - bw) // 2
    d.rounded_rectangle((x0, 3, x0 + bw, 3 + bh), 18, fill=BOXFILL, outline=edge, width=3)
    for i, ln in enumerate(lines):
        rich_draw(d, (W - rich_width(ln, KIND, size)) / 2, 3 + 17 + i * lh, ln, KIND, size, fg)
    return im


def item_layer(item):
    style = item.get("style", "note")
    text = item.get("text", "")
    if style == "equation":
        return text_layer(text, 54, WHITE)
    if style == "result":
        return text_layer(text, 54, TITLE)
    if style == "badge":
        return box_layer(text, 38, EDGE_BLUE, TXT_BLUE)
    if style == "box":
        return box_layer(text, 44, EDGE_YEL, TXT_YEL)
    return text_layer(text, 36, MUTED)


def flow_layers(nodes, yc):
    """Qutilar va o'qlar zanjiri. Har bir qatlam (qutini + undan oldingi o'qni) birga ochadi."""
    nodes = [dict(n, text=fix_text(n.get("text", "")), op=fix_text(n.get("op", ""))) for n in nodes]
    fs = 40
    while True:
        bw = [max(150, int(rich_width(n["text"], KIND, fs)) + 56) for n in nodes]
        gaps = [max(150, int(rich_width(n["op"], KIND, fs - 6)) + 50) for n in nodes[:-1]]
        total = sum(bw) + sum(gaps)
        if total <= W - 70 or fs <= 22:
            break
        fs -= 2
    bh = 92
    x = (W - total) / 2
    layers = []
    n = len(nodes)
    for i, nd in enumerate(nodes):
        layer = _transparent()
        d = ImageDraw.Draw(layer)
        if i > 0:  # oldingi o'q
            gx0 = x - gaps[i - 1]
            ay = yc
            col = EDGE_YEL if i == n - 1 else ARROW
            d.line((gx0 + 6, ay, x - 24, ay), fill=col, width=4)
            d.polygon([(x - 6, ay), (x - 30, ay - 14), (x - 30, ay + 14)], fill=col)
            op = nodes[i - 1]["op"]
            if op:
                rich_draw(d, gx0 + (gaps[i - 1] - rich_width(op, KIND, fs - 6)) / 2, ay - 14 - _lh(KIND, fs - 6),
                          op, KIND, fs - 6, WHITE)
        edge, txt = (EDGE_BLUE, TXT_BLUE) if i == 0 else ((EDGE_GRN, TXT_GRN) if i == n - 1 else (EDGE_YEL, TXT_YEL))
        d.rounded_rectangle((x, yc - bh / 2, x + bw[i], yc + bh / 2), 16, fill=BOXFILL, outline=edge, width=3)
        rich_draw(d, x + (bw[i] - rich_width(nd["text"], KIND, fs)) / 2, yc - _lh(KIND, fs) / 2, nd["text"], KIND, fs, txt)
        layers.append(layer)
        x += bw[i] + (gaps[i] if i < n - 1 else 0)
    return layers


# ---------------------------------------------------------------- slaydlar
def _layout(step_items, flow, y0=185, y1=660):
    """(qatlam, y) ro'yxati va har biri uchun o'qish vaqti. Blok [y0, y1] oralig'ida vertikal markazlanadi."""
    pre = [(item_layer(it), it.get("text", "")) for it in step_items]
    gap = 30
    flow_h = 150 if flow else 0
    total = sum(l.height for l, _ in pre) + gap * max(len(pre) - 1, 0) + flow_h
    y = y0 + max(0, (y1 - y0 - total) // 2)
    items, reveals = [], []
    for lay, txt in pre:
        items.append((lay, y))
        reveals.append(R.reading_time(fix_text(txt), 0.7, 0.02))
        y += lay.height + gap
    if flow:
        for lay in flow_layers(flow, y + 60):
            items.append((lay, 0))
            reveals.append(1.3)
    return items, reveals


def build_slides(data):
    subject = "Biologiya" if str(data.get("subject", "")).lower().startswith("bio") else "Kimyo"
    teachers = R.teachers_for(data.get("subject"))
    mode = "theory" if data.get("mode") == "theory" else "problem"
    kind = "Nazariya" if mode == "theory" else "Masala yechimi"
    header = f"{subject} | {kind}: {fix_text(data.get('title', ''))}"
    slides = []

    for st in data.get("steps", []):
        base = base_frame(header, fix_text(st.get("title", "")), teachers)
        items, reveals = _layout(st.get("lines", []), st.get("flow"))
        slides.append(Slide(base, items, None, None, hold=1.0, reveal=reveals, say=st.get("narration")))

    rules = (data.get("rules") or []) if os.getenv("SHOW_RULES", "0") == "1" else []
    if rules:
        base = base_frame(header, "Esda saqlang", teachers)
        items, reveals, y = [], [], 200
        for i, r in enumerate(rules[:6]):
            lay = text_layer(f"{i + 1}.  {r}", 42, WHITE, maxw=1080)
            items.append((lay, y))
            reveals.append(R.reading_time(fix_text(r), 0.9, 0.03))
            y += lay.height + 26
        slides.append(Slide(base, items, None, None, hold=1.6, reveal=reveals,
                            say=data.get("rules_narration") if os.getenv("VOICE_SUMMARY", "1") == "1" else None))

    answers = data.get("answers") or []
    if answers:
        base = base_frame(header, "Javob", teachers)
        items, reveals, y = [], [], 230
        for a in answers[:5]:
            lab = text_layer(a.get("label", ""), 34, MUTED)
            val = text_layer(a.get("value", ""), 64, TITLE)
            items.append((lab, y))
            items.append((val, y + lab.height))
            reveals += [0.5, 1.1]
            y += lab.height + val.height + 24
        slides.append(Slide(base, items, None, None, hold=2.4, reveal=reveals,
                            say=data.get("answers_narration") if os.getenv("VOICE_SUMMARY", "1") == "1" else None))
    return slides
