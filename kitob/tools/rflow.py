"""Flow layout for reaction sections in the card style (see reaction_style.py for the look).

    import sys; sys.path.insert(0, "/home/user/video-processor/kitob/tools")
    import pymupdf, rflow as rf
    src = pymupdf.open("Kimyo_1-qism_yakuniy_v18_namuna85.pdf")           # original pages (read only)
    fl = rf.Flow(src)                                                      # builds body-only pages (no header / footer)
    fl.add(rf.raw(70, (57, 78, 553, 190)))                                 # copy a region of source page 70 as it is
    fl.add_section(5, "Asosli oksidlar — Kimyoviy xossalari", subhead=..., ...)   # macro, see add_section
    out = fl.finish()                                                      # pymupdf.Document: one blank-header page per output page
    out.save("xK.pdf")

Every block is a dict {"kind": ...}; flat kinds:
  heading(num, title)                         numbered circle + title (keep-with-next is automatic)
  pills(items=[(text, 'n'|'y')], ops=['+','='])      equation capsules
  dashed(text)                                dashed general-formula box
  general(items=[(eq, note_or_None)])         full-width cards (eq + grey note)
  note(lines, term=False)                     arrow-marked info card, one string per line (last line in blue if term)
  cards(items, ncols=2)                       example cards, row-wise order
  bar(text)                                   full-width light sub-heading bar (e.g. "a) Kislotalar bilan reaksiyasi")
  subhead(text)                               blue sub-heading line
  callout(parts=[(text, colour|None)])        info box with thick left edge, wrapped text
  triple(cols=[dict(label, items, no=False)]) three framed columns with capsule labels
  para(parts, size=None)                      plain wrapped text (parts as in callout)
  raw(page_no, rect)                          copy rect (pt) of source page `page_no` (1-based) at the same x
Equation strings: plain text; a digit after a letter or ")" is a subscript; "→" "↑" "↓" "=" are fine.
"""
import re
import pymupdf
import reaction_style as rs
from reaction_style import (Canvas, card, pill, pill_c, triangle, runs_of, ACCENT, CARD, PILL, TERM, TITLE, NUM, GRAY, BLACK,
                            RED, RED_FILL, RED_TEXT, Y_FILL, Y_LINE, Y_TEXT, X0, X1)

W = X1 - X0
DEFAULT = dict(CH=19.5, STEP=23.5, FS=10.4, SEC_GAP=9.5, HEAD=25.0, PILL_H=20.5, GAP=4.5)


# ---------------------------------------------------------------- block constructors
def heading(num, title): return dict(kind="heading", num=num, title=title)
def pills(items, ops): return dict(kind="pills", items=items, ops=ops)
def dashed(text): return dict(kind="dashed", text=text)
def general(items): return dict(kind="general", items=items)
def note(lines, term=False): return dict(kind="note", lines=lines, term=term)
def cards(items, ncols=2): return dict(kind="cards", items=items, ncols=ncols)
def bar(text): return dict(kind="bar", text=text)
def subhead(text): return dict(kind="subhead", text=text)
def callout(parts): return dict(kind="callout", parts=parts)
def triple(cols): return dict(kind="triple", cols=cols)
def para(parts, size=None): return dict(kind="para", parts=parts, size=size)
def raw(page_no, rect): return dict(kind="raw", page=page_no, rect=tuple(rect))
def raw_aligned(page_no, rect):
    """like raw(), but shifts the copy horizontally so the page's card column (x 43.1 or 57.4 on the source page)
    lines up with the flow layout (x 57.5).  Use it for every region copied from a page whose cards start at x~43."""
    return dict(kind="raw", page=page_no, rect=tuple(rect), align=True)


def body_x(page):
    """left edge of the card column of a source page: 43.1 or 57.4 (most frequent wide frame; None if none found)"""
    import collections
    c = collections.Counter()
    for dr in page.get_drawings():
        r = dr["rect"]
        if r.width > 440 and r.height > 30 and 60 < r.y0 < 780 and r.x0 > 30:
            c[43.1 if r.x0 < 50 else 57.4] += 1
    if not c:
        return None
    return c.most_common(1)[0][0]


