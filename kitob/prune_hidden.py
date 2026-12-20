"""Remove drawing operations that are entirely outside the current clip region.

The book PDFs are collages: every page draws whole other pages inside forms, clipped to thin
bands, nested several levels deep, so a page executes millions of operators although almost
none of them is visible.  Phone viewers give up and show a blurry preview.  This walks every
content stream with its CTM and (axis-aligned bounding box of the) clip path, drops path
paints, images, text objects and form calls that cannot touch the visible area, and writes
filtered copies of forms per (form, CTM, clip).  Nothing visible changes.

usage: prune_hidden.py IN.pdf OUT.pdf
"""
import sys, hashlib
import pikepdf
from pikepdf import Name

PAINT = {'S', 's', 'f', 'F', 'f*', 'B', 'B*', 'b', 'b*'}
PATH = {'m', 'l', 'c', 'v', 'y', 'h', 're'}
BIG = 1e9


def mul(a, b):
    return [a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3], a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3],
            a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5]]


def tp(m, x, y):
    return x*m[0] + y*m[2] + m[4], x*m[1] + y*m[3] + m[5]


def box(m, pts, pad=0.0):
    P = [tp(m, x, y) for x, y in pts]
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)


def inter(a, b):
    r = (max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]))
    return r


def empty(r):
    return r[0] > r[2] or r[1] > r[3]


def hits(r, clip, m=1.0):
    return not (r[2] < clip[0] - m or r[0] > clip[2] + m or r[3] < clip[1] - m or r[1] > clip[3] + m)


def num(a):
    try:
        return [float(x) for x in a]
    except Exception:
        return None


def pts_of(path):
    P = []
    for pa, po in path:
        s = str(po)
        if s == 'h':
            continue
        v = num(pa)
        if not v:
            continue
        if s == 're':
            P += [(v[0], v[1]), (v[0]+v[2], v[1]+v[3]), (v[0], v[1]+v[3]), (v[0]+v[2], v[1])]
        else:
            P += list(zip(v[0::2], v[1::2]))
    return P


SETGROUP = {'RG': 'SC', 'G': 'SC', 'K': 'SC', 'rg': 'fc', 'g': 'fc', 'k': 'fc',
            'w': 'w', 'd': 'd', 'J': 'J', 'j': 'j', 'M': 'M'}


def tidy(ops):
    """Drop state changes that no longer affect anything once hidden drawings are gone:
    q..Q groups with nothing visible inside, setters right before Q, overwritten setters."""
    out = []
    stack = []          # (index of q in out, visible-so-far flag)
    vis = False
    inbt = False
    pend = {}           # setter group -> index in out since last visible op
    for a, o in ops:
        op = str(o)
        if inbt:
            out.append((a, o))
            if op == 'ET':
                inbt = False
            continue
        if op == 'BT':
            inbt = True; vis = True; pend = {}
            out.append((a, o)); continue
        if op == 'q':
            stack.append((len(out), vis)); vis = False; pend = {}
            out.append((a, o)); continue
        if op == 'Q':
            if stack:
                start, pvis = stack.pop()
                if not vis:
                    del out[start:]
                    vis = pvis; pend = {}
                    continue
                # trailing dead state before Q
                while out and len(out) - 1 > start and (out[-1] is None or str(out[-1][1]) not in VISIBLE) and (out[-1] is None or str(out[-1][1]) not in ('Q', 'ET')):
                    out.pop()
                vis = True
            out.append((a, o)); pend = {}
            continue
        if op in SETGROUP:
            g = SETGROUP[op]
            if g in pend:
                out[pend[g]] = None
            pend[g] = len(out)
            out.append((a, o)); continue
        if op in VISIBLE:
            vis = True; pend = {}
        out.append((a, o))
    return [x for x in out if x is not None]


VISIBLE = PAINT | {'Do', 'sh', 'BI', 'EI', 'INLINE IMAGE', 'ET'}


