"""Halqadan chiqqan bog' chizig'i bog'langan atomning o'ziga (OH da O, CH2OH da C ...) tegadigan qilib yozuvni suradi.

usage: python3 fix_ring_bonds.py IN.pdf OUT.pdf [--list FILE.json]
IN: hali tuzatilmagan PDF (ikkinchi marta qo'llanmaydi). Avtomatik topilmaydigan joylar: ring_manual_1qism.json / _2qism.json.
Halqalar chizmadan, yozuv chegarasi esa ko'rinib turgan tasvirdan (piksellardan) topiladi: sahifalarda
ko'rinmaydigan eski matn qatlami bor, unga tayanib bo'lmaydi. Yozuv asl betdan qirqib ko'chiriladi.
"""
import os, sys, json, math
from multiprocessing import Pool
import numpy as np
import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)
Z = 8


def rings(draws):
    found, segs = {}, {}
    for d in draws:
        col = d.get('color')
        if not col:
            continue
        for it in d['items']:
            if it[0] == 'l':
                p, q = it[1], it[2]
                if 4 <= math.hypot(q.x - p.x, q.y - p.y) <= 60:
                    segs[tuple(sorted([(round(p.x, 1), round(p.y, 1)), (round(q.x, 1), round(q.y, 1))]))] = 1
        its, r = d['items'], d['rect']
        if (not d.get('fill') and len(its) == 4 and all(i[0] == 'c' for i in its) and abs(r.width - r.height) < 1
                and 8 < r.width < 70 and sum(col) < 1.6):
            cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            found[(round(cx), round(cy))] = (cx, cy, r.width / 2 / 0.62)
        ls = [i for i in its if i[0] == 'l']
        if len(ls) >= 6 and 12 < r.width < 90 and 12 < r.height < 90:
            pts = {(round(i[1].x, 1), round(i[1].y, 1)) for i in ls[:6]} | {(round(i[2].x, 1), round(i[2].y, 1)) for i in ls[:6]}
            if len(pts) == 6:
                cx, cy = sum(p[0] for p in pts) / 6, sum(p[1] for p in pts) / 6
                rr = [math.hypot(p[0] - cx, p[1] - cy) for p in pts]
                if max(rr) - min(rr) < 0.12 * max(rr):
                    found[(round(cx), round(cy))] = (cx, cy, sum(rr) / 6)
    return list(found.values()), list(segs)


def bonds(pg, img):
    """halqadan tashqariga chiqqan chiziqlar: (yozuv tomondagi uch, yo'nalish)"""
    R, segs = rings(pg.get_drawings())
    if not R:
        return []
    R = np.array(R)
    out = {}
    for p, q in segs:
        for a, b in ((p, q), (q, p)):
            da = np.hypot(a[0] - R[:, 0], a[1] - R[:, 1])
            db = np.hypot(b[0] - R[:, 0], b[1] - R[:, 1])
            sel = np.nonzero((np.abs(da - R[:, 2]) < np.maximum(2.0, 0.1 * R[:, 2])) & (db > da + 3))[0]
            for k in sel:
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
                if L > 20 or u[0] * (a[0] - R[k, 0]) / da[k] + u[1] * (a[1] - R[k, 1]) / da[k] <= 0.97:
                    continue
                m = [(a[i] + b[i]) / 2 for i in (0, 1)]
                x, y = int(m[0] * Z), int(m[1] * Z)
                patch = img[max(y - 5, 0):y + 6, max(x - 5, 0):x + 6]
                if patch.size and (patch.max(axis=2) < 140).mean() > 0.04:
                    out[(round(b[0] / 2), round(b[1] / 2))] = (b, u)
    return list(out.values())


def visible_end(img, b, u):
    """geometrik uch emas, ko'rinadigan uch: betda yashirin eski nusxalar 1-3 pt siljigan bo'lishi mumkin"""
    def dark(t):
        x, y = int((b[0] + u[0] * t) * Z), int((b[1] + u[1] * t) * Z)
        a = img[max(y - 2, 0):y + 3, max(x - 2, 0):x + 3]
        return a.size > 0 and (a.max(axis=2) < 140).any()
    t = -3.0
    while t < 0 and not dark(t):
        t += 0.25
    while t < 4.0 and dark(t + 0.25):
        t += 0.25
    return (b[0] + u[0] * t, b[1] + u[1] * t)


