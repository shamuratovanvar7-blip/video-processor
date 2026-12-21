"""Insert new figure blocks into the finished book and re-lay the affected chapters.

usage: reflow_book.py BOOK.pdf INS.json RENDER_DIR OUT.pdf
  INS.json: [{"page": 7, "y": 412.0, "fig": "kitob/qosh/kirish.pdf", "idx": 0}, ...]
    page/y: book page and y (pt from the top) where the block goes; a y inside a frame cuts the
            frame there (closed with rounded dashed edges above, reopened below); "y": "end"
            puts it after the last slice of the page.
  RENDER_DIR: cache of 144 dpi grey / 72 dpi colour renders of BOOK.pdf (made when missing).

Chapters without insertions are copied page by page (body unchanged); every page gets the
header/footer strip of its new parity (taken from a page of the same chapter, or for a
one-parity chapter, a neighbour's strip with the chapter badge pasted in).  Page numbers are
drawn afterwards by renumber_1qism.py (after flatten_forms.py)."""
import sys, json, os, subprocess
import numpy as np
from PIL import Image
import pikepdf
from pikepdf import Operator as Op, Name
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'alkenlar'))
from yfilter import Filter

BOOK, INSJ, RDIR, OUT = sys.argv[1:5]
PH, PW = 841.89, 595.28
TOP, BOT, GAP = 62.0, 772.0, 10.0
FL, FR = 51.0, 543.75
K = 2
HB, FB = 56.0, 778.0            # header band [0,HB], footer band [FB,PH]

src = pikepdf.open(BOOK)
NP = len(src.pages)
os.makedirs(RDIR, exist_ok=True)
if not os.path.exists(f'{RDIR}/g-{NP:03d}.png'):
    subprocess.run(['pdftoppm', '-r', '144', '-gray', '-png', BOOK, f'{RDIR}/g'], check=True)
    subprocess.run(['pdftoppm', '-r', '72', '-png', BOOK, f'{RDIR}/c'], check=True)
def fn(kind, p):
    for w in (3, 2, 1):
        f = f'{RDIR}/{kind}-{p:0{w}d}.png'
        if os.path.exists(f): return f
    raise FileNotFoundError(p)
imgs, cimgs = {}, {}
def gray(p):
    if p not in imgs: imgs[p] = np.array(Image.open(fn('g', p)).convert('L')).astype(int)
    return imgs[p]
def col(p):
    if p not in cimgs: cimgs[p] = np.array(Image.open(fn('c', p)).convert('RGB')).astype(int)
    return cimgs[p]

# ---------------- chapters
CHAP = [(1, 12), (13, 37), (38, 47), (48, 72), (73, 83), (84, 87), (88, 100), (101, 118), (119, 127), (128, 142), (143, 143)]
def chap_of(p): return next(i for i, (a, b) in enumerate(CHAP) if a <= p <= b)

# ---------------- page geometry: most pages have the frame at x=50.9 ('S'); the first chapter and part of
# one other chapter have a parity-dependent margin (even pages 42.2 'E', odd pages 56.6 'O')
LX = {'E': 42.2, 'S': 50.9, 'O': 56.6}
WD = {'E': 496.0, 'S': 492.5, 'O': 496.0}
_pc = {}
def pagecls(p):
    if p not in _pc:
        a = gray(p)[int(70*K):int(770*K)]
        cnt = {c: int((a[:, int((x-0.6)*K):int((x+1.0)*K)] < 235).sum()) for c, x in LX.items()}
        _pc[p] = next((c for c in 'ESO' if cnt[c] > 40), 'S')
    return _pc[p]
def ix(p):
    c = pagecls(p); return (LX[c] + 7, LX[c] + WD[c] - 7)
def target_cls(cls, pageno):
    return cls if cls == 'S' else ('E' if pageno % 2 == 0 else 'O')

