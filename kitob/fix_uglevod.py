"""2-qism: muallif ko'rsatgan joylarni olib tashlash (pKa, ikki rasm bo'limi, yog'lar oksidlanishi,
"Uglevodlarning ahamiyati", takroriy amiloza), 215-betdagi bog' chiziqlari, uglevod halqalarini yagona
dizaynda qayta chizish (qosh/sugar.py) va XIV-XVII boblarni qayta oqimlash.

usage: python3 fix_uglevod.py IN.pdf OUT.pdf      (bir marta qo'llanadi)
"""
import os, sys, copy, tempfile
import numpy as np
import pymupdf
import patchlib as L
import reflow2 as R
import reflow_2qism as Q
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, 'qosh'))
import sugar

W, H = 595.28, 841.89
WHITE = (1, 1, 1)
# (bob boshi, oxiri) 0-asosli, oxiri kirmaydi
CHAPTERS = [(42, 66), (66, 72), (72, 78), (78, 93), (111, 124)]
# matni olib tashlangach bir betga qisqargan boblar (jami juft son: keyingi boblarning juft/toqligi saqlanadi)
SHORTER = {(66, 72): 1, (72, 78): 1}

FIGS = [('monos', 79, (119, 578, 476, 755)), ('furan', 82, (256, 527, 482, 610)), ('piran', 83, (164, 91, 414, 169)),
        ('tri', 85, (88, 343, 512, 453)), ('tetra', 85, (86, 533, 522, 622)), ('penta', 85, (72, 689, 528, 761)),
        ('pektin', 89, (60, 317, 540, 543)), ('sellyuloza', 90, (59, 352, 505, 500))]


OLD = {'monos': (62, 570, 534, 764), 'furan': (256, 522, 484, 612), 'piran': (150, 88, 446, 173.5)}


def white(pg, rect):
    pg.draw_rect(pymupdf.Rect(rect), color=None, fill=WHITE, width=0, overlay=True)


def typeset(pg, x, y, maxw, parts, size):
    """parts: (matn, 'R'|'B', rang, pastki_indeks) -- bir qator; sig'masa kichraytiriladi"""
    fonts = {k: (n, f) for k, n, f in (('R', 'LMR', '/usr/share/texmf/fonts/opentype/public/lm/lmroman10-regular.otf'),
                                       ('B', 'LMBt', Q.FONT_B))}
    ms = {k: pymupdf.Font(fontfile=f) for k, (n, f) in fonts.items()}
    total = sum(ms[k].text_length(t, size * (0.72 if sub else 1)) for t, k, c, sub in parts)
    size *= min(1.0, maxw / total)
    for t, k, c, sub in parts:
        fs = size * (0.72 if sub else 1)
        pg.insert_text((x, y + (size * 0.16 if sub else 0)), t, fontname=fonts[k][0], fontfile=fonts[k][1], fontsize=fs, color=c)
        x += ms[k].text_length(t, fs)


def redraw(doc):
    pdf, idx = sugar.build(tempfile.mkdtemp())
    sg = pymupdf.open(pdf)
    for name, p, rect in FIGS:
        white(doc[p], rect)
        if name in OLD:                      # eski rasm yangisidan kengroq joy egallagan
            white(doc[p], OLD[name])
        doc[p].show_pdf_page(pymupdf.Rect(rect), sg, idx[name])