def runs(flags, gap):
    """True bo'laklari; oralig'i gap dan kichik bo'lsa birlashtiriladi"""
    idx = np.nonzero(flags)[0]
    res = []
    for i in idx:
        if res and i - res[-1][1] <= gap:
            res[-1][1] = i
        else:
            res.append([i, i])
    return res


def label_box(ink, joined, end, u):
    """chiziq uchidagi yozuvning piksel chegarasi"""
    ex, ey = int(end[0] * Z), int(end[1] * Z)
    H, W = ink.shape
    wx0, wx1 = max(ex - 7 * Z, 0), min(ex + 7 * Z, W)
    if u[0] > 0.5:
        wx0, wx1 = ex + Z // 2, min(ex + 9 * Z, W)
    elif u[0] < -0.5:
        wx0, wx1 = max(ex - 9 * Z, 0), ex - Z // 2
    if abs(u[0]) <= 0.5:
        if u[1] < 0:
            y1 = ey - Z // 3
            y0 = max(y1 - 24 * Z, 0)
            rows = [r for r in runs(ink[y0:y1, wx0:wx1].any(axis=1), int(0.7 * Z)) if r[1] - r[0] >= 3 * Z]   # chiziq uchi qoldig'i emas
            if not rows:
                return None
            a, b = rows[-1]
            if y1 - (y0 + b) > 6 * Z:
                return None
        else:
            y0 = ey + Z // 3
            y1 = min(y0 + 24 * Z, H)
            rows = [r for r in runs(ink[y0:y1, wx0:wx1].any(axis=1), int(0.7 * Z)) if r[1] - r[0] >= 3 * Z]   # chiziq uchi qoldig'i emas
            if not rows or rows[0][0] > 6 * Z:
                return None
            a, b = rows[0]
        top, bot = y0 + a, y0 + b
    else:
        y0, y1 = max(ey - 11 * Z, 0), min(ey + 11 * Z, H)
        rows = [r for r in runs(ink[y0:y1, wx0:wx1].any(axis=1), int(0.7 * Z)) if r[1] - r[0] >= 3 * Z]   # chiziq uchi qoldig'i emas
        if not rows:
            return None
        a, b = min(rows, key=lambda r: abs(y0 + (r[0] + r[1]) / 2 - ey))
        top, bot = y0 + a, y0 + b
    if not 5 * Z <= bot - top <= 14 * Z:
        return None
    x0, x1 = max(ex - 80 * Z, 0), min(ex + 80 * Z, W)
    lim0, lim1 = 0, H
    if abs(u[0]) <= 0.5:          # yozuv chegarasi bog' uchidan o'tmaydi
        if u[1] < 0:
            lim1 = ey - Z // 4
        else:
            lim0 = ey + Z // 4
    for _ in range(3):
        cols = runs(joined[top:bot + 1, x0:x1].any(axis=0), int(3.4 * Z))
        if not cols:
            return None
        c = min(cols, key=lambda r: max(x0 + r[0] - ex, 0, ex - x0 - r[1]))
        left, right = x0 + c[0], x0 + c[1]
        if max(left - ex, 0, ex - right) > 7 * Z or right - left > 75 * Z:
            return None
        # indeks va dumli harflar ham kirsin
        ya, yb = max(top - 8 * Z, lim0), min(bot + 8 * Z, lim1)
        rows = [r for r in runs(ink[ya:yb, left:right + 1].any(axis=1), int(0.3 * Z))
                if ya + r[1] >= top and ya + r[0] <= bot]
        if not rows:
            return None
        t2, b2 = ya + rows[0][0], ya + rows[-1][1]
        if b2 - t2 > 15 * Z or (t2, b2) == (top, bot):
            break
        top, bot = t2, b2
    used = np.nonzero(ink[top:bot + 1, left:right + 1].any(axis=0))[0]
    if not len(used):
        return None
    left, right = left + used[0], left + used[-1]
    return left, top, right, bot


