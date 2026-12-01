#!/usr/bin/env python3
"""Close empty space in a book PDF without touching the design.

Every page body (y 64..779) is cut into horizontal *bands* (cards, banners, figures) at empty gaps >= GAP pt.
Inside a band, uniform (empty) runs longer than SQ_MIN pt are shortened to SQ_KEEP pt.
Bands are then packed again, in the original order, chapter by chapter: a band moves up to the previous page when it fits;
inter-band gaps are the original gaps; big banners are kept together with the next band; every chapter starts on a new page.
Pages are rebuilt on a clean header / footer template of the same chapter and parity, content is placed with show_pdf_page
(vector, no rasterising).  A page that comes out exactly like its source page is copied unchanged.

    compact.py SRC.pdf DST.pdf --offset N [--report]
        N = book page number of the first PDF page minus 1  (e.g. 91 for the 2nd part: PDF page 1 = book page 92)
"""
import sys, re, json, warnings, collections
warnings.filterwarnings("ignore")
import numpy as np
import pymupdf

sys.path.insert(0, "/home/user/video-processor/kitob/tools")
from rflow import body_x

FONT = "/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin.ttf"
TOP, BOT = 64.0, 779.0          # body rows (pt)
GAP = 17.0                      # empty rows >= GAP separate two bands
SQ_MIN, SQ_KEEP = 38.0, 16.0    # inside a band: uniform runs > SQ_MIN pt -> SQ_KEEP pt
LIMIT = 780.0                   # lowest y a band may reach
DEF_GAP = (12.0, 30.0)          # clamp for the gap that precedes a moved band
TOL = 9                         # colour tolerance of a "uniform" row


def chapter_of(page):
    t = page.get_text("text", clip=pymupdf.Rect(0, 0, 595, 62)).replace("\n", " | ")
    m = re.search(r"\b(\d{1,2})\s*\|\s*([A-Z][^|]+?)\s*\|", t)
    return m.group(2).strip() if m else None


def render(page):
    pm = page.get_pixmap(dpi=72, alpha=False)
    return np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, 3).astype(np.int16)


def row_flags(img, x0, x1):
    """True = uniform row inside columns x0..x1 (nothing but one flat colour)"""
    seg = img[:, x0:x1, :]
    med = np.median(seg, axis=1, keepdims=True)
    dev = np.abs(seg - med).max(axis=(1, 2))
    return dev <= TOL


def runs(flags, lo, hi, val):
    """list of (start, end) row runs (end exclusive) with flags == val inside [lo, hi)"""
    out, s = [], None
    for y in range(lo, hi):
        if flags[y] == val:
            if s is None:
                s = y
        else:
            if s is not None:
                out.append((s, y)); s = None
    if s is not None:
        out.append((s, hi))
    return out


