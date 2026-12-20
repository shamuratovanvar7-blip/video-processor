# Alkenlar-style inner frames:
#  * rounded boxes stroked in teal ('B' fill+stroke, e.g. diagram boxes, cards) -> dashed cyan border
#    (header chapter capsule w=0.498 and page badges w=0.797 are left alone)
#  * solid cyan vertical lines on the outer frame edges (x = 51 / 544, sides of frames broken
#    across collage bands) -> dashed like the rest of the frame
# usage: dash_inner.py IN.pdf OUT.pdf
import sys, pikepdf
from pikepdf import Operator as Op
src, dst = sys.argv[1:3]
TEAL = (0.082, 0.627, 0.639); CY = [0, 0.8, 1]
def near(a, t): 
    try: return len(a) == 3 and all(abs(float(x) - y) < 0.003 for x, y in zip(a, t))
    except Exception: return False
def isteal(a):
    # the book's teal in its several spellings (0.082/0.078/0.071/0.08 .627 .639, flowchart 0.122 .647 .577)
    try:
        r, g, b = [float(x) for x in a]
        return 0.06 <= r <= 0.135 and 0.615 <= g <= 0.66 and 0.56 <= b <= 0.65
    except Exception: return False
def mul(m, n):
    a, b, c, d, e, f = m; A, B, C, D, E, F = n
    return [a*A + b*C, a*B + b*D, c*A + d*C, c*B + d*D, e*A + f*C + E, e*B + f*D + F]
pdf = pikepdf.open(src); nb = ns = 0; done = set()
PATH = {'m', 'l', 'c', 'v', 'y', 're', 'h'}
def process(obj, res, ctm):
    global nb, ns
    ops = pikepdf.parse_content_stream(obj); out = []; sc = None; fc = None; w = 1.0; dash = False
    st = []; ps = None; pts = []; cur = False; kids = []
    for a, o in ops:
        s = str(o)
        if s == 'q': st.append((ctm, sc, fc, w, dash))
        elif s == 'Q' and st: ctm, sc, fc, w, dash = st.pop()
        elif s == 'cm': ctm = mul([float(x) for x in a], ctm)
        elif s == 'RG': sc = list(a)
        elif s in ('G', 'K', 'SC', 'SCN'): sc = None
        elif s == 'rg': fc = list(a)
        elif s in ('g', 'k', 'sc', 'scn'): fc = None
        elif s == 'w': w = float(a[0])
        elif s == 'd': dash = len(a[0]) > 0
        if s in PATH:
            if ps is None: ps = len(out)
            if s in ('c', 'v', 'y'): cur = True
            try:
                v = [float(x) for x in a]
                pts += [(v[0], v[1]), (v[0]+v[2], v[1]+v[3])] if s == 're' else list(zip(v[0::2], v[1::2]))
            except Exception: pass
            out.append((a, o)); continue
        if s in ('B', 'b', 'B*', 'b*') and ps is not None and pts and cur and sc is not None and isteal(sc):
            W = max(p[0] for p in pts) - min(p[0] for p in pts); H = max(p[1] for p in pts) - min(p[1] for p in pts)
            yellow = fc is not None and near(fc, (1, 1, 0.4))
            cx = (max(p[0] for p in pts) + min(p[0] for p in pts)) / 2; cy = (max(p[1] for p in pts) + min(p[1] for p in pts)) / 2
            py = ctm[1]*cx + ctm[3]*cy + ctm[5]
            if W >= 15 and H >= 8 and w < 1.2 and abs(w - 0.797) > 0.05 and not (yellow and abs(w - 0.498) < 0.03) and 60 < py < 775:
                # fill as before, then stroke the same path dashed cyan
                path = out[ps:]
                out.append(([], Op('f*' if s in ('B*', 'b*') else 'f')))
                del out[ps:-1]; fillop = out.pop()
                out += path[:0]
                out += path + [fillop, ([], Op('q')), (CY, Op('RG')), ([0.6], Op('w')), ([pikepdf.Array([2, 1.5]), 0], Op('d'))] + path + [([], Op('S')), ([], Op('Q'))]
                nb += 1; ps = None; pts = []; cur = False; continue
        if s == 'S' and ps is not None and pts and not cur and not dash and sc is not None and near(sc, CY):
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            if max(xs) - min(xs) < 0.5 and max(ys) - min(ys) >= 8:
                x = ctm[0]*xs[0] + ctm[2]*ys[0] + ctm[4]
                if abs(x - 51.02) < 1.5 or abs(x - 544.26) < 1.5 or (0.45 <= w <= 0.8 and 60 < ctm[1]*xs[0] + ctm[3]*ys[0] + ctm[5] < 775 and (45 < x < 80 or 500 < x < 550)):
                    out[ps:ps] = [([], Op('q')), ([0.6], Op('w')), ([pikepdf.Array([3, 2]), 0], Op('d'))]
                    out.append((a, o)); out.append(([], Op('Q'))); ns += 1
                    ps = None; pts = []; cur = False; continue
        if s in ('S', 's', 'f', 'F', 'f*', 'B', 'b', 'B*', 'b*', 'n'):
            ps = None; pts = []; cur = False
        if s == 'Do' and res is not None and '/XObject' in res:
            x = res.XObject.get(str(a[0]))
            if x is not None and x.get('/Subtype') == '/Form':
                m = [float(v) for v in x.get('/Matrix', [1, 0, 0, 1, 0, 0])]
                kids.append((x, x.get('/Resources', res), mul(m, ctm)))
        out.append((a, o))
    return out, kids
for pg in pdf.pages:
    stack = [(pg, pg.Resources, [1, 0, 0, 1, 0, 0], True)]
    while stack:
        obj, res, ctm, ispage = stack.pop()
        key = (obj.objgen, tuple(round(v, 1) for v in ctm))
        if not ispage and obj.objgen in done: continue
        if not ispage: done.add(obj.objgen)
        out, kids = process(obj, res, ctm)
        data = pikepdf.unparse_content_stream(out)
        if ispage: pg.Contents = pdf.make_stream(data)
        else: obj.write(data)
        for x, r, m in kids: stack.append((x, r, m, False))
pdf.save(dst); print('boxes', nb, 'frame sides', ns)