def glycerol_bonds(doc):
    """215-bet: CH2-CH-CH2 orasidagi vertikal chiziqlar H ostida emas, C atomi ostida"""
    pg = doc[72]
    z = 8
    for d in list(pg.get_drawings()):
        r = d['rect']
        if r.width < 0.2 and 8 < r.height < 25 and 200 < r.y0 < 420 and d['type'] == 's':
            x = r.x0
            if not (120 < x < 180 or 360 < x < 420):
                continue
            # chiziqdan yuqoridagi yozuvning chap uchi = C atomining boshlanishi
            clip = pymupdf.Rect(x - 25, r.y0 - 24, x + 6, r.y0 - 3)
            mid = pg.get_pixmap(dpi=216, clip=pymupdf.Rect(x - 0.3, r.y0 + r.height / 2 - 1, x + 0.3, r.y0 + r.height / 2 + 1))
            if min(mid.samples) > 140:                    # yashirin (oq bilan yopilgan) chiziq
                continue
            pm = pg.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=clip)
            a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)
            cols = np.where((a[:, :, :3].max(axis=2) < 110).any(axis=0))[0]
            if not len(cols):
                continue
            nx = clip.x0 + cols.min() / z + 4.0           # "C" harfining markazi
            if abs(nx - x) < 1.5:
                continue
            white(pg, (x - 1.2, r.y0 - 0.5, x + 1.2, r.y1 + 0.5))
            pg.draw_line((nx, r.y0), (nx, r.y1), color=(0, 0, 0), width=d.get('width') or 0.8)


def removals(doc, orig):
    white(doc[92], (0, 553, W, 716))                          # "Esda saqlang"
    # globulyar va fibrillyar qatorlari: ostidagi mazmun ko'tariladi (ramka chiziqlari uzilmaydi)
    white(doc[117], (0, 372, W, 779))
    doc[117].show_pdf_page(pymupdf.Rect(0, 372, W, 779 - 69), orig, 117, clip=pymupdf.Rect(0, 441, W, 779))
    white(doc[120], (0, 607, W, 779))                         # oqsil strukturalarini taqqoslash jadvali
    white(doc[121], (0, 55, W, 151))
    pg = doc[68]                                              # 6 usuldan 2 tasi olib tashlandi: qator qayta teriladi
    r = pg.search_for('olti')[0]
    end = max(x.x1 for x in pg.search_for('misollar') if abs(x.y0 - r.y0) < 3)
    white(pg, (r.x0 - 0.5, r.y0 + 1, end + 6, r.y1 - 1))
    teal = (19 / 255, 143 / 255, 148 / 255)
    typeset(pg, r.x0, r.y0 + 11.8, end + 3.5 - r.x0, [('to\u2018rt', 'B', teal, 0), (' usulda olinadi; har birida avval ', 'R', (0, 0, 0), 0),
                                                  ('umumiy tenglama', 'B', teal, 0), (', so\u2018ng misollar.', 'R', (0, 0, 0), 0)], 11.5)
    white(doc[69], (0, 321, W, 511))                          # alken/atsetilen + karbon kislota
    white(doc[76], (0, 236, W, 778))                          # yog'lar: Vagner va C=C uzilishi
    white(doc[77], (0, 55, W, 186))
    pg = doc[77]
    r = pg.search_for('9) Aralash')
    assert r, "9) sarlavhasi topilmadi"
    d = pymupdf.Rect(r[0].x0, r[0].y0, pg.search_for('9)')[0].x1, r[0].y1)
    L.rt(pg, '9)', '8)', bg=(1, 1, 0.4)) if d else None
    white(doc[78], (0, 588, W, 747))                          # Uglevodlarning ahamiyati
    # pKa: jadval, qiymatlar va jumla
    pg = doc[45]
    white(pg, (0, 58, W, 190))
    for y0, y1 in ((209, 225), (280, 296)):
        white(pg, (64, y0, 546, y1))
    lines = [b for b in pg.search_for('Cl soni') if b.y0 > 320]
    y = lines[0].y0
    white(pg, (64, y - 0.5, 546, y + 30))
    typeset(pg, 71.5, y + 11, 470, [('Cl soni ko\u2018p bo\u2018lsa, ta\u2019sir kuchliroq.', 'R', (0, 0, 0), 0)], 10.8)
    typeset(pg, 71.5, y + 25, 470, [('Karbon kislotalar mineral kislotalardan kuchsiz, lekin H', 'R', (0, 0, 0), 0),
                                    ('2', 'R', (0, 0, 0), 1), ('CO', 'R', (0, 0, 0), 0), ('3', 'R', (0, 0, 0), 1),
                                    (' dan kuchli.', 'R', (0, 0, 0), 0)], 10.8)
    white(doc[88], (0, 376, W, 745))                          # takroriy amiloza rasmlari
    doc[89].insert_text((84, 292), '1000\u20136000 ta \u03b1-glyukoza, shoxlanmagan', fontname='LMM',
                        fontfile='/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf', fontsize=8.6, color=(0.09, 0.15, 0.37))


