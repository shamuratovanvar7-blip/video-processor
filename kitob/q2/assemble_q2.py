#!/usr/bin/env python3
"""Assemble the book from original pages and re-flowed body pages; fix header / footer / page numbers.

CONFIG json:
  {"base": "Kimyo_1-qism_yakuniy_v18_namuna85.pdf",
   "segments": [ {"type": "orig", "from": 1, "to": 68},
                 {"type": "flow", "pdf": "parts_x/x1.pdf", "chapter": 2},
                 {"type": "orig", "from": 73, "to": 76}, ... ]}

* every output page gets its final page number in the footer circle,
* a page whose parity changed (odd <-> even) or any flow page is built on a clean template page of its chapter
  and parity (mirrored header / footer), with the body clipped from the source page (y 62..778),
* other pages are copied unchanged (only the number is rewritten).
Chapters: 1 Kimyoning asosiy tushunchalari, 2 Oksidlar, 3 Asoslar (templates are taken from the base book).
Usage: assemble_reactions.py CONFIG.json OUT.pdf
"""
import sys, json, warnings
warnings.filterwarnings("ignore")
import pymupdf
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
from rflow import body_x

HERE = "/home/user/video-processor/kitob"
FONT = f"{HERE}/fonts/stix/STIXTwoText-latin.ttf"
OFFSET = 91                                  # book page = pdf page + 91
TEMPLATES = {(4, 1): 2, (4, 0): 3, (5, 1): 24, (5, 0): 23, (6, 1): 50, (6, 0): 51, (7, 1): 82, (7, 0): 83}      # (chapter, BOOK parity odd=1) -> base pdf page
MIRRORED = {5}
CHAPTER_LABEL = [("Kislotalar", 4), ("Tuzlar", 5), ("Kimyoning asosiy qonunlari", 6), ("Gazlar", 7)]
BODY = pymupdf.Rect(0, 62, 595, 778)


def chapter_of(page):
    t = page.get_text("text", clip=pymupdf.Rect(0, 0, 595, 62))
    for lab, c in CHAPTER_LABEL:
        if lab in t:
            return c
    return None


def target_x(n, chapter):
    """left edge of the card column that page n of `chapter` should have.
    Standard book: odd pages 57.4, even pages 43.1.  The original chapter 2 (Oksidlar) is mirrored (odd 43.1, even 57.4)."""
    odd = (n % 2 == 1)                     # n = BOOK page number
    return 57.4 if (odd != (chapter in MIRRORED)) else 43.1


def clear_body(page):
    page.add_redact_annot(BODY)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,
                          text=pymupdf.PDF_REDACT_TEXT_REMOVE)


def footer_number(page):
    """-> (rect, size, colour, text) of the page-number text in the footer, or None"""
    best = None
    for b in page.get_text("dict", clip=pymupdf.Rect(0, 778, 595, 842))["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = s["text"].strip()
                if t.isdigit() and len(t) <= 3:
                    best = (pymupdf.Rect(s["bbox"]), s["size"], s["color"], t)
    return best


def renumber(page, n):
    fn = footer_number(page)
    if fn is None:
        return False
    rect, size, color, old = fn
    if old == str(n):
        return True
    page.add_redact_annot(rect + (-1, -1, 1, 1))
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
                          text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    font = pymupdf.Font(fontfile=FONT)
    col = tuple(((color >> sh) & 255) / 255 for sh in (16, 8, 0))
    s = str(n)
    wd = font.text_length(s, fontsize=size)
    cx = (rect.x0 + rect.x1) / 2
    base = rect.y1 - size * 0.25
    tw = pymupdf.TextWriter(page.rect, color=col)
    tw.append((cx - wd / 2, base), s, font=font, fontsize=size)
    tw.write_text(page)
    return True


def main():
    cfg = json.load(open(sys.argv[1]))
    out_path = sys.argv[2]
    base = pymupdf.open(cfg["base"])
    # clean templates
    tdoc = pymupdf.open()
    tix = {}
    for key, bp in TEMPLATES.items():
        tdoc.insert_pdf(base, from_page=bp - 1, to_page=bp - 1)
        clear_body(tdoc[-1])
        FR = pymupdf.Rect(0, 776, 595, 842)
        tdoc[-1].show_pdf_page(FR, base, bp - 1, clip=FR)          # clear_body also removed the page-number circle: put the footer back
        tix[key] = len(tdoc) - 1
    out = pymupdf.open()
    log = []
    flows = {}
    for seg in cfg["segments"]:
        if seg["type"] == "orig":
            for pn in range(seg["from"], seg["to"] + 1):
                n = len(out) + 1
                src = base[pn - 1]
                if n % 2 == pn % 2:
                    out.insert_pdf(base, from_page=pn - 1, to_page=pn - 1)
                    renumber(out[-1], n + OFFSET)
                    log.append((n, "orig", pn))
                else:
                    c = chapter_of(src) or seg.get("chapter", 4)
                    sx = body_x(src)
                    if sx is None:
                        sx = target_x(pn + OFFSET, c)
                    dx = target_x(n + OFFSET, c) - sx
                    out.insert_pdf(tdoc, from_page=tix[(c, (n + OFFSET) % 2)], to_page=tix[(c, (n + OFFSET) % 2)])
                    pg = out[-1]
                    pg.show_pdf_page(BODY + (dx, 0, dx, 0), base, pn - 1, clip=BODY)
                    renumber(pg, n + OFFSET)
                    log.append((n, "orig-rehost", pn))
        else:
            fd = flows.setdefault(seg["pdf"], pymupdf.open(seg["pdf"]))
            c = seg["chapter"]
            for fi in range(len(fd)):
                n = len(out) + 1
                out.insert_pdf(tdoc, from_page=tix[(c, (n + OFFSET) % 2)], to_page=tix[(c, (n + OFFSET) % 2)])
                pg = out[-1]
                dx = target_x(n + OFFSET, c) - 57.4
                pg.show_pdf_page(pymupdf.Rect(0, 0, 595, 842) + (dx, 0, dx, 0), fd, fi)
                renumber(pg, n + OFFSET)
                log.append((n, "flow", seg["pdf"] + ":" + str(fi + 1)))
    out.save(out_path, garbage=4, deflate=True, clean=True)
    print("pages:", len(out))
    for r in log:
        if r[1] != "orig":
            print(" ", r)


if __name__ == "__main__":
    main()
