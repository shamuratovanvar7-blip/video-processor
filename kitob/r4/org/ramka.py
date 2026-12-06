# Karta ramkalarini Kimyo 1-5 qismlari uslubiga o'tkazish:
# yaxlit feruza (0.08,0.63,0.64) chiziq -> punktir #00CCFF, 0.75 pt, [2.25 1.8].
# Tayyor (taxlangan) PDF ustida piksel bo'yicha ishlaydi.
import sys, fitz, numpy as np
Z = 4
TEAL = np.array([21, 160, 163])
NEWC = (0.0, 0.8, 1.0)
DASH = '[2.25 1.8] 0'
Y0, Y1 = 58.0, 781.0        # kolontitullar orasidagi maydon


def grab(page):
    pm = page.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=fitz.Rect(0, Y0, page.rect.width, Y1))
    return np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3].astype(int)


def P(i): return Y0 + i / Z      # qator -> y
def X(j): return j / Z


def vlines(core):
    """uzun vertikal feruza chiziqlar: (x, ia, ib, qalinlik)"""
    H, W = core.shape
    runs = {}
    for j in np.where(core.sum(0) > 12 * Z)[0]:
        c = core[:, j].copy()
        # 1-2 pikselli uzilishlarni yamash
        for g in (1, 2):
            c[:-g] |= core[g:, j] & np.r_[c[:-g]][:] if False else c[:-g]
        idx = np.where(c)[0]
        if not len(idx): continue
        br = np.where(np.diff(idx) > 3)[0]
        st = np.r_[idx[0], idx[br + 1]]; en = np.r_[idx[br], idx[-1]]
        runs[j] = [(x, y + 1) for x, y in zip(st, en) if (y - x) / Z >= 12]
    lines = []   # [cols, a, b]
    for j in sorted(runs):
        for a, b in runs[j]:
            for L in lines:
                if L[0][-1] == j - 1 and min(b, L[2]) - max(a, L[1]) > 0.8 * min(b - a, L[2] - L[1]):
                    L[0].append(j); L[1] = min(L[1], a); L[2] = max(L[2], b); break
            else:
                lines.append([[j], a, b])
    return [(np.mean(L[0]), L[1], L[2], len(L[0])) for L in lines]


def hrow(core, i, ja, jb):
    if i < 0 or i >= core.shape[0]: return 0
    return core[max(0, i - 1):i + 2, ja:jb].any(0).mean()


