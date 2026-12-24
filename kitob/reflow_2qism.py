"""2-qism: har bob ichida ramkalarni bet oxirida bo'sh joy qoldirmay qayta joylash (reflow2.py dvigateli asosida).
Sarlavha/kolontitul chiqish betining juft/toqligiga mos manba betdan olinadi, shuning uchun bet soni erkin kamayadi.

usage: python3 reflow_2qism.py IN.pdf OUT.pdf INFO.json [FIRST_PAGE_NO]
(FIRST_PAGE_NO odatda 143: 1-qism 142 bet)
IN: sarlavhasi va ramkalari tayyor, chetlari hali surilmagan 2-qism. Keyin renumber_1qism.py va alkenlar/margins.py.
Oxirgi qadam (xato tuzatishlari): apply_patches.py FINISHED.pdf OUT.pdf patches2/r0*.py (subset_fonts ishlatilmasin: belgilar yoqoladi).
Keyin: fix_ring_bonds.py (halqa bog'lari; ring_manual_2qism.json) va qosh2_rasmlar.apply (muallif rasmlari).
So'ng: fix_misol_fenol.py (Misol ramkalari olinadi, XII bobga fenol gibridlanishi qo'shiladi).
"""
import os, sys, json, tempfile
import numpy as np
import pymupdf
import reflow2 as R
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qosh'))
import x_reaksiyalar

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


def real_rules(pg, b):
    """reflow2 matn asos chizig'ini ham jadval chizig'i deb oladi: atrofi deyarli bo'sh bo'lgan chiziqlargina qoldiriladi"""
    keep = []
    for ya, yb in b.cuts:
        if ya == yb:
            cov = []
            for y0, y1 in ((ya - 2.2, ya - 1.0), (ya + 1.0, ya + 2.2)):
                pm = pg.get_pixmap(dpi=144, clip=pymupdf.Rect(b.x0 + 6, y0, b.x1 - 6, y1), colorspace=pymupdf.csGRAY)
                a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width) < 247
                cov.append(float(a.mean(axis=1).max()) if a.size else 0.0)
            if max(cov) >= 0.08:
                continue
            # ikki alohida kartochkaning yuqori cheti ham "chiziq" bo'lib ko'rinadi: o'rtasida keng uzilish bor
            pm = pg.get_pixmap(dpi=144, clip=pymupdf.Rect(b.x0 + 6, ya - 0.8, b.x1 - 6, ya + 0.8), colorspace=pymupdf.csGRAY)
            row = (np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width) < 247).any(axis=0)
            xs = np.where(row)[0]
            if len(xs) > 1 and np.diff(xs).max() > 16:
                continue
        keep.append((ya, yb))
    return keep


def no_orphan_heads(pg, b):
    """sariq sarlavha qatoridan keyin darrov kesilmaydi (sarlavha bet tagida yolg'iz qolmasin)"""
    if not b.cuts or b.y1 - b.y0 < 5:
        return b.cuts
    pm = pg.get_pixmap(dpi=72, clip=pymupdf.Rect(b.x0, b.y0, b.x1, b.y1))
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n).astype(int)
    yellow = (a[:, :, 0] > 240) & (a[:, :, 1] > 240) & (a[:, :, 2] < 140)
    heads = np.where(yellow.sum(axis=1) >= 100)[0] + b.y0
    return [(ya, yb) for ya, yb in b.cuts if not ((heads < ya + 1) & (heads > ya - 9)).any()]


def page_blocks(src, p):
    bl = R.blocks_of(src[p], p)
    for b in bl:
        b.cuts = real_rules(src[p], b)
        b.cuts = no_orphan_heads(src[p], b)
    return bl


def framed(b):
    return b.x1 - b.x0 > 478


def chapter_blocks(src, a, b):
    bl = []
    for p in range(a - 1, b):
        page_bl = page_blocks(src, p)
        if bl and page_bl:
            prev, first = bl[-1], page_bl[0]
            joined = (framed(prev) and framed(first) and edge_cov(src[prev.pno], prev, False) < 0.3
                      and edge_cov(src[p], first, True) < 0.3)
            first.gap = 0.0 if joined else 7.0
            first.joined = joined
        bl += page_bl
    return bl


