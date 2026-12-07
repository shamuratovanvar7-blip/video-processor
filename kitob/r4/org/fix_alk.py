# Alkenlar bobi (asl 52-75 betlar): Alkanlar uslubida qayta taxlash
import fitz, sys
sys.path.insert(0, '/home/user/video-processor/kitob/r4/org')
from olib import *
from sep import clean
from pack import build_strip, pack, render, GAP
import qurt as Q

SRC = K + 'Organik_kimyo_Alkenlar.pdf'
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


FIRST = 52

from olib import html as _html

# ---------------------------------------------------------------- QA tuzatishlari (Alkenlar)
def rmtext(p, r):
    p.add_redact_annot(fitz.Rect(r)); p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
        graphics=fitz.PDF_REDACT_LINE_ART_NONE, text=fitz.PDF_REDACT_TEXT_REMOVE)
def _fnt(f): return 'b' if 'Bold' in f else ('i' if 'Ital' in f else 'r')
def reflow(pno, y0, y1, gx0, gx1, tf, keep=lambda s: False):
    """[y0,y1] qatorni qayta joylash: grafika (matnsiz nusxa) va matn spanlari tf(x,y)->(x,y,k) bilan."""
    g = fitz.open(); g.insert_pdf(ed, from_page=pno, to_page=pno)
    g[0].add_redact_annot(fitz.Rect(0, y0, 595.28, y1)); g[0].apply_redactions(images=0, graphics=0, text=fitz.PDF_REDACT_TEXT_REMOVE)
    sp = [s for b in orig[pno].get_text('rawdict')['blocks'] for l in b.get('lines', []) for s in l['spans']
          if y0 < (s['bbox'][1] + s['bbox'][3]) / 2 < y1 and ''.join(c['c'] for c in s['chars']).strip()]
    p = ed[pno]
    rmtext(p, (gx0, y0, 595.0, y1)); cover(p, (gx0, y0, gx1, y1))
    a = tf(gx0, y0); b = tf(gx1, y1)
    p.show_pdf_page(fitz.Rect(a[0], a[1], b[0], b[1]), g, 0, clip=fitz.Rect(gx0, y0, gx1, y1), keep_proportion=False)
    for s in sp:
        c = s['color']; col = ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)
        kp = keep(s) or ''.join(ch['c'] for ch in s['chars']).strip() == 'umumiy' and keep(dict(s, text='umumiy'))
        fn = s['font']
        ff = FFILE[_fnt(fn)]; nm = FNAME[_fnt(fn)]
        for ch in s['chars']:
            if not ch['c'].strip(): continue
            if kp: x, y, k = ch['origin'][0], ch['origin'][1], 1.0
            else: x, y, k = tf(*ch['origin'])
            cc = {'₃': '3', '₂': '2'}.get(ch['c'], ch['c'])
            p.insert_text(fitz.Point(x, y), cc, fontname=nm, fontfile=ff, fontsize=s['size'] * k, color=col)

# 69-bet: Vagner umumiy tenglamasi — "umumiy" yorlig'i KOH ni yopgan edi: tenglama chapga suriladi
reflow(19, 401.0, 447.0, 88.0, 479.6, lambda x, y: (x - 30.0, y, 1.0), keep=lambda s: s.get('text', '').strip() == 'umumiy')
# propen / metilpropen tenglamalari ramkadan chiqib ketgan: kichraytirish
for y0, y1 in ((492.5, 536.5), (537.0, 581.5)):
    k_ = (535.0 - 62.0) / (576.5 - 62.0); yc = (y0 + y1) / 2
    reflow(19, y0, y1, 62.0, 542.6, lambda x, y, k_=k_, yc=yc: (62.0 + (x - 62.0) * k_, yc + (y - yc) * k_, k_))

# buten-2 + Cl2: ikkinchi Cl tushib qolgan (CH3–CHCl–CHCl–CH3)
p = ed[16]
cover(p, (477.6, 526.0, 530.0, 546.0)); rmtext(p, (478.0, 527.0, 530.0, 545.0))
BLUE = (0x1b / 255, 0x7f / 255, 0xd6 / 255); NAVY_ = (0x14 / 255, 0x14 / 255, 0x6e / 255)
x_ = text(p, 477.6, 540.7, 'Cl', 'r', 13.6, BLUE)
x_ = text(p, x_ + 1.0, 540.7, '–', 'r', 13.6, NAVY_)
x_ = text(p, x_ + 1.0, 540.7, 'CH', 'r', 13.6, NAVY_)
text(p, x_, 543.5, '3', 'r', 9.5, NAVY_)

# IUPAK nomi: etilen -> eten
for x0_, f_, sz in ((186.2, 'r', 10.96), (186.6, 'b', 10.91)):
    pass
rmtext(ed[3], (186.0, 172.5, 217.5, 184.0))
text(ed[3], 186.6, 182.2, 'eten', 'b', 10.91)

