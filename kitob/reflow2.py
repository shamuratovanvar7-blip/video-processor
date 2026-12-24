"""reflow2.py - bob ichidagi mazmunni bo'shliqsiz qayta oqimlash (ramkalar kerak bo'lsa qatorlar orasidan bo'linadi).

usage: python3 reflow2.py IN.pdf OUT.pdf CONFIG.py

CONFIG.py:  CHAPTERS = [(a, b), ...]          # 1-asosli bet oralig'i (bob)
            def prepare(blocks, doc): ...     # {bob_boshi_bet: [Block,...]} ni o'zgartirish (olib tashlash / ko'chirish)
Har bir Block: .pno (manba bet, 0-asosli), .y0,.y1 (manba koordinata), .x0,.x1 (ramka chetlari),
               .cuts (ichki xavfsiz kesish nuqtalari [(ya,yb)]), .gap (oldingi blokdan bo'shliq)
"""
import sys, importlib.util
import numpy as np
import pymupdf

CT, CB = 52.0, 782.2
CBF = 782.8        # kontent oynasi (sarlavha/kolontitul tashqarisida)
LIM = 779.0                 # joylashtirish quyi chegarasi
TOP = 58.0                  # bet kontent boshi
DPI = 144
S = DPI / 72.0
CYAN = (0.0, 0.8, 1.0)
MINBAND = 4.0


class Block:
    def __init__(self, pno, y0, y1, x0, x1, cuts, gap):
        self.pno, self.y0, self.y1, self.x0, self.x1, self.cuts, self.gap = pno, y0, y1, x0, x1, cuts, gap
        self.sx = 0.0   # (manba bet) -> maqsad dx hisoblash uchun

    @property
    def h(self):
        return self.y1 - self.y0

    def __repr__(self):
        return f'B(p{self.pno + 1} {self.y0:.0f}-{self.y1:.0f} h={self.h:.0f} cuts={len(self.cuts)} gap={self.gap:.0f})'


def squeeze(b, keep=8.0, edge=25.0):
    """blokning ichki katta oq bandlarini `keep` pt gacha qisqartiradi; blok butun qoladi (bo'linmaydi)"""
    parts, cur, saved = [], b.y0, 0.0
    for (ya, yb) in b.cuts:
        w = yb - ya
        if yb == ya or w <= keep + 1 or ya - b.y0 < edge or b.y1 - yb < edge:
            continue
        parts.append((cur, ya + keep / 2))
        cur = yb - keep / 2
        saved += w - keep
    parts.append((cur, b.y1))
    b.parts = parts
    b.cuts = []
    b.y1 = b.y1 - saved
    b.saved = saved
    return b


def squeeze_soft(b, keep=10.0, minw=18.0, edge=25.0):
    """katta bandlarni qisqartiradi, lekin blok bo'linadigan qoladi: blokni bir nechta mayda bloklarga ajratmaydi,
    shuning uchun faqat blok ichidagi >=minw bandlar bo'yicha qisqartirib, qolgan kesish nuqtalarini siljitadi"""
    parts, cur, saved = [], b.y0, 0.0
    newcuts = []
    for (ya, yb) in b.cuts:
        w = yb - ya
        if yb == ya or w < minw or ya - b.y0 < edge or b.y1 - yb < edge:
            continue
        parts.append((cur, ya + keep / 2))
        cur = yb - keep / 2
        saved += w - keep
    if saved <= 0:
        return b
    b.parts = parts + [(cur, b.y1)]
    b.cuts = []
    b.y1 -= saved
    return b


def ink_rows(page, y0=CT, y1=CB):
    pm = page.get_pixmap(dpi=DPI, clip=pymupdf.Rect(0, y0, 595.28, y1), colorspace=pymupdf.csGRAY)
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width)
    return a < 247