def boxes(a):
    d = np.abs(a - TEAL).sum(2)
    core = d < 40
    vl = [v + ([v[0]],) for v in vlines(core)]
    # asosiy ramka yon chiziqlari: bo'lak-bo'lak (x biroz siljigan) bo'lsa — birlashtirish
    def chain(g):
        g = sorted(g, key=lambda v: v[1]); out = []
        for v in g:
            if out and v[1] - out[-1][2] < 4 * Z:
                o = out[-1]
                x = o[0] if (o[2] - o[1]) >= (v[2] - v[1]) else v[0]
                out[-1] = (x, o[1], max(o[2], v[2]), max(o[3], v[3]), o[4] + v[4])
            else:
                out.append(v)
        return out
    Lg = [v for v in vl if 50 * Z <= v[0] <= 52.5 * Z]
    Rg = [v for v in vl if 539.5 * Z <= v[0] <= 545.5 * Z]
    vl = [v for v in vl if v not in Lg and v not in Rg] + chain(Lg) + chain(Rg)
    cand = []
    for i, L in enumerate(vl):
        for k in sorted(range(len(vl)), key=lambda q: vl[q][0]):
            R = vl[k]
            if R[0] - L[0] < 40 * Z: continue
            tol = 4 * Z if (50 * Z <= L[0] <= 52.5 * Z and R[0] > 539.5 * Z) else 2 * Z
            if abs(L[1] - R[1]) > tol or abs(L[2] - R[2]) > tol: continue
            cand.append((R[0] - L[0], i, k)); break
    cand.sort()
    used = set(); res = []
    def make(L, R):
        xl, xr = L[0], R[0]
        ja, jb = int(xl + 10 * Z), int(xr - 10 * Z)
        ia, ib = min(L[1], R[1]), max(L[2], R[2])
        top = None
        for t in range(ia - int(2.5 * Z), max(-1, ia - 16 * Z), -1):
            if hrow(core, t, ja, jb) > 0.9: top = t; break
        bot = None
        for t in range(ib + int(2.5 * Z), min(core.shape[0], ib + 16 * Z)):
            if hrow(core, t, ja, jb) > 0.9: bot = t; break
        def sq(t):   # burchak nuqtasida chiziq bo'lsa — to'g'ri burchak (jadval)
            return core[max(0, t - 2):t + 3, int(xl) - 2:int(xl) + 3].any() or core[max(0, t - 2):t + 3, int(xr) - 2:int(xr) + 3].any()
        if top is not None and sq(top): top = None
        if bot is not None and sq(bot): bot = None
        r = None
        if top is not None: r = (ia - top) / Z
        elif bot is not None: r = (bot - ib) / Z
        if r is not None and r < 2.5: return None          # to'g'ri burchak — jadval
        main = abs(X(xl) - 51.0) < 1 and X(xr) > 540
        if not main and (top is None or bot is None): return None
        if r is None and not main: return None
        return dict(xls=[X(x) for x in L[4]], xrs=[X(x) for x in R[4]], xl=X(xl), xr=X(xr), ya=P(ia), yb=P(ib), top=None if top is None else P(top),
                    bot=None if bot is None else P(bot), r=r if r else 7.0)
    for _, i, k in cand:
        if i in used or k in used: continue
        bx = make(vl[i], vl[k])
        if bx is None: continue
        used.add(i); used.add(k); res.append(bx)
    # o'ng chizig'i siljigan/bo'lak-bo'lak asosiy kartalar: chap chiziq bo'yicha (o'ng tomon 543.9 da)
    for i, L in enumerate(vl):
        if i in used or not (50 * Z <= L[0] <= 52.5 * Z) or (L[2] - L[1]) < 30 * Z: continue
        if any(bx['ya'] - 3 < P(L[1]) < bx['yb'] + 3 and abs(bx['xl'] - 51) < 2 for bx in res): continue
        xs = [v[0] for v in vl if 536 * Z <= v[0] <= 547 * Z and min(v[2], L[2]) - max(v[1], L[1]) > 0]
        R = (543.9 * Z, L[1], L[2], 1, sorted(set(xs + [543.9 * Z])))
        bx = make(L, R)
        if bx is None: continue
        bx['orphan'] = True; used.add(i); res.append(bx)
    return res


def path_mask(shape, b, tol):
    """ramka chizig'idan tol (pt) masofadagi piksellar"""
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W]
    y = Y0 + (yy + 0.5) / Z; x = (xx + 0.5) / Z
    r = b['r']
    t = b['top'] if b['top'] is not None else b['ya']
    bo = b['bot'] if b['bot'] is not None else b['yb']
    # yumaloq to'rtburchakgacha masofa (chegara bo'yicha)
    cx = np.clip(x, b['xl'] + r, b['xr'] - r); cy = np.clip(y, t + r, bo - r)
    inside_corner = np.hypot(x - cx, y - cy)
    dist = np.abs(inside_corner - r)
    # to'g'ri qismlar
    side = (np.minimum(np.abs(x - b['xl']), np.abs(x - b['xr'])))
    edge = np.minimum(np.abs(y - t), np.abs(y - bo))
    inx = (x > b['xl'] + r) & (x < b['xr'] - r); iny = (y > t + r) & (y < bo - r)
    d = np.where(iny & ~inx, side, np.where(inx & ~iny, edge, dist))
    m = d < tol
    if b['top'] is None: m &= y >= b['ya'] - 0.5
    if b['bot'] is None: m &= y <= b['yb'] + 0.5
    return m


