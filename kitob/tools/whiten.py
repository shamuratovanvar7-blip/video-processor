#!/usr/bin/env python3
"""Text that sits on a saturated teal (#12A0A3) fill must be white.

For every text span whose colour is dark and whose background (most common colour under the span) is the saturated teal, the span's glyphs
are removed (text only) and drawn again, glyph by glyph at the same origin, in white (STIX Two Text).  Spans containing glyphs that STIX
does not have are left alone.   Usage: whiten.py SRC.pdf DST.pdf
"""
import sys, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pymupdf

FONT = pymupdf.Font(fontfile="/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin.ttf")
FALL = pymupdf.Font(fontfile="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
TEAL = np.array([0x12, 0xA0, 0xA3])


def lum(c):
    r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def main():
    src, dst = sys.argv[1:3]
    doc = pymupdf.open(src)
    total = 0
    pages = collections.Counter()
    for pn, page in enumerate(doc):
        pm = page.get_pixmap(dpi=72, alpha=False)
        img = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, 3).astype(int)
        todo = []
        for b in page.get_text("rawdict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    chars = [c for c in s["chars"] if c["c"].strip()]
                    if not chars or lum(s["color"]) > 0.62:
                        continue
                    x0, y0, x1, y1 = s["bbox"]
                    if y0 < 63 or y1 > 782:
                        continue
                    X0, X1, Y0, Y1 = int(max(0, x0)), int(min(img.shape[1], x1 + 1)), int(max(0, y0)), int(min(img.shape[0], y1 + 1))
                    if X1 - X0 < 2 or Y1 - Y0 < 2:
                        continue
                    reg = img[Y0:Y1, X0:X1].reshape(-1, 3)
                    # background = most common colour (quantised)
                    q = (reg // 6) * 6
                    cnt = collections.Counter(map(tuple, q))
                    top, n = cnt.most_common(1)[0]
                    if n < 0.30 * len(reg):
                        continue
                    if np.abs(np.array(top) + 3 - TEAL).sum() > 45:
                        continue
                    if any(not FONT.has_glyph(ord(c["c"])) and not FALL.has_glyph(ord(c["c"])) for c in chars):
                        continue
                    todo.append((s, chars))
        if not todo:
            continue
        for s, chars in todo:
            r = pymupdf.Rect(min(c["bbox"][0] for c in chars) + 0.25, min(c["bbox"][1] for c in chars) + 0.25,
                             max(c["bbox"][2] for c in chars) - 0.25, max(c["bbox"][3] for c in chars) - 0.25)
            page.add_redact_annot(r)
        page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
        tw = pymupdf.TextWriter(page.rect, color=(1, 1, 1))
        for s, chars in todo:
            for c in chars:
                tw.append(c["origin"], c["c"], font=FONT if FONT.has_glyph(ord(c["c"])) else FALL, fontsize=s["size"] * (1.0 if FONT.has_glyph(ord(c["c"])) else 0.85))
            total += 1; pages[pn + 1] += 1
        tw.write_text(page)
    doc.save(dst, garbage=4, deflate=True, clean=True)
    print("spans whitened:", total, "| pages:", len(pages))
    print(dict(list(pages.items())[:40]))


if __name__ == "__main__":
    main()