def unborder(pg, x0, x1, y, top):
    """ramkaning yuqori (top) yoki pastki chizig'ini o'chirib, yon chiziqlarini davom ettiradi"""
    pm = pg.get_pixmap(dpi=288, clip=pymupdf.Rect(x0 + 40, y - 1.5, x0 + 90, y + 2))
    a = np.frombuffer(pm.samples, np.uint8).reshape(-1, pm.n)[:, :3].astype(int)
    color = tuple(a[a.sum(axis=1).argmin()] / 255)
    white(pg, (x0 + 8, y - 1.2, x1 - 8, y + 1.7))
    ys, ye = (y - 1.2, y + 9) if top else (y - 9, y + 1.7)
    for x, inward in ((x0, 1), (x1, -1)):
        white(pg, (min(x - 2 * inward, x + 10 * inward), ys, max(x - 2 * inward, x + 10 * inward), ye))
        pg.draw_line((x, ys), (x, ye), color=color, width=0.6, dashes='[3 2] 0')


def joins(doc):
    """sahifa uzilishidan ikkiga bo'linib qolgan ramkalar ulanadi"""
    for p, x0, x1, bottom, top in ((69, 56.7, 553.2, 90.7, 98.7), (89, 56.7, 552.3, 93.2, 101.2)):
        pg = doc[p]
        unborder(pg, x0, x1, bottom, False)
        unborder(pg, x0, x1, top, True)
        for x in (x0, x1):
            pg.draw_line((x, bottom), (x, top), color=(0.55, 0.86, 0.93), width=0.6, dashes='[3 2] 0')
    unborder(doc[89], 56.7, 552.5, 63.2, True)            # "Amiloza -- spiral" oldingi ramkaning davomi
    unborder(doc[89], 56.7, 552.5, 778.2, False)          # "To'liq gidrolizning ..." 4-ramkaning davomi
    unborder(doc[90], 42.5, 538.3, 63.2, True)
    white(doc[91], (0, 55, W, 98))                        # 6-ramkadan qolgan bo'sh bo'lak


def cap_gaps(src, blocks):
    """olib tashlangan joydan qolgan katta oraliqlar yopiladi"""
    for prev, b in zip(blocks, blocks[1:]):
        if b.pno != prev.pno and Q.framed(prev) and Q.framed(b):
            if (b.pno in (89, 90) or Q.edge_cov(src[prev.pno], prev, False) < 0.3
                    and Q.edge_cov(src[b.pno], b, True) < 0.3):
                b.gap = 0.0                                   # bitta ramkaning ikki bo'lagi
        elif b.gap > 14:
            joined = (Q.framed(prev) and Q.framed(b) and Q.edge_cov(src[prev.pno], prev, False) < 0.3
                      and Q.edge_cov(src[b.pno], b, True) < 0.3)
            b.gap = 0.0 if joined else 7.0
    return blocks


def keep_heads(pg, b):
    """qisqa sariq sarlavha (masalan "Turlari") ham jadvalidan ajralib qolmaydi"""
    if not b.cuts or b.y1 - b.y0 < 5:
        return b.cuts
    pm = pg.get_pixmap(dpi=72, clip=pymupdf.Rect(b.x0, b.y0, b.x1, b.y1))
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n).astype(int)
    yellow = (a[:, :, 0] > 240) & (a[:, :, 1] > 240) & (a[:, :, 2] < 140)
    heads = np.where(yellow.sum(axis=1) >= 40)[0] + b.y0
    return [(ya, yb) for ya, yb in b.cuts if not ((heads < ya + 1) & (heads > ya - 14)).any()]


