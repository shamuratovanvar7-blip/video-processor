"""Dars uslubi (zamonaviy slaydlar): har bir bo'lim alohida slayd, tepada to'q ko'k sarlavha polosasi va rangli raqam,
ichida kartochkalar (atama, tenglama, natija, xulosa), pastda progress polosa va ustoz ismi.
Birinchi slayd: katta mavzu nomi. JSON formati `notes` bilan bir xil (steps[].lines[].style: item|note|equation|result|box).
"""
import os

from PIL import Image, ImageDraw

import render as R
import render_cognito as C
from render import H, W, fix_text
from render_cognito import Act, CogSlide, TypedText

C.STYLE = "cmu"
NAVY = (16, 30, 74)
INK = (28, 34, 64)
MUTED = (120, 128, 150)
BG = (246, 248, 252)
CARD = (255, 255, 255)
CARD_EDGE = (222, 228, 240)
TERM = (36, 84, 214)
EQ_FILL, EQ_EDGE = (255, 247, 214), (240, 196, 80)
OK_FILL, OK_EDGE = (225, 245, 233), (70, 170, 110)
ACCENTS = [(45, 98, 230), (20, 150, 140), (236, 126, 40), (132, 84, 200), (200, 52, 84), (30, 130, 190)]

CPS = float(os.getenv("LESSON_CPS", "28"))
X0, X1 = 70, W - 70            # kartochkalar chegarasi
Y0, Y1 = 142, 646              # kartochkalar uchun vertikal oraliq
GAP = 14


def _dur(n):
    return max(0.4, n / CPS) / max(R.SPEED, 0.1)


def _blank():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def _rr(d, box, r, fill=None, edge=None, width=2):
    d.rounded_rectangle(box, r, fill=fill, outline=edge, width=width)


def _tw(text, size, bold):
    return C.rt_width(text, size, bold)


# ---------------------------------------------------------------- umumiy ramka (tepa polosa, pastki progress)
def _frame(title, num, total, accent, teachers, series):
    im = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 108), fill=NAVY)
    d.rectangle((0, 108, W, 114), fill=accent)
    d.ellipse((34, 24, 94, 84), fill=accent)
    t = str(num)
    C.rt_draw(d, 64 - _tw(t, 36, True) / 2, 54 - C.F(36, True).getmetrics()[0] * 0.62, t, 36, (255, 255, 255), True)
    # pastki qism: ustoz ismi va progress
    names = ", ".join(teachers or [])
    if names:
        C.rt_draw(d, 40, H - 40, names + ("  \u2022  " + series if series else ""), 21, MUTED, False)
    bw, seg = 360, 0
    if total > 1:
        seg = (bw - 8 * (total - 1)) / total
        x = W - 40 - bw
        for i in range(total):
            d.rounded_rectangle((x, H - 34, x + seg, H - 26), 4, fill=accent if i < num else (212, 218, 232))
            x += seg + 8
    return im


def _title_acts(title, cont):
    size = 54
    txt = fix_text(title) + (" (davomi)" if cont else "")
    while _tw(txt, size, True) > W - 260 and size > 28:
        size -= 2
    tt = TypedText(124, 54 - size * 0.64, txt, size, (255, 255, 255), W - 200, True, False, align="left")
    return [Act("type", typed=tt, dur=_dur(tt.total))]


# ---------------------------------------------------------------- kartochkalar
def _split_term(text):
    term, sep, rest = text.partition(" \u2014 ")
    if not sep:
        term, sep, rest = text.partition(" - ")
    return (term, rest) if sep else (None, text)