# ---------------- slices (bands of content separated by white rows)
def slices(p):
    a = gray(p); x0, x1 = int(40*K), int(555*K); y0, y1 = int(HB*K), int(FB*K)
    nonw = (a[y0:y1, x0:x1] < 235).any(axis=1)
    runs = []; s = None
    for j, v in enumerate(nonw):
        if v and s is None: s = j
        if not v and s is not None: runs.append([s, j]); s = None
    if s is not None: runs.append([s, len(nonw)])
    m = []
    for r in runs:
        if m and r[0] - m[-1][1] < 3*K: m[-1][1] = r[1]
        else: m.append(r)
    return [(round((r[0]+y0)/K, 1), round((r[1]+y0)/K, 1)) for r in m if r[1] - r[0] > 2*K]

def inner_white(p):
    x0, x1 = ix(p)
    return (gray(p)[:, int(x0*K):int(x1*K)] > 235).all(axis=1)
def is_frame(p, y0, y1):
    """dashed side border present (a filled title bar is solid, not a frame)"""
    L = LX[pagecls(p)]
    h_ = y1 - y0; m_ = 0.15 * h_
    c = gray(p)[int((y0+m_)*K):int((y1-m_)*K), int((L-0.6)*K):int((L+1.2)*K)]
    if not c.size: return False
    on = (c < 235).any(axis=1); f = on.mean()
    tr = int((on[1:] != on[:-1]).sum())          # a dashed border alternates; a filled bar does not
    return 0.3 < f < 0.88 and tr >= max(2, 0.8 * (y1 - y0 - 2 * m_) / 5.0)
def edge_closed(p, y, top):
    """is there a dashed cyan frame edge in the first/last rows of a slice (a title pill may hide part of it)"""
    a = gray(p); x0, x1 = ix(p); yy = int(y*K)
    rows = range(yy, yy + 4) if top else range(yy - 4, yy + 1)
    for r in rows:
        row = a[r, int(x0*K):int(x1*K)]
        cy = ((row > 100) & (row < 250)).mean(); dk = (row < 100).mean()
        if 0.1 <= cy <= 0.85 and dk < 0.03: return True
    return False
def split_cands(p, y0, y1):
    w = inner_white(p); c = []; s = None
    for y in range(int(y0*K), int(y1*K)):
        if w[y] and s is None: s = y
        if not w[y] and s is not None:
            if y - s >= 2*K: c.append((s + y) / 2 / K)
            s = None
    return [v for v in c if v - y0 >= 75 and y1 - v >= 55]
def is_heading(p, a, b, lim=32):
    if b - a > lim: return False
    c = col(p)[int(a):int(b)+1, int(ix(p)[0]):int(ix(p)[1])]
    yel = (c[..., 0] > 235) & (c[..., 1] > 235) & (c[..., 2] < 200)
    return yel.sum(axis=1).max(initial=0) > 40
def has_black(p, a, b):
    x0, x1 = ix(p)
    g = gray(p)[int(a*K):int(b*K), int(x0*K):int(x1*K)] < 150
    return g.any(axis=0).mean() > 0.15
def table_rule_near(a, y):
    for yy in range(max(0, y - 5*K), min(len(a), y + 5*K + 1)):
        r = a[yy]
        if (r < 235).mean() > 0.4 and (r < 120).mean() < 0.02: return True
    return False
