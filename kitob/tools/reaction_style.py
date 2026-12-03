"""Draw reaction sections in the "cards" style (numbered heading, pill equation row, light cards with a curved accent
edge, two-column example cards) as pure vector + live text on a PDF page.

    import sys; sys.path.insert(0, "/home/user/video-processor/kitob/tools")
    import reaction_style as rs
    page = doc[84]
    rs.clear_body(page)                                   # removes the old body (text + graphics), keeps header / footer
    ok = rs.render(page, blocks, top=76, bottom=772)      # blocks: list of dicts, see below -> final y or None (does not fit)

blocks:
    dict(kind="cards2", items=[eq, eq, ...])              # 2-column example cards (row-wise order)
    dict(kind="section", num=2, title="Metall oksidi + suv → ishqor",
         pills=[("Metall oksidi","n"),("suv","n"),("ishqor","n")]   (+ signs between, "=" before the last; 'y' = yellow pill)
         pill_ops=["+", "="],
         general=[(eq, "(izoh)"), ...], cards=[eq, ...], note=[line, ...] or None, note_term=[...] last-line term colour)
Equation strings: plain text; a digit after a letter or ")" is a subscript; "→" and "↑" are supported.
"""
import pymupdf

HERE = "/home/user/video-processor/kitob"
STIX = pymupdf.Font(fontfile=f"{HERE}/fonts/stix/STIXTwoText-latin.ttf")
FALL = pymupdf.Font(fontfile="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
STIXB = pymupdf.Font(fontfile=f"{HERE}/fonts/stix/STIXTwoText-latin-bold.ttf")
FALLB = pymupdf.Font(fontfile="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
GREEK = pymupdf.Font(fontfile=f"{HERE}/fonts/stix/STIXTwoText-greek.ttf")

ACCENT = (1 / 255, 249 / 255, 198 / 255)            # #01F9C6
CARD = (235 / 255, 254 / 255, 250 / 255)            # light tint of the accent
PILL = (230 / 255, 254 / 255, 249 / 255)
TERM = (0, 0, 230 / 255)                            # #0000E6 text colour of the book
TITLE = (20 / 255, 32 / 255, 106 / 255)             # #14206A
NUM = (128 / 255, 0, 32 / 255)                      # #800020
GRAY = (0.42, 0.46, 0.47)
BLACK = (0, 0, 0)
Y_FILL, Y_LINE, Y_TEXT = (1.0, 0.98, 0.82), (0.89, 0.72, 0.0), (0.45, 0.33, 0.0)
X0, X1 = 57.5, 552.5


def clear_body(page, y0=62, y1=778):
    page.add_redact_annot(pymupdf.Rect(0, y0, page.rect.width, y1))
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,
                          text=pymupdf.PDF_REDACT_TEXT_REMOVE)


def runs_of(s):
    """plain string -> [(text, 'n'|'sub')]"""
    out, prev = [], ""
    for ch in s:
        sub = ch.isdigit() and (prev.isalpha() or prev == ")" or (out and out[-1][1] == "sub" and prev.isdigit()))
        st = "sub" if sub else "n"
        if out and out[-1][1] == st:
            out[-1] = (out[-1][0] + ch, st)
        else:
            out.append((ch, st))
        prev = ch
    return out


def _pieces(text, bold=False):
    """split text into chunks drawn with STIX, STIX greek or the fallback font (bold variants when bold=True)"""
    main, fb = (STIXB, FALLB) if bold else (STIX, FALL)
    res, cur, cf = [], "", None
    for ch in text:
        if main.has_glyph(ord(ch)) or ch.isspace(): f = main
        elif GREEK.has_glyph(ord(ch)): f = GREEK
        else: f = fb
        if cf is None or f is cf:
            cur += ch
        else:
            res.append((cur, cf)); cur = ch
        cf = f
    if cur:
        res.append((cur, cf))
    return res


class Canvas:
    def __init__(self, page):
        self.page = page
        self.ops = []          # (color, (x, y), chunk, font, size) in drawing (= reading) order

    def text(self, x, y, runs, size, color, bold=False):
        """runs: [(text, style)]; style n / sub ; returns end x"""
        for text, st in runs:
            sz = size * (0.68 if st in ("sub", "sup") else 1.0)
            yy = y + (size * 0.20 if st == "sub" else (-size * 0.38 if st == "sup" else 0))
            for chunk, f in _pieces(text, bold):
                szc = sz * (0.92 if f in (FALL, FALLB) else 1.0)
                self.ops.append((color, (x, yy), chunk, f, szc))
                x += f.text_length(chunk, fontsize=szc)
        return x

    def width(self, runs, size, bold=False):
        w = 0.0
        for text, st in runs:
            sz = size * (0.68 if st in ("sub", "sup") else 1.0)
            for chunk, f in _pieces(text, bold):
                w += f.text_length(chunk, fontsize=sz * (0.92 if f in (FALL, FALLB) else 1.0))
        return w

    def flush(self):
        """consecutive chunks of one colour share a TextWriter, so the text layer keeps the reading order"""
        tw, cur = None, None
        for color, pos, chunk, f, sz in self.ops:
            if color != cur:
                if tw is not None:
                    tw.write_text(self.page)
                tw, cur = pymupdf.TextWriter(self.page.rect, color=color), color
            tw.append(pos, chunk, font=f, fontsize=sz)
        if tw is not None:
            tw.write_text(self.page)
        self.ops = []


RED = (0.88, 0.35, 0.25)
RED_FILL, RED_TEXT = (1.0, 0.93, 0.90), (0.75, 0.22, 0.16)


def card(page, x, y, w, h, accent=ACCENT, fill=CARD):
    sh = page.new_shape()
    sh.draw_rect(pymupdf.Rect(x, y, x + 9, y + h), radius=0.4)
    sh.finish(color=None, fill=accent)
    sh.draw_rect(pymupdf.Rect(x + 3.0, y, x + w, y + h), radius=0.32)
    sh.finish(color=None, fill=fill)
    sh.commit()


def pill_c(page, x, y, w, h, line, fill):
    sh = page.new_shape()
    sh.draw_rect(pymupdf.Rect(x, y, x + w, y + h), radius=0.5)
    sh.finish(color=line, fill=fill, width=0.9)
    sh.commit()


def pill(page, x, y, w, h, kind):
    sh = page.new_shape()
    sh.draw_rect(pymupdf.Rect(x, y, x + w, y + h), radius=0.5)
    if kind == "y":
        sh.finish(color=Y_LINE, fill=Y_FILL, width=0.9)
    else:
        sh.finish(color=ACCENT, fill=PILL, width=0.9)
    sh.commit()


def triangle(page, x, y, s):
    sh = page.new_shape()
    sh.draw_polyline([(x, y), (x, y + s), (x + s * 0.9, y + s / 2)])
    sh.finish(color=None, fill=ACCENT, closePath=True)
    sh.commit()


def render(page, blocks, top=76, bottom=772, p=None):
    p = dict(CH=21.0, STEP=26.0, FS=10.6, SEC_GAP=11.0, HEAD=26.0, PILL_H=17.5) if p is None else p
    cv = Canvas(page)
    W = X1 - X0
    CW = (W - 14) / 2
    y = top
    for bi, b in enumerate(blocks):
        if bi:
            y += p["SEC_GAP"] if b["kind"] in ("section", "cards2") else 2
        if b["kind"] == "subhead":
            cv.text(X0 + 1, y + 11, runs_of(b["text"]), 12.2, TERM)
            y += 20
            continue
        if b["kind"] == "callout":
            import re as _re
            words = []
            for txt, col in b["parts"]:
                for w_ in _re.findall(r"\s*\S+\s*", txt):
                    words.append((w_, col or BLACK))
            fs, pad, lh = p["FS"] + 0.4, 15.0, p["FS"] + 4.4
            maxw = W - pad - 14
            lines, cur, cw = [], [], 0.0
            for w_, col in words:
                ww = cv.width([(w_.rstrip(), "n")], fs)
                if cur and cw + ww > maxw:
                    lines.append(cur); cur, cw = [], 0.0
                if not cur:
                    w_ = w_.lstrip()
                cur.append((w_, col)); cw += cv.width([(w_, "n")], fs)
            if cur: lines.append(cur)
            hh = 10 + lh * len(lines)
            sh = page.new_shape()
            sh.draw_rect(pymupdf.Rect(X0, y, X0 + 12, y + hh), radius=0.3); sh.finish(color=None, fill=ACCENT)
            sh.draw_rect(pymupdf.Rect(X0 + 4.5, y, X1, y + hh), radius=0.16); sh.finish(color=None, fill=CARD)
            sh.commit()
            for i, ln in enumerate(lines):
                x = X0 + pad
                for w_, col in ln:
                    x = cv.text(x, y + 8.5 + lh * i + 3.2, runs_of(w_), fs, col)
            y += hh + 8
            continue
        if b["kind"] == "triple":
            fw = (W - 20) / 3
            fh = 12 + 18 + 8 + 4 * p["STEP"] - (p["STEP"] - p["CH"]) + 10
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
            y += fh + 6
            continue
        if b["kind"] == "section":
            cy = y + 11
            page.draw_circle((X0 + 11, cy), 11, color=None, fill=NUM)
            cv.text(X0 + 11 - cv.width([(str(b["num"]), "n")], 12) / 2, cy + 4.2, [(str(b["num"]), "n")], 12, (1, 1, 1))
            cv.text(X0 + 30, cy + 4.6, runs_of(b["title"]), 13.2, TITLE)
            y += p["HEAD"] + 3
            if b.get("dashed"):
                dh = 22
                sh = page.new_shape()
                sh.draw_rect(pymupdf.Rect(X0, y, X1, y + dh), radius=0.22)
                sh.finish(color=ACCENT, fill=(1, 1, 1), width=1.0, dashes="[3 2.5] 0")
                sh.commit()
                r_ = runs_of(b["dashed"]); wd = cv.width(r_, p["FS"] + 0.6)
                cv.text(X0 + (W - wd) / 2, y + dh / 2 + 3.8, r_, p["FS"] + 0.6, BLACK)
                y += dh + 8
            if b.get("pills"):
                ph = p["PILL_H"]
                rr = [(runs_of(t), k) for t, k in b["pills"]]
                ws = [cv.width(r, 9.8) + 20 for r, _ in rr]
                ops = b["pill_ops"]
                tot = sum(ws) + sum(cv.width([(o, "n")], 10) + 18 for o in ops)
                x = X0 + (W - tot) / 2
                for i, ((r, k), w) in enumerate(zip(rr, ws)):
                    pill(page, x, y, w, ph, k)
                    cv.text(x + 10, y + ph / 2 + 3.4, r, 9.8, Y_TEXT if k == "y" else TERM)
                    x += w
                    if i < len(ops):
                        ow = cv.width([(ops[i], "n")], 10)
                        cv.text(x + 9, y + ph / 2 + 3.6, [(ops[i], "n")], 10, GRAY)
                        x += ow + 18
                y += ph + 7
            for eq, note in b.get("general", []):
                card(page, X0, y, W, p["CH"])
                e = runs_of(eq)
                x = cv.text(X0 + 13, y + p["CH"] / 2 + 3.6, e, p["FS"], BLACK)
                if note:
                    cv.text(x + 6, y + p["CH"] / 2 + 3.4, [(note, "n")], p["FS"] - 1, GRAY)
                y += p["STEP"]
            if b.get("general"):
                y += 3
            if b.get("note"):
                lines = b["note"]
                nh = 8 + 13.5 * len(lines)
                card(page, X0, y, W, nh)
                triangle(page, X0 + 11, y + 8.2, 7)
                for i, ln in enumerate(lines):
                    col = TERM if (b.get("note_term") and i == len(lines) - 1) else BLACK
                    cv.text(X0 + 24 if i == 0 else X0 + 24, y + 13.6 + 13.5 * i, runs_of(ln), p["FS"] - 0.4, col)
                y += nh + 6
            items = b.get("cards", [])
        else:
            items = b["items"]
        for i in range(0, len(items), 2):
            for j in range(2):
                if i + j < len(items):
                    x = X0 + j * (CW + 14)
                    card(page, x, y, CW, p["CH"])
                    cv.text(x + 13, y + p["CH"] / 2 + 3.6, runs_of(items[i + j]), p["FS"], BLACK)
            y += p["STEP"]
        y -= (p["STEP"] - p["CH"]) if items else 0
        if b["kind"] == "section" and not items:
            y -= 0
    cv.flush()
    return y if y <= bottom else None


def measure(blocks, top=76, p=None):
    """dry run on a scratch page -> end y"""
    doc = pymupdf.open()
    pg = doc.new_page(width=595, height=842)
    return render(pg, blocks, top=top, bottom=10 ** 6, p=p)