# noto'g'ri joydagi jumla ("H ni C3 dan ... Zaytsev qoidasi") olib tashlanadi
for _b in orig[11].get_text('rawdict')['blocks']:
    for _l in _b.get('lines', []):
        if ''.join(c['c'] for sp_ in _l['spans'] for c in sp_['chars']).startswith('H ni C'):
            for sp_ in _l['spans']:
                for c in sp_['chars']:
                    _r = fitz.Rect(c['bbox']); _m = (_r.tl + _r.br) / 2
                    ed[11].add_redact_annot(fitz.Rect(_m.x - 0.4, _m.y - 0.4, _m.x + 0.4, _m.y + 0.4))
ed[11].apply_redactions(images=0, graphics=0, text=fitz.PDF_REDACT_TEXT_REMOVE)
text(ed[11], 318.968, 653.413, 'Pd, t°', 'r', 10.96, (0x13 / 255, 0x8F / 255, 0x94 / 255))
# sahifa oxirida yolg'iz qolgan sarlavhalar / izohlar: birga qolsin
op(11, 515.0, 700.0, 'keep')
op(17, 466.0, 610.0, 'keep')
op(18, 650.0, 776.0, 'keep')
op(19, 255.0, 386.0, 'keep')
op(23, 156.0, 240.0, 'keep')

# 61-bet: "Spirtlarning degidratlashga moyilligi" — ikki nusxa ustma-ust edi: qayta yozish
p = ed[9]
rmtext(p, (70.0, 502.5, 531.0, 515.8)); cover(p, (70.0, 502.5, 531.0, 515.6))
TEALT_ = (0x13 / 255, 0x8f / 255, 0x94 / 255)
x_ = text(p, 73.7, 512.5, 'Spirtlarning degidratlashga moyilligi: ', 'r', 11.46)
x_ = text(p, x_, 512.5, 'uchlamchi > ikkilamchi > birlamchi', 'b', 11.46, TEALT_)
text(p, x_ + 3.5, 512.5, '(barqaror', 'r', 11.46)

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
            sh = p.new_shape(); sh.draw_line((xx, y0 + 9), (xx, y1 - 9)); sh.finish(color=TEAL, width=1.4); sh.commit()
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

def _erase_ring(p, A, T, R0, tol=1.4):
    """R0 chegarasi atrofidagi (±tol) yashil piksellarni oq bilan bo'yash (matn/yorliq foniga tegmaydi)."""
    Zp = 3
    x0, y0, x1, y1 = int((R0.x0 - tol) * Zp), int((R0.y0 - tol) * Zp), int((R0.x1 + tol) * Zp) + 1, int((R0.y1 + tol) * Zp) + 1
    x0 = max(0, x0); y0 = max(0, y0)
    sub = T[y0:y1, x0:x1].copy()
    ix0, iy0, ix1, iy1 = int((R0.x0 + tol) * Zp) - x0, int((R0.y0 + tol) * Zp) - y0, int((R0.x1 - tol) * Zp) - x0, int((R0.y1 - tol) * Zp) - y0
    if ix1 > ix0 and iy1 > iy0: sub[iy0:iy1, ix0:ix1] = False
    sh = p.new_shape(); n = 0
    for i in range(sub.shape[0]):
        row = _np.where(sub[i])[0]
        if not len(row): continue
        a = b = row[0]
        for c in list(row[1:]) + [None]:
            if c is not None and c == b + 1: b = c; continue
            sh.draw_rect(fitz.Rect((x0 + a) / Zp, (y0 + i) / Zp, (x0 + b + 1) / Zp, (y0 + i + 1) / Zp)); n += 1
            if c is not None: a = b = c
    if n: sh.finish(color=None, fill=(1, 1, 1)); sh.commit()

import halqa as _hq
_hq.apply(orig, ed, rmtext, cover)

# ichki qutilar (qattiq yashil yoki uzun shtrixli yashil yumaloq ramkalar): vektor darajasida #00CCFF punktirga
import ramka as _rk
for pno in range(len(orig)):
    seen = set(); pm = None; n_ = 0
    for dr in orig[pno].get_drawings():
        c = dr.get('color'); w = dr.get('width') or 0
        if not c or not (c[1] > 0.5 and c[2] > 0.45 and c[0] < 0.3 and c[1] - c[0] > 0.35): continue
        if not any(it[0] == 'c' for it in dr['items']) or not (0.4 <= w <= 1.8): continue
        ds = dr.get('dashes') or ''
        if '.99628' in ds: continue
        r = dr['rect']
        if r.width > 470 or r.width < 40 or r.height < 18 or r.y0 < 60 or r.y1 > 785: continue
        k = tuple(round(v, 1) for v in r)
        if k in seen: continue
        seen.add(k)
        if pm is None:
            pm = ed[pno].get_pixmap(matrix=fitz.Matrix(3, 3))
            A = _np.frombuffer(pm.samples, _np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3].astype(int)
        xa, xb = int((r.x0 + 12) * 3), int((r.x1 - 12) * 3); y_ = int(round(r.y0 * 3))
        row = A[max(0, y_ - 2):y_ + 3, xa:xb]
        if row.size == 0 or ((row[:, :, 1] - row[:, :, 0] > 40) & (row[:, :, 0] < 170)).any(0).mean() < (0.12 if ds not in ('', '[] 0') else 0.3): continue
        T2 = ((A[:, :, 1] - A[:, :, 0] > 25) & (A[:, :, 0] < 200))
        _thr = 0.15 if ds not in ('', '[] 0') else 0.5
        _ya, _yb = int((r.y0 + 10) * 3), int((min(r.y1, 790) - 10) * 3)
        if _yb - _ya < 6: continue
        _ok = True
        for _x in (r.x0 + w / 2, r.x1 - w / 2):
            _xi = int(round(_x * 3))
            if T2[_ya:_yb, max(0, _xi - 2):_xi + 3].any(1).mean() < _thr: _ok = False
        if not _ok: continue
        _erase_ring(ed[pno], A, T2, fitz.Rect(r.x0 + w / 2, r.y0 + w / 2, r.x1 - w / 2, r.y1 - w / 2), w / 2 + 1.0)
        for col_, wd, dsh in ((_rk.NEWC, 0.75, _rk.DASH),):
            sh = ed[pno].new_shape()
            for it in dr['items']:
                if it[0] == 'l': sh.draw_line(it[1], it[2])
                elif it[0] == 'c': sh.draw_bezier(*it[1:5])
                elif it[0] == 're': sh.draw_rect(it[1])
            sh.finish(color=col_, width=wd, dashes=dsh, closePath=dr.get('closePath', False)); sh.commit()
        n_ += 1
    if n_: print('ichki quti', pno, n_)

