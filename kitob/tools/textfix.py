"""In-place text corrections on the finished PDF (live text, STIX Two Text Regular).

    import sys; sys.path.insert(0, "/home/user/video-processor/kitob/tools")
    import pymupdf, textfix as tf
    doc = pymupdf.open("in.pdf")
    ed = tf.Edits(doc)
    ed.replace(page_no, "old", "new", align="left", which=None)     # first span of the page that contains `old` (which = index to pick)
    ed.equation(page_no, "K2O + Cl2O5 = 2KClO3", "K2O + Cl2O7 = 2KClO4")      # re-draw a card line made of subscript runs
    ed.apostrophes()                                                           # book-wide: o‘ g‘ -> U+2018, tutuq -> U+2019
    report = ed.apply()                                                        # list of (page, old, new, status)
    doc.save("out.pdf", garbage=4, deflate=True, clean=True)

replace(): the *span* (one text run) containing `old` is erased (redaction, text only) and drawn again with the same
size / colour / baseline; the left edge is kept (align="left"), the centre (align="center") or the right edge.
"""
import re
import pymupdf
import reaction_style as rs

FONT = pymupdf.Font(fontfile="/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin.ttf")
APOS = "'’‘ʻʼ`"


def _text(span):
    return "".join(c["c"] for c in span["chars"])


def page_spans(page):
    out = []
    for bi, b in enumerate(page.get_text("rawdict")["blocks"]):
        for li, l in enumerate(b.get("lines", [])):
            for s in l["spans"]:
                if s["chars"]:
                    out.append(dict(text=_text(s), size=s["size"], color=s["color"], bbox=pymupdf.Rect(s["bbox"]),
                                    origin=s["chars"][0]["origin"], line_y=l["bbox"], chars=s["chars"], font=s["font"], lid=(bi, li)))
    return out


def fix_apostrophes(text):
    """word-internal apostrophes: after o / g -> U+2018, otherwise U+2019"""
    chars = list(text)
    for i, ch in enumerate(chars):
        if ch in APOS and 0 < i < len(chars) - 1 and chars[i - 1].isalpha() and chars[i + 1].isalpha():
            chars[i] = "‘" if chars[i - 1] in "oOgG" else "’"
    return "".join(chars)


