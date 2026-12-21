"""Reflow the Alkenlar chapter (pages 52..74): definition block (def2.pdf) under 4.1-§ plus the
extra figures of figs.pdf, each inserted before a given source slice.
usage: reflow_figs.py SRC.pdf slices.json r144_dir marks.pdf OUT.pdf secs.pdf blk.pdf [MAP.json]"""
import sys, json, glob
import numpy as np
from PIL import Image
import pikepdf
from pikepdf import Operator as Op, Name
sys.path.insert(0, __import__('os').path.dirname(__file__))
from yfilter import Filter

SRC, SLJ, RDIR, MARKS, OUT = sys.argv[1:6]
SECS, BLK = sys.argv[6:8]
PH = 841.89
TOP, BOT, GAP = 62.0, 768.0, 10.0
FL, FR = 51.0, 543.75            # outer frame x (from left)
K = 2                            # px per pt in r144 renders
sl = {int(k): v for k, v in json.load(open(SLJ)).items()}
imgs = {}
def gray(p):
    if p not in imgs:
        imgs[p] = np.array(Image.open(f'{RDIR}/p-{p-51:02d}.png').convert('L')).astype(int)
    return imgs[p]
def inner_white(p):
    a = gray(p)[:, int(57*K):int(537*K)]
    return (a > 235).all(axis=1)
def is_frame(p, y0, y1):
    col = gray(p)[int(y0*K):int(y1*K), int((FL-1)*K):int((FL+1.5)*K)]
    return (col < 235).any(axis=1).mean() > 0.3
def split_cands(p, y0, y1):
    w = inner_white(p); c = []; s = None
    for y in range(int(y0*K), int(y1*K)):
        if w[y] and s is None: s = y
        if not w[y] and s is not None:
            if y - s >= 2*K: c.append((s + y) / 2 / K)
            s = None
    return [v for v in c if v - y0 >= 75 and y1 - v >= 55]
cimgs = {}
def is_heading(p, a, b, lim=32):
    # chunk is a yellow-capsule sub-heading (must not end a page)
    if b - a > lim: return False
    if p not in cimgs:
        cimgs[p] = np.array(Image.open(f'{RDIR}/../c72/p-{p-51:02d}.png').convert('RGB')).astype(int)
    c = cimgs[p][int(a):int(b)+1, 57:537]
    yel = (c[..., 0] > 235) & (c[..., 1] > 235) & (c[..., 2] < 200)
    return yel.sum(axis=1).max(initial=0) > 40
def has_black(p, a, b):
    # a full text line (dark pixels spread over most of the width), not a short caption
    g = gray(p)[int(a*K):int(b*K), int(57*K):int(537*K)] < 150
    return g.any(axis=0).mean() > 0.15