def section(num, title, pills_=None, ops=None, dashed_=None, general_=None, note_=None, note_term=False, cards_=None, ncols=2):
    """macro -> list of flat blocks"""
    out = [heading(num, title)]
    if dashed_: out.append(dashed(dashed_))
    if pills_: out.append(pills(pills_, ops or []))
    if general_: out.append(general(general_))
    if note_: out.append(note(note_, note_term))
    if cards_: out.append(cards(cards_, ncols))
    return out


# ---------------------------------------------------------------- drawing
def _wrap(cv, parts, fs, maxw):
    words = []
    for txt, col in parts:
        for w_ in re.findall(r"\s*\S+\s*", txt):
            words.append((w_, col or BLACK))
    lines, cur, cw = [], [], 0.0
    for w_, col in words:
        ww = cv.width([(w_.rstrip(), "n")], fs)
        if cur and cw + ww > maxw:
            lines.append(cur); cur, cw = [], 0.0
        if not cur:
            w_ = w_.lstrip()
        cur.append((w_, col)); cw += cv.width([(w_, "n")], fs)
    if cur:
        lines.append(cur)
    return lines


def draw_block(page, cv, b, y, p, src=None):
    """draws block b with its top at y; returns the y of its bottom edge"""
    k = b["kind"]
    if k == "heading":
        cy = y + 11
        page.draw_circle((X0 + 11, cy), 11, color=None, fill=NUM)
        num = str(b["num"])
        cv.text(X0 + 11 - cv.width([(num, "n")], 12) / 2, cy + 4.2, [(num, "n")], 12, (1, 1, 1))
        r_ = runs_of(b["title"])
        if cv.width(r_, 13.2) > W - 34:                      # long title -> two lines
            words = b["title"].split(" ")
            l1, l2 = [], []
            for w_ in words:
                (l1 if cv.width(runs_of(" ".join(l1 + [w_])), 13.2) <= W - 34 and not l2 else l2).append(w_)
            cv.text(X0 + 30, cy - 3.0, runs_of(" ".join(l1)), 13.2, TITLE)
            cv.text(X0 + 30, cy + 12.4, runs_of(" ".join(l2)), 13.2, TITLE)
            return y + p["HEAD"] + 14
        cv.text(X0 + 30, cy + 4.6, r_, 13.2, TITLE)
        return y + p["HEAD"] - 2
    if k == "subhead":
        cv.text(X0 + 1, y + 11, runs_of(b["text"]), 12.2, TERM)
        return y + 17
    if k == "bar":
        sh = page.new_shape()
        sh.draw_rect(pymupdf.Rect(X0, y, X1, y + 19), radius=0.5)
        sh.finish(color=ACCENT, fill=PILL, width=0.9)
        sh.commit()
        r_ = runs_of(b["text"])
        cv.text(X0 + 12, y + 9.5 + 3.6, r_, 10.6, TERM)
        return y + 19
    if k == "dashed":
        dh = 21.0
        sh = page.new_shape()
        sh.draw_rect(pymupdf.Rect(X0, y, X1, y + dh), radius=0.22)
        sh.finish(color=ACCENT, fill=(1, 1, 1), width=1.0, dashes="[3 2.5] 0")
        sh.commit()
        r_ = runs_of(b["text"]); wd = cv.width(r_, p["FS"] + 0.5)
        cv.text(X0 + (W - wd) / 2, y + dh / 2 + 3.8, r_, p["FS"] + 0.5, BLACK)
        return y + dh
    if k == "pills":
        ph = p["PILL_H"]; fsz = 11.4                         # larger bold capsules
        rr = [(runs_of(t), kd) for t, kd in b["items"]]
        ws = [cv.width(r, fsz, True) + 24 for r, _ in rr]
        ops = b["ops"]
        tot = sum(ws) + sum(cv.width([(o, "n")], 11.5, True) + 20 for o in ops)
        x = X0 + max(0, (W - tot) / 2)
        if tot > W:                                          # very long row: shrink the font a little
            fsz = 11.4 * W / tot * 0.98
            ws = [cv.width(r, fsz, True) + 20 for r, _ in rr]
            tot = sum(ws) + sum(cv.width([(o, "n")], 11.5, True) + 16 for o in ops)
            x = X0 + max(0, (W - tot) / 2)
        for i, ((r, kd), w) in enumerate(zip(rr, ws)):
            pill(page, x, y, w, ph, kd)
            cv.text(x + (w - cv.width(r, fsz, True)) / 2, y + ph / 2 + fsz * 0.34, r, fsz, Y_TEXT if kd == "y" else TERM, True)
            x += w
            if i < len(ops):
                ow = cv.width([(ops[i], "n")], 11.5, True)
                gap = 10 if tot <= W else 8
                cv.text(x + gap, y + ph / 2 + 4.0, [(ops[i], "n")], 11.5, GRAY, True)
                x += ow + 2 * gap
        return y + ph
    if k == "general":
        for eq, nt in b["items"]:
            card(page, X0, y, W, p["CH"])
            x = cv.text(X0 + 13, y + p["CH"] / 2 + 3.6, runs_of(eq), p["FS"], BLACK)
            if nt:
                cv.text(x + 6, y + p["CH"] / 2 + 3.4, [(nt, "n")], p["FS"] - 1, GRAY)
            y += p["STEP"]
        return y - (p["STEP"] - p["CH"])
    if k == "note":
        lines = b["lines"]
        nh = 8 + 13.5 * len(lines)
        card(page, X0, y, W, nh)
        triangle(page, X0 + 11, y + 8.2, 7)
        for i, ln in enumerate(lines):
            col = TERM if (b.get("term") and i == len(lines) - 1) else BLACK
            cv.text(X0 + 24, y + 13.6 + 13.5 * i, runs_of(ln), p["FS"] - 0.4, col)
        return y + nh
    if k == "cards":
        nc = b.get("ncols", 2)
        gap = 14
        cw = (W - gap * (nc - 1)) / nc
        items = b["items"]
        for i in range(0, len(items), nc):
            for j in range(nc):
                if i + j < len(items):
                    x = X0 + j * (cw + gap)
                    card(page, x, y, cw, p["CH"])
                    cv.text(x + 13, y + p["CH"] / 2 + 3.6, runs_of(items[i + j]), p["FS"], BLACK)
            y += p["STEP"]
        return y - (p["STEP"] - p["CH"])
    if k == "callout":
        fs, pad, lh = p["FS"] + 0.4, 15.0, p["FS"] + 4.4
        lines = _wrap(cv, b["parts"], fs, W - pad - 14)
        hh = 10 + lh * len(lines)
        sh = page.new_shape()
        sh.draw_rect(pymupdf.Rect(X0, y, X0 + 12, y + hh), radius=0.3); sh.finish(color=None, fill=ACCENT)
        sh.draw_rect(pymupdf.Rect(X0 + 4.5, y, X1, y + hh), radius=0.16); sh.finish(color=None, fill=CARD)
        sh.commit()
        for i, ln in enumerate(lines):
            x = X0 + pad
            for w_, col in ln:
                x = cv.text(x, y + 8.5 + lh * i + 3.2, runs_of(w_), fs, col)
        return y + hh
    if k == "para":
        fs = b.get("size") or p["FS"]
        lh = fs + 4.2
        lines = _wrap(cv, b["parts"], fs, W - 6)
        for i, ln in enumerate(lines):
            x = X0 + 3
            for w_, col in ln:
                x = cv.text(x, y + fs + lh * i, runs_of(w_), fs, col)
        return y + lh * len(lines)
    if k == "triple":
        fw = (W - 20) / 3
        nrows = max(len(c["items"]) for c in b["cols"])
        fh = 10 + 17.5 + 9 + nrows * p["STEP"] - (p["STEP"] - p["CH"]) + 10
        for ci, col in enumerate(b["cols"]):
            fx = X0 + ci * (fw + 10)
            sh = page.new_shape()
            sh.draw_rect(pymupdf.Rect(fx, y, fx + fw, y + fh), radius=0.07)
            sh.finish(color=(0.80, 0.90, 0.88), fill=(1, 1, 1), width=0.8)
            sh.commit()
            no = col.get("no")
            lab = runs_of(col["label"])
            lw = cv.width(lab, 9.6) + 20
            pill_c(page, fx + 10, y + 10, lw, 17.5, RED if no else ACCENT, RED_FILL if no else PILL)
            cv.text(fx + 20, y + 10 + 8.75 + 3.4, lab, 9.6, RED_TEXT if no else TERM)
            yy = y + 10 + 17.5 + 9
            for eq in col["items"]:
                card(page, fx + 10, yy, fw - 20, p["CH"], accent=RED if no else ACCENT, fill=(0.992, 0.965, 0.955) if no else CARD)
                cv.text(fx + 22, yy + p["CH"] / 2 + 3.6, runs_of(eq), p["FS"], BLACK)
                yy += p["STEP"]
        return y + fh
    if k == "raw":
        r = pymupdf.Rect(b["rect"])
        dx = 0.0
        if b.get("align"):
            bx = body_x(src[b["page"] - 1])
            dx = (X0 - bx) if bx is not None else 0.0
        page.show_pdf_page(pymupdf.Rect(r.x0 + dx, y, r.x1 + dx, y + r.height), src, b["page"] - 1, clip=r)
        return y + r.height
    raise ValueError("unknown block kind " + k)


