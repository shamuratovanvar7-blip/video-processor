# Sikloalkanlar bobi (41-51 betlar): Alkanlar uslubida qayta taxlash
import fitz, sys
sys.path.insert(0, '/home/user/video-processor/kitob/r4/org')
from olib import *
from sep import clean
from pack import build_strip, pack, render, GAP
import qurt as Q

SRC = K + 'Organik_kimyo_Sikloalkanlar.pdf'
OUT = sys.argv[1]
orig = fitz.open(SRC)
ed = fitz.open(SRC)
for p in ed: clean(p)
NEW = fitz.open()
OPS = {}


def op(pno, a, b, blk=None): OPS.setdefault(pno, []).append((a, b, blk))


def newblock(fn, kind='closed', pad=10.0):
    """fn(page, y) -> pastki y. Ikki bosqich: o'lchash, keyin ramka + kontent."""
    t = fitz.open(); tp = t.new_page(width=595.28, height=2000)
    yb = fn(tp, 100.0)
    h = yb - 100.0 + pad
    p = NEW.new_page(width=595.28, height=max(841.89, h + 200))
    if kind.startswith('closed'): card(p, 100.0, 100.0 + h)
    else: sides(p, 100.0, 100.0 + h)
    fn(p, 100.0)
    return (NEW, len(NEW) - 1, 100.0, 100.0 + h, kind)


def cover(p, r, fill=(1, 1, 1)): white(p, fitz.Rect(r), fill)


def baseline(bb_bottom, size=11.46): return bb_bottom - 0.205 * size


FIRST = 41

# bo'lim raqamlari: "Olinishi" 5 takrorlangan edi -> 6, keyingilari +1
for pno, org_y, n in ((4, 94.732, 6), (6, 473.75, 7), (6, 557.874, 8), (9, 571.587, 9), (10, 343.94, 10)):
    p = ed[pno]; c = fitz.Point(74.98, org_y - 3.55)
    sh = p.new_shape(); sh.draw_circle(c, 9.6); sh.finish(fill=MAROON, color=None); sh.commit()
    s_ = str(n); w = tlen(s_, 'b', 10.96); text(p, c.x - w / 2, org_y, s_, 'b', 10.96, (1, 1, 1))

# fizik holat (sikloalkanlar): C5–C11 suyuq, C12 dan qattiq
p = ed[6]
for x, s_ in ((209.3, '11'), (273.1, '12')):
    cover(p, (x - 0.3, 485.0, x + 10.6, 495.5)); text(p, x, 492.7, s_, 'r', 10.37)

# 1,1-/1,2-/1,3-dimetilsiklobutan kartalari qatori bo'linmasin
op(3, 66.0, 171.0, 'keep')

# siljigan ramka yon chiziqlari (manbadagi xato): to'g'ri joyga (51.02 / 544.26) ko'chirish
import numpy as _np
def _fixsides(p):
    Zs = 4
    pm = p.get_pixmap(matrix=fitz.Matrix(Zs, Zs), clip=fitz.Rect(0, 60, 595.28, 785))
    A = _np.frombuffer(pm.samples, _np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3].astype(int)
    teal = (_np.abs(A - _np.array([21, 160, 163])).sum(2) < 90)
    for xi in range(A.shape[1]):
        x = xi / Zs
        if abs(x - 51.0) < 2.2 or abs(x - 544.3) < 2.2: continue
        if not (abs(x - 51.0) < 6 or abs(x - 544.3) < 6): continue   # faqat tashqi ramka
        col = teal[:, xi]
        if col.sum() < 100 * Zs: continue
        ys = _np.where(col)[0]
        # uzluksiz bo'laklar
        runs = []; a = ys[0]; b = ys[0]
        for y in ys[1:]:
            if y - b > 3: runs.append((a, b)); a = y
            b = y
        runs.append((a, b))
        for a, b in runs:
            if (b - a) / Zs < 100: continue
            y0, y1 = 60 + a / Zs, 60 + (b + 1) / Zs
            cover(p, (x - 0.9, y0, x + 0.9, y1))
            xx = FX0 if x < 297 else FX1
            sh = p.new_shape(); sh.draw_line((xx, y0), (xx, y1)); sh.finish(color=TEAL, width=1.4); sh.commit()
            print('yon chiziq', p.number, round(x, 1), '->', xx, round(y0), round(y1))
for p in ed: _fixsides(p)

# ---------------------------------------------------------------- mazmun (muallif so'rovlari shu yerga)

