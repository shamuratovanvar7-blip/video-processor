"""2-qism: har bob ichida ramkalarni bet oxirida bo'sh joy qoldirmay qayta joylash (reflow2.py dvigateli asosida).
Sarlavha/kolontitul chiqish betining juft/toqligiga mos manba betdan olinadi, shuning uchun bet soni erkin kamayadi.

usage: python3 reflow_2qism.py IN.pdf OUT.pdf INFO.json [FIRST_PAGE_NO]
(FIRST_PAGE_NO odatda 143: 1-qism 142 bet)
IN: sarlavhasi va ramkalari tayyor, chetlari hali surilmagan 2-qism. Keyin renumber_1qism.py va alkenlar/margins.py.
"""
import sys, json
import numpy as np
import pymupdf
import reflow2 as R

# kirish faylining 1-2-betlari: 1-qismdan ko'chirilgan "X-bob. Ko'p atomli spirtlar" boshi (10.1-§)
LEAD = 2
CHAPTERS = [(1, 10 + LEAD)] + [(a + LEAD, b + LEAD) for a, b in (
    (11, 16), (17, 33), (34, 42), (43, 67), (68, 73), (74, 79), (80, 94),
    (95, 106), (107, 112), (113, 125), (126, 137), (138, 145))]
X0 = 51.0                  # chiqishda ramka chap cheti (margins.py shuni kutadi)
W, H = 595.28, 841.89
TOP = 63.0


def edge_cov(pg, b, top):
    """blokning yuqori/quyi 2 pt ida ramka gorizontal chizig'i bormi (qoplanish ulushi)"""
    y0, y1 = (b.y0, b.y0 + 2.0) if top else (b.y1 - 2.0, b.y1)
    pm = pg.get_pixmap(dpi=144, clip=pymupdf.Rect(b.x0 + 14, y0, b.x1 - 14, y1), colorspace=pymupdf.csGRAY)
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width) < 247
    return float(a.mean(axis=1).max()) if a.size else 0.0


def framed(b):
    return b.x1 - b.x0 > 478


def chapter_blocks(src, a, b):
    bl = []
    for p in range(a - 1, b):
        page_bl = R.blocks_of(src[p], p)
        if bl and page_bl:
            prev, first = bl[-1], page_bl[0]
            joined = (framed(prev) and framed(first) and edge_cov(src[prev.pno], prev, False) < 0.3
                      and edge_cov(src[p], first, True) < 0.3)
            first.gap = 0.0 if joined else 7.0
            first.joined = joined
        bl += page_bl
    return bl


def sides(blocks):
    xs = {0: [], 1: []}
    for x in blocks:
        if framed(x) and 38 <= x.x0 <= 60:
            xs[x.pno % 2].append(x.x0)
    med = {k: (float(np.median(v)) if v else None) for k, v in xs.items()}
    for k in (0, 1):
        if med[k] is None:
            med[k] = med[1 - k] if med[1 - k] is not None else X0
    return med


def main(inp, outp, infop, first=143):
    src = pymupdf.open(inp)
    out = pymupdf.open()
    info, ch_out = [], []
    for (a, b) in CHAPTERS:
        blocks = chapter_blocks(src, a, b)
        side = sides(blocks)
        best = None
        for mb in (12.0, 10.0, 8.0, 6.0, 4.0):
            try:
                pages = R.layout_pages(blocks, TOP, mb)
            except RuntimeError as e:
                print('  ', (a, b), mb, e)
                continue
            if best is None or len(pages) < len(best[1]):
                best = (mb, pages)
        mb, pages = best
        print(f'bob {a}-{b}: bet {b - a + 1} -> {len(pages)} (minband {mb})')
        ch_out.append((len(out) + 1, len(out) + len(pages)))
        for items in pages:
            k = len(out)
            pg = out.new_page(width=W, height=H)
            frame_src = next(p for p in range(max(a - 1, LEAD), b) if p % 2 == k % 2)
            for (ya, yb) in ((0, R.CT), (R.CBF, H)):
                r = pymupdf.Rect(0, ya, W, yb)
                pg.show_pdf_page(r, src, frame_src, clip=r)
            for (blk, ya, yb, ytop, topline, botline) in items:
                dx = X0 - side[blk.pno % 2]
                pg.show_pdf_page(pymupdf.Rect(dx, ytop, W + dx, ytop + yb - ya), src, blk.pno,
                                 clip=pymupdf.Rect(0, ya, W, yb))
                for flag, y in ((topline, ytop + 0.3), (botline, ytop + yb - ya - 0.3)):
                    if flag:
                        pg.draw_line((blk.x0 + dx, y), (blk.x1 + dx, y), color=R.CYAN, width=0.6, dashes='[3 2] 0')
            info.append({'old': 0, 'new': first + k, 'flip': False})
    json.dump(info, open(infop, 'w'))
    out.save(outp, garbage=3, deflate=True)
    print('jami bet', len(out), 'boblar', ch_out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 143)