def blocks_of(page, pno):
    ink = ink_rows(page)
    H, W = ink.shape
    row = ink.any(axis=1)
    # kichik oraliqlarni (punktir yon chiziqlar uzilishi) yopish
    close = int(5 * S)
    r2 = row.copy()
    i = 0
    while i < H:
        if not row[i]:
            j = i
            while j < H and not row[j]:
                j += 1
            if j - i < close and i > 0 and j < H:
                r2[i:j] = True
            i = j
        else:
            i += 1
    res = []
    i = 0
    prev_end = None
    while i < H:
        if r2[i]:
            j = i
            while j < H and r2[j]:
                j += 1
            ys0, ys1 = CT + i / S, CT + j / S
            cols = np.where(ink[i:j].any(axis=0))[0]
            x0, x1 = cols.min() / S, (cols.max() + 1) / S
            # ichki kesish bandlari: yon chiziqlardan tashqari (x0+5..x1-5) hamma qator oq
            ia, ib = int((x0 + 6) * S), int((x1 - 6) * S)
            sub = ink[i:j, ia:ib].any(axis=1)
            cuts = []
            k = 0
            n = j - i
            while k < n:
                if not sub[k]:
                    m = k
                    while m < n and not sub[m]:
                        m += 1
                    ya, yb = ys0 + k / S, ys0 + m / S
                    if yb - ya >= MINBAND and k > 0 and m < n:
                        cuts.append((ya, yb))
                    k = m
                else:
                    k += 1
            # jadval qator chiziqlari: ichki kenglikning >=50% i qora, qalinligi <=4px, atrofi toza
            cov = ink[i:j, ia:ib].mean(axis=1)
            k = 0
            while k < n:
                if cov[k] >= 0.5:
                    m = k
                    while m < n and cov[m] >= 0.5:
                        m += 1
                    if m - k <= 4 and k > 6 and m < n - 6 and cov[max(0, k - 3):k].max() < 0.35 and cov[m:m + 3].max() < 0.35:
                        c = ys0 + (k + m) / 2 / S
                        cuts.append((c, c))
                    k = m
                else:
                    k += 1
            cuts.sort()
            gap = (ys0 - prev_end) if prev_end is not None else 0.0
            res.append(Block(pno, ys0, ys1, x0, x1, cuts, gap))
            prev_end = ys1
            i = j
        else:
            i += 1
    return res


def side_map(doc, a, b):
    """bob ichida har bir bet uchun asosiy ramka chap cheti (juft/toq farqi hisobga olinadi)"""
    xs = {0: [], 1: []}
    tops = []
    for pno in range(a - 1, b):
        bl = blocks_of(doc[pno], pno)
        if bl:
            tops.append(bl[0].y0)
        for x in bl:
            if x.x1 - x.x0 > 480:
                xs[pno % 2].append(round(x.x0))
    med = {k: float(np.median(v)) if v else None for k, v in xs.items()}
    for k in (0, 1):
        if med[k] is None:
            med[k] = med[1 - k]
    return {pno: med[pno % 2] for pno in range(a - 1, b)}, float(np.median(tops))