def bands_of(page):
    img = render(page)
    H, W = img.shape[:2]
    lo, hi = int(TOP), int(min(BOT, H))
    # whole-width rows: page background colour is white; "empty" = uniform white-ish row
    white = (img[:, 4:W - 4, :].min(axis=(1, 2)) >= 246)
    empty = white
    bands = []
    ys = runs(empty, lo, hi, False)                       # ink runs
    # merge ink runs separated by gaps < GAP
    merged = []
    for a, b in ys:
        if merged and a - merged[-1][1] < GAP:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    frames = []
    for dr in page.get_drawings():
        r = dr["rect"]
        if dr.get("type") in ("s", "fs") and dr.get("color") and r.width >= 380 and r.height >= 40 and (dr.get("width") or 0) > 0:
            rad = 10.0
            cw = [abs(it[4].x - it[1].x) for it in dr["items"] if it[0] == "c"]
            if cw:
                rad = max(4.0, min(cw))
            frames.append(dict(rect=pymupdf.Rect(r), color=dr["color"], width=dr["width"], radius=rad, dashes=dr.get("dashes")))
    spans = [(pymupdf.Rect(s["bbox"]), s["size"]) for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"] if s["text"].strip()]
    for a, b in merged:
        a = max(lo, a - 1); b = min(hi, b + 1)
        cols = np.where((img[a:b, :, :].min(axis=(0, 2)) < 246))[0]
        x0, x1 = (int(cols.min()), int(cols.max()) + 1) if len(cols) else (0, W)
        # interior uniform runs (squeeze)
        segs = [(a, b)]
        if b - a > SQ_MIN + 20 and x1 - x0 > 60:
            ix0, ix1 = min(W - 1, x0 + 12), max(x0 + 13, x1 - 12)
            fl = row_flags(img, ix0, ix1)
            cuts = [(s, e) for s, e in runs(fl, a, b, True) if e - s > SQ_MIN and s > a + 6 and e < b - 6]
            if cuts:
                segs, cur = [], a
                for s, e in cuts:
                    keep_top = int(SQ_KEEP / 2)
                    segs.append((cur, s + keep_top))
                    cur = e - (int(SQ_KEEP) - keep_top)
                segs.append((cur, b))
        big = max((sz for r, sz in spans if r.y0 >= a - 2 and r.y1 <= b + 2), default=0)
        # frame of the card (stroked rounded rectangle that spans the band)
        frame = None
        for fr in frames:
            r = fr["rect"]
            if abs(r.y0 - a) <= 5 and abs(r.y1 - b) <= 5:
                frame = fr; break
        # split candidates: uniform interior runs (>= 4 pt) away from top / bottom
        cands = []
        if b - a > 110 and x1 - x0 > 60:
            ix0, ix1 = min(W - 1, x0 + 12), max(x0 + 13, x1 - 12)
            fl2 = row_flags(img, ix0, ix1)
            for s_, e_ in runs(fl2, a, b, True):
                if e_ - s_ >= 3 and s_ > a + 46 and e_ < b - 40:
                    cands.append((s_, e_))
        if frame is None:                                    # stacked cards: cut only between them (pure page-white rows across the whole width)
            cands = [(s_, e_) for s_, e_ in cands if e_ - s_ >= 8 and bool(white[s_:e_].all())]
        bands.append(dict(y0=a, y1=b, segs=segs, h=sum(e - s for s, e in segs), big=big, dx0=x0, dx1=x1, frame=frame, cands=cands))
    return bands


def main():
    src, dst = sys.argv[1:3]
    off = int(sys.argv[sys.argv.index("--offset") + 1])
    doc = pymupdf.open(src)
    n = len(doc)
    info = []
    for i in range(n):
        pg = doc[i]
        bx = body_x(pg)
        info.append(dict(pn=i, ch=chapter_of(pg), bx=bx, bands=bands_of(pg)))
    # chapter order + templates + target x per (chapter, parity)
    chapters = []
    for it in info:
        if not chapters or chapters[-1] != it["ch"]:
            chapters.append(it["ch"])
    tmpl, tx = {}, {}
    for ch in chapters:
        for par in (0, 1):
            cand = [it for it in info if it["ch"] == ch and (it["pn"] + 1 + off) % 2 == par]
            if cand:
                tmpl[(ch, par)] = cand[0]["pn"]
                xs = [c["bx"] for c in cand if c["bx"]]
                tx[(ch, par)] = collections.Counter(xs).most_common(1)[0][0] if xs else None
        for par in (0, 1):                                  # chapter with one parity only: borrow from neighbour parity
            if (ch, par) not in tmpl:
                tmpl[(ch, par)] = tmpl[(ch, 1 - par)]; tx[(ch, par)] = tx.get((ch, 1 - par))
    # clean templates
    tdoc = pymupdf.open(); tix = {}
    FR = pymupdf.Rect(0, 776, 595, 842)
    for key, pn in tmpl.items():
        tdoc.insert_pdf(doc, from_page=pn, to_page=pn)
        t = tdoc[-1]
        t.add_redact_annot(pymupdf.Rect(0, 62, 595, 778))
        t.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
        t.show_pdf_page(FR, doc, pn, clip=FR)
        tix[key] = len(tdoc) - 1
    # first-band top per chapter (typical)
    first_tops = [it["bands"][0]["y0"] for it in info if it["bands"]]
    TOP0 = float(np.median(first_tops)) if first_tops else 76.0
    # sequence of band items
    items = []
    for it in info:
        prev_y1 = None
        for k, b in enumerate(it["bands"]):
            gap = (b["y0"] - prev_y1) if prev_y1 is not None else None
            items.append(dict(src=it["pn"], ch=it["ch"], band=b, gap=gap, first=(k == 0), bx=it["bx"]))
            prev_y1 = b["y1"]
    # pack
    import os as _os
    NOPACK = bool(_os.environ.get("NOPACK"))
    def offset(bd, ysrc):
        return sum(max(0.0, min(e, ysrc) - s_) for s_, e in bd["segs"])

    def split_band(bd, avail):
        """largest first piece that fits into `avail`; returns (piece1, piece2) or None"""
        import os
        if os.environ.get("NOSPLIT") or not bd["cands"] or (bd["big"] >= 16 and bd["h"] <= 95):
            return None
        best = None
        for s_, e_ in bd["cands"]:
            h1 = offset(bd, s_ + min(3, (e_ - s_) // 2)) + 0.0
            if 50 <= h1 <= avail and bd["h"] - h1 >= 40 and (best is None or h1 > best[0]):
                best = (h1, s_, e_)
        if best is None:
            return None
        h1, s_, e_ = best
        pad = min(3, (e_ - s_) // 2)
        cut1, start2 = s_ + pad, e_ - pad
        segs1 = [(s, min(e, cut1)) for s, e in bd["segs"] if s < cut1]
        segs2 = [(max(s, start2), e) for s, e in bd["segs"] if e > start2]
        p1 = dict(bd, segs=segs1, h=sum(e - s for s, e in segs1), cands=[c for c in bd["cands"] if c[1] <= s_ - 10], y1=cut1, cap_bot=bd.get("cap_bot", False) or (bd["frame"] is not None), split=True)
        p2 = dict(bd, segs=segs2, h=sum(e - s for s, e in segs2), cands=[c for c in bd["cands"] if c[0] >= e_ + 10], y0=start2, cap_top=(bd["frame"] is not None), split=True)
        if bd["frame"] is None:
            p1["cap_bot"] = False
        return p1, p2

    import collections as _c
    queue = _c.deque(items)
    pages = []
    cur = None
    if NOPACK:                                              # every source page stays a page; bands keep their order and place
        last_src = None
        for itm in items:
            if itm["src"] != last_src:
                cur = dict(ch=itm["ch"], pl=[], y=None); pages.append(cur); last_src = itm["src"]
            cur["pl"].append((itm, itm["band"]["y0"]))
        queue = _c.deque()
    while queue:
        itm = queue.popleft()
        b = itm["band"]
        h = b["h"]
        need = h
        if b["big"] >= 16 and h <= 95 and queue and queue[0]["ch"] == itm["ch"]:
            nb = queue[0]
            need = h + (nb["gap"] if nb["gap"] is not None else 22) + min(nb["band"]["h"], 120)
        if cur is None or cur["ch"] != itm["ch"]:
            cur = dict(ch=itm["ch"], pl=[], y=None); pages.append(cur)
        if cur["y"] is None:
            y = TOP0 if itm.get("src_split") else (b["y0"] if itm["first"] else TOP0)
        else:
            g = itm["gap"] if itm["gap"] is not None else 22
            y = cur["y"] + (22.0 if itm["first"] else min(max(g, DEF_GAP[0]), DEF_GAP[1]))
        if cur["pl"] and y + need > LIMIT:
            sp = split_band(b, LIMIT - y) if (LIMIT - y) >= 70 else None
            if sp is not None and need == h:
                p1, p2 = sp
                cur["pl"].append((dict(itm, band=p1), y)); cur["y"] = y + p1["h"]
                cur = dict(ch=itm["ch"], pl=[], y=None); pages.append(cur)
                queue.appendleft(dict(itm, band=p2, gap=None, first=True, src_split=True))
                continue
            cur = dict(ch=itm["ch"], pl=[], y=None); pages.append(cur)
            y = TOP0 if itm.get("src_split") else (b["y0"] if itm["first"] else TOP0)
        cur["pl"].append((itm, y))
        cur["y"] = y + h
    if _os.environ.get("JUSTIFY"):
        MAXGAP = float(_os.environ.get("MAXGAP", "40"))
        nj = 0
        for pg in pages:
            if len(pg["pl"]) < 2:
                continue
            last = pg["pl"][-1]
            bottom = last[1] + last[0]["band"]["h"]
            free = 772.0 - bottom
            big_first = pg["pl"][0][0]["band"]["big"] >= 16 and pg["pl"][0][0]["band"]["h"] <= 95
            if free < 40:
                continue
            nb = len(pg["pl"])
            extra = min(free - 12.0, MAXGAP * (nb - 1))
            per = extra / (nb - 1)
            pg["pl"] = [(itm, y + per * k) for k, (itm, y) in enumerate(pg["pl"])]
            nj += 1
        print("justified pages:", nj)
    # build
    out = pymupdf.open()
    stats = dict(before=n, after=len(pages))
    for pi, pg in enumerate(pages):
        book = pi + 1 + off
        par = book % 2
        srcs = {itm["src"] for itm, _ in pg["pl"]}
        ident = False
        if len(srcs) == 1:
            sp = next(iter(srcs)); sinfo = info[sp]
            same = len(pg["pl"]) == len(sinfo["bands"]) and all(abs(y - itm["band"]["y0"]) < 1.5 and itm["band"]["h"] == itm["band"]["y1"] - itm["band"]["y0"] for itm, y in pg["pl"])
            if same and (sp + 1 + off) % 2 == par and sp == pi:
                ident = True
        if ident:
            out.insert_pdf(doc, from_page=sp, to_page=sp)
            fn_renumber(out[-1], book, FR)
            continue
        out.insert_pdf(tdoc, from_page=tix[(pg["ch"], par)], to_page=tix[(pg["ch"], par)])
        page = out[-1]
        tgt = tx.get((pg["ch"], par))
        for itm, y in pg["pl"]:
            sx = itm["bx"]
            dx = (tgt - sx) if (tgt is not None and sx is not None and ((itm["src"] + 1 + off) % 2) != par) else 0.0
            yy = y
            for s, e in itm["band"]["segs"]:
                page.show_pdf_page(pymupdf.Rect(0 + dx, yy, 595 + dx, yy + (e - s)), doc, itm["src"], clip=pymupdf.Rect(0, s, 595, e))
                yy += e - s
            bd = itm["band"]
            if bd.get("frame") is not None and (bd.get("cap_top") or bd.get("cap_bot")):
                fr = bd["frame"]; r = fr["radius"]; X0, X1 = fr["rect"].x0 + dx, fr["rect"].x1 + dx
                sh = page.new_shape(); k = 0.5523 * r
                if bd.get("cap_top"):
                    yt = y + 1.0
                    sh.draw_line((X0, yt + r + 2), (X0, yt + r)); sh.draw_bezier((X0, yt + r), (X0, yt + r - k), (X0 + r - k, yt), (X0 + r, yt))
                    sh.draw_line((X0 + r, yt), (X1 - r, yt)); sh.draw_bezier((X1 - r, yt), (X1 - r + k, yt), (X1, yt + r - k), (X1, yt + r))
                if bd.get("cap_bot"):
                    yb = y + bd["h"] - 1.0
                    sh.draw_bezier((X0, yb - r), (X0, yb - r + k), (X0 + r - k, yb), (X0 + r, yb))
                    sh.draw_line((X0 + r, yb), (X1 - r, yb)); sh.draw_bezier((X1 - r, yb), (X1 - r + k, yb), (X1, yb - r + k), (X1, yb - r))
                sh.finish(color=fr["color"], width=fr["width"], closePath=False, fill=None, dashes=(fr.get("dashes") or None))
                sh.commit()
        fn_renumber(page, book, FR)
    out.save(dst, garbage=4, deflate=True, clean=True)
    print("pages", n, "->", len(out))


def fn_renumber(page, n, FR):
    best = None
    for b in page.get_text("dict", clip=pymupdf.Rect(0, 778, 595, 842))["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = s["text"].strip()
                if t.isdigit() and len(t) <= 3:
                    best = (pymupdf.Rect(s["bbox"]), s["size"], s["color"], t)
    if best is None or best[3] == str(n):
        return
    rect, size, color, old = best
    page.add_redact_annot(rect + (-1, -1, 1, 1))
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    font = pymupdf.Font(fontfile=FONT)
    col = tuple(((color >> s) & 255) / 255 for s in (16, 8, 0))
    wd = font.text_length(str(n), fontsize=size)
    tw = pymupdf.TextWriter(page.rect, color=col)
    tw.append(((rect.x0 + rect.x1) / 2 - wd / 2, rect.y1 - size * 0.25), str(n), font=font, fontsize=size)
    tw.write_text(page)


if __name__ == "__main__":
    main()