def erase(page, a, b):
    y0 = max(b['top'] if b['top'] is not None else b['ya'], Y0) - 2
    y1 = min(b['bot'] if b['bot'] is not None else b['yb'], Y1) + 2
    i0, i1 = int((y0 - Y0) * Z), int((y1 - Y0) * Z)
    j0, j1 = int((b['xl'] - 2) * Z), int((b['xr'] + 2) * Z)
    sub = a[i0:i1, j0:j1]
    m = path_mask(sub.shape[:2], dict(b, ya=b['ya'], yb=b['yb']), 0.0) if False else None
    H, W = sub.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    # mahalliy koordinatalar bilan masofa
    bb = dict(b);
    m = _mask_local(sub.shape[:2], bb, i0, j0, 1.3)
    nonwhite = sub.min(2) < 250
    teal = ((np.abs(sub - TEAL).sum(2) < 260) & (sub[:, :, 1] > sub[:, :, 0] + 15)) | \
           ((sub[:, :, 1] > sub[:, :, 0] + 10) & (sub[:, :, 2] > sub[:, :, 0] + 10))   # och (anti-alias) cheti ham
    tint = (sub[:, :, 1] > sub[:, :, 0] + 3) & (sub[:, :, 2] > sub[:, :, 0] + 3) & (sub.min(2) < 254)
    yy2 = Y0 + (i0 + yy + 0.5) / Z; xx2 = (j0 + xx + 0.5) / Z
    t_ = b['top'] if b['top'] is not None else b['ya'] - 50
    bo_ = b['bot'] if b['bot'] is not None else b['yb'] + 50
    band = np.zeros_like(m)
    if abs(b['xl'] - 51) < 2 and b['xr'] > 538:     # asosiy karta: yon chiziqlar atrofidagi barcha qoldiq
        band |= (np.abs(xx2 - b['xl']) < 2.4) | ((xx2 > b['xr'] - 4.5) & (xx2 < b['xr'] + 2.6))
    rr = b['r'] + 1.5                                # burchaklardagi eski yoy qoldiqlari
    cx_ = (xx2 < b['xl'] + rr) | (xx2 > b['xr'] - rr); cy_ = (yy2 < t_ + rr) | (yy2 > bo_ - rr)
    band |= cx_ & cy_
    band &= (yy2 > t_ - 2.5) & (yy2 < bo_ + 2.5)
    if b['top'] is None: band &= yy2 >= b['ya'] - 0.3
    if b['bot'] is None: band &= yy2 <= b['yb'] + 0.3
    kill = (m & nonwhite & (teal | tint)) | (band & nonwhite & (teal | tint))
    sh = page.new_shape()
    for i in range(H):
        row = np.where(kill[i])[0]
        if not len(row): continue
        s = row[0]; p = row[0]
        for c in list(row[1:]) + [None]:
            if c is not None and c == p + 1: p = c; continue
            sh.draw_rect(fitz.Rect((j0 + s) / Z, Y0 + (i0 + i) / Z, (j0 + p + 1) / Z, Y0 + (i0 + i + 1) / Z))
            if c is not None: s = p = c
    sh.finish(color=None, fill=(1, 1, 1)); sh.commit()


def _mask_local(shape, b, i0, j0, tol):
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W]
    y = Y0 + (i0 + yy + 0.5) / Z; x = (j0 + xx + 0.5) / Z
    r = b['r']
    t = b['top'] if b['top'] is not None else b['ya'] - 50
    bo = b['bot'] if b['bot'] is not None else b['yb'] + 50
    cx = np.clip(x, b['xl'] + r, b['xr'] - r); cy = np.clip(y, t + r, bo - r)
    corner = np.abs(np.hypot(x - cx, y - cy) - r)
    m = corner < tol
    if b['top'] is None: m &= y >= b['ya'] - 0.3
    if b['bot'] is None: m &= y <= b['yb'] + 0.3
    return m


