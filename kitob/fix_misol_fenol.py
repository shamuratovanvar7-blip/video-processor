"""2-qism: "Misol 1-2" ramkalarini olib tashlash, pKa jadvalini birlashtirish, XII bobga fenol/krezol
gibridlanishi (struktura) rasmini qo'shib, bobni bet soni o'zgarmagan holda qayta oqimlash.

usage: python3 fix_misol_fenol.py IN.pdf OUT.pdf      (bir marta qo'llanadi)
"""
import os, sys, copy, subprocess, tempfile
import pymupdf
import reflow2 as R
import reflow_2qism as Q

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 595.28, 841.89
WHITE = (1, 1, 1)
CH_A, CH_B = 18, 33          # XII bob (1-asosli betlar)


def shift_up(doc, src, p, y_from, y_to, y_end):
    """[y_from, y_end] bo'lagini y_to ga ko'taradi (orasidagi mazmun yo'qoladi)"""
    pg = doc[p]
    pg.draw_rect(pymupdf.Rect(0, y_to, W, y_end), color=None, fill=WHITE, width=0)
    pg.show_pdf_page(pymupdf.Rect(0, y_to, W, y_to + y_end - y_from), src, p, clip=pymupdf.Rect(0, y_from, W, y_end))


def remove_misol(doc, src):
    shift_up(doc, src, 10, 260, 150, 625)
    shift_up(doc, src, 23, 204, 115, 725)
    shift_up(doc, src, 27, 636, 547, 650)


def join_table(doc, src):
    """187-betda yolg'iz qolgan CCl3-COOH qatori 188-betdagi jadvalga o'tadi"""
    doc[44].draw_rect(pymupdf.Rect(0, 713.5, W, 753), color=None, fill=WHITE, width=0)
    pg = doc[45]
    top, row = 80.3, 17.7
    pg.draw_rect(pymupdf.Rect(0, top, W, 782), color=None, fill=WHITE, width=0)
    pg.show_pdf_page(pymupdf.Rect(0, top + row, W, 765 + row), src, 45, clip=pymupdf.Rect(0, top, W, 765))
    for x0, x1 in ((0, 68), (545, W)):            # ramkaning yon chiziqlari
        r = pymupdf.Rect(x0, top, x1, top + row)
        pg.show_pdf_page(r, src, 45, clip=r)
    r = pymupdf.Rect(57.0, 732.9, 525.4, 749.4)
    pg.show_pdf_page(pymupdf.Rect(71.7, top + 0.3, 71.7 + r.width, top + 0.3 + r.height), src, 44, clip=r)
    sep = pymupdf.Rect(68, 115.2, 545, 116.4)     # qatorlar orasidagi punktir
    pg.show_pdf_page(sep + (0, -row, 0, -row), src, 45, clip=sep)


def fenol_block(src, after):
    """struktura rasmini src ga yordamchi bet qilib qo'shadi"""
    tmp = tempfile.mkdtemp()
    subprocess.run(['xelatex', '-interaction=batchmode', '-halt-on-error', '-output-directory', tmp,
                    os.path.join(HERE, 'qosh', 'fenol_gibrid.tex')], check=True, stdout=subprocess.DEVNULL)
    fg = pymupdf.open(os.path.join(tmp, 'fenol_gibrid.pdf'))
    h = fg[0].rect.height
    pg = src.new_page(width=W, height=H)
    w = after.x1 - after.x0
    pg.show_pdf_page(pymupdf.Rect(after.x0, 0, after.x0 + w, h), fg, 0)
    b = R.Block(pg.number, 0.0, h, after.x0, after.x1, [], 7.0)
    b.side_pno = after.pno
    return b


def reflow_chapter(doc):
    src = pymupdf.open('pdf', doc.tobytes())
    blocks = Q.merge_heads(src, Q.chapter_blocks(src, CH_A, CH_B))
    # "σ-bog'lar va gibridlanish" ramkasi: 164-bet (indeks 21), y ~ 143..236
    i = next(k for k, b in enumerate(blocks) if b.pno == 21 and b.y0 < 190 < b.y1)
    print('   keyin qo\'yiladi:', blocks[i])
    blocks.insert(i + 1, fenol_block(src, blocks[i]))
    pnos = list(range(CH_A - 1, CH_B))
    best = None
    for gs in (1.0, 0.9, 0.8, 1.1, 1.25, 1.4):
        bl = []
        for x in blocks:
            y = copy.copy(x)
            y.gap = x.gap * gs
            bl.append(y)
        for mb in (12.0, 10.0, 8.0, 6.0, 4.0):
            try:
                pages = R.layout_pages(bl, Q.TOP, mb)
            except RuntimeError as e:
                print('  ', mb, e)
                continue
            if len(pages) == len(pnos):
                best = (gs, mb, pages)
                break
        if best:
            break
    assert best, 'bob bet soni saqlanmadi'
    gs, mb, pages = best
    print(f'   XII bob: {len(pnos)} bet, gap*{gs}, minband {mb}')
    side = Q.sides(blocks[:i + 1])
    for tp, items in zip(pnos, pages):
        pg = doc[tp]
        cx = doc.get_new_xref()
        doc.update_object(cx, '<<>>')
        doc.update_stream(cx, b' ')
        doc.xref_set_key(pg.xref, 'Contents', '%d 0 R' % cx)
        doc.xref_set_key(pg.xref, 'Resources', '<<>>')
        pg = doc.reload_page(pg)
        for ya, yb in ((0, R.CT), (R.CBF, H)):        # kolontitullar
            r = pymupdf.Rect(0, ya, W, yb)
            pg.show_pdf_page(r, src, tp, clip=r)
        for blk, ya, yb, ytop, topline, botline in items:
            dx = side[tp % 2] - side[getattr(blk, 'side_pno', blk.pno) % 2]
            segs = getattr(blk, 'segs', None) or [(blk.y0 - 1000, blk.y1 + 1000, blk.pno, blk.y0 - 1000)]
            for v0, v1, sp, s0 in segs:
                a, c = max(ya, v0), min(yb, v1)
                if c - a < 0.05:
                    continue
                sa, sc = s0 + a - v0, s0 + c - v0
                d_ = side[tp % 2] - side[sp % 2] if sp < len(doc) else dx
                top_ = ytop + a - ya
                pg.show_pdf_page(pymupdf.Rect(d_, top_, W + d_, top_ + c - a), src, sp,
                                 clip=pymupdf.Rect(0, sa, W, sc))
            for flag, y in ((topline, ytop + 0.3), (botline, ytop + yb - ya - 0.3)):
                if flag:
                    pg.draw_line((blk.x0 + dx, y), (blk.x1 + dx, y), color=R.CYAN, width=0.6, dashes='[3 2] 0')


def main(inp, outp):
    doc = pymupdf.open(inp)
    src = pymupdf.open(inp)
    remove_misol(doc, src)
    join_table(doc, src)
    reflow_chapter(doc)
    doc.save(outp, garbage=4, deflate=True, deflate_images=True, deflate_fonts=True, use_objstms=1)
    print('jami', len(doc), os.path.getsize(outp))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
