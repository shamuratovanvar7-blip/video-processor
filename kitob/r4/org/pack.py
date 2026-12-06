# Bo'lakli qayta taxlash: sahifalarni kartalar oralig'idagi/ichidagi bo'sh qatorlardan kesib,
# bo'shliqlarsiz qaytadan joylash. Yangi bloklar (yangi kartalar) ham qo'shiladi.
import fitz, numpy as np
from ana import rowtypes, Z
TOP, BOT = 66.0, 774.0          # kontent maydoni
HDR, FTR = 55.0, 783.0          # sarlavha/pastki kolontitul chegarasi
GAP = 10.0                      # kartalar orasidagi masofa
PAD = 5.0                       # ochiq karta uchidagi yon chiziq qoldig'i
DEBUG = False
import os
SMIN = float(os.environ.get('SMIN', 5)); HMIN = float(os.environ.get('HMIN', 40))
BANDC = np.array([180, 232, 232])


def analyse(page, y0=HDR + 7, y1=FTR):
    t, a = rowtypes(page, y0, y1)
    band = (np.abs(a.astype(int) - BANDC).sum(2) < 25).sum(1) > 800
    return t, band


def piece_info(doc, pno, y0, y1):
    """[y0,y1] oralig'idagi qator turlari."""
    t, band = analyse(doc[pno])
    o = HDR + 7
    s, e = int(round((y0 - o) * Z)), int(round((y1 - o) * Z))
    return t[s:e], band[s:e]


def page_extent(doc, pno):
    t, band = analyse(doc[pno])
    o = HDR + 7
    idx = np.where(t != 'w')[0]
    first, last = idx[0], idx[-1]
    fc = np.where(t == 'c')[0]
    open_top = t[first] == 's' or _fullrow(doc[pno], o + first / Z)
    open_bot = t[last] == 's' or _fullrow(doc[pno], o + last / Z)
    return dict(first=o + first / Z, last=o + last / Z, fc=o + fc[0] / Z, lc=o + fc[-1] / Z,
                open_top=bool(open_top), open_bot=bool(open_bot))


def _fullrow(page, y):
    pm = page.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=fitz.Rect(40, y - 0.2, 556, y + 0.6))
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3]
    nw = np.where(a[0].min(1) < 235)[0]
    return len(nw) and 40 + nw[0] / Z < 51.8


_HC = {}
RUN, KEEP = 17.0, 11.0      # bir xil qatorlarning uzun qatorini qisqartirish


def _hashes(doc, pno):
    k = (id(doc), pno)
    if k not in _HC:
        pm = doc[pno].get_pixmap(matrix=fitz.Matrix(Z, Z), clip=fitz.Rect(40, 0, 556, doc[pno].rect.height))
        a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3]
        _HC[k] = [hash(a[i].tobytes()) for i in range(pm.height)]
    return _HC[k]


class Strip:
    def __init__(self):
        self.items = []   # (doc, pno, y0, y1)
        self.compress = True
        self.keep = set()   # bo'linmaydigan bloklar (items indekslari)

    def add(self, doc, pno, y0, y1, keep=False):
        if y1 - y0 <= 0.4: return
        if keep:
            self.keep.add(len(self.items)); self.items.append([doc, pno, y0, y1]); return
        if not self.compress:
            self.items.append([doc, pno, y0, y1]); return
        h = _hashes(doc, pno)
        i0, i1 = int(round(y0 * Z)), int(round(y1 * Z))
        y = y0; i = i0
        while i < i1:
            j = i
            while j + 1 < i1 and h[j + 1] == h[i]: j += 1
            if (j - i + 1) / Z > RUN:
                a = i / Z + KEEP / 2; b = (j + 1) / Z - KEEP / 2
                if a - y > 0.4: self.items.append([doc, pno, y, a])
                y = b
            i = j + 1
        if y1 - y > 0.4: self.items.append([doc, pno, y, y1])

    def gap(self, h):
        self.items.append([None, None, 0, h])

    def length(self):
        return sum(i[3] - i[2] for i in self.items)

    def profile(self):
        """butun lenta bo'ylab qator turlari (Z qadam)."""
        T, B = [], []
        for k, (doc, pno, y0, y1) in enumerate(self.items):
            n = int(round((y1 - y0) * Z))
            if doc is None:
                T.append(np.full(n, 'w')); B.append(np.zeros(n, bool)); continue
            t, b = piece_info(doc, pno, y0, y1)
            t = t[:n]; b = b[:n]
            if len(t) < n:
                t = np.concatenate([t, np.full(n - len(t), 'w')]); b = np.concatenate([b, np.zeros(n - len(b), bool)])
            if k in self.keep:
                t = t.copy(); t[2:-2] = 'c'
            T.append(t); B.append(b)
        return np.concatenate(T), np.concatenate(B)

    def segment(self, s, e):
        """lenta [s,e) (pt) oralig'iga mos bo'laklar: (doc,pno,y0,y1,offset)"""
        out = []; pos = 0
        for doc, pno, y0, y1 in self.items:
            L = y1 - y0
            a, b = max(s, pos), min(e, pos + L)
            if b - a > 0.01 and doc is not None:
                out.append((doc, pno, y0 + (a - pos), y0 + (b - pos), a - s))
            pos += L
        return out