def run(inp, outp, cfg):
    spec = importlib.util.spec_from_file_location('cfg', cfg)
    C = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(C)
    src = pymupdf.open(inp)
    dst = pymupdf.open(inp)
    sidex, tops, chblocks = {}, {}, {}
    for (a, b) in C.CHAPTERS:
        m, t = side_map(src, a, b)
        sidex.update(m)
        tops[(a, b)] = t
        bl = []
        for p in range(a - 1, b):
            bl += blocks_of(src[p], p)
        chblocks[(a, b)] = bl
    formx = {}
    scratch = []

    def form_of(sp):
        if sp not in formx:
            scp = dst.new_page(-1, width=595.28, height=841.89)
            scratch.append(scp.number)
            formx[sp] = scp.show_pdf_page(scp.rect, src, sp)
        return formx[sp]

    drop = []
    for ch in C.CHAPTERS:
        chblocks[ch] = C.prepare(ch, chblocks[ch], chblocks)
    for (a, b) in C.CHAPTERS:
        pnos = list(range(a - 1, b))
        blocks = chblocks[(a, b)]
        total = sum(x.h + x.gap for x in blocks)
        top = tops[(a, b)] - getattr(C, 'TOPADJ', {}).get((a, b), 0.0)
        import copy
        done = False
        target = getattr(C, 'TARGET', {}).get((a, b), len(pnos))
        for gs in (1.0, 0.95, 0.9, 0.85, 0.8, 0.7):
            bl2 = []
            for x in blocks:
                y = copy.copy(x)
                y.gap = x.gap * gs
                bl2.append(y)
            for mb in getattr(C, 'MBLIST', {}).get((a, b), (12.0, 10.0, 8.0, 6.0, 4.0)):
                pages = layout_pages(bl2, top, mb)
                if len(pages) <= target:
                    done = True
                    break
            if done:
                break
        minp = getattr(C, 'MINPAGES', {}).get((a, b))
        if minp and len(pages) < minp:      # bob bet sonini saqlash: bloklar orasi kengaytiriladi (oxirgi bet bo'sh qolmasin)
            for gs in [1.0 + 0.04 * i for i in range(1, 60)]:
                bl2 = []
                for x in blocks:
                    y = copy.copy(x)
                    y.gap = x.gap * gs
                    bl2.append(y)
                pages = layout_pages(bl2, top, mb)
                if len(pages) >= minp:
                    break
        blocks = bl2
        print('   minband', mb, 'gap*', gs)
        print(f'bob {a}-{b}: kontent {total:.0f}pt, bet {len(pnos)}, kerak {len(pages)}')
        if len(pages) > target:
            raise RuntimeError('bob uzayib ketdi')
        drop.extend(pnos[len(pages):] if target < len(pnos) else [])
        W_, H_ = 595.28, 841.89
        ops = {p: [] for p in pnos}
        used = {p: {} for p in pnos}

        def place(tp, sp, ya, yb, dx, ytop):
            """sp-manba betining [ya,yb] qismini tp-betga qo'yadi (bitta umumiy forma, kesish — chizma buyruqlari bilan)"""
            nm = 'fzR%d' % sp
            used[tp][nm] = form_of(sp)
            h = yb - ya
            ops[tp].append('q %.3f %.3f %.3f %.3f re W n 1 0 0 1 %.3f %.3f cm /%s Do Q' % (
                dx, H_ - ytop - h, W_, h, dx, ya - ytop, nm))

        def line(tp, x0, x1, y):
            ops[tp].append('q 0 0.8 1 RG 0.6 w [3 2] 0 d %.3f %.3f m %.3f %.3f l S Q' % (x0, H_ - y, x1, H_ - y))

        for p in pnos:
            place(p, p, 0, CT, 0, 0)
            place(p, p, CBF, H_, 0, CBF)
        for k, items in enumerate(pages):
            tp = pnos[k]
            for (blk, ya, yb, ytop, topline, botline) in items:
                sp = blk.pno
                dx = sidex[tp] - sidex[sp]
                if getattr(blk, 'vmap', None):      # ichidan oraliq olib tashlangan blok: virtual koordinata -> manba
                    for (v0, v1, s0) in blk.vmap:
                        a_, c_ = max(ya, v0), min(yb, v1)
                        if c_ > a_:
                            place(tp, sp, s0 + (a_ - v0), s0 + (c_ - v0), dx, ytop + (a_ - ya))
                elif getattr(blk, 'parts', None):
                    off = 0.0
                    for (p0, p1) in blk.parts:
                        place(tp, sp, p0, p1, dx, ytop + off)
                        off += p1 - p0
                else:
                    place(tp, sp, ya, yb, dx, ytop)
                x0, x1 = blk.x0 + dx, blk.x1 + dx
                if topline:
                    line(tp, x0, x1, ytop + 0.3)
                if botline:
                    line(tp, x0, x1, ytop + yb - ya - 0.3)
        for p in pnos:
            ops[p].append('q 1 1 1 rg 0 %.3f %.3f %.3f re f Q' % (H_ - CBF, W_, CBF - LIM - 0.4))
            dst.insert_page(p, width=W_, height=H_)
            dst.delete_page(p + 1)
            pg = dst[p]
            cx = dst.get_new_xref()
            dst.update_object(cx, '<<>>')
            dst.update_stream(cx, ('\n'.join(ops[p])).encode('latin1'))
            dst.xref_set_key(pg.xref, 'Contents', '%d 0 R' % cx)
            dst.xref_set_key(pg.xref, 'Resources', '<<>>')
            for nm, xr in used[p].items():
                dst.xref_set_key(pg.xref, 'Resources/XObject/' + nm, '%d 0 R' % xr)
        print('  oxirgi bet band:', round(max([it[3] + it[2] - it[1] for it in pages[-1]] or [0])))
    for n in sorted(scratch, reverse=True):
        dst.delete_page(n)
    if drop:
        assert len(drop) % 2 == 0, 'toq sondagi betni o`chirish juft/toq tartibni buzadi'
        import json, tempfile, subprocess, os
        n0 = len(dst)
        keep = [i for i in range(n0) if i not in set(drop)]
        dst.select(keep)
        info = [{'old': keep[i] + 1, 'new': i + 1, 'flip': False} for i in range(len(keep))]
        tmp = outp + '.tmp.pdf'
        dst.save(tmp, garbage=3, deflate=True)
        ij = outp + '.info.json'
        json.dump(info, open(ij, 'w'))
        subprocess.check_call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'renumber_1qism.py'), tmp, ij, outp])
        os.remove(tmp); os.remove(ij)
        return
    dst.save(outp, garbage=3, deflate=True)


