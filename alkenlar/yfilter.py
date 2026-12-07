"""Build y-range-filtered copies of PDF content (pages / form XObjects), recursing into forms."""
import pikepdf
from pikepdf import Operator as Op, Name

PAINT = {'S', 's', 'f', 'F', 'f*', 'B', 'B*', 'b', 'b*', 'n'}
PATH = {'m', 'l', 'c', 'v', 'y', 'h', 're'}

def mul(a, b):  # a then b (row-vector convention used by PDF: x' = x*a*b)
    return [a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3], a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3],
            a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5]]
def ty(m, x, y): return x*m[1] + y*m[3] + m[5]
def yr(m, pts):
    ys = [ty(m, x, y) for x, y in pts]
    return min(ys), max(ys)
def num(a):
    try: return [float(x) for x in a]
    except Exception: return None

class Filter:
    def __init__(self, pdf):
        self.pdf = pdf; self.cache = {}; self.n = 0
    def ok(self, lo, hi, a, b, m=2.0):
        return b >= lo - m and a <= hi + m
    def form(self, f, ctm, lo, hi):
        """Return (possibly new) form XObject restricted to page-y range [lo,hi] under ctm."""
        key = (f.objgen, tuple(round(v, 2) for v in ctm), round(lo, 1), round(hi, 1))
        if key in self.cache: return self.cache[key]
        fm = num(f.get('/Matrix', [1, 0, 0, 1, 0, 0]))
        m = mul(fm, ctm)
        bb = num(f.get('/BBox'))
        if bb:
            a, b = yr(m, [(bb[0], bb[1]), (bb[2], bb[3]), (bb[0], bb[3]), (bb[2], bb[1])])
            if not self.ok(lo, hi, a, b): self.cache[key] = None; return None
        res = f.get('/Resources')
        ops = self.ops(list(pikepdf.parse_content_stream(f)), m, lo, hi, res)
        nf = self.pdf.make_stream(pikepdf.unparse_content_stream(ops))
        for k in ('/Type', '/Subtype', '/BBox', '/Matrix', '/Resources', '/Group'):
            if k in f: nf[k] = f[k]
        self.cache[key] = nf
        return nf
    def ops(self, ops, ctm, lo, hi, res):
        out = []; stack = []; m = list(ctm)
        path = []; pts = []; inbt = False; bt = []; tys = []; tm_ctm = None
        newres = {}
        for a, o in ops:
            op = str(o)
            if inbt:
                bt.append((a, o))
                if op == 'cm':
                    v = num(a); m = mul(v, m) if v else m
                elif op == 'Tm':
                    v = num(a)
                    if v: tys.append(ty(m, v[4], v[5]))
                elif op == 'ET':
                    inbt = False
                    if not tys or any(lo - 25 <= y <= hi + 25 for y in tys): out += bt
                    else:  # keep state-changing ops inside? text state is local to BT; cm inside BT must persist
                        out += [(x, y) for x, y in bt if str(y) in ('cm',)]
                    bt = []; tys = []
                continue
            if op == 'BT': inbt = True; bt = [(a, o)]; tys = []; continue
            if op == 'q': stack.append(list(m)); out.append((a, o)); continue
            if op == 'Q':
                if stack: m = stack.pop()
                out.append((a, o)); continue
            if op == 'cm':
                v = num(a)
                if v: m = mul(v, m)
                out.append((a, o)); continue
            if op in PATH:
                path.append((a, o)); continue
            if op in ('W', 'W*'):
                path.append((a, o)); continue
            if op in PAINT:
                clip = any(str(x[1]) in ('W', 'W*') for x in path)
                if clip or op == 'n':
                    out += path + [(a, o)]
                else:
                    onlyre = all(str(x[1]) == 're' for x in path)
                    if onlyre:
                        kept = []
                        for pa, po in path:
                            v = num(pa)
                            if v is None: kept.append((pa, po)); continue
                            y0, y1 = yr(m, [(v[0], v[1]), (v[0]+v[2], v[1]+v[3])])
                            if self.ok(lo, hi, y0, y1): kept.append((pa, po))
                        if kept: out += kept + [(a, o)]
                    else:
                        P = []
                        for pa, po in path:
                            v = num(pa)
                            if not v: continue
                            if str(po) == 're': P += [(v[0], v[1]), (v[0]+v[2], v[1]+v[3])]
                            else: P += list(zip(v[0::2], v[1::2]))
                        if not P: out += path + [(a, o)]
                        else:
                            y0, y1 = yr(m, P)
                            if self.ok(lo, hi, y0, y1): out += path + [(a, o)]
                path = []; continue
            if op == 'Do':
                nm = str(a[0])
                try: x = res['/XObject'][nm]
                except Exception: out.append((a, o)); continue
                st = x.get('/Subtype')
                if st == '/Form':
                    nf = self.form(x, m, lo, hi)
                    if nf is None: continue
                    if nf is x: out.append((a, o)); continue
                    self.n += 1; alias = nm + '_y%d' % self.n
                    newres[alias] = nf
                    out.append(([Name(alias)], o))
                else:  # image: unit square
                    y0, y1 = yr(m, [(0, 0), (1, 1), (0, 1), (1, 0)])
                    if self.ok(lo, hi, y0, y1): out.append((a, o))
                continue
            out.append((a, o))
        if newres:
            # register aliases in the resources dict (shared dict: aliases are unique names)
            xo = res.get('/XObject')
            for k, v in newres.items(): xo[Name(k)] = v
        return out
