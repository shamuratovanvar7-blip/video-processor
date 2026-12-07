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


# ---------------------------------------------------------------- QA tuzatishlari (10 agent)
from olib import html as _html
_o = {}
def rmtext(p, r):
    """eski matnni haqiqatan o'chirish (shrift.py yopilgan matnni qayta tiklamasin)."""
    p.add_redact_annot(fitz.Rect(r)); p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
        graphics=fitz.PDF_REDACT_LINE_ART_NONE, text=fitz.PDF_REDACT_TEXT_REMOVE)
def retext(p, cov, x0, xf, y, h, x1=TX1, fill=(1, 1, 1), align='justify'):
    """cov ni bo'yab, birinchi qatori xf dan (tayanch y) boshlanadigan xatboshi yozish."""
    if 'k' not in _o:
        t = fitz.open(); tp = t.new_page()
        _html(tp, fitz.Rect(0, 100, 400, 300), 'Xy')
        sp = tp.get_text('dict')['blocks'][0]['lines'][0]['spans'][0]
        _o['k'] = (sp['origin'][1] - 100, sp['origin'][0])
    dy, dx = _o['k']
    rmtext(p, (cov[0] + 0.8, cov[1] + 0.5, cov[2], y + 3.0))
    if cov[3] > y + 3.0: rmtext(p, (min(cov[0], x0 - 1.0), y + 3.0, cov[2], cov[3] - 0.5))
    cover(p, (cov[0], cov[1], cov[2], y + 3.0), fill)
    if cov[3] > y + 3.0: cover(p, (min(cov[0], x0 - 1.0), y + 3.0, cov[2], cov[3]), fill)
    _html(p, fitz.Rect(x0 - dx, y - dy, x1 + 1, y - dy + 300), h, align=align, indent=xf - x0)
BOX = (221 / 255, 241 / 255, 242 / 255)
NI = 'C<sub><i>n</i></sub>H<sub>2<i>n</i></sub>'
# 41: Eslatma
retext(ed[0], (115.0, 345.5, 528.0, 372.0), 67.8, 118.4, 355.57,
       'Sikloalkanlarning umumiy formulasi (' + NI + ') <b>alkenlar</b>niki bilan bir xil – ular o‘zaro <b>sinfiy izomerlar</b>.', 527.5, BOX)
# 42: oksidlanish darajasi qoidasi (o'rinbosarli CH = –1)
retext(ed[1], (65.0, 133.8, 530.0, 148.2), 65.5, 65.5, 143.69,
       'CH<sub>2</sub> guruhi — shuning uchun <b>–2</b> (o‘rinbosar tutgan CH uglerodi esa –1).', align='left')
# 43: metilsiklopropan — bitta radikal raqamlanmaydi (qizil "1" olib tashlanadi)
cover(ed[2], (137.2, 256.2, 143.5, 264.6))
sh = ed[2].new_shape(); sh.draw_polyline([(140.374, 252.624), (154.613, 277.287), (126.135, 277.287), (140.374, 252.624)])
sh.finish(color=NAVY, width=0.8966, closePath=True); sh.commit()
# 43: 2-qator kartalari 3 pt pastga uzaytiriladi (1,2,4-trimetilsiklogeksan nomi ramkaga tegmasin)
for x0, x1 in ((66.0, 215.0), (223.0, 372.0), (380.0, 530.0)):
    p = ed[2]
    cover(p, (x0 + 0.6, 438.9, x1 - 0.6, 441.0))
    cover(p, (x0 + 0.6, 430.0, x0 + 7.5, 441.0)); cover(p, (x1 - 7.5, 430.0, x1 - 0.6, 441.0))
    rrect(p, fitz.Rect(x0 + 0.35, 332.35, x1 - 0.35, 443.0), 8.0, color=TEAL, width=0.7)
# 44: sinfiy izomeriya
retext(ed[3], (157.5, 611.0, 528.0, 638.6), 67.8, 161.2, 620.64,
       '– sikloalkanlar alkenlar bilan izomerdir: <b>C<sub>3</sub>H<sub>6</sub></b> – siklopropan va propen (CH<sub>2</sub>=CH–CH<sub>3</sub>); '
       '<b>C<sub>4</sub>H<sub>8</sub></b> – siklobutan, metilsiklopropan, 1-buten, 2-buten, 2-metilpropen.', 527.5, BOX)
# 47: kimyoviy xossalar qoidasi; Markovnikov jumlasi
retext(ed[6], (110.2, 567.2, 530.0, 593.0), 65.5, 115.2, 576.86,
       'kichik halqalar (C<sub>3</sub>, C<sub>4</sub>) <b>birikish</b> reaksiyalariga kirishadi (halqa ochiladi); <b>siklopentan</b> va '
       '<b>siklogeksan</b> esa alkanlarga o‘xshab <b>almashinish</b> reaksiyasiga kiradi.')