def _measure(ln, k):
    st, text = ln.get("style", "item"), fix_text(ln.get("text", ""))
    w = X1 - X0
    if st in ("equation",):
        return TypedText(0, 0, text, int(46 * k), INK, w - 80, True, False).height + 34
    if st in ("result",):
        return TypedText(0, 0, text, int(38 * k), INK, w - 150, True, False, align="left").height + 30
    if st in ("box", "bar", "ybox"):
        return TypedText(0, 0, text, int(38 * k), (255, 255, 255), w - 90, True, False).height + 40
    term, rest = _split_term(text)
    if term and st in ("item", "badge", "arrow", "mint"):
        h = TypedText(0, 0, term, int(36 * k), TERM, w - 90, True, False, align="left").height
        h += TypedText(0, 0, rest, int(32 * k), INK, w - 90, False, False, align="left").height
        return h + 34
    return TypedText(0, 0, text, int(34 * k), INK, w - 60, False, False, align="left").height + 18


def _card(ln, y, k, accent):
    """Kartochka: (fade qatlami, [terish harakatlari], balandlik)."""
    st, text = ln.get("style", "item"), fix_text(ln.get("text", ""))
    w = X1 - X0
    lay = _blank()
    d = ImageDraw.Draw(lay)
    acts = []
    if st == "equation":
        tt = TypedText(W / 2, y + 17, text, int(46 * k), INK, w - 80, True, False)
        h = tt.height + 34
        _rr(d, (X0, y, X1, y + h), 22, EQ_FILL, EQ_EDGE, 3)
        acts = [Act("type", typed=tt, dur=_dur(tt.total))]
    elif st == "result":
        tt = TypedText(X0 + 96, y + 15, text, int(38 * k), INK, w - 150, True, False, align="left")
        h = tt.height + 30
        _rr(d, (X0, y, X1, y + h), 22, OK_FILL, OK_EDGE, 3)
        cx, cy = X0 + 48, y + h / 2
        d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=OK_EDGE)
        d.line([(cx - 11, cy + 1), (cx - 3, cy + 10), (cx + 12, cy - 9)], fill=(255, 255, 255), width=6, joint="curve")
        acts = [Act("type", typed=tt, dur=_dur(tt.total))]
    elif st in ("box", "bar", "ybox"):
        tt = TypedText(W / 2, y + 20, text, int(38 * k), (255, 255, 255), w - 90, True, False)
        h = tt.height + 40
        _rr(d, (X0, y, X1, y + h), 24, NAVY)
        d.rounded_rectangle((X0, y, X0 + 14, y + h), 7, fill=accent)
        acts = [Act("type", typed=tt, dur=_dur(tt.total))]
    else:
        term, rest = _split_term(text)
        if term and st in ("item", "badge", "arrow", "mint"):
            t1 = TypedText(X0 + 44, y + 14, term, int(36 * k), TERM, w - 90, True, False, align="left")
            t2 = TypedText(X0 + 44, y + 14 + t1.height + 2, rest, int(32 * k), INK, w - 90, False, False, align="left")
            h = t1.height + t2.height + 34
            _rr(d, (X0, y, X1, y + h), 20, CARD, CARD_EDGE, 2)
            d.rounded_rectangle((X0, y + 10, X0 + 10, y + h - 10), 5, fill=accent)
            acts = [Act("type", typed=t1, dur=_dur(t1.total)), Act("type", typed=t2, dur=_dur(t2.total))]
        else:
            tt = TypedText(X0 + 40, y + 9, text, int(34 * k), INK, w - 60, False, False, align="left")
            h = tt.height + 18
            r = 6
            cy = y + 9 + tt.lh * 0.52
            d.ellipse((X0 + 14 - r, cy - r, X0 + 14 + r, cy + r), fill=accent)
            acts = [Act("type", typed=tt, dur=_dur(tt.total))]
    return lay, acts, h