def glue_titles(src, blocks):
    """§ sarlavhasi (va uning ostidagi kichik izoh) keyingi ramkaga biriktiriladi"""
    out, open_ = [], False
    for x in blocks:
        small = x.y1 - x.y0 < 20 and not Q.framed(x)
        if open_:
            h = out[-1]
            was_head = small
            shift = h.y1 + x.gap - x.y0
            h.segs = Q.get_segs(h) + [(v0 + shift, v1 + shift, sp, s0) for v0, v1, sp, s0 in Q.get_segs(x)]
            h.cuts = list(h.cuts) + [(ya + shift, yb + shift) for ya, yb in x.cuts if ya - x.y0 > 45]
            h.y1 = x.y1 + shift
            open_ = was_head
            continue
        out.append(x)
        open_ = heading(src, x)
        if open_:
            out[-1] = copy.copy(x)
            out[-1].title = True
    return out


def layouts(src, a, b):
    blocks = cap_gaps(src, Q.chapter_blocks(src, a + 1, b))
    for x in blocks:
        x.cuts = keep_heads(src[x.pno], x)
    blocks = glue_titles(src, Q.merge_heads(src, blocks))
    found = []
    for gs in (1.0, 0.85, 1.15, 1.3, 1.5):
        bl = []
        for x in blocks:
            y = copy.copy(x)
            y.gap = x.gap * gs
            bl.append(y)
        for mb in (12.0, 10.0, 8.0, 6.0, 4.0):
            try:
                found.append((R.layout_pages(bl, Q.TOP, mb), gs, mb))
            except RuntimeError as e:
                print('  ', mb, e)
    return blocks, found



def heading(src, b):
    """§ sarlavhasi (och zangori to'ldirilgan quti)mi"""
    if b.y1 - b.y0 > 90:
        return False
    pm = src[b.pno].get_pixmap(dpi=36, clip=pymupdf.Rect(b.x0, b.y0, b.x1, b.y1))
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n).astype(int)
    teal = (abs(a[:, :, 0] - 180) < 14) & (abs(a[:, :, 1] - 231) < 14) & (abs(a[:, :, 2] - 231) < 14)
    return teal.mean() > 0.3


def fill(pages):
    return max(it[3] + it[2] - it[1] for it in pages[-1]) - Q.TOP


def choose(src, blocks, found, n):
    """n betli joylashuv; bo'lmasa bitta joyda (imkon qadar § boshida) yangi betga o'tiladi"""
    same = [f for f in found if len(f[0]) == n]
    if same:                                  # oxirgisidan boshqa betlar imkon qadar to'la bo'lgani
        pages, gs, mb = max(same, key=lambda f: (sorted(fill([p]) for p in f[0][:-1]), -abs(f[1] - 1)))
        return pages, 'gap*%s, minband %s, eng kam to\'lish %d pt' % (gs, mb, min(fill([p]) for p in pages[:-1]))
    best = None
    heads = {k for k, b in enumerate(blocks) if getattr(b, 'title', False)}
    for mb in (12.0, 10.0, 8.0, 6.0):
        for k in range(1, len(blocks)):
            if not blocks[k].gap:
                continue
            try:
                p1 = R.layout_pages(blocks[:k], Q.TOP, mb)
                p2 = R.layout_pages(blocks[k:], Q.TOP, mb)
            except RuntimeError:
                continue
            if len(p1) + len(p2) != n:
                continue
            score = min(fill(p1), fill(p2)) + (250 if k in heads else 0)
            if best is None or score > best[0]:
                best = (score, p1 + p2, 'uzilish: blok %d%s, to\'lish %d va %d pt' % (k, ' (§)' if k in heads else '', fill(p1), fill(p2)))
    assert best, '%d betli joylashuv topilmadi' % n
    return best[1], best[2]