def glyphs(ink, box):
    l, t, r, b = box
    return [(l + a, l + c) for a, c in runs(ink[t:b + 1, l:r + 1].any(axis=0), 1)]


def highlight(img, box):
    """sariq belgi bo'lsa uning chegarasini qo'shadi"""
    l, t, r, b = box
    y0, y1 = max(t - 3 * Z, 0), b + 3 * Z
    x0, x1 = max(l - 30 * Z, 0), r + 30 * Z
    a = img[y0:y1, x0:x1]
    yellow = (a[:, :, 0] > 225) & (a[:, :, 1] > 225) & (a[:, :, 2] < 170)
    ylw = None
    for ca, cb in runs(yellow.any(axis=0), 3 * Z):
        if x0 + ca <= r + Z and x0 + cb >= l - Z:
            rows = np.nonzero(yellow[:, ca:cb + 1].any(axis=1))[0]
            h = (x0 + ca - int(1.2 * Z), y0 + rows[0] - int(1.2 * Z), x0 + cb + int(1.2 * Z), y0 + rows[-1] + int(1.2 * Z))
            ylw = h if ylw is None else (min(h[0], ylw[0]), min(h[1], ylw[1]), max(h[2], ylw[2]), max(h[3], ylw[3]))
    if ylw is None:
        return box, False
    return (min(l, ylw[0]), min(t, ylw[1]), max(r, ylw[2]), max(b, ylw[3])), True


def background(img, box):
    l, t, r, b = box
    ring = np.concatenate([img[max(t - 4, 0), l:r], img[t:b, max(l - 6, 0)], img[t:b, min(r + 6, img.shape[1] - 1)]])
    light = ring[ring.min(axis=1) > 180]
    if not len(light):
        return (1, 1, 1)
    vals, n = np.unique(light, axis=0, return_counts=True)
    return tuple(float(v) / 255 for v in vals[n.argmax()])


def rect(box, pad=0.5):
    return pymupdf.Rect(box[0] / Z - pad, box[1] / Z - pad, (box[2] + 1) / Z + pad, (box[3] + 1) / Z + pad)


def render(pg):
    pm = pg.get_pixmap(matrix=pymupdf.Matrix(Z, Z), alpha=False)
    return np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, 3)


# chapga qaragan bog'larda bog'langan atom yozuvning o'ng chetida turishi kerak: OH -> HO, NO2 -> O2N
# (bet, x, y, chiziq yo'nalishi: -1 yuqoriga, 1 pastga)
FLIP = {'2qism': [(17, 409.9, 696.8, 1), (26, 350.0, 475.0, -1), (94, 205.3, 233.0, -1), (94, 319.3, 233.0, -1),
                  (96, 383.2, 539.0, -1), (96, 383.2, 641.0, -1)],
        '1qism': [(106, 446.6, 534.4, 1), (107, 346.6, 613.9, 1), (113, 349.9, 337.8, -1), (113, 349.9, 429.4, -1)]}


# quyuq halqa chizig'i yaqin turgan yozuvlar (94, 96-bet): chegara uch yonidagi oynadan olinadi
def manual_box(ink, x, y):
    x0, y0, x1, y1 = int((x - 21) * Z), int((y - 9.5) * Z), int((x - 0.6) * Z), int((y + 6) * Z)
    rows, cols = np.nonzero(ink[y0:y1, x0:x1])
    return None if not len(cols) else (x0 + cols.min(), y0 + rows.min(), x0 + cols.max(), y0 + rows.max())


def flip(pg, frozen, img, ink, joined, pno, x, y, up):
    u = (-0.87, 0.5 * up)
    box = manual_box(ink, x, y) if pno in (94, 96) else label_box(ink, joined, visible_end(img, (x, y), u), u)
    if box is None:
        print('teskari: yozuv topilmadi', pno, x, y)
        return
    l, t, r, b = box
    cols = np.nonzero(ink[t:b + 1, l:r + 1].any(axis=0))[0]
    box = (l + cols[0], t, l + cols[-1], b)
    g = glyphs(ink, box)
    vals, n = np.unique(img[t:b, box[0]:box[2]].reshape(-1, 3), axis=0, return_counts=True)
    pg.draw_rect(rect(box, 0.35), color=None, fill=tuple(float(v) / 255 for v in vals[n.argmax()]), width=0, overlay=True)
    atom, rest = (g[0][0], g[0][1]), (g[1][0], g[-1][1])
    for part, dx in ((rest, (box[0] - rest[0]) / Z), (atom, (box[2] - atom[1]) / Z)):
        c = rect((part[0], t, part[1], b), 0.3)
        pg.show_pdf_page(c + (dx, 0, dx, 0), frozen, pno, clip=c, overlay=True)