def layout_pages(blocks, top, minband=8.0):
    """sahifalar: [(blk, ya, yb, ytop, topline, botline)]"""
    pages = [[]]
    y = top
    qi = 0
    cont_from = None
    cont_line = False
    while qi < len(blocks):
        b = blocks[qi]
        gap = 0.0 if not pages[-1] else b.gap
        y0 = cont_from if cont_from is not None else b.y0
        avail = LIM - (y + gap)
        rem = b.y1 - y0
        nxt = blocks[qi + 1] if qi + 1 < len(blocks) else None
        short = (not b.cuts) and b.h < 70 and cont_from is None and nxt is not None
        if short:
            fp = [((ya + yb) / 2 - nxt.y0) for (ya, yb) in nxt.cuts
                  if (yb == ya or yb - ya >= minband) and 45 <= (ya + yb) / 2 - nxt.y0 and (ya + yb) / 2 < nxt.y1 - 20]
            need = rem + nxt.gap + (min(fp) if fp else nxt.h)
        else:
            need = rem
        topline = cont_from is not None and not cont_line
        if need <= avail + 0.01:
            pages[-1].append((b, y0, b.y1, y + gap, topline, False))
            y += gap + rem
            cont_from = None
            qi += 1
            continue
        best = None
        if not short:
            for (ya, yb) in b.cuts:
                isl = (yb == ya)
                if not isl and yb - ya < minband:
                    continue
                cy = (ya + yb) / 2
                if cy <= y0 + 45 or cy >= b.y1 - 20:
                    continue
                part = cy - y0
                if 45 <= part <= avail:
                    sc = part + 6 * (6 if isl else min(yb - ya, 24))
                    if best is None or sc > best[0]:
                        best = (sc, cy, isl)
        if best:
            cy, isl = best[1], best[2]
            pages[-1].append((b, y0, cy + (0.6 if isl else 0), y + gap, topline, not isl))
            pages.append([])
            y = top
            cont_from = cy - (0.6 if isl else 0)
            cont_line = isl
            continue
        if not pages[-1]:
            raise RuntimeError(f"blok sig'maydi: {b}")
        pages.append([])
        y = top
    return pages


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], sys.argv[3])