def compose(doc, src, a, blocks, pages, shift):
    """pages -> doc[a:a+len(pages)]; shift: shu bobgacha olib tashlangan betlar soni (juft/toqlik uchun)"""
    side = Q.sides(blocks)
    info = []
    for j, items in enumerate(pages):
        tp = a + j
        par = (tp - shift) % 2
        hp = tp if tp % 2 == par else (tp + 1 if j == 0 else tp - 1)        # shu juft/toqlikdagi kolontitul
        pg = doc[tp]
        cx = doc.get_new_xref()
        doc.update_object(cx, '<<>>')
        doc.update_stream(cx, b' ')
        doc.xref_set_key(pg.xref, 'Contents', '%d 0 R' % cx)
        doc.xref_set_key(pg.xref, 'Resources', '<<>>')
        pg = doc.reload_page(pg)
        for ya, yb in ((0, R.CT), (R.CBF, H)):
            r = pymupdf.Rect(0, ya, W, yb)
            pg.show_pdf_page(r, src, hp, clip=r)
        for blk, ya, yb, ytop, topline, botline in items:
            dx = side[par] - side[blk.pno % 2]
            segs = getattr(blk, 'segs', None) or [(blk.y0 - 1000, blk.y1 + 1000, blk.pno, blk.y0 - 1000)]
            for v0, v1, sp, s0 in segs:
                u, v = max(ya, v0), min(yb, v1)
                if v - u < 0.05:
                    continue
                sa, sc = s0 + u - v0, s0 + v - v0
                d_ = side[par] - side[sp % 2]
                top_ = ytop + u - ya
                pg.show_pdf_page(pymupdf.Rect(d_, top_, W + d_, top_ + v - u), src, sp, clip=pymupdf.Rect(0, sa, W, sc))
            for flag, y in ((topline, ytop + 0.3), (botline, ytop + yb - ya - 0.3)):
                if flag:
                    pg.draw_line((blk.x0 + dx, y), (blk.x1 + dx, y), color=R.CYAN, width=0.6, dashes='[3 2] 0')
        info.append(hp)
    return info


def number(pg, n):
    """kolontituldagi yumaloq nishonga bet raqamini qayta yozadi (2-qism o'lchamlari)"""
    cx, cy = (558.75 if n % 2 else 36.88), 803.5
    pg.draw_circle((cx, cy), 15.9, color=None, fill=(1, 1, 0.4), width=0)
    used = {f[4] for f in pg.get_fonts(full=True)}
    name = next('PgN%d' % i for i in range(10 ** 6) if 'PgN%d' % i not in used)      # nom to'qnashsa raqam buziladi
    t = str(n)
    w = pymupdf.Font(fontfile=Q.FONT_B).text_length(t, 13)
    pg.insert_text((cx - w / 2, 808.02), t, fontsize=13, fontname=name, fontfile=Q.FONT_B, color=(0, 0, 0))


if __name__ == '__main__':
    # usage: fix_uglevod.py IN.pdf OUT.pdf
    inp, outp = sys.argv[1], sys.argv[2]
    pre = outp + '.pre.pdf'
    R.LIM = 781.0                             # sahifani to'liq egallagan blok 1 pt uchun bo'linmasin
    doc = pymupdf.open(inp)
    redraw(doc)
    glycerol_bonds(doc)
    removals(doc, pymupdf.open(inp))
    joins(doc)
    doc.save(pre, garbage=3, deflate=True)
    src = pymupdf.open(pre)
    doc = pymupdf.open(pre)
    footer = list(range(len(src)))            # har slot kolontituli qaysi asl betdan olingani
    drop, shift = [], 0
    for a, b in CHAPTERS:
        blocks, found = layouts(src, a, b)
        n = b - a - SHORTER.get((a, b), 0)
        pages, how = choose(src, blocks, found, n)
        print((a, b), n, how, flush=True)
        footer[a:a + n] = compose(doc, src, a, blocks, pages, shift)
        drop += range(a + n, b)
        shift += b - a - n
    assert shift % 2 == 0
    keep = [k for k in range(len(doc)) if k not in drop]
    doc.delete_pages(drop)
    for i, k in enumerate(keep):
        if i != k or footer[k] != k:
            number(doc[i], i + 143)
    doc.save(outp, garbage=4, deflate=True, deflate_images=True, deflate_fonts=True, use_objstms=1)
    os.remove(pre)
    print('jami', len(doc), os.path.getsize(outp))