class Pruner:
    def __init__(self, pdf):
        self.pdf = pdf
        self.cache = {}
        self.dedup = {}
        self.n = 0

    def private_res(self, res, out, newres):
        """A resource dict of our own: same fonts etc., XObjects only those this stream calls."""
        nr = pikepdf.Dictionary()
        if res is not None:
            for k, v in res.items():
                if k != '/XObject':
                    nr[k] = v
        xo = pikepdf.Dictionary()
        old = res.get('/XObject') if res is not None else None
        for a, o in out:
            if str(o) == 'Do' and a:
                nm = str(a[0])
                if nm in newres:
                    xo[Name(nm)] = newres[nm]
                elif old is not None and nm in old:
                    xo[Name(nm)] = old[nm]
        if len(xo):
            nr.XObject = xo
        return nr

    def form(self, f, m, clip, pres):
        key = (f.objgen, tuple(round(v, 2) for v in m), tuple(round(v, 1) for v in clip))
        if key in self.cache:
            return self.cache[key]
        res = f.get('/Resources')
        if res is None:
            res = pres
        out, newres = self.ops(list(pikepdf.parse_content_stream(f)), m, clip, res)
        data = pikepdf.unparse_content_stream(out)
        sig = tuple(sorted((k, v.objgen) for k, v in newres.items()))
        h = (hashlib.sha1(data).hexdigest(), res.objgen if res is not None and res.is_indirect else id(res), sig)
        if h in self.dedup:
            nf = self.dedup[h]
        else:
            nf = self.pdf.make_stream(data)
            for k in ('/Type', '/Subtype', '/BBox', '/Matrix', '/Group'):
                if k in f:
                    nf[k] = f[k]
            nf.Resources = self.private_res(res, out, newres)
            nf = self.pdf.make_indirect(nf)
            self.dedup[h] = nf
        self.cache[key] = nf
        return nf

    def ops(self, ops, ctm, clip, res):
        out = []
        m = list(ctm)
        stack = []
        path = []
        lw = 1.0
        inbt = False; bt = []; tpos = []; tlm = None; lead = 0.0
        newres = {}
        for a, o in ops:
            op = str(o)
            if inbt:
                bt.append((a, o))
                if op == 'Tm':
                    v = num(a)
                    if v:
                        tlm = v; tpos.append(tp(m, v[4], v[5]))
                elif op in ('Td', 'TD'):
                    v = num(a)
                    if v:
                        base = tlm or [1, 0, 0, 1, 0, 0]
                        tlm = [base[0], base[1], base[2], base[3], base[4] + v[0]*base[0] + v[1]*base[2], base[5] + v[0]*base[1] + v[1]*base[3]]
                        if op == 'TD':
                            lead = -v[1]
                        tpos.append(tp(m, tlm[4], tlm[5]))
                elif op == 'TL':
                    v = num(a)
                    if v:
                        lead = v[0]
                elif op in ('T*', "'", '"'):
                    base = tlm or [1, 0, 0, 1, 0, 0]
                    tlm = [base[0], base[1], base[2], base[3], base[4] - lead*base[2], base[5] - lead*base[3]]
                    tpos.append(tp(m, tlm[4], tlm[5]))
                elif op in ('Tj', 'TJ') and not tpos:
                    tpos.append(tp(m, 0, 0))
                elif op == 'ET':
                    inbt = False
                    keep = (not tpos) or any(clip[1] - 30 <= y <= clip[3] + 30 and clip[0] - 600 <= x <= clip[2] + 30 for x, y in tpos)
                    if keep:
                        out += bt
                    bt = []; tpos = []; tlm = None
                continue
            if op == 'BT':
                inbt = True; bt = [(a, o)]; tpos = []; tlm = None
                continue
            if op == 'q':
                stack.append((list(m), clip, lw)); out.append((a, o)); continue
            if op == 'Q':
                if stack:
                    m, clip, lw = stack.pop()
                out.append((a, o)); continue
            if op == 'cm':
                v = num(a)
                if v:
                    m = mul(v, m)
                out.append((a, o)); continue
            if op == 'w':
                v = num(a)
                if v:
                    lw = v[0]
                out.append((a, o)); continue
            if op in PATH or op in ('W', 'W*'):
                path.append((a, o)); continue
            if op in PAINT or op == 'n':
                isclip = any(str(x[1]) in ('W', 'W*') for x in path)
                P = pts_of(path)
                if isclip:
                    if P:
                        clip = inter(clip, box(m, P))
                    out += path + [(a, o)]
                elif op == 'n':
                    pass  # no-op path
                elif not P:
                    out += path + [(a, o)]
                else:
                    sc = max(abs(m[0]) + abs(m[2]), abs(m[1]) + abs(m[3]))
                    r = box(m, P, pad=lw * sc + 1.0)
                    if not empty(clip) and hits(r, clip):
                        out += path + [(a, o)]
                path = []
                continue
            if op == 'Do':
                nm = str(a[0])
                try:
                    x = res['/XObject'][nm]
                except Exception:
                    out.append((a, o)); continue
                if empty(clip):
                    continue
                if x.get('/Subtype') == '/Form':
                    fm = num(x.get('/Matrix', [1, 0, 0, 1, 0, 0])) or [1, 0, 0, 1, 0, 0]
                    mm = mul(fm, m)
                    bb = num(x.get('/BBox', [-BIG, -BIG, BIG, BIG]))
                    fclip = inter(clip, box(mm, [(bb[0], bb[1]), (bb[2], bb[3]), (bb[0], bb[3]), (bb[2], bb[1])]))
                    if empty(fclip):
                        continue
                    nf = self.form(x, mm, fclip, res)
                    self.n += 1
                    alias = '/P%d' % self.n
                    newres[alias] = nf
                    out.append(([Name(alias)], o))
                else:
                    r = box(m, [(0, 0), (1, 1), (0, 1), (1, 0)])
                    if hits(r, clip):
                        out.append((a, o))
                continue
            if op == 'sh':
                if not empty(clip):
                    out.append((a, o))
                continue
            out.append((a, o))
        return tidy(out), newres


def main():
    src, dst = sys.argv[1:3]
    pdf = pikepdf.open(src)
    pr = Pruner(pdf)
    for pg in pdf.pages:
        mb = num(pg.MediaBox)
        res = pg.obj.get('/Resources')
        clip = (mb[0], mb[1], mb[2], mb[3])
        out, newres = pr.ops(list(pikepdf.parse_content_stream(pg)), [1, 0, 0, 1, 0, 0], clip, res)
        pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
        pg.obj.Resources = pr.private_res(res, out, newres)
    pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    print('pruned', src, '->', dst)


if __name__ == '__main__':
    main()