# X-bobdagi o'zgarishlar. kalit: (kirish beti 0-asosli, blok y0) -> [(ya, yb, amal)]:
#   'drop'     -> blok butunlay olib tashlanadi (bo'sh qolgan ramka qoldig'i)
#   amal None  -> [ya, yb] olib tashlanadi
#   amal ('mv', bet, pa, pb) -> o'rniga kirish betining [pa, pb] bo'lagi qo'yiladi
#   amal ('rx', guruhlar)    -> o'rniga tuzilma formulali reaksiyalar (qosh/x_reaksiyalar.py) qo'yiladi
# 1-betning (1-qismdan kelgan eski 144-bet) 3- va 5-band mazmuni o'z bo'limlariga ko'chirilgan.
EDITS = {
    (4, 117): [(246.0, 296.0, ('rx', 'vagner')), (418.0, 464.0, ('rx', 'digal')),
               (464.0, 511.0, ('mv', 1, 98.0, 218.0)), (624.0, 726.0, ('rx', 'oksid'))],
    (5, 80): [(163.0, 322.0, ('rx', 'yog')), (437.5, 437.5, ('rx', 'trixlor')), (437.5, 437.5, ('mv', 5, 637.0, 679.0)),
              (508.0, 542.0, ('rx', 'allil')), (563.0, 579.0, None), (595.0, 680.0, None)],
    (6, 117): [(300.0, 655.0, ('rx', 'na')), (678.0, 762.0, ('rx', 'naoh'))],
    (7, 68): 'drop',
    (7, 139): [(226.0, 730.0, ('rx', 'hal'))],
    (8, 68): 'drop',
    (5, 71): 'drop',
    (8, 142): [(228.0, 762.0, ('rx', 'kislota'))],
    (9, 65): [(67.0, 105.0, None)],
    (9, 175): [(252.5, 525.0, ('mv', 1, 405.0, 670.0))],
    (9, 598): [(650.0, 712.0, ('rx', 'aldegid'))],
    (10, 71): [(74.0, 262.0, ('rx', 'dioksan')), (280.0, 362.0, ('rx', 'kmno4')), (472.0, 562.0, ('rx', 'yonish'))],
}
BADGE_FROM = 4             # 3-band ko'chirilgach, 4-14-bandlar 3-13 bo'ladi
FONT_B = '/usr/share/texmf/fonts/opentype/public/lm/lmroman10-bold.otf'


def renumber_badges(src):
    """X-bobdagi band raqamlarini (to'q qizil doira) bittaga kamaytiradi"""
    done = []
    for p in range(LEAD, CHAPTERS[0][1]):
        pg = src[p]
        words = pg.get_text('words')
        seen = set()
        for d in pg.get_drawings():
            f, r = d.get('fill'), d['rect']
            if not f or not (11 < r.width < 22 and abs(r.width - r.height) < 1 and r.x0 < 110):
                continue
            if abs(f[0] - 0.482) > 0.03 or abs(f[1] - 0.051) > 0.03:
                continue
            key = (round(r.x0), round(r.y0))
            nums = [int(w[4]) for w in words if w[4].isdigit() and r.contains(pymupdf.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2))]
            if key in seen or not nums or nums[0] < BADGE_FROM:
                continue
            seen.add(key)
            done.append((p, nums[0], r))
    for p, n, r in done:
        pg = src[p]
        c = pymupdf.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
        pg.draw_circle(c, r.width / 2 + 0.2, color=None, fill=(0.482, 0.051, 0.165))
        t = str(n - 1)
        font = pymupdf.Font(fontfile=FONT_B)
        pg.insert_text((c.x - font.text_length(t, 9) / 2, c.y + 3.1), t, fontsize=9, fontname='LMBbadge', fontfile=FONT_B, color=(1, 1, 1))
    print('  band raqamlari:', sorted((p, n) for p, n, _ in done))


def make_strip(src, group, rxdoc, rxidx, x0, x1):
    """reaksiyalar guruhini bitta yordamchi betga teradi -> (bet raqami, balandlik, kesish joylari)"""
    pages = [rxdoc[i] for i in rxidx[group]]
    gap = 10.0
    h = 4.0 + sum(p.rect.height for p in pages) + gap * (len(pages) - 1) + 4.0
    pg = src.new_page(width=W, height=max(h, H))
    y, cuts = 4.0, []
    for k, p in enumerate(pages):
        if k:
            cuts.append((y + 1.0, y + gap - 1.0))
            y += gap
        pg.show_pdf_page(pymupdf.Rect(72.4, y, 72.4 + p.rect.width, y + p.rect.height), rxdoc, p.number)
        y += p.rect.height
    for x in (x0 + 0.4, x1 - 0.55):
        pg.draw_line((x, 0), (x, h), color=R.CYAN, width=0.6, dashes='[3 2] 0')
    return pg.number, h, cuts


def compose(src, blocks, rxdoc, rxidx):
    """X-bob bloklariga EDITS ni qo'llaydi; 144-bet bloklarining o'zi olib tashlanadi"""
    cache = {p: [c for x in page_blocks(src, p) for c in x.cuts] for p in (1, 5)}
    out, used = [], set()
    for b in blocks:
        if b.pno == 1:
            continue
        key = next((k for k in EDITS if k[0] == b.pno and abs(k[1] - b.y0) < 2), None)
        if not key:
            out.append(b)
            continue
        used.add(key)
        if EDITS[key] == 'drop':
            continue
        parts, at = [], b.y0
        for ya, yb, act in EDITS[key]:
            if ya > at:
                parts.append((b.pno, at, ya, b.cuts))
            if act and act[0] == 'mv':
                parts.append((act[1], act[2], act[3], cache[act[1]]))
            elif act:
                n, h, cc = make_strip(src, act[1], rxdoc, rxidx, b.x0, b.x1)
                parts.append((n, 0.0, h, cc))
            at = max(at, yb)
        if b.y1 > at:
            parts.append((b.pno, at, b.y1, b.cuts))
        v, segs, bands = b.y0, [], []
        for k, (sp, s0, s1, cc) in enumerate(parts):
            segs.append((v, v + s1 - s0, sp, s0))
            if k:
                bands.append((v - 0.5, v + 0.5))
            for c0, c1 in cc:
                lo, hi = max(c0, s0), min(c1, s1)
                if hi > lo or (c0 == c1 and s0 < c0 < s1):
                    bands.append((v + lo - s0, v + hi - s0))
            v += s1 - s0
        merged = []
        for lo, hi in sorted(bands):
            if merged and lo <= merged[-1][1] + 0.1 and hi > lo and merged[-1][1] > merged[-1][0]:
                merged[-1] = (merged[-1][0], max(hi, merged[-1][1]))
            else:
                merged.append((lo, hi))
        b.segs, b.cuts, b.y1 = segs, merged, v
        out.append(b)
    assert used == set(EDITS), ('blok topilmadi', set(EDITS) - used)
    return out


