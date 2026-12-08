# Recolor tcolorbox frames (teal filled rounded outlines) to the outer-frame cyan #00CCFF.
# Header/footer bands (height < 22 pt) and small items are left as they are.
# usage: recolor_boxes.py IN.pdf OUT.pdf [dashed]
import sys, pikepdf
from pikepdf import Operator as Op
src, dst = sys.argv[1:3]
DASHED = len(sys.argv) > 3 and sys.argv[3] == 'dashed'
TEAL = (0.082, 0.627, 0.639); CY = [0, 0.8, 1]
PATH = {'m', 'l', 're', 'c', 'v', 'y', 'h'}
def isteal(a):
    try: return len(a) == 3 and all(abs(float(x) - t) < 0.002 for x, t in zip(a, TEAL))
    except Exception: return False
pdf = pikepdf.open(src); n = 0; seen = set()
def process(obj):
    global n
    ops = pikepdf.parse_content_stream(obj); out = []; fill = None; ps = None; curve = False; pts = []; k = 0; stk = []
    for a, o in ops:
        s = str(o)
        if s == 'rg': fill = list(a)
        elif s in ('g', 'k', 'sc', 'scn', 'cs'): fill = None
        elif s == 'q': stk.append(fill)
        elif s == 'Q' and stk: fill = stk.pop()
        if s in PATH:
            if ps is None: ps = len(out)
            if s in ('c', 'v', 'y'): curve = True
            try:
                v = [float(x) for x in a]
                pts += [(v[0], v[1]), (v[0]+v[2], v[1]+v[3])] if s == 're' else list(zip(v[0::2], v[1::2]))
            except Exception: pass
            out.append((a, o)); continue
        if s in ('f', 'f*', 'F') and ps is not None:
            if fill is not None and isteal(fill) and curve and pts:
                w = max(p[0] for p in pts) - min(p[0] for p in pts); h = max(p[1] for p in pts) - min(p[1] for p in pts)
                if w >= 40 and h >= 22:
                    if DASHED:   # Alkenlar style: dashed cyan outline instead of a solid ring
                        out[ps:ps] = [([], Op('q')), (CY, Op('RG')), ([0.6], Op('w')), ([pikepdf.Array([3, 2]), 0], Op('d'))]
                        out.append(([], Op('S'))); out.append(([], Op('Q')))
                    else:
                        out.insert(ps, (CY, Op('rg'))); out.append((a, o)); out.append((fill, Op('rg')))
                    k += 1
                    ps = None; curve = False; pts = []; continue
        if s in ('f', 'f*', 'F', 'S', 's', 'B', 'B*', 'b', 'b*', 'n'):
            ps = None; curve = False; pts = []
        out.append((a, o))
    n += k
    return pikepdf.unparse_content_stream(out) if k else None
for pg in pdf.pages:
    stack = [(pg, pg.Resources, True)]
    while stack:
        obj, res, ispage = stack.pop()
        data = process(obj)
        if data is not None:
            if ispage: pg.Contents = pdf.make_stream(data)
            else: obj.write(data)
        for a, o in pikepdf.parse_content_stream(obj):
            if str(o) == 'Do' and res is not None and '/XObject' in res:
                x = res.XObject.get(str(a[0]))
                if x is None or x.get('/Subtype') != '/Form' or x.objgen in seen: continue
                seen.add(x.objgen); stack.append((x, x.get('/Resources', res), False))
pdf.save(dst); print('recolored boxes', n)