def _predgap(b, p, first):
    if first:
        return 0.0
    k = b["kind"]
    if k in ("heading",):
        return p["SEC_GAP"]
    if k == "raw":
        return 8.0
    return p["GAP"]


class Flow:
    def __init__(self, src, params=None, top=76.0, bottom=772.0):
        self.src, self.p = src, dict(DEFAULT, **(params or {}))
        self.top, self.bottom = top, bottom
        self.doc = pymupdf.open()
        self.page = None
        self.cv = None
        self.y = top
        self.first = True
        self._scratch = pymupdf.open().new_page(width=595, height=842)
        self.n_pages = 0

    def _height(self, b):
        cv = Canvas(self._scratch)
        end = draw_block(self._scratch, cv, b, 0.0, self.p, self.src)
        cv.ops = []
        return end

    def _new_page(self):
        if self.cv is not None:
            self.cv.flush()
        self.page = self.doc.new_page(width=595, height=842)
        self.cv = Canvas(self.page)
        self.y, self.first = self.top, True
        self.n_pages += 1

    def add(self, blocks):
        blocks = [blocks] if isinstance(blocks, dict) else list(blocks)
        i = 0
        while i < len(blocks):
            unit = [blocks[i]]
            if blocks[i]["kind"] == "heading" and i + 1 < len(blocks):          # keep heading with the next block
                unit.append(blocks[i + 1])
            i += len(unit)
            hs = [self._height(b) for b in unit]
            gaps = [_predgap(b, self.p, False) for b in unit]
            need = hs[0] + sum(gaps[j] + hs[j] for j in range(1, len(unit)))
            if self.page is None:
                self._new_page()
            g0 = _predgap(unit[0], self.p, self.first)
            if self.y + g0 + need > self.bottom and not self.first:
                self._new_page(); g0 = 0.0
            if self.first:
                g0 = 0.0
            for j, b in enumerate(unit):
                self.y += g0 if j == 0 else gaps[j]
                self.y = draw_block(self.page, self.cv, b, self.y, self.p, self.src)
                self.first = False
            if self.y > self.bottom + 0.5 and self.first is False and need > self.bottom - self.top:
                raise ValueError("block taller than a page: %s" % unit[0]["kind"])

    def new_page(self):
        """force a page break"""
        if self.page is not None:
            self._new_page()

    def finish(self):
        if self.cv is not None:
            self.cv.flush()
        return self.doc