class Edits:
    def __init__(self, doc):
        self.doc = doc
        self.todo = {}                  # page_no -> list of dict(span, new, align, key)
        self.report = []

    def _add(self, pn, span, new, align, key):
        self.todo.setdefault(pn, []).append(dict(span=span, new=new, align=align, key=key))

    def replace(self, pn, old, new, align="left", which=0, count_all=False, y=None, fit=False):
        """re-draws the whole text line that contains `old` (keeps the original letter spacing and the gaps between runs)"""
        spans = page_spans(self.doc[pn - 1])
        first = old[0] if isinstance(old, list) else old
        hits = [s for s in spans if first in s["text"] and (y is None or abs(s["origin"][1] - y) < 2.5)]
        if not hits:
            self.report.append((pn, old, new, "NOT FOUND"))
            return False
        picks = hits if count_all else hits[which:which + 1]
        for h in picks:
            line = sorted([s for s in spans if s["lid"] == h["lid"]], key=lambda s: s["bbox"].x0)
            self.todo.setdefault(pn, []).append(dict(kind="line", line=line, hit=h, old=old, new=new, align=align, fit=fit, key=(old, new)))
        return True

    def map_lines(self, pn, func, align="left"):
        """func(text) -> new text for every span; every line with at least one changed span is redrawn once"""
        spans = page_spans(self.doc[pn - 1]); n = 0
        by = {}
        for s_ in spans:
            by.setdefault(s_["lid"], []).append(s_)
        for lid, grp in by.items():
            grp.sort(key=lambda g: g["bbox"].x0)
            hit = next((g for g in grp if func(g["text"]) != g["text"]), None)
            if hit is None:
                continue
            self.todo.setdefault(pn, []).append(dict(kind="line", line=grp, hit=hit, old=None, new=None, mapfn=func, align=align, fit=False, key=("map", "map")))
            n += 1
        return n

    def equation(self, pn, old_plain, new_plain):
        """card equation drawn as subscript runs: find the baseline group whose plain text equals old_plain"""
        norm = lambda t: re.sub(r"\s+", "", t)
        spans = page_spans(self.doc[pn - 1])
        spans.sort(key=lambda s: (round(s["origin"][1] / 8), s["bbox"].x0))
        rows = {}
        for s in spans:                        # group by baseline of the *main* run (subscripts sit ~2 pt lower)
            rows.setdefault(round(s["line_y"][1]), []).append(s)
        for y, grp in rows.items():
            grp.sort(key=lambda s: s["bbox"].x0)
            joined = ""
            for i, s in enumerate(grp):
                for j in range(i, len(grp)):
                    joined = "".join(g["text"] for g in grp[i:j + 1])
                    if norm(joined) == norm(old_plain):
                        main = max(grp[i:j + 1], key=lambda g: g["size"])
                        self.todo.setdefault(pn, []).append(dict(span=None, group=grp[i:j + 1], main=main, new=new_plain, align="left", key=(old_plain, new_plain)))
                        return True
        self.report.append((pn, old_plain, new_plain, "NOT FOUND (equation)"))
        return False

    def apostrophes(self):
        """book-wide: only the apostrophe glyphs are replaced (position, size and colour of the glyph stay)"""
        n = 0
        for pn in range(1, len(self.doc) + 1):
            spans_all = page_spans(self.doc[pn - 1])
            for s in spans_all:
                new = fix_apostrophes(s["text"])
                if new == s["text"]:
                    continue
                for i, (a_, b_) in enumerate(zip(s["text"], new)):
                    if a_ != b_:
                        ch = s["chars"][i]
                        bb = pymupdf.Rect(ch["bbox"]); w = bb.width
                        probe = pymupdf.Rect(bb.x0 + w*0.3, bb.y0, bb.x1 - w*0.3, bb.y0 + (bb.y1-bb.y0)*0.55)
                        clash = any(o["lid"] != s["lid"] and c2["c"].strip() and
                                    probe.intersects(pymupdf.Rect(c2["bbox"]))
                                    for o in spans_all if o is not s for c2 in o["chars"])
                        if clash:
                            self.report.append((pn, "apostrof", "skip (yashirin dublikat/ustma-ust)", "skipped"))
                            continue
                        self.todo.setdefault(pn, []).append(dict(kind="char", span=s, ch=ch, new=b_, key=("apostrof", b_)))
                        n += 1
        return n

    # ------------------------------------------------------------------ apply
    def apply(self):
        for pn, items in self.todo.items():
            page = self.doc[pn - 1]
            for it in items:
                k = it.get("kind")
                if k == "char":
                    c = it["ch"]; bb = pymupdf.Rect(c["bbox"]); w = bb.width; it["rect"] = pymupdf.Rect(bb.x0 + w*0.3, bb.y0, bb.x1 - w*0.3, bb.y0 + (bb.y1-bb.y0)*0.55)
                elif k == "line":
                    ln = it["line"]
                    it["rect"] = pymupdf.Rect(min(g["bbox"].x0 for g in ln) - 0.4, min(g["origin"][1] - g["size"] * 0.82 for g in (ln if not any(x["size"] > 9 for x in ln) else [x for x in ln if x["size"] > 9])),
                                              max(g["bbox"].x1 for g in ln) + 0.4, max(g["origin"][1] + g["size"] * 0.30 for g in (ln if not any(x["size"] > 9 for x in ln) else [x for x in ln if x["size"] > 9])))
                else:
                    grp = it["group"]
                    it["rect"] = pymupdf.Rect(min(g["bbox"].x0 for g in grp) - 0.4, min(g["bbox"].y0 for g in grp) - 0.5,
                                              max(g["bbox"].x1 for g in grp) + 0.4, max(g["bbox"].y1 for g in grp) + 0.5)
                page.add_redact_annot(it["rect"])
            page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                                  text=pymupdf.PDF_REDACT_TEXT_REMOVE)
            writers = {}
            def tw(col):
                return writers.setdefault(col, pymupdf.TextWriter(page.rect, color=col))
            for it in items:
                k = it.get("kind")
                if k == "char":
                    s = it["span"]; c = it["ch"]
                    col = tuple((s["color"] >> sh & 255) / 255 for sh in (16, 8, 0))
                    tw(col).append(c["origin"], it["new"], font=FONT, fontsize=s["size"])
                    self.report.append((pn, "’/‘", it["new"], "ok (char)"))
                elif k == "line":
                    ln = it["line"]; hit = it["hit"]
                    x = ln[0]["bbox"].x0
                    old_w = ln[-1]["bbox"].x1 - ln[0]["bbox"].x0
                    placed = []
                    for i, g in enumerate(ln):
                        text = g["text"]
                        if it.get("mapfn"):
                            text = it["mapfn"](text)
                        else:
                            pairs = it["old"] if isinstance(it["old"], list) else [it["old"]]
                            news = it["new"] if isinstance(it["new"], list) else [it["new"]]
                            if len(pairs) == 1:
                                if g is hit:
                                    text = text.replace(pairs[0], news[0], 1)
                            else:                  # several simultaneous replacements (no re-scanning of new text)
                                mp = dict(zip(pairs, news))
                                text = re.sub("|".join(re.escape(k) for k in pairs), lambda m: mp[m.group(0)], text)
                        nat_old = FONT.text_length(g["text"], fontsize=g["size"])
                        n_old = max(1, len(g["text"]) - 1)
                        t = max(-0.4, min(3.0, (g["bbox"].width - nat_old) / n_old)) if len(g["text"]) > 1 else 0.0
                        gap = (ln[i + 1]["bbox"].x0 - g["bbox"].x1) if i + 1 < len(ln) else 0.0
                        placed.append((g, text, t, gap))
                    # total new width
                    tot = 0.0
                    for g, text, t, gap in placed:
                        tot += FONT.text_length(text, fontsize=g["size"]) + t * max(0, len(text) - 1) + gap
                    new_w = tot - placed[-1][3]
                    if it.get("fit") and new_w > old_w:
                        nch = sum(max(1, len(tx) - 1) for _, tx, _, _ in placed)
                        d = (old_w - new_w) / nch
                        placed = [(g, tx, t + d, gp) for g, tx, t, gp in placed]
                        new_w = old_w
                    if it["align"] == "center":
                        x = (ln[0]["bbox"].x0 + ln[-1]["bbox"].x1) / 2 - new_w / 2
                    elif it["align"] == "right":
                        x = ln[-1]["bbox"].x1 - new_w
                    for g, text, t, gap in placed:
                        col = tuple((g["color"] >> sh & 255) / 255 for sh in (16, 8, 0))
                        for ch in text:
                            tw(col).append((x, g["origin"][1]), ch, font=FONT, fontsize=g["size"])
                            x += FONT.text_length(ch, fontsize=g["size"]) + t
                        x += gap - t if text else gap
                    self.report.append((pn, str(it["key"][0]), str(it["key"][1]), "ok  (line width %+.1f pt)" % (new_w - old_w)))
                else:
                    main = it["main"]; grp = it["group"]
                    col = tuple((main["color"] >> sh & 255) / 255 for sh in (16, 8, 0))
                    cv = rs.Canvas(page)
                    cv.text(min(g["bbox"].x0 for g in grp), main["origin"][1], rs.runs_of(it["new"]), main["size"], col)
                    cv.flush()
                    self.report.append((pn, it["key"][0], it["key"][1], "ok (equation)"))
            for w in writers.values():
                w.write_text(page)
        self.todo = {}
        return self.report