rmtext(ed[6], (366.0, 627.0, 409.0, 637.5)); cover(ed[6], (365.0, 626.2, 410.0, 638.2)); text(ed[6], 365.6, 635.64, 'qoidasi).', 'r', BODY)
# 48: C–Br, C–Cl bog' chizig'i (yuqoriga ko'tarilgan kichik "–")
for y_old, y_new, xd in ((305.0, 309.4, 413.7), (352.9, 357.3, 411.1)):
    rmtext(ed[7], (xd + 0.5, y_old - 6.0, xd + 4.5, y_old + 0.5)); cover(ed[7], (xd - 0.2, y_old - 7.0, xd + 5.4, y_old + 1.2)); text(ed[7], xd - 1.0, y_new, '–', 'r', BODY)
# 48: siklopropan -> propen faqat n = 3
p = ed[7]; rmtext(p, (245.0, 590.5, 292.0, 601.0)); cover(p, (244.0, 589.5, 293.0, 602.0))
s_ = 'siklopropan'; w = tlen(s_, 'r', 10.96); text(p, 268.4 - w / 2, 598.87, s_, 'r', 10.96, GRAY)
# 50: oksidlanish
retext(ed[9], (157.5, 165.0, 530.0, 204.0), 65.5, 162.7, 174.37,
       'Kuchli oksidlovchilar (masalan, qizdirilgan konsentrlangan HNO<sub>3</sub>) ta’sirida sikloalkan halqasi uzilib, '
       '<b>ikki asosli karbon kislotalar</b> hosil bo‘ladi (siklogeksandan – adipin kislota, naylon ishlab chiqarish xomashyosi):')
# 50: Muhim
retext(ed[9], (67.0, 515.2, 528.0, 529.6), 67.8, 67.8, 524.97,
       'biriktiradi; Br<sub>2</sub> va HBr bilan juda qiyin (qattiq sharoitda) reaksiyaga kirishadi.', 527.5, BOX, align='left')
# 51: Ishlatilishi jadvali
p = ed[10]
retext(p, (244.0, 373.5, 512.5, 399.6), 245.2, 245.2, 383.24,
       'narkoz vositasi (ingalyatsion anestetik) sifatida ishlatilgan; organik sintezda xomashyo', 511.6, align='left')
retext(p, (244.0, 403.4, 512.5, 443.2), 245.2, 245.2, 413.51,
       'erituvchi (lak, bo‘yoq, smola); adipin kislota (→ naylon) va kaprolaktam (→ kapron) olishda xomashyo; aromatizatsiyada benzol beradi', 511.6, align='left')
retext(p, (244.0, 447.8, 512.5, 474.6), 245.2, 245.2, 457.62,
       'qishloq xo‘jaligida insektitsid sifatida ishlatilgan (hozir zaharliligi sababli taqiqlangan)', 511.6, align='left')
# ikki nuqta bilan tugagan xatboshi o'z misolidan ajralmasin
# ikki nuqta bilan tugagan xatboshilar sahifa oxirida qolmasin: nuqta bilan tugaydi (so'z butunligicha qayta yoziladi)
for pno, word, y in ((4, 'bo‘ladi:', 140.14), (6, 'olinadi:', 250.08)):
    for b in orig[pno].get_text('dict', clip=fitz.Rect(40, y - 9, 556, y + 3))['blocks']:
        for l in b.get('lines', []):
            for sp in l['spans']:
                if sp['text'].strip() == word:
                    r = sp['bbox']; rmtext(ed[pno], (r[0] + 0.3, r[1] + 1, r[2] - 0.3, r[3] - 1)); cover(ed[pno], (r[0] - 0.3, r[1], r[2] + 0.6, r[3]))
                    text(ed[pno], sp['origin'][0], sp['origin'][1], word[:-1] + '.', 'r', BODY); print('nuqta', pno, word)

# 1,1-/1,2-/1,3-dimetilsiklobutan kartalari qatori bo'linmasin
op(3, 66.0, 171.0, 'keep')

# Gustavson reaksiyalari: qisqa formulali takror ro'yxat olib tashlanadi, faqat tuzilish formulali (rasmdagidek) qoladi
op(4, 145.0, 450.0)
rmtext(ed[4], (66.3, 455.5, 470.0, 465.5)); cover(ed[4], (66.0, 454.5, 470.0, 467.0))
text(ed[4], 66.784, 463.868, 'Reaksiyalar tuzilish formulalari bilan (qizil ramka – ajraladigan atomlar):', 'r', 10.9589)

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