def draw(page, b):
    r = b['r']; xl, xr = b['xl'], b['xr']
    t, bo = b['top'], b['bot']
    # sahifada uzilgan karta ham yopiq ko'rinsin: ochiq uchiga chiziq
    if t is None: t = max(b['ya'] - 3.5, Y0 + 3)
    if bo is None: bo = min(b['yb'] + 3.5, Y1 - 3)
    if t is not None and bo is not None and bo - t < 2 * r + 1:
        print('ramka: tashlab ketildi', page.number, round(t, 1), round(bo, 1)); return
    k = 0.5523 * r
    sh = page.new_shape()
    P_ = fitz.Point
    if t is not None and bo is not None:
        sh.draw_rect(fitz.Rect(xl, t, xr, bo), radius=min(0.5, r / min(xr - xl, bo - t)))
    else:
        ya = t + r if t is not None else b['ya']
        yb = bo - r if bo is not None else b['yb']
        # chap tomon
        sh.draw_line(P_(xl, ya), P_(xl, yb))
        sh.draw_line(P_(xr, ya), P_(xr, yb))
        if t is not None:
            sh.draw_bezier(P_(xl, ya), P_(xl, ya - k), P_(xl + r - k, t), P_(xl + r, t))
            sh.draw_line(P_(xl + r, t), P_(xr - r, t))
            sh.draw_bezier(P_(xr - r, t), P_(xr - r + k, t), P_(xr, ya - k), P_(xr, ya))
        if bo is not None:
            sh.draw_bezier(P_(xl, yb), P_(xl, yb + k), P_(xl + r - k, bo), P_(xl + r, bo))
            sh.draw_line(P_(xl + r, bo), P_(xr - r, bo))
            sh.draw_bezier(P_(xr - r, bo), P_(xr - r + k, bo), P_(xr, yb + k), P_(xr, yb))
    sh.finish(color=NEWC, width=0.75, dashes=DASH, closePath=False)
    sh.commit()


def merge(bs):
    bs = sorted(bs, key=lambda b: (round(b['xl']), b['ya']))
    out = []
    for b in bs:
        if out:
            o = out[-1]
            if abs(o['xl'] - b['xl']) < 3 and abs(o['xr'] - b['xr']) < 3 and o['bot'] is not None and b['top'] is not None \
               and -1 <= b['top'] - o['bot'] < 3:
                out[-1] = dict(o, bot=b['bot'], yb=b['yb']); continue
            if abs(o['xl'] - b['xl']) < 3 and abs(o['xr'] - b['xr']) < 3 and o['bot'] is None and b['top'] is None \
               and 0 <= b['ya'] - o['yb'] < 15:
                out[-1] = dict(o, bot=b['bot'], yb=b['yb']); continue
        out.append(b)
    return out


def run(src, dst, verbose=False):
    d = fitz.open(src)
    for n, page in enumerate(d):
        a = grab(page)
        bs = boxes(a)
        for b in bs:
            for xl in set(b['xls']):
                for xr in set(b['xrs']):
                    erase(page, a, dict(b, xl=xl, xr=xr))
        mb = merge(bs)
        mains = [b for b in mb if abs(b['xl'] - 51) < 2 and b['xr'] > 538]
        sh = page.new_shape()
        for b in mains:                      # vektor qoldiqlar (osti rang to'rtburchagi) — yonlari va chetlari oq bilan
            t_ = b['top'] if b['top'] is not None else b['ya']
            bo_ = b['bot'] if b['bot'] is not None else b['yb']
            up = min([t_ - (o['bot'] if o['bot'] is not None else o['yb']) for o in mains if o is not b and (o['bot'] or o['yb']) <= t_ + 1] + [24]) / 2
            dn = min([(o['top'] if o['top'] is not None else o['ya']) - bo_ for o in mains if o is not b and (o['top'] or o['ya']) >= bo_ - 1] + [24]) / 2
            ya, yb = max(Y0, t_ - min(up, 11)), min(Y1, bo_ + min(dn, 11))
            sh.draw_rect(fitz.Rect(b['xl'] - 2.2, ya, b['xl'] + 1.6, yb))
            sh.draw_rect(fitz.Rect(b['xr'] - 2.8, ya, b['xr'] + 2.2, yb))
            sh.draw_rect(fitz.Rect(b['xl'], t_ - 2.0, b['xr'], t_ + 1.0))
            sh.draw_rect(fitz.Rect(b['xl'], bo_ - 1.0, b['xr'], bo_ + 2.0))
        sh.finish(color=None, fill=(1, 1, 1)); sh.commit()
        for b in mb:
            draw(page, b)
        if verbose:
            print(n, [(round(b['xl'], 1), round(b['xr'], 1), b['top'] and round(b['top'], 1), b['bot'] and round(b['bot'], 1), round(b['r'], 1)) for b in bs])
    d.save(dst, garbage=4, deflate=True)


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], verbose=True)
