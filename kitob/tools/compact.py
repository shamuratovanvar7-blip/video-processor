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
        bands.append(dict(y0=a, y1=b, segs=segs, h=sum(e - s for s, e in segs), big=big, dx0=x0, dx1=x1))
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
    pages = []                                              # each: dict(ch, placements=[(item, y)])
    cur = None
    for idx, itm in enumerate(items):
        b = itm["band"]
        h = b["h"]
        # keep banner (big text, short band) with the next band
        need = h
        if b["big"] >= 16 and h <= 95 and idx + 1 < len(items) and items[idx + 1]["ch"] == itm["ch"]:
            nb = items[idx + 1]
            need = h + (nb["gap"] if nb["gap"] is not None else 22) + min(nb["band"]["h"], 120)
        if cur is None or cur["ch"] != itm["ch"]:
            cur = dict(ch=itm["ch"], pl=[], y=None); pages.append(cur)
        if cur["y"] is None:
            y = b["y0"] if itm["first"] else TOP0
            y = max(TOP0 - 6, min(y, 110)) if not itm["first"] else b["y0"]
        else:
            g = itm["gap"] if itm["gap"] is not None else 22
            y = cur["y"] + min(max(g, DEF_GAP[0]), DEF_GAP[1]) if not itm["first"] or True else cur["y"] + 22
            if itm["first"]:
                g0 = 22.0
                y = cur["y"] + g0
        if cur["pl"] and y + need > LIMIT:
            cur = dict(ch=itm["ch"], pl=[], y=None); pages.append(cur)
            y = b["y0"] if itm["first"] else TOP0
        cur["pl"].append((itm, y))
        cur["y"] = y + h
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