# ichki kartalar (yashil to'ldirilgan + 0.7pt ichkarida oq): chetini oq bilan o'chirib, #00CCFF punktir
def _isteal(c): return c and c[1] > 0.5 and c[2] > 0.45 and c[0] < 0.3 and c[1] - c[0] > 0.35
for pno in range(len(orig)):
    drs = orig[pno].get_drawings(); seen = set(); pm = None; n_ = 0
    whites = [d['rect'] for d in drs if d.get('fill') and min(d['fill']) > 0.99 and d.get('color') is None]
    for dr in drs:
        if dr.get('color') is not None or not _isteal(dr.get('fill')) or not any(it[0] == 'c' for it in dr['items']): continue
        r = dr['rect']
        if r.width > 470 or r.width < 40 or r.height < 18 or r.y0 < 58: continue
        if not any(abs(w.x0 - r.x0 - 0.7) < 0.3 and abs(w.y0 - r.y0 - 0.7) < 0.3 and abs(r.x1 - w.x1 - 0.7) < 0.3 for w in whites): continue
        k = tuple(round(v, 1) for v in r)
        if k in seen: continue
        seen.add(k)
        if pm is None:
            pm = ed[pno].get_pixmap(matrix=fitz.Matrix(3, 3))
            A = _np.frombuffer(pm.samples, _np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3].astype(int)
        T = (A[:, :, 1] - A[:, :, 0] > 40) & (A[:, :, 0] < 170)
        xa, xb = int((r.x0 + 12) * 3), int((r.x1 - 12) * 3)
        y_ = int(round((r.y0 + 0.35) * 3))
        if T[max(0, y_ - 2):y_ + 3, xa:xb].any(0).mean() < 0.3: continue      # ko'rinmaydi
        # ko'rinadigan pastki chegara (kesilgan bo'lishi mumkin)
        xl = int(round((r.x0 + 0.35) * 3)); colm = T[:, max(0, xl - 2):xl + 3].any(1)
        ys = _np.where(colm[int(r.y0 * 3):int(min(r.y1, 790) * 3) + 2])[0]
        yb = r.y0 + (ys[-1] + 1) / 3 if len(ys) else r.y1
        yb = min(yb, r.y1)
        _ya, _yb = int((r.y0 + 8) * 3), int((yb - 8) * 3)
        if _yb - _ya < 6: continue
        if any(T[_ya:_yb, max(0, int(round(_x * 3)) - 2):int(round(_x * 3)) + 3].any(1).mean() < 0.6 for _x in (r.x0 + 0.35, r.x1 - 0.35)): continue
        R0 = fitz.Rect(r.x0 + 0.35, r.y0 + 0.35, r.x1 - 0.35, r.y1 - 0.35)
        R1 = fitz.Rect(r.x0 + 0.35, r.y0 + 0.35, r.x1 - 0.35, min(r.y1, yb + 0.3) - 0.35)
        rad = 7.0
        if R1.height < 12: continue
        _erase_ring(ed[pno], A, T | ((A[:, :, 1] - A[:, :, 0] > 12) & (A[:, :, 2] - A[:, :, 0] > 12) & (A.min(2) < 252) & (A[:, :, 0] > 150) & (A[:, :, 0] < 235)), R0, 1.3)
        sh = ed[pno].new_shape(); sh.draw_rect(R1, radius=min(0.5, rad / min(R1.width, R1.height)))
        sh.finish(color=_rk.NEWC, width=0.75, dashes=_rk.DASH); sh.commit()
        n_ += 1
    if n_: print('ichki karta', pno, n_)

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
for k in range(len(outd)):
    p = outd[k]
    cx = 564.2 if (FIRST + k) % 2 else 31.4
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