# punktir yorliqlar (umumiy, termik, R–R′, "2 ta – di-", kon gazi ...): chegarasi #00CCFF
import numpy as _np
for pno in range(len(orig)):
    seen = set(); pm = None
    for dr in orig[pno].get_drawings():
        c = dr.get('color'); ds = dr.get('dashes') or ''
        if not c or abs(c[0] - 0.08) > 0.02 or abs(c[1] - 0.63) > 0.02 or ds in ('', '[] 0') or '.99628' in ds: continue
        if dr.get('fill') is None or not any(it[0] == 'c' for it in dr['items']): continue
        r = dr['rect']; k = tuple(round(v, 1) for v in r)
        if k in seen or r.y0 < 60 or r.y1 > 785 or r.width < 12: continue
        seen.add(k)
        if pm is None:
            pm = ed[pno].get_pixmap(matrix=fitz.Matrix(3, 3))
            A = _np.frombuffer(pm.samples, _np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3].astype(int)
        y = int(round(r.y0 * 3)); x0, x1 = int((r.x0 + 5) * 3), int((r.x1 - 5) * 3)
        row = A[max(0, y - 1):y + 2, x0:x1]
        tl = ((row[:, :, 1] - row[:, :, 0] > 40) & (row[:, :, 0] < 150)).any(0).mean()
        ya, yb = int((r.y0 + 4) * 3), int((r.y1 - 4) * 3)
        def colv(x):
            col = A[ya:yb, max(0, int(round(x * 3)) - 1):int(round(x * 3)) + 2]
            return ((col[:, :, 1] - col[:, :, 0] > 40) & (col[:, :, 0] < 150)).any(1).mean() if col.size else 0
        if tl < 0.2 or colv(r.x0) < 0.2 or colv(r.x1) < 0.2: continue      # ko'rinmaydi (yopilgan yoki boshqa sahifadan)
        sh = ed[pno].new_shape()
        for it in dr['items']:
            if it[0] == 'l': sh.draw_line(it[1], it[2])
            elif it[0] == 'c': sh.draw_bezier(*it[1:5])
        sh.finish(color=(0.0, 0.8, 1.0), width=dr['width'] + 0.3, dashes=ds, closePath=False); sh.commit()

# ---------------------------------------------------------------- taxlash
ed = fitz.open('pdf', ed.tobytes())   # overlaylarni muhrlash
import os
if os.environ.get('DUMP'): ed.save(os.environ['DUMP']); NEW.save(os.environ['DUMP'] + '.new.pdf'); raise SystemExit
if not len(NEW): NEW.new_page()
NEWD = fitz.open('pdf', NEW.tobytes())
ops = {k: [(a, b, blk if blk == 'keep' else (NEWD, blk[1], blk[2], blk[3], blk[4]) if blk else None) for a, b, blk in v] for k, v in OPS.items()}
st = build_strip([(ed, i) for i in range(len(ed))], ops)
import pack as PK; PK.DEBUG = True
if len(sys.argv) > 2:
    T, B = st.profile(); a, b = map(float, sys.argv[2].split(','))
    for k in range(int(a * 2), int(b * 2), 120): print(k / 2, ''.join(T[k:k + 120]), int(B[k:k + 120].sum()))
    sys.exit()
cuts = pack(st)
print(len(cuts), 'bet;', [round(b - a) for a, b in cuts])
N0 = len(orig)
hf = [(orig, k if k < N0 else N0 - 2 + k % 2) for k in range(len(cuts))]
outd = render(st, cuts, hf)
# bob 28 betdan oshsa: yangi betlarga to'g'ri raqam (FIRST + k)
for k in range(N0, len(outd)):
    p = outd[k]
    cx = 564.2 if k % 2 == 0 else 31.4
    pm = p.get_pixmap(clip=fitz.Rect(cx + 7, 796, cx + 8, 797))
    col = tuple(v / 255 for v in pm.pixel(0, 0)[:3])
    sh = p.new_shape(); sh.draw_circle(fitz.Point(cx, 803.0), 9.2); sh.finish(fill=col, color=None); sh.commit()
    s_ = str(FIRST + k); w = tlen(s_, 'b', 13.0)
    p.insert_text(fitz.Point(cx - w / 2, 808.0), s_, fontname='pgnum', fontfile=FFILE['b'], fontsize=13.0, color=(0, 0, 0))
outd.save(OUT, garbage=4, deflate=True)
if os.environ.get('PRE'): outd.save(OUT + '.pre.pdf')
# ramkalar: Kimyo 1-5 qismlari uslubi (punktir #00CCFF)
import ramka
ramka.run(OUT, OUT + '.tmp')
import os; os.replace(OUT + '.tmp', OUT)
