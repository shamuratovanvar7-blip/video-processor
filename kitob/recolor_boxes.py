# Recolor tcolorbox frames (teal filled rounded outlines) to the outer-frame cyan #00CCFF.
# Header/footer bands (height < 22 pt) and small items are left as they are.
# usage: recolor_boxes.py IN.pdf OUT.pdf [dashed]
import sys, pikepdf
from pikepdf import Operator as Op
src, dst = sys.argv[1:3]
DASHED = len(sys.argv) > 3 and sys.argv[3] == 'dashed'
TEAL = (0.082, 0.627, 0.639); CY = [0, 0.8, 1]
PATH = {'m', 'l', 're', 'c', 'v', 'y', 'h'}
def openpath(seg):
    # rebuild path ops; drop horizontal straight edges lying between two straight vertical
    # edges: those are the open ends of a box broken across pages.
    out = []; subs = []; cur = None
    for a, o in seg:
        s = str(o); v = [float(x) for x in a]
        if s == 'm': cur = [(v[0], v[1]), []]; subs.append(cur)
        elif s == 'l': cur[1].append(('l', (v[0], v[1]), v))
        elif s == 'c': cur[1].append(('c', (v[4], v[5]), v))
        elif s == 'v': cur[1].append(('v', (v[2], v[3]), v))
        elif s == 'y': cur[1].append(('y', (v[2], v[3]), v))
        elif s == 'h' and cur is not None:
            last = cur[1][-1][1] if cur[1] else cur[0]
            if abs(last[0]-cur[0][0]) > .01 or abs(last[1]-cur[0][1]) > .01: cur[1].append(('l', cur[0], list(cur[0])))
            cur.append(True)
        elif s == 're':
            x, y, w, h = v; cur = [(x, y), [('l', (x+w, y), [x+w, y]), ('l', (x+w, y+h), [x+w, y+h]), ('l', (x, y+h), [x, y+h]), ('l', (x, y), [x, y])], True]; subs.append(cur)
    for sp in subs:
        start, segs = sp[0], sp[1]; closed = len(sp) > 2; n = len(segs)
        pts = [start] + [g[1] for g in segs]
        def kind(i):
            if i < 0 or i >= n:
                if not closed: return None
                i %= n
            t, e, _ = segs[i]; b = pts[i]
            if t != 'l': return 'curve'
            dx, dy = abs(e[0]-b[0]), abs(e[1]-b[1])
            return 'h' if dy < .01 and dx > 3 else ('v' if dx < .01 and dy > 3 else 'o')
        out.append((list(start), Op('m')))
        for i, (t, e, v) in enumerate(segs):
            if kind(i) == 'h' and kind(i-1) == 'v' and kind(i+1) == 'v': out.append((list(e), Op('m')))
            else: out.append((v, Op(t)))
    return out
def isteal(a):
    # the book's teal in its several spellings (0.082/0.078/0.071/0.08 .627 .639, flowchart 0.122 .647 .577)
    try:
        r, g, b = [float(x) for x in a]
        return 0.06 <= r <= 0.135 and 0.615 <= g <= 0.66 and 0.56 <= b <= 0.65
    except Exception: return False
pdf = pikepdf.open(src); n = 0; seen = set()
def process(obj):
    global n
    ops = pikepdf.parse_content_stream(obj); out = []; fill = None; ps = None; curve = False; pts = []; k = 0; stk = []
    for idx, (a, o) in enumerate(ops):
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
            nxt = [str(o2) for a2, o2 in ops[idx+1:idx+8]]
            ring = 'g' in nxt and any(str(a2[0]) == '1' for a2, o2 in ops[idx+1:idx+8] if str(o2) == 'g')
            if fill is not None and isteal(fill) and (curve or ring) and pts:
                w = max(p[0] for p in pts) - min(p[0] for p in pts); h = max(p[1] for p in pts) - min(p[1] for p in pts)
                if w >= 40 and h >= 22:
                    if DASHED:   # Alkenlar style: dashed cyan outline instead of a solid ring
                        seg = openpath(out[ps:]); del out[ps:]; out += seg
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