# yozuv emas, halqaning bo'lagi topiladigan joylar
SKIP = {'1qism': [(12, 376.5, 307.0), (113, 182.0, 589.0)], '2qism': [(17, 483.7, 512.8)]}
# uzun yozuvli tor ramkalar (29-betning yuqori qatori): yozuv yarmiga o'ngga, halqa yarmiga chapga suriladi
SPLIT = {'2qism': (29, 113.5), '1qism': (-1, 0)}


def manual(doc, frozen, path):
    """rasm (raster) ko'rinishidagi formulalar: [{p, rect, dx}] bo'lagi qirqib suriladi"""
    if not os.path.exists(path):
        return
    imgs = {}
    entries = json.load(open(path))
    for e in entries:
        if 'rect' not in e:
            continue
        p, r = e['p'], pymupdf.Rect(e['rect'])
        if p not in imgs:
            imgs[p] = render(frozen[p])
        a = imgs[p][int(r.y0 * Z):int(r.y1 * Z), int(r.x0 * Z):int(r.x1 * Z)].reshape(-1, 3)
        vals, n = np.unique(a, axis=0, return_counts=True)
        doc[p].draw_rect(r, color=None, fill=tuple(float(v) / 255 for v in vals[n.argmax()]), width=0, overlay=True)
    for e in entries:
        if 'erase' in e:
            doc[e['p']].draw_rect(pymupdf.Rect(e['erase']), color=None, fill=(1, 1, 1), width=0, overlay=True)
    for e in entries:
        if 'line' in e:                      # [x1, y1, x2, y2, qalinlik, [r, g, b]]
            x1, y1, x2, y2, w, col = e['line']
            doc[e['p']].draw_line((x1, y1), (x2, y2), color=col, width=w, overlay=True)
    for e in entries:                        # avval hammasi o'chiriladi, keyin yopishtiriladi
        if 'rect' not in e:
            continue
        r = pymupdf.Rect(e['rect'])
        d = (e['dx'], e.get('dy', 0))
        doc[e['p']].show_pdf_page(r + (d[0], d[1], d[0], d[1]), frozen, e['p'], clip=r, overlay=True)


    for e in entries:                        # toza nusxa: asl betning boshqa joyidagi xuddi shu yozuv
        if 'copy' in e:
            r = pymupdf.Rect(e['copy'])
            doc[e['p']].show_pdf_page(r + (e['dx'], e['dy'], e['dx'], e['dy']), frozen, e['p'], clip=r, overlay=True)