def split_cands_loose(p, y0, y1):
    # rows that are almost white (only thin vertical table rules cross them): table-row boundaries
    a = gray(p)[:, int(57*K):int(537*K)]
    w = (a < 200).mean(axis=1) < 0.03
    c = []; s = None
    for y in range(int(y0*K), int(y1*K)):
        if w[y] and s is None: s = y
        if not w[y] and s is not None:
            if y - s >= 3 and table_rule_near(a, (s + y) // 2): c.append((s + y) / 2 / K)
            s = None
    return [v for v in c if v - y0 >= 75 and y1 - v >= 55]
def table_rule_near(a, y):
    # a table row boundary: a wide light (cyan dashed) horizontal rule within +-5 pt
    for yy in range(max(0, y - 5*K), min(len(a), y + 5*K + 1)):
        r = a[yy]
        if (r < 235).mean() > 0.4 and (r < 120).mean() < 0.02: return True
    return False

def label_after(p, v):
    # the line right below a cut holds only grey captions (names under a formula): keep them with it
    g = gray(p)[int(v*K):int((v+11)*K), int(57*K):int(537*K)]
    return (g < 200).any() and not (g < 110).any()

# source bands removed because the same reaction is in one of the new figures (figs.tex)
EXCISE = {60: [(678.5, 740.0)], 61: [(67.0, 110.0)], 70: [(263.0, 352.0)],
          71: [(302.0, 386.5), (664.0, 723.5)], 72: [(126.0, 187.0), (249.5, 292.5)]}
def segs_of(p, a, b):
    out = [(p, a, b)]
    for (u, v) in EXCISE.get(p, []):
        nxt = []
        for (q, x, y) in out:
            if v <= x or u >= y: nxt.append((q, x, y)); continue
            if u > x: nxt.append((q, x, u))
            if v < y: nxt.append((q, v, y))
        out = nxt
    return out

def el(p, i, ov=None):
    y0, y1 = sl[p][i]
    return dict(segs=segs_of(p, y0, y1), ov=ov or [], frame=is_frame(p, y0, y1),
                title=(y1 - y0) < 45 and not is_frame(p, y0, y1))

def H(k): return dict(segs=[], mk=('S', k), hgt=38.5, dx=51.0, ov=[], frame=False, title=True)
DEF = dict(segs=[], mk=('D', 0), hgt=148.0, sc=1.2, x0=49.75, y0=69.5, ov=[], frame=True, title=False)
B23 = dict(segs=[], mk=('B', 0), hgt=166.0, sc=1.2, x0=49.75, y0=69.5, ov=[], frame=True, title=False)
_fd = __import__('os').path.join(__import__('os').path.dirname(__file__) or '.', 'figs.json')
FIGS = json.load(open(_fd)) if __import__('os').path.exists(_fd) else []
def FIG(k, hgt, nodefer=False): return dict(segs=[], mk=('F', k), hgt=hgt, defer=9 if nodefer else 0, sc=1.2, x0=49.75, y0=69.5, ov=[], frame=True, title=False)
BEFORE = {}; CUT = {}
for k, f in enumerate(FIGS):
    if f.get('cut'):
        CUT.setdefault(tuple(f['before']), (f['cut'], []))[1].append(FIG(k, f['hgt'], True))
    else:
        BEFORE.setdefault(tuple(f['before']), []).append(FIG(k, f['hgt'], f.get('nodefer', False)))
# whole chapter in its own order; the definition block (1) goes right after the 4.1-§ heading
seq = []; elmap = {}
for p in range(52, 75):
    for i in range(len(sl[p])):
        seq.extend(BEFORE.get((p, i), []))
        if (p, i) in CUT:
            # figure goes inside this slice: close the frame above it, reopen below it
            y0, y1 = sl[p][i]; yc, figs = CUT[p, i]
            top = el(p, i); top['segs'] = segs_of(p, y0, yc); top['closebot'] = True
            bot = el(p, i); bot['segs'] = segs_of(p, yc, y1); bot['cont'] = True
            seq.append(top); seq.extend(figs); seq.append(bot)
            elmap[p, i, 'top'] = top
            continue
        seq.append(el(p, i)); elmap[p, i] = seq[-1]
        if (p, i) == (52, 1): seq.append(DEF)

# frames split by a page break in the source: glue the parts back into one frame
# (a, b, cut-off bottom of a, start of b below its top edge, blank band put between them)
JOIN = [((53, 1), (54, 0, 'top'), 745.0, 74.8, (54, 108.0, 115.0))]
for ka, kb, ya, yb, spacer in JOIN:
    A, B = elmap.get(ka), elmap.get(kb)
    if A is None or B is None: continue
    q, a0, _ = A['segs'][-1]; A['segs'][-1] = (q, a0, ya)
    q, _, b1 = B['segs'][0]; A['segs'] += [spacer, (q, yb, b1)] + B['segs'][1:]   # spacer: blank band inside the frame
    A['ov'] = A['ov'] + B['ov']
    if B.get('closebot'): A['closebot'] = True
    seq.remove(B)

def h(e): return e['hgt'] if 'mk' in e else sum(b - a for _, a, b in e['segs'])

# --- pack
pages = [[]]; cur = TOP
i = 0
queue = list(seq)
while queue:
    e = queue.pop(0)
    room = BOT - cur
    if h(e) <= room:
        # keep titles with something after them
        if e['title'] and queue and room - h(e) - GAP < min(80, h(queue[0])):
            pages.append([]); cur = TOP; queue.insert(0, e); continue
        pages[-1].append((e, cur, False, False)); cur += h(e) + GAP; continue
    # a figure that does not fit floats below the next element (which fills this page)
    if 'mk' in e and e['mk'][0] == 'F' and e.get('defer', 0) < 2 and queue and room > 120 \
            and not queue[0].get('cont') and 'mk' not in queue[0]:
        nxt = queue.pop(0); queue.insert(0, dict(e, defer=e.get('defer', 0) + 1)); queue.insert(0, nxt); continue
    # try split: inside the latest piece that still starts on this page, or between two pieces
    done = False
    for j in range(len(e['segs']) - 1, -1, -1):
        pre = e['segs'][:j]; off = sum(b_ - a_ for _, a_, b_ in pre)
        if room - off <= 60 and not (j and room - off > 0):
            continue
        p, y0, y1 = e['segs'][j]; r2 = room - off
        c = []
        if room - off > 60:
            allc = split_cands(p, y0, y1)
            # don't leave a lone title/caption (< 45 pt chunk) at the bottom of a page
            c = [v for k_, v in enumerate(allc) if v - y0 <= r2 and not is_heading(p, allc[k_-1] if k_ else y0, v)
                 and not (k_ >= 2 and v - allc[k_-1] < 20 and not has_black(p, allc[k_-1], v) and v - allc[k_-2] <= 50 and is_heading(p, allc[k_-2], v, 50))]
            cg = [v for v in c if not label_after(p, v)]
            if c and cg and max(c) - max(cg) <= 90: c = cg
            strict_all = [y0] + [v for v in allc]
            # loose (table-row) cuts: keep at least ~2 table rows above the cut
            cl = [v for v in split_cands_loose(p, y0, y1) if v - y0 <= r2 and v - max(u for u in strict_all if u < v) >= 45]
            if cl and (not c or max(cl) > max(c) + 40):
                c = cl
        if not c and j and off >= 75 and h(e) - off >= 55:
            c = [y0]          # cut exactly where an excised band was
        if c:
            v = max(c)
            later = lambda o: o[0] == p and o[1] >= v
            topsegs = pre + ([(p, y0, v)] if v > y0 else [])
            top = dict(e, segs=topsegs, ov=[o for o in e['ov'] if not later(o)])
            rest = dict(e, segs=[(p, v, y1)] + e['segs'][j+1:], ov=[o for o in e['ov'] if later(o)], cont=True)
            pages[-1].append((top, cur, False, e['frame']))
            pages.append([]); cur = TOP; queue.insert(0, rest); done = True
            break
    if done: continue
    pages.append([]); cur = TOP; queue.insert(0, e)

# --- build pdf
pdf = pikepdf.open(SRC)
marks = pikepdf.open(MARKS)
forms = {}
def form(p):
    if p not in forms:
        forms[p] = pdf.copy_foreign(pikepdf.Page(pdf.pages[p-52]).as_form_xobject()) if False else pikepdf.Page(pdf.pages[p-52]).as_form_xobject()
    return forms[p]
for p in range(52, 75): form(p)
flt = Filter(pdf)
mk = {}
def mform(idx):
    if idx not in mk: mk[idx] = pdf.copy_foreign(pikepdf.Page(marks.pages[idx]).as_form_xobject())
    return mk[idx]
dfb = pikepdf.open(__import__('os').path.join(__import__('os').path.dirname(__file__) or '.', 'def2.pdf')); secs = pikepdf.open(SECS); blk = pikepdf.open(BLK); xk = {}
fgs = pikepdf.open(__import__('os').path.join(__import__('os').path.dirname(__file__) or '.', 'figs.pdf'))
def xform(kind, idx):
    if (kind, idx) not in xk:
        d = secs if kind == 'S' else blk if kind == 'B' else fgs if kind == 'F' else dfb
        xk[kind, idx] = pdf.copy_foreign(pikepdf.Page(d.pages[idx]).as_form_xobject())
    return xk[kind, idx]
def badge_idx(n): return n - 52
CIRC = {'8': 29, '9': 30, '10': 31}

newpages = []
for k, items in enumerate(pages):
    num = 52 + k
    srcp = 53 if num % 2 else 54
    res = pikepdf.Dictionary(XObject=pikepdf.Dictionary())
    ops = []
    def use(name, f): res.XObject[Name('/' + name)] = f
    def clipdraw(name, y_top_dst, y_bot_dst, dy):
        # draw form `name` clipped to dst band [y_top_dst,y_bot_dst] (from top), shifted down by dy
        ops.extend([([], Op('q')), ([0, PH - y_bot_dst, 595.28, y_bot_dst - y_top_dst], Op('re')), ([], Op('W')), ([], Op('n')),
                    ([1, 0, 0, 1, 0, -dy], Op('cm')), ([Name('/' + name)], Op('Do')), ([], Op('Q'))])
    sx = pdf.pages[srcp-52].Resources.XObject
    hd = [v for v in sx.values() if float(v.BBox[1]) > 700][0]
    ft = [v for v in sx.values() if float(v.BBox[1]) < 1][0]
    use('HD', flt.form(hd, [1, 0, 0, 1, 0, 0], 786, PH)); use('FT', flt.form(ft, [1, 0, 0, 1, 0, 0], 0, 59))
    ops.extend([([], Op('q')), ([Name('/HD')], Op('Do')), ([], Op('Q')), ([], Op('q')), ([Name('/FT')], Op('Do')), ([], Op('Q'))])
    for e, t, _, cutbottom in items:
        y = t
        if 'mk' in e:
            kind, idx = e['mk']; nm = f'M{kind}{idx}'; use(nm, xform(kind, idx))
            if kind == 'S':
                ops.extend([([], Op('q')), ([1, 0, 0, 1, e['dx'], PH - t - e['hgt']], Op('cm')), ([Name('/' + nm)], Op('Do')), ([], Op('Q'))])
            else:   # full-page form: shift so its y0 lands at t
                ops.extend([([], Op('q')), ([0, PH - t - e['hgt'], 595.28, e['hgt']], Op('re')), ([], Op('W')), ([], Op('n')),
                            ([e['sc'], 0, 0, e['sc'], FL - e['sc'] * e['x0'], PH - t + 1 - e['sc'] * (PH - e['y0'])], Op('cm')), ([Name('/' + nm)], Op('Do')), ([], Op('Q'))])
        for (p, a, b) in e['segs']:
            nm = f'P{p}_{int(a*10)}'; use(nm, flt.form(forms[p], [1, 0, 0, 1, 0, 0], PH - b - 1, PH - a + 1))
            clipdraw(nm, y - 0.4, y + (b - a) + 0.4, y - a)
            for (op_, oy, lab) in e['ov']:
                if a <= oy <= b:
                    cf = mform(CIRC[lab]); use('C' + lab, cf)
                    cx, cy = 74.75, y + (oy - a)
                    ops.extend([([], Op('q')), ([1, 0, 0, 1, cx - 9.965, PH - cy - 9.965], Op('cm')), ([Name('/C' + lab)], Op('Do')), ([], Op('Q'))])
            y += b - a
        # closing edges for split frames: dashed like the frames, with rounded corners
        def close(Y, up):
            r, k = 6.0, 6.0 * 0.5523; xl, xr = 51.3, 543.8; sg = 1 if up else -1
            # hide the cut ends of the side lines, then draw corner - edge - corner
            ops.extend([([], Op('q')), ([1], Op('g')),
                        ([xl - 1.5, Y - 3 if up else Y - r - 0.6, 3.0, r + 3.6], Op('re')),
                        ([xr - 1.5, Y - 3 if up else Y - r - 0.6, 3.0, r + 3.6], Op('re')), ([], Op('f')), ([], Op('Q'))])
            ops.extend([([], Op('q')), ([0, 0.8, 1], Op('RG')), ([0.6], Op('w')), ([pikepdf.Array([3, 2]), 0], Op('d')),
                        ([xl, Y + sg * r], Op('m')), ([xl, Y + sg * (r - k), xl + r - k, Y, xl + r, Y], Op('c')),
                        ([xr - r, Y], Op('l')), ([xr - r + k, Y, xr, Y + sg * (r - k), xr, Y + sg * r], Op('c')),
                        ([], Op('S')), ([], Op('Q'))])
        if cutbottom or e.get('closebot'):
            close(PH - y + 0.4, True)
        if e.get('cont') and e['frame']:
            close(PH - t - 0.4, False)
    bf = mform(badge_idx(num)); use('BG', bf)
    bx = 563.8 if num % 2 else 31.2
    ops.extend([([], Op('q')), ([1, 0, 0, 1, bx - 17.935, PH - 803.2 - 17.935], Op('cm')), ([Name('/BG')], Op('Do')), ([], Op('Q'))])
    page = pikepdf.Dictionary(Type=Name.Page, MediaBox=[0, 0, 595.28, PH], Resources=res,
                              Contents=pdf.make_stream(pikepdf.unparse_content_stream(ops)))
    newpages.append(pdf.make_indirect(page))
n_old = len(pdf.pages)
for np_ in newpages: pdf.pages.append(pikepdf.Page(np_))
for _ in range(n_old): del pdf.pages[0]
pdf.remove_unreferenced_resources() if False else None
pdf.save(OUT)
print('pages', len(pdf.pages), '(52 +', len(newpages), ')')
for k, items in enumerate(pages):
    used = sum(h(e) for e, *_ in items) + GAP * (len(items) - 1)
    print(52 + k, 'fill %.0f%%' % (100 * used / (BOT - TOP)), [(e['segs'][0][0] if e['segs'] else e['mk'], round(h(e))) for e, *_ in items])
if len(sys.argv) > 8:
    json.dump([[dict(segs=e['segs'], mk=e.get('mk'), t=t) for e, t, *_ in items] for items in pages], open(sys.argv[8], 'w'))