def build_strip(pages, ops=None):
    """pages: [(doc,pno)]; ops: {pno: [(a, b, blk)]} — [a,b) oraliq olib tashlanadi va o'rniga blk qo'yiladi.
    blk = (doc, pno, y0, y1, 'closed'|'inner') yoki None."""
    st = Strip()
    prev_open = None
    for k, (doc, pno) in enumerate(pages):
        ex = page_extent(doc, pno)
        y0 = ex['first']; y1 = ex['last'] + 0.5
        if ex['open_top']: y0 = max(y0, ex['fc'] - PAD)
        if ex['open_bot']: y1 = min(y1, ex['lc'] + PAD)
        if k and not (prev_open and ex['open_top']): st.gap(GAP)
        y = y0
        for a, b, blk in sorted((ops or {}).get(pno, []), key=lambda c: c[0]):
            st.add(doc, pno, y, min(a, y1))
            if blk == 'keep':   # manba oralig'ining o'zi bo'linmasin
                st.add(doc, pno, a, b, True); y = max(y, b); continue
            if blk:
                bd, bp, by0, by1, kind = blk
                keep = kind.endswith('k') and kind != 'k'
                if kind.startswith('closed'):
                    if st.items and st.items[-1][0] is not None: st.gap(GAP)
                    st.add(bd, bp, by0, by1, keep)
                    if b < y1 - 2: st.gap(GAP)
                else:
                    st.add(bd, bp, by0, by1, keep)
            y = max(y, b)
        st.add(doc, pno, y, y1)
        prev_open = ex['open_bot']
    return st