def _section_slides(title, num, total, accent, lines, narration, teachers, series):
    """Bo'lim -> bir yoki bir necha slayd (sig'masa 'davomi')."""
    lines = [l for l in lines if str(l.get("text", "")).strip()]
    for k in (1.3, 1.2, 1.1, 1.0, 0.92, 0.84, 0.76, 0.7):
        if sum(_measure(l, k) for l in lines) + GAP * max(len(lines) - 1, 0) <= Y1 - Y0:
            chunks = [lines]
            break
    else:
        k, chunks, cur, hh = 0.76, [], [], 0
        for l in lines:
            m = _measure(l, k) + GAP
            if cur and hh + m > Y1 - Y0:
                chunks.append(cur)
                cur, hh = [], 0
            cur.append(l)
            hh += m
        if cur:
            chunks.append(cur)
    out = []
    for ci, chunk in enumerate(chunks):
        base = _frame(title, num, total, accent, teachers, series)
        acts = _title_acts(title, ci > 0)
        used = sum(_measure(l, k) for l in chunk) + GAP * (len(chunk) - 1)
        y = Y0 + max((Y1 - Y0 - used) * 0.2, 0)  # biroz yuqoriroqdan boshlanadi
        for ln in chunk:
            lay, a, h = _card(ln, y, k, accent)
            acts.append(Act("fade", layer=lay, dur=0.25))
            acts += a
            y += h + GAP
        say = narration if ci == 0 else None
        out.append(CogSlide(base, acts, hold=1.5, say=say))
    return out


# ---------------------------------------------------------------- birinchi slayd
def _cover(data, teachers, series):
    im = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(im)
    for cx, cy, r, c in ((1130, 130, 210, (28, 48, 112)), (1190, 620, 150, (24, 40, 98)), (90, 640, 120, (24, 40, 98))):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    acts = []
    chip = fix_text(series or "KIMYO").upper()
    cw = _tw(chip, 26, True) + 56
    lay = _blank()
    _rr(ImageDraw.Draw(lay), (W / 2 - cw / 2, 150, W / 2 + cw / 2, 200), 25, ACCENTS[0])
    ct = TypedText(W / 2, 156, chip, 26, (255, 255, 255), cw, True, False)
    acts += [Act("fade", layer=lay, dur=0.25), Act("type", typed=ct, dur=_dur(ct.total))]
    title = fix_text(data.get("title", ""))
    size = 78
    tt = TypedText(W / 2, 250, title, size, (255, 255, 255), W - 240, True, False)
    while tt.height > 230 and size > 40:
        size -= 4
        tt = TypedText(W / 2, 250, title, size, (255, 255, 255), W - 240, True, False)
    acts.append(Act("type", typed=tt, dur=_dur(tt.total)))
    ly = 250 + tt.height + 28
    lay = _blank()
    ImageDraw.Draw(lay).rounded_rectangle((W / 2 - 60, ly, W / 2 + 60, ly + 8), 4, fill=ACCENTS[2])
    acts.append(Act("fade", layer=lay, dur=0.25))
    if teachers:
        t = ("Ustoz: " if len(teachers) == 1 else "Ustozlar: ") + ", ".join(teachers)
        st = TypedText(W / 2, ly + 40, t, 32, (190, 204, 240), W - 240, False, False)
        acts.append(Act("type", typed=st, dur=_dur(st.total)))
    return CogSlide(im, acts, hold=1.2, say=data.get("intro_narration"))


def build_slides(data):
    teachers = R.teachers_for(data.get("subject"))
    series = os.getenv("NOTES_SERIES", "") or ("UMUMIY BIOLOGIYA" if str(data.get("subject", "")).lower().startswith("bio") else "UMUMIY KIMYO")
    steps = list(data.get("steps", []))
    answers = [a for a in (data.get("answers") or [])[:3] if str(a.get("value", "")).strip()]
    total = len(steps) + (1 if answers else 0)
    slides = [_cover(data, teachers, series)]
    for i, st in enumerate(steps, 1):
        slides += _section_slides(fix_text(st.get("title", "")), i, total, ACCENTS[(i - 1) % len(ACCENTS)],
                                  st.get("lines", []), st.get("narration"), teachers, series)
    if answers:
        lines = [{"text": (a.get("label") or "Javob") + ": " + str(a.get("value", "")), "style": "box"} for a in answers]
        n = os.getenv("VOICE_SUMMARY", "1") == "1" and data.get("answers_narration") or None
        slides += _section_slides("Xulosa", total, total, ACCENTS[(total - 1) % len(ACCENTS)], lines, n, teachers, series)
    return slides