def get_segs(b):
    return getattr(b, 'segs', None) or [(b.y0, b.y1, b.pno, b.y0)]


def ends_with_head(src, b):
    """blok oxirida (yoki butun kichik blok sifatida) sarlavha qatori bormi"""
    v0, v1, sp, s0 = get_segs(b)[-1]
    s1 = s0 + v1 - v0
    pm = src[sp].get_pixmap(dpi=72, clip=pymupdf.Rect(b.x0, max(s0, s1 - (30 if b.h < 45 else 14)), b.x1, s1))
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n).astype(int)
    yellow = (a[:, :, 0] > 240) & (a[:, :, 1] > 240) & (a[:, :, 2] < 140)
    return bool((yellow.sum(axis=1) >= 100).any())


def merge_heads(src, blocks):
    """sarlavha bilan tugagan blok keyingisiga biriktiriladi"""
    out = []
    for b in blocks:
        if out and ends_with_head(src, out[-1]):
            a = out[-1]
            shift = a.y1 + b.gap - b.y0
            a.segs = get_segs(a) + [(v0 + shift, v1 + shift, sp, s0) for v0, v1, sp, s0 in get_segs(b)]
            a.cuts = list(a.cuts) + [(ya + shift, yb + shift) for ya, yb in b.cuts]
            a.y1 = b.y1 + shift
            print('  sarlavha biriktirildi: bet', a.pno + 1, '+', b.pno + 1)
        else:
            out.append(b)
    return out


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
    norig = len(src)
    rxdir = tempfile.mkdtemp()
    x_reaksiyalar.build(rxdir)
    rxdoc = pymupdf.open(rxdir + '/x_rx.pdf')
    rxidx = json.load(open(rxdir + '/x_rx.json'))
    out = pymupdf.open()
    info, ch_out = [], []
    renumber_badges(src)
    # olib tashlanadigan eski chizmaning yuqori "H" harfi matn qatoriga yaqin turadi: oq bilan yopiladi
    src[9].draw_rect(pymupdf.Rect(250, 249.5, 420, 266), color=None, fill=(1, 1, 1))
    for (a, b) in CHAPTERS:
        blocks = chapter_blocks(src, a, b)
        if a == 1:
            blocks = compose(src, blocks, rxdoc, rxidx)
        blocks = merge_heads(src, blocks)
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
            placed = []
            frame_src = next(p for p in range(max(a - 1, LEAD), b) if p % 2 == k % 2)
            for (ya, yb) in ((0, R.CT), (R.CBF, H)):
                r = pymupdf.Rect(0, ya, W, yb)
                pg.show_pdf_page(r, src, frame_src, clip=r)
            for (blk, ya, yb, ytop, topline, botline) in items:
                dx = X0 - side[blk.pno % 2]
                segs = getattr(blk, 'segs', None) or [(blk.y0 - 1000, blk.y1 + 1000, blk.pno, blk.y0 - 1000)]
                for v0, v1, sp, s0 in segs:
                    a_, c_ = max(ya, v0), min(yb, v1)
                    if c_ - a_ < 0.05:
                        continue
                    sa, sc = s0 + a_ - v0, s0 + c_ - v0
                    d_ = X0 - side[sp % 2] if sp != 1 and sp < norig else dx
                    top_ = ytop + a_ - ya
                    placed.append((sp, round(sa, 1), round(sc, 1)))
                    pg.show_pdf_page(pymupdf.Rect(d_, top_, W + d_, top_ + c_ - a_), src, sp,
                                     clip=pymupdf.Rect(0, sa, W, sc))
                for flag, y in ((topline, ytop + 0.3), (botline, ytop + yb - ya - 0.3)):
                    if flag:
                        pg.draw_line((blk.x0 + dx, y), (blk.x1 + dx, y), color=R.CYAN, width=0.6, dashes='[3 2] 0')
            info.append({'old': 0, 'new': first + k, 'flip': False, 'src': placed})
    json.dump(info, open(infop, 'w'))
    out.save(outp, garbage=3, deflate=True)
    print('jami bet', len(out), 'boblar', ch_out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 143)