def pack(st, H=BOT - TOP, minfill=0.72):
    T, B = st.profile()
    N = len(T); L = N / Z
    # karta boshi (w->c o'tishi) va oxiri
    starts = [i for i in range(1, N) if T[i] != 'w' and T[i - 1] == 'w']
    ends = [i for i in range(1, N) if T[i] == 'w' and T[i - 1] != 'w']
    pages = []
    s = 0
    pe = 0
    while s < N:
        while s < N and T[s] == 'w': s += 1
        if s >= N: break
        if T[s] not in 'sv': s = max(pe, s - int(1.0 * Z))   # karta yuqori chizig'i kesilmasin
        # ochiq boshlanish: yon chiziqlarni qisqartirish
        if T[s] in 'sv':
            j = s
            while j < N and T[j] in 'sv': j += 1
            s = max(s, j - int(PAD * Z))
        lim = s + int(H * Z)
        if lim >= N:
            pages.append((s / Z, N / Z)); break
        best = None; gbest = None; ibest = None
        # 1) kartalar orasidagi bo'sh joy
        for c in range(lim, s + int(H * 0.3 * Z), -1):
            if T[c] == 'w' and T[c - 1] == 'w':
                k = c
                while k > s and T[k - 1] == 'w': k -= 1
                st0 = k
                while st0 > s and not (T[st0 - 1] == 'w' and T[st0] != 'w'): st0 -= 1
                if B[st0:k].sum() > 0.4 * (k - st0) and (k - st0) / Z < 75:
                    continue   # sahifa oxirida yolg'iz bo'lim sarlavhasi
                bi = np.where(B[s:k])[0]
                if len(bi):
                    e1 = s + bi[-1]
                if len(bi) and B[max(s, e1 - int(45 * Z)):e1 + 1].sum() / Z > 15 and (k - e1) / Z < 25:
                    continue   # sarlavha + izoh satri
                gbest = c; break
        # 2) karta ichida (faqat yon chiziqlar)
        for c in range(lim, s + int(H * 0.3 * Z), -1):
            if T[c] == 's' and T[c - 1] == 's':
                a = c
                while a > s and T[a - 1] == 's': a -= 1
                b = c
                while b < N - 1 and T[b + 1] == 's': b += 1
                if (b - a + 1) / Z < SMIN: continue   # qisqa oraliq (masalan, shart yozuvi va strelka orasi)
                m = (a + b + 1) // 2
                if m > lim: continue
                cs = max([x for x in starts if x <= m] or [0]); ce = min([x for x in ends if x > m] or [N])
                if (m - cs) / Z < 60 or (ce - m) / Z < 35: continue
                ibest = m; break
        tbest = None
        for c in range(lim, s + int(H * 0.3 * Z), -1):
            if (T[c] == 't' and T[c - 2] not in 'wt' and T[min(N - 1, c + 2)] not in 'w') or \
               (T[c] == 'v' and T[c - 1] == 'v' and T[c - 2] == 'v' and T[min(N - 1, c + 1)] == 'v'):
                cs = max([x for x in starts if x <= c] or [0]); ce = min([x for x in ends if x > c] or [N])
                if (c - cs) / Z < 60 or (ce - c) / Z < 35: continue
                j = c
                while j > s and T[j - 1] not in 'sw': j -= 1
                if (c - j) / Z < HMIN: continue   # jadval sarlavhasi yolg'iz qolmasin
                tbest = c; break
        inner = max([x for x in (ibest, tbest) if x is not None], default=None)
        if gbest is not None and (inner is None or (lim - gbest) / Z < 60 or inner - gbest < 45 * Z):
            best = gbest
        elif inner is not None:
            best = inner
        else:
            best = gbest
        if best is None:
            for c in range(lim, s, -1):
                if T[c] in 'ws': best = c; break
        if best is None: best = lim
        if DEBUG: print('page', len(pages), 's', s / Z, 'lim', lim / Z, 'g', gbest and gbest / Z, 'i', ibest and ibest / Z, 't', tbest and tbest / Z, '->', best / Z)
        e = best
        while e > s and T[e - 1] == 'w': e -= 1
        if T[e - 1] == 's' and T[best] not in 'tv':  # ochiq tugash: yon chiziqni PAD gacha qisqartirish
            k = e
            while k > s and T[k - 1] == 's': k -= 1
            e = min(e, k + int(PAD * Z))
        pages.append((s / Z, e / Z))
        pe = e; s = best
    return pages


def render(st, cuts, hf, out_path=None):
    """hf: chiqish sahifalari uchun (doc,pno) sarlavha/pastki kolontitul manbalari."""
    out = fitz.open()
    for k, (s, e) in enumerate(cuts):
        hd, hp = hf[k]
        W, Hh = hd[hp].rect.width, hd[hp].rect.height
        p = out.new_page(width=W, height=Hh)
        p.show_pdf_page(fitz.Rect(0, 0, W, HDR), hd, hp, clip=fitz.Rect(0, 0, W, HDR))
        p.show_pdf_page(fitz.Rect(0, FTR, W, Hh), hd, hp, clip=fitz.Rect(0, FTR, W, Hh))
        for doc, pno, y0, y1, off in st.segment(s, e):
            r = fitz.Rect(0, TOP + off, W, TOP + off + (y1 - y0))
            p.show_pdf_page(r, doc, pno, clip=fitz.Rect(0, y0, W, y1))
    if out_path: out.save(out_path, garbage=4, deflate=True)
    return out
