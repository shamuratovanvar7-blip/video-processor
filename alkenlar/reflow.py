"""Reflow pages 53..74 of the Alkenlar PDF: reorder/excise blocks, pack without gaps.
usage: reflow.py SRC.pdf slices.json r144_dir marks.pdf OUT.pdf"""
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

def el(p, i, ov=None):
    y0, y1 = sl[p][i]
    return dict(segs=[(p, y0, y1)], ov=ov or [], frame=is_frame(p, y0, y1),
                title=(y1 - y0) < 45 and not is_frame(p, y0, y1))

def H(k): return dict(segs=[], mk=('S', k), hgt=38.5, dx=51.0, ov=[], frame=False, title=True)
DEF = dict(segs=[], mk=('D', 0), hgt=80.0, sc=1.2, x0=49.75, y0=69.5, ov=[], frame=True, title=False)
B23 = dict(segs=[], mk=('B', 0), hgt=166.0, sc=1.2, x0=49.75, y0=69.5, ov=[], frame=True, title=False)
seq = []
for p in range(52, 60):
    for i in range(len(sl[p])):
        if (p, i) == (52, 1): seq += [H(1), DEF]; continue
        if (p, i) == (53, 0): seq.append(H(2))
        if (p, i) == (58, 1): seq.append(H(4))
        seq.append(H(3) if (p, i) == (54, 1) else el(p, i))
# --- pages 60..63: new order (alkanlardan -> spirtlardan -> Zaytsev), Misol cards removed
e60c = dict(segs=[(60, 224.0, 342.5), (60, 437.0, 446.5)], ov=[], frame=True, title=False)
seq += [el(60, 0), H(5), e60c, H(6),
        el(62, 1, [(62, 460.5, '8')]), el(62, 2), el(63, 0),
        el(60, 4, [(60, 528.75, '9')]), el(60, 5), el(61, 0),
        el(61, 1, [(61, 411.5, '10')]), el(61, 2), el(62, 0),
        el(63, 1), el(63, 2)]
for p in range(64, 75):
    for i in range(len(sl[p])):
        if (p, i) == (71, 0): continue          # Misol 1-2 cards removed
        if (p, i) == (69, 2):                   # bromine-water test-tube picture removed
            seq.append(dict(segs=[(69, 553.0, 557.0), (69, 636.0, sl[69][2][1])], ov=[], frame=True, title=False)); continue
        if (p, i) == (70, 0):                   # Vagner test-tube picture removed
            # ...and the electron-balance part (+ its continuation frame) removed
            seq.append(dict(segs=[(70, 62.0, 88.0), (70, 183.5, 452.0), (70, 728.0, sl[70][1][1])], ov=[], frame=True, title=False)); continue
        if (p, i) == (70, 1): continue
        if (p, i) == (66, 3): seq.append(H(8))
        seq.append(H(7) if (p, i) == (66, 1) else el(p, i))
seq += [H(9), B23]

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
    # try split (single-segment elements only)
    pre = e['segs'][:-1]; off = sum(b - a for _, a, b in pre)
    if room - off > 60:
        p, y0, y1 = e['segs'][-1]; r2 = room - off
        allc = split_cands(p, y0, y1)
        # don't leave a lone title/caption (< 45 pt chunk) at the bottom of a page
        c = [v for k_, v in enumerate(allc) if v - y0 <= r2 and not is_heading(p, allc[k_-1] if k_ else y0, v)
             and not (k_ >= 2 and v - allc[k_-1] < 20 and not has_black(p, allc[k_-1], v) and v - allc[k_-2] <= 50 and is_heading(p, allc[k_-2], v, 50))]
        strict_all = [y0] + split_cands(p, y0, y1) if False else [y0] + [v for v in allc]
        # loose (table-row) cuts: keep at least ~2 table rows above the cut
        cl = [v for v in split_cands_loose(p, y0, y1) if v - y0 <= r2 and v - max(u for u in strict_all if u < v) >= 45]
        if cl and (not c or max(cl) > max(c) + 40):
            c = cl
        if c:
            v = max(c)
            later = lambda o: o[0] == p and o[1] >= v
            top = dict(e, segs=pre + [(p, y0, v)], ov=[o for o in e['ov'] if not later(o)])
            rest = dict(e, segs=[(p, v, y1)], ov=[o for o in e['ov'] if later(o)], cont=True)
            pages[-1].append((top, cur, False, e['frame']))
            pages.append([]); cur = TOP; queue.insert(0, rest); continue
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
dfb = pikepdf.open(__import__('os').path.join(__import__('os').path.dirname(__file__) or '.', 'def1.pdf')); secs = pikepdf.open(SECS); blk = pikepdf.open(BLK); xk = {}
def xform(kind, idx):
    if (kind, idx) not in xk:
        d = secs if kind == 'S' else blk if kind == 'B' else dfb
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
        # closing edges for split frames
        dash = [([], Op('q')), ([0, 0.8, 1], Op('RG')), ([0.75], Op('w')), ([pikepdf.Array([3, 2]), 0], Op('d'))]
        if cutbottom:
            ops.extend(dash + [([FL, PH - y + 0.4], Op('m')), ([FR, PH - y + 0.4], Op('l')), ([], Op('S')), ([], Op('Q'))])
        if e.get('cont') and e['frame']:
            ops.extend(dash + [([FL, PH - t - 0.4], Op('m')), ([FR, PH - t - 0.4], Op('l')), ([], Op('S')), ([], Op('Q'))])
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