def detect(job):
    """bitta bet: suriladigan yozuvlar (parallel ishlaydi)"""
    inp, pno = job
    src = pymupdf.open(inp)[pno]
    log, edits = [], []
    if not any(d.get('color') for d in src.get_drawings()):
        return log, edits
    img = render(src)
    ink = img.max(axis=2) < 110
    # sariq belgi yozuvning bir qismi: gorizontal birlashtirishda u ham siyoh hisoblanadi
    joined = ink | ((img[:, :, 0] > 225) & (img[:, :, 1] > 225) & (img[:, :, 2] < 170))
    done = []
    for end, u in bonds(src, img):
        if not (20 < end[0] < src.rect.x1 - 20 and 20 < end[1] < src.rect.y1 - 20):
            continue
        end = visible_end(img, end, u)
        box = label_box(ink, joined, end, u)
        if box is None:
            continue
        rec = dict(p=pno, end=[float(end[0]), float(end[1])], u=[round(float(u[0]), 2), round(float(u[1]), 2)],
                   box=[float(v) / Z for v in box])
        log.append(rec)
        if any(p == pno and math.hypot(end[0] - x, end[1] - y) < 4 for p, x, y in SKIP['1qism' if '1-qism' in inp else '2qism']):
            continue
        if abs(u[0]) >= 0.12 or (box[2] - box[0] > 30 * Z and box[3] - box[1] < 7 * Z):     # oxirgisi: matn satri
            continue
        g = glyphs(ink, box)
        # bog'langan atom: yozuvning birinchi harfi
        off = end[0] - (g[0][0] + g[0][1] + 1) / 2 / Z
        mid = end[0] - (box[0] + box[2] + 1) / 2 / Z
        if len(g) == 2 and abs(mid) < 1.3 and (box[2] - box[0]) / Z < 13:
            off = mid            # Br, Cl, Na: bitta atom, o'zi markazda turibdi
        off = float(off)
        rec['dx'] = round(off, 2)
        if off < 1.3 or off > 40:      # markazlangan yozuv faqat o'ngga suriladi
            continue
        if any(abs(box[0] - d[0]) < 2 * Z and abs(box[1] - d[1]) < 2 * Z for d in done):
            continue
        done.append(box)
        full, hl = highlight(img, box)
        r = rect(full, 0.25 if hl else 0.5)
        if u[1] < 0:
            r.y1 = min(r.y1, end[1] - 0.12)
        else:
            r.y0 = max(r.y0, end[1] + 0.12)
        if r.is_empty or r.width < 1 or r.height < 1:
            continue
        dest = r + (off, 0, off, 0)
        # to'qnashuv: yangi joyda (eskisidan tashqarida) siyoh bormi
        d0, d1 = int(dest.x0 * Z), int(dest.x1 * Z)
        zone = ink[int(dest.y0 * Z) + 4:int(dest.y1 * Z) - 4, d0:d1].copy()
        a0, a1 = max(int(r.x0 * Z) - d0, 0), max(int(r.x1 * Z) - d0, 0)
        zone[:, a0:a1] = False
        rec['hit'] = bool(zone.sum() > 12)
        rec['moved'] = True
        sp, sy = SPLIT['1qism' if '1-qism' in inp else '2qism']
        if pno == sp and abs(end[1] - sy) < 3:
            off /= 2
            cx, cy, rad = min(rings(src.get_drawings())[0], key=lambda k: abs(k[0] - end[0]) + abs(k[1] - end[1] - 30))
            ring = [cx - rad - 1.2, end[1] - 0.12, cx + rad + 1.2, cy + rad + 1.2]
            edits.append((ring, -off, (1, 1, 1)))
        edits.append(([float(v) for v in r], off, background(img, full)))
    return log, edits


def main(inp, outp, listfile=None):
    doc = pymupdf.open(inp)
    frozen = pymupdf.open('pdf', doc.tobytes())
    log = []
    with Pool(4) as pool:
        results = pool.map(detect, [(inp, p) for p in range(len(doc))], chunksize=1)
    for pno, (l, edits) in enumerate(results):
        log += l
        for r, off, bg in edits:
            r = pymupdf.Rect(r)
            pg = doc[pno]
            pg.draw_rect(r, color=None, fill=bg, width=0, overlay=True)
            pg.show_pdf_page(r + (off, 0, off, 0), frozen, pno, clip=r, overlay=True)
    key = '1qism' if '1-qism' in inp else '2qism'
    manual(doc, frozen, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ring_manual_%s.json' % key))
    for pno, x, y, up in FLIP[key]:
        img = render(frozen[pno])
        ink = img.max(axis=2) < 110
        joined = ink | ((img[:, :, 0] > 225) & (img[:, :, 1] > 225) & (img[:, :, 2] < 170))
        flip(doc[pno], frozen, img, ink, joined, pno, x, y, up)
    doc.save(outp, garbage=4, deflate=True, deflate_images=True, deflate_fonts=True, use_objstms=1)
    if listfile:
        json.dump(log, open(listfile, 'w'))
    moved = [x for x in log if x.get('moved')]
    print('boglar', len(log), 'surildi', len(moved), 'toqnashuv', [(x['p'], x['dx']) for x in moved if x['hit']])


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], a[3] if len(a) > 3 else None)