def split_cands_loose(p, y0, y1):
    x0_, x1_ = ix(p)
    a = gray(p)[:, int(x0_*K):int(x1_*K)]
    w = (a < 200).mean(axis=1) < 0.03
    c = []; s = None
    for y in range(int(y0*K), int(y1*K)):
        if w[y] and s is None: s = y
        if not w[y] and s is not None:
            if y - s >= 3 and table_rule_near(a, (s + y) // 2): c.append((s + y) / 2 / K)
            s = None
    return [v for v in c if v - y0 >= 40 and y1 - v >= 30]
def label_after(p, v):
    x0, x1 = ix(p)
    g = gray(p)[int(v*K):int((v+11)*K), int(x0*K):int(x1*K)]
    return (g < 200).any() and not (g < 110).any()

def el(p, y0, y1):
    fr = is_frame(p, y0, y1)
    return dict(segs=[(p, y0, y1)], frame=fr, title=(y1 - y0) < 45 and not fr)
PAD = 7.0
def h(e):
    if 'fig' in e: return e['hgt']
    return sum(b - a for _, a, b in e['segs']) + e.get('padtop', 0) + e.get('padbot', 0)

# ---------------- insertions
INS = json.load(open(INSJ))
figpdfs = {}
def fig_el(d, sc=1.2):
    f = d['fig']
    if f not in figpdfs:
        figpdfs[f] = pikepdf.open(f)
    pg = figpdfs[f].pages[d['idx']]
    # content height: last non-white row of a render of that page
    if 'hgt' not in d:
        subprocess.run(['pdftoppm', '-r', '72', '-gray', '-png', '-f', str(d['idx']+1), '-l', str(d['idx']+1), '-singlefile', f, f'{RDIR}/_fh'], check=True)
        a = np.array(Image.open(f'{RDIR}/_fh.png').convert('L'))
        rows = np.where((a < 245).any(axis=1))[0]
        d['hgt'] = round((rows.max() + 1.5 - 69.5) * 1.2, 1)
    return dict(fig=(f, d['idx']), hgt=round(d['hgt'] * sc / 1.2, 1), sc=sc, frame=True, title=False, segs=[])

ins_by_page = {}; del_by_page = {}
for d in INS:
    if 'del' in d: del_by_page.setdefault(d['page'], []).append(tuple(d['del']))
    else: ins_by_page.setdefault(d['page'], []).append(d)

# ---------------- build element sequence per chapter
chapters = []   # list of (chapter index, kind, payload)
for ci, (a, b) in enumerate(CHAP):
    pages_here = range(a, b + 1)
    def needs_fix(p):
        if pagecls(p) != 'S': return True
        sl_ = slices(p)
        if not sl_: return False
        (u0, _), (_, v1) = sl_[0], sl_[-1]
        return (is_frame(p, *sl_[0]) and not edge_closed(p, u0, True)) or \
               (is_frame(p, *sl_[-1]) and not edge_closed(p, v1, False))
    if not any(p in ins_by_page or p in del_by_page for p in pages_here):
        chapters.append((ci, 'copy', list(pages_here))); continue
    fsc = 1.208 if ci == 0 else 1.2
    seq = []
    for p in pages_here:
        sl = slices(p)
        ins = sorted(ins_by_page.get(p, []), key=lambda d: 1e9 if d['y'] == 'end' else d['y'])
        dels = sorted(del_by_page.get(p, []))
        for si, (y0, y1) in enumerate(sl):
            while ins and ins[0]['y'] != 'end' and ins[0]['y'] <= y0 + 3:
                seq.append(fig_el(ins.pop(0), fsc))
            cuts = []
            while ins and ins[0]['y'] != 'end' and ins[0]['y'] < y1 - 3:
                cuts.append(ins.pop(0))
            fr = is_frame(p, y0, y1)
            o_top = fr and si == 0 and not edge_closed(p, y0, True)
            o_bot = fr and si == len(sl) - 1 and not edge_closed(p, y1, False)
            # kept intervals of the slice (deletions removed), then split at the insertion points;
            # pieces separated only by a deletion stay one element (one frame, no closing edges)
            keep = [[y0, y1]]
            for d0, d1 in dels:
                nk = []
                for u0, u1 in keep:
                    if d1 <= u0 or d0 >= u1: nk.append([u0, u1]); continue
                    if d0 > u0: nk.append([u0, d0])
                    if d1 < u1: nk.append([d1, u1])
                keep = [k_ for k_ in nk if k_[1] - k_[0] > 0.5]
            if dels and len(keep) > 1:   # a bare frame edge left by a deletion: dropped (the edge is redrawn)
                keep = [k_ for k_ in keep if k_[1] - k_[0] >= 12 or (k_[0] > y0 and k_[1] < y1)]
            if not keep:
                for d in cuts: seq.append(fig_el(d, fsc))
                continue
            groups = [[]]   # list of segment lists, a figure goes between groups
            figs_between = []
            ci_ = 0
            for u0, u1 in keep:
                pts = [d for d in cuts[ci_:] if u0 - 0.01 <= d['y'] < u1]
                cur0 = u0
                for d in pts:
                    if d['y'] > cur0 + 0.5: groups[-1].append((p, cur0, d['y']))
                    figs_between.append(d); groups.append([]); cur0 = d['y']; ci_ += 1
                groups[-1].append((p, cur0, u1))
            rest_figs = cuts[ci_:]
            for k, g in enumerate(groups):
                if g:
                    hh = sum(b_ - a_ for _, a_, b_ in g)
                    e = dict(segs=g, frame=fr,
                             title=hh < 45 and len(g) == 1 and (not fr or is_heading(p, g[0][1], g[0][2], 45)))
                    if g[-1][2] < y1 - 0.01: e['closebot'] = True
                    elif o_bot and k == len(groups) - 1: e['openbot'] = True
                    if g[0][1] > y0 + 0.01: e['cont'] = True
                    elif o_top and k == 0: e['opentop'] = True
                    seq.append(e)
                if k < len(figs_between): seq.append(fig_el(figs_between[k], fsc))
            for d in rest_figs: seq.append(fig_el(d, fsc))
        for d in ins:   # 'end' or past the last slice
            seq.append(fig_el(d, fsc))
    # an open frame (cut by the source page edge) continues on the next source page: join the two halves
    out = []
    for e in seq:
        if out and 'fig' not in e and 'fig' not in out[-1] and out[-1].get('openbot') and e.get('opentop'):
            a_ = out[-1]; n_ = len(a_['segs'])
            m_ = dict(a_, segs=a_['segs'] + e['segs'], title=False, closebot=e.get('closebot'),
                      openj=a_.get('openj', []) + [n_ - 1] + [j + n_ for j in e.get('openj', [])])
            if e.get('openbot'): m_['openbot'] = True
            else: m_.pop('openbot', None)
            out[-1] = m_
        else: out.append(e)
    for e in out:
        if e.get('openbot'): e['closebot'] = True; e['padbot'] = PAD
        if e.get('opentop'): e['cont'] = True; e['padtop'] = PAD
    seq = out
    chapters.append((ci, 'flow', seq))

# ---------------- pack a flow chapter
def pack(seq, GAP=GAP):
    pages = [[]]; cur = TOP
    queue = list(seq)
    while queue:
        e = queue.pop(0)
        room = BOT - cur
        if h(e) <= room:
            if e['title'] and queue and room - h(e) - GAP < min(80, h(queue[0])):
                pages.append([]); cur = TOP; queue.insert(0, e); continue
            pages[-1].append((e, cur, False)); cur += h(e) + GAP; continue
        if 'fig' in e:
            if e.get('defer', 0) < 2 and queue and room > 120 and not queue[0].get('cont') and 'fig' not in queue[0] \
                    and not queue[0]['title']:
                nxt = queue.pop(0); queue.insert(0, dict(e, defer=e.get('defer', 0) + 1)); queue.insert(0, nxt); continue
            pages.append([]); cur = TOP; queue.insert(0, e); continue
        if len(e['segs']) > 1:
            segs = e['segs']; oj = e.get('openj', []); k = 0; acc = e.get('padtop', 0)
            while k < len(segs) - 1:
                hh = segs[k][2] - segs[k][1]
                if acc + hh + (PAD if k in oj else 0) <= room + (4 if k in oj else 0): acc += hh; k += 1
                else: break
            k = max(k, 0)
            def split_at(k):
                top = dict(e, segs=segs[:k], closebot=False, padbot=PAD if (k - 1) in oj else 0,
                           openj=[j for j in oj if j < k - 1], openbot=False)
                rest = dict(e, segs=segs[k:], cont=True, padtop=PAD if (k - 1) in oj else 0,
                            openj=[j - k for j in oj if j >= k], opentop=False)
                return top, rest
            if k >= 1:
                top, rest = split_at(k)
                if h(top) <= room + 4:
                    pages[-1].append((top, cur, True)); pages.append([]); cur = TOP; queue.insert(0, rest); continue
            if room <= 60 and pages[-1]:
                pages.append([]); cur = TOP; queue.insert(0, e); continue
        done = False
        p, y0, y1 = e['segs'][0]
        if room > 60:
            room_ = room - e.get('padtop', 0)
            allc = split_cands(p, y0, y1)
            c = [v for k_, v in enumerate(allc) if v - y0 <= room_ and not is_heading(p, allc[k_-1] if k_ else y0, v)
                 and not (k_ >= 2 and v - allc[k_-1] < 20 and not has_black(p, allc[k_-1], v) and v - allc[k_-2] <= 50 and is_heading(p, allc[k_-2], v, 50))]
            cg = [v for v in c if not label_after(p, v)]
            if c and cg and max(c) - max(cg) <= 90: c = cg
            strict_all = [y0] + allc
            cl = [v for v in split_cands_loose(p, y0, y1) if v - y0 <= room_ and v - max(u for u in strict_all if u < v) >= 45]
            if cl and (not c or max(cl) > max(c) + 40): c = cl
            if c:
                v = max(c)
                top = dict(e, segs=[(p, y0, v)], padbot=0, openbot=False)
                rest = dict(e, segs=[(p, v, y1)] + e['segs'][1:], cont=True, closebot=e.get('closebot'), padtop=0, opentop=False)
                top['closebot'] = False
                pages[-1].append((top, cur, e['frame'])); pages.append([]); cur = TOP; queue.insert(0, rest); done = True
        if done: continue
        if not pages[-1]:   # taller than a page and no cut: place anyway (clipped at BOT)
            pages[-1].append((e, cur, False)); pages.append([]); cur = TOP; continue
        pages.append([]); cur = TOP; queue.insert(0, e)
    if not pages[-1]: pages.pop()
    return pages

# ---------------- header strip donors
def badge_x(p):
    a = col(p)[26:51, :, :]
    yel = (a[:, :, 0] > 240) & (a[:, :, 1] > 240) & (a[:, :, 2] < 140)
    cols = np.where(yel.sum(0) > 3)[0]
    return cols.min() - 1.2, cols.max() + 1.7
def donor(ci, parity):
    a, b = CHAP[ci]
    for p in range(a + 1, b + 1):
        if p % 2 == parity: return (p, None)
    if a % 2 == parity: return (a, None)
    # no page of that parity in the chapter: neighbour strip + own badge
    for q in (a - 1, b + 1, a - 3, b + 3):
        if 1 <= q <= NP and q % 2 == parity: return (q, a)
    raise SystemExit('no donor')

# ---------------- build
pdf = src
forms = {}
def form(p):
    if p not in forms: forms[p] = pikepdf.Page(pdf.pages[p - 1]).as_form_xobject()
    return forms[p]
flt = Filter(pdf)
xk = {}
def figform(f, idx):
    if (f, idx) not in xk: xk[f, idx] = pdf.copy_foreign(pikepdf.Page(figpdfs[f].pages[idx]).as_form_xobject())
    return xk[f, idx]

newpages = []; info = []
pageno = 0
def start_page(ci):
    global pageno
    pageno += 1
    res = pikepdf.Dictionary(XObject=pikepdf.Dictionary()); ops = []
    def use(nm, f): res.XObject[Name('/' + nm)] = f
    def band(nm, p, a, b, dy=0.0, dx=0.0):
        use(nm, flt.form(form(p), [1, 0, 0, 1, 0, 0], PH - b - 1, PH - a + 1))
        ops.extend([([], Op('q')), ([0, PH - b - dy, PW, b - a], Op('re')), ([], Op('W')), ([], Op('n')),
                    ([1, 0, 0, 1, dx, -dy], Op('cm')), ([Name('/' + nm)], Op('Do')), ([], Op('Q'))])
    dp, own = donor(ci, pageno % 2)
    band('HD', dp, 0, HB); band('FT', dp, FB, PH)
    if own:
        dx0, dx1 = badge_x(dp); ox0, ox1 = badge_x(own)
        bar = (0, 564.1) if pageno % 2 else (31.2, PW)
        ops.extend([([], Op('q')), ([1], Op('g')), ([dx0, PH - 49.7, dx1 - dx0, 22.3], Op('re')), ([], Op('f')),
                    ([0.082, 0.627, 0.639], Op('rg')), ([max(dx0, bar[0]), PH - 47.3, min(dx1, bar[1]) - max(dx0, bar[0]), 17.5], Op('re')), ([], Op('f')), ([], Op('Q'))])
        nx0 = dx1 - (ox1 - ox0) if pageno % 2 else dx0
        use('OB', form(own))
        ops.extend([([], Op('q')), ([nx0, PH - 49.7, ox1 - ox0, 22.3], Op('re')), ([], Op('W')), ([], Op('n')),
                    ([1, 0, 0, 1, nx0 - ox0, 0], Op('cm')), ([Name('/OB')], Op('Do')), ([], Op('Q'))])
    return res, ops, use, band

def clean(v):
    if isinstance(v, (np.floating, np.integer)): return float(v)
    return v
def finish(res, ops):
    ops = [([clean(v) for v in a], o) for a, o in ops]
    page = pikepdf.Dictionary(Type=Name.Page, MediaBox=[0, 0, PW, PH], Resources=res,
                              Contents=pdf.make_stream(pikepdf.unparse_content_stream(ops)))
    newpages.append(pdf.make_indirect(page))

def sides(ops, xl, xr, ya, yb):
    ops.extend([([], Op('q')), ([0, 0.8, 1], Op('RG')), ([0.6], Op('w')), ([pikepdf.Array([3, 2]), 0], Op('d')),
                ([xl, PH - ya], Op('m')), ([xl, PH - yb], Op('l')), ([], Op('S')),
                ([xr, PH - ya], Op('m')), ([xr, PH - yb], Op('l')), ([], Op('S')), ([], Op('Q'))])
def geom(e, pageno):
    tc = target_cls(pagecls(e['segs'][0][0]) if e['segs'] else 'S', pageno)
    xl = LX[tc] + 0.4
    return xl, xl + WD[tc]
def close(ops, Y, up, xl=51.3, xr=543.8):
    r, k = 6.0, 6.0 * 0.5523; sg = 1 if up else -1
    ops.extend([([], Op('q')), ([1], Op('g')),
                ([xl - 1.5, Y - 3 if up else Y - r - 0.6, 3.0, r + 3.6], Op('re')),
                ([xr - 1.5, Y - 3 if up else Y - r - 0.6, 3.0, r + 3.6], Op('re')), ([], Op('f')), ([], Op('Q'))])
    ops.extend([([], Op('q')), ([0, 0.8, 1], Op('RG')), ([0.6], Op('w')), ([pikepdf.Array([3, 2]), 0], Op('d')),
                ([xl, Y + sg * r], Op('m')), ([xl, Y + sg * (r - k), xl + r - k, Y, xl + r, Y], Op('c')),
                ([xr - r, Y], Op('l')), ([xr - r + k, Y, xr, Y + sg * (r - k), xr, Y + sg * r], Op('c')),
                ([], Op('S')), ([], Op('Q'))])

report = []; figlog = []
for ci, kind, payload in chapters:
    if kind == 'copy':
        for p in payload:
            res, ops, use, band = start_page(ci)
            c_ = pagecls(p); tc_ = target_cls(c_, pageno)
            band('BD', p, HB, FB, dx=LX[tc_] - LX[c_])
            sl_ = slices(p)       # frames cut by the source page edge: close them with rounded dashed edges
            if sl_:
                xl_ = LX[tc_] + 0.4; xr_ = xl_ + WD[tc_]
                f_, l_ = sl_[0], sl_[-1]
                if is_frame(p, *f_) and not edge_closed(p, f_[0], True): close(ops, PH - f_[0] - 0.4, False, xl_, xr_)
                if is_frame(p, *l_) and not edge_closed(p, l_[1], False): close(ops, PH - l_[1] + 0.4, True, xl_, xr_)
            finish(res, ops); info.append(dict(new=pageno, src=p))
        continue
    for gap in (GAP, 9.0, 8.0, 7.0):   # a near-empty last page: pack the chapter a little tighter
        pages = pack([dict(e) for e in payload], gap)
        if sum(h(e) for e, *_ in pages[-1]) >= 0.25 * (BOT - TOP): break
    for items in pages:
        res, ops, use, band = start_page(ci)
        n = 0
        for e, t, cutbottom in items:
            n += 1
            if 'fig' in e:
                figlog.append((pageno, os.path.basename(e['fig'][0]), e['fig'][1]))
                nm = f'F{n}'; use(nm, figform(*e['fig']))
                sc = e['sc']; fl = FL if sc == 1.2 else LX[target_cls('E', pageno)] + 0.1
                ops.extend([([], Op('q')), ([0, PH - t - e['hgt'] - 1, PW, e['hgt'] + 2], Op('re')), ([], Op('W')), ([], Op('n')),
                            ([sc, 0, 0, sc, fl - sc * 49.75, PH - t + 1 - sc * (PH - 69.5)], Op('cm')), ([Name('/' + nm)], Op('Do')), ([], Op('Q'))])
                continue
            y = t
            xl, xr = geom(e, pageno)
            if e.get('padtop'): sides(ops, xl, xr, t, t + e['padtop']); y += e['padtop']
            for (p, a, b) in e['segs']:
                nm = f'P{p}_{int(a*10)}'; use(nm, flt.form(form(p), [1, 0, 0, 1, 0, 0], PH - b - 1, PH - a + 1))
                dy = y - a
                dx = LX[target_cls(pagecls(p), pageno)] - LX[pagecls(p)]
                ops.extend([([], Op('q')), ([0, PH - (y + b - a + 0.4), PW, b - a + 0.8], Op('re')), ([], Op('W')), ([], Op('n')),
                            ([1, 0, 0, 1, dx, -dy], Op('cm')), ([Name('/' + nm)], Op('Do')), ([], Op('Q'))])
                y += b - a
            if e.get('padbot'): sides(ops, xl, xr, y, y + e['padbot']); y += e['padbot']
            if (cutbottom or e.get('closebot')) and e['frame']: close(ops, PH - y + 0.4, True, xl, xr)
            if e.get('cont') and e['frame']: close(ops, PH - t - 0.4, False, xl, xr)
        finish(res, ops); info.append(dict(new=pageno, src=None))
        report.append((pageno, round(sum(h(e) for e, *_ in items) / (BOT - TOP) * 100)))

n_old = len(pdf.pages)
for np_ in newpages: pdf.pages.append(pikepdf.Page(np_))
for _ in range(n_old): del pdf.pages[0]
pdf.save(OUT)
json.dump([dict(new=x['new'], old=-1, flip=True, donor=None) for x in info], open(OUT + '.json', 'w'))
print('pages', len(pdf.pages))
print('reflowed page fill %:', report)
print('figures:', figlog)
