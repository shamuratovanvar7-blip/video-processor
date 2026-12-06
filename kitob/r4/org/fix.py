# Alkanlar bobi: xato va kamchiliklarni tuzatish + qayta taxlash
import fitz, sys
sys.path.insert(0, '/home/user/video-processor/kitob/r4/org')
from olib import *
from sep import clean
from pack import build_strip, pack, render, GAP
import qurt as Q

SRC = K + 'Organik_kimyo_Alkanlar.pdf'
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


# ---------------------------------------------------------------- A. mazmun
# A1 (14-bet) gomolog ta'rifi
p = ed[1]
cover(p, (73.0, 171.0, 530.5, 185.0))
html(p, fitz.Rect(73.7 - 1, 171.0, 531, 200), 'Gomologlar <b>bitta sinfga</b> mansub, tuzilishi o‘xshash, tarkibi n·CH<sub>2</sub> ga farq qiladi.', align='left')

# A10 (14-bet) gomologik qator: qurtcha o'xshatmasi (4-karta ichida)
LT = (0.75, 0.90, 0.91)


def qurt(pg, y):
    """Gomologik qator — qurtcha o'xshatmasi (har bir bo'g'in bitta CH2), ikki ustunda."""
    yy = para(pg, y + 11, '<span class="t">Qurtcha o‘xshatmasi:</span> har bir bo‘g‘in – bitta CH<sub>2</sub> guruhi; M<sub>r</sub> har qadamda <b>14</b> ga ortadi.')
    rows = [('metan', 'CH_4', ['CH_4'], 16), ('etan', 'C_2H_6', ['CH_3', 'CH_3'], 30),
            ('propan', 'C_3H_8', ['CH_3', 'CH_2', 'CH_3'], 44), ('butan', 'C_4H_{10}', ['CH_3'] + ['CH_2'] * 2 + ['CH_3'], 58),
            ('pentan', 'C_5H_{12}', ['CH_3'] + ['CH_2'] * 3 + ['CH_3'], 72), ('geksan', 'C_6H_{14}', ['CH_3'] + ['CH_2'] * 4 + ['CH_3'], 86)]
    P, R, ST = 20.0, 7.0, 16.6
    c0 = yy + 16
    for i, (nm, fm, segs, mr) in enumerate(rows):
        x0 = 74.0 if i < 3 else 306.0
        cy = c0 + (i % 3) * P
        text(pg, x0, cy + 3.6, nm, 'b', 10.0)
        rich(pg, x0 + 41.0, cy + 3.6, fm, 'r', 10.0)
        X0 = x0 + 80.0
        xs = [X0 + k * ST for k in range(len(segs))]
        sh = pg.new_shape()
        for a, b in zip(xs, xs[1:]): sh.draw_line(fitz.Point(a + R, cy), fitz.Point(b - R, cy))
        sh.finish(color=TEAL, width=1.0); sh.commit()
        hx = xs[0]
        for dx in (-3.0, 3.0):
            tip = fitz.Point(hx + dx * 1.4, cy - R - 3.0)
            sh = pg.new_shape(); sh.draw_line(fitz.Point(hx + dx * 0.7, cy - R + 0.4), tip)
            sh.finish(color=TEAL, width=0.7); sh.commit()
            sh = pg.new_shape(); sh.draw_circle(tip, 1.25); sh.finish(fill=(1, 1, 1), color=TEAL, width=0.55); sh.commit()
        for x, s in zip(xs, segs):
            dark = s == 'CH_2'
            sh = pg.new_shape(); sh.draw_circle(fitz.Point(x, cy), R)
            sh.finish(fill=MAROON if dark else LT, color=MAROON if dark else TEAL, width=0.55); sh.commit()
            w = rich_len(s, 'b', 5.9)
            rich(pg, x - w / 2, cy + 1.9, s, 'b', 5.9, (1, 1, 1) if dark else (0, 0, 0))
        mt = 'M_r = %d' % mr
        rich(pg, x0 + 222.0 - rich_len(mt, 'r', 10.0), cy + 3.6, mt, 'r', 10.0)
    return c0 + 2 * P + R + 1


op(1, 186.0, 186.0, newblock(lambda pg, y: y + 8.0, 'inner', pad=0))   # bo'linish uchun oraliq
op(1, 186.0, 186.0, newblock(Q.fig_gomolog_z, 'innerk', pad=2))   # zanjir ko'rinishi (oldingi qurtcha o'rniga)

# A8 (15-bet) valent orbitallar
p = ed[2]
cover(p, (78.0, 717.5, 214.0, 746.0))
text(p, 78.8, 728.4, 'jami valent', 'r', BODY)
text(p, 78.8, 741.8, 'orbitallar soni', 'r', BODY)

# A7 (17-bet) izomeriya ta'rifi — yangi blok bilan almashtiriladi
def izo_par(pg, y):
    return para(pg, y + 11, '<span class="t">Izomerlar</span> – molekulyar formulasi bir xil, lekin atomlarning bog‘lanish tartibi (tuzilishi) har xil bo‘lgan moddalar. Alkanlarda tuzilish izomeriyasining faqat bitta turi – <b>uglerod skeleti (zanjir) izomeriyasi</b> bo‘ladi: zanjir tarmoqlanmagan yoki tarmoqlangan. C<sub>7</sub>H<sub>16</sub> dan boshlab <b>optik (fazoviy) izomerlar</b> ham uchraydi.') + 4

# A9 (21-bet) izobutan/izopentan izohlari
p = ed[8]
for (x0, x1, s) in ((133.5, 220.2, 'izobutan (izo- = 2-metil)'), (369.2, 460.7, 'izopentan (izo- = 2-metil)')):
    cover(p, (x0 - 1, 191.5, x1 + 1, 204.5))
    w = tlen(s, 'r', 10.9); text(p, (x0 + x1) / 2 - w / 2, 200.9, s, 'r', 10.9)

# A2 raqamlash qoidasi (22, 26, 27-betlar)
p = ed[9]
cover(p, (110.5, 472.5, 519.5, 514.0))
html(p, fitz.Rect(111.1, 472.6, 518.4, 540), 'Raqamlash o‘rinbosarga eng yaqin uchdan boshlanadi; ikkala uchdan teng bo‘lsa, <b>birinchi farq qiluvchi raqami kichik</b> tomon tanlanadi; u ham teng bo‘lsa, alifbo bo‘yicha birinchi o‘rinbosarga kichik raqam beriladi.')
p = ed[13]
cover(p, (110.5, 233.5, 519.5, 275.0))
html(p, fitz.Rect(111.1, 233.6, 518.4, 300), 'Ikkala uchdan teng uzoqlikda bo‘lsa, raqamlar to‘plamini solishtiring: <b>birinchi farq qiluvchi raqami kichik</b> bo‘lgan tomondan raqamlang (raqamlar yig‘indisi emas).')
p = ed[14]
cover(p, (385.5, 155.0, 519.5, 183.0))
text(p, 386.6, 165.6, '2,5,5- (birinchi farq', 'r', BODY)
text(p, 386.6, 179.0, 'qiluvchi raqam: 2 < 5)', 'r', BODY)

# A4 (29-bet) 1897-yil sintezi — 2 qatorli blok
def syn(pg, y):
    return para(pg, y + 11, '<span class="t">1897-yil:</span> 1200 °C da uglerod va vodoroddan katalizatorsiz <span class="hl">metan</span> olingan. Nikel katalizatori ishtirokida bu reaksiya ancha past haroratda (~500 °C) boradi.') + 4
op(16, 643.0, 663.0, newblock(syn, 'inner', pad=0))

# A3 (36-bet) metanning parchalanishi
def parc(pg, y):
    return para(pg, y + 11, '<span class="t">Metanning mono-, di-, tri- va tetraxlorlanishi</span> (xlor miqdoriga qarab). Kuchli yorug‘likda (to‘g‘ridan-to‘g‘ri quyosh nurida) metan bilan xlor aralashmasi <b>portlab</b>, C va HCl ga parchalanadi:') + 4
op(23, 233.0, 261.5, newblock(parc, 'inner', pad=0))

# D3 (36-bet) etanning xlorlanishi: izoh
def etan_note(pg, y):
    return para(pg, y + 13, 'Amalda etan xlorlanganda izomerlar aralashmasi hosil bo‘ladi (masalan, 1,1,1- va 1,1,2-trixloretan); tenglamalarda asosiy mahsulot ko‘rsatilgan.') + 2
op(23, 672.0, 672.0, newblock(etan_note, 'inner', pad=0))
op(25, 390.0, 408.9, None)   # katalitik kreking: ortiqcha bo'sh satr

# A5 (33-bet) Vyurs: radikallarni rangda ko'rsatish
RED, GRN = (0.86, 0.13, 0.20), (0.05, 0.55, 0.30)
p = ed[20]
cover(p, (120.0, 437.5, 470.0, 598.0))


def grp(pg, x, y, s, col):
    return rich(pg, x, y, s, 'r', BODY, col)


def bond(pg, x0, x1, y, col=(0, 0, 0)):
    sh = pg.new_shape(); sh.draw_line(fitz.Point(x0, y - 3.6), fitz.Point(x1, y - 3.6)); sh.finish(color=col, width=0.5); sh.commit()


def vbond(pg, x, y0, y1, col):
    sh = pg.new_shape(); sh.draw_line(fitz.Point(x, y0), fitz.Point(x, y1)); sh.finish(color=col, width=0.5); sh.commit()


def chain(pg, x, y, parts, B=9.0):
    """parts: [(matn, rang, ustidagi, ostidagi)] — ketma-ket guruhlar, orasida bog'."""
    pos = []
    for k, (s, col, up, dn) in enumerate(parts):
        if k:
            bond(pg, x + 1.5, x + B - 1.5, y, parts[k - 1][1] if parts[k - 1][1] == col else (0, 0, 0)); x += B
        w = rich_len(s, 'r', BODY); cx = x + w / 2
        if s.startswith('H_3C'): cx = x + rich_len('H_3', 'r', BODY) + tlen('C', 'r', BODY) / 2
        if s.startswith('CH'): cx = x + tlen('C', 'r', BODY) / 2
        grp(pg, x, y, s, col)
        if up:
            vbond(pg, cx, y - 19.5, y - 10.5, col); ww = rich_len(up, 'r', BODY); grp(pg, cx - tlen('C', 'r', BODY) / 2, y - 22.5, up, col)
        if dn:
            vbond(pg, cx, y + 3.5, y + 12.5, col); grp(pg, cx - tlen('C', 'r', BODY) / 2, y + 24.0, dn, col)
        pos.append((x, x + w)); x += w
    return x


y1 = 473.0
xe = chain(p, 178.0, y1, [('H_3C', RED, None, None), ('CH', RED, 'CH_3', None), ('CH_2', RED, None, None), ('Br', (0, 0, 0), None, None)])
text(p, 196.6, y1 + 14.6, 'izobutil bromid', 'r', SMALL, GRAY)
text(p, xe + 10, y1, '+', 'r', BODY)
xe2 = chain(p, xe + 27, y1, [('H_3C', GRN, None, None), ('C', GRN, 'CH_3', 'CH_3'), ('Br', (0, 0, 0), None, None)])
text(p, 304.3, y1 + 37.5, 'uchlamchi butil bromid', 'r', SMALL, GRAY)
y2 = 555.5
arrow(p, 178.0, 222.0, y2 - 3.4, '2Na, efir')
xe3 = chain(p, 228.0, y2, [('H_3C', RED, None, None), ('CH', RED, 'CH_3', None), ('CH_2', RED, None, None),
                           ('C', GRN, 'CH_3', 'CH_3'), ('CH_3', GRN, None, None)])
text(p, xe3 + 8, y2, '+ 2 NaBr', 'r', BODY)
w = tlen('2,2,4-trimetilpentan', 'r', SMALL); text(p, 300 - w / 2 + 20, y2 + 37.0, '2,2,4-trimetilpentan', 'r', SMALL, GRAY)

# A6 (40-bet) galogenli hosilalar jadvali
p = ed[27]
cover(p, (289.5, 493.0, 525.8, 507.0)); text(p, 290.7, 503.4, 'erituvchi; ilgari o‘t o‘chirgich (zaharli)', 'r', BODY)
cover(p, (176.0, 527.5, 252.0, 542.0)); s = 'etil bromid'; text(p, 213.0 - tlen(s) / 2, 537.75, s)
cover(p, (289.5, 527.5, 525.8, 555.0))
text(p, 290.7, 537.75, 'ilgari narkoz (og‘riqsizlantirish) uchun;', 'r', BODY)
text(p, 290.7, 551.15, 'organik sintezda etillovchi reagent', 'r', BODY)
cover(p, (176.0, 558.0, 252.0, 572.5)); s = 'etil xlorid'; text(p, 213.0 - tlen(s) / 2, 568.45, s)
cover(p, (289.5, 558.0, 525.8, 585.5))
text(p, 290.7, 568.45, 'tetraetilqo‘rg‘oshin olishda; tibbiyotda', 'r', BODY)
text(p, 290.7, 581.95, 'sovutib og‘riqsizlantiruvchi purkagich', 'r', BODY)

# ---------------------------------------------------------------- B. tuzilish
# B10 izomeriya bo'limi: 2.2-§ + karta sarlavhalari asosiy uslubda
p = ed[4]
cover(p, (50.3, 395.0, 545.0, 437.0))
band(p, 397.0, '2.2-§ Alkanlar izomeriyasi')
TIT = [(5, 321.7, 334.3, 259.5, 2, 'Izomerlar soni: C_4H_{10} → C_{12}H_{26}'),
       (5, 486.9, 499.5, 261.1, 3, 'C_3H_7 – 2 ta radikal (propandan)'),
       (6, 88.6, 101.2, 333.6, 4, 'C_4H_9 – 4 ta radikal (n-butan va izobutandan)')]
for pno, t0, t1, x1, n, s in TIT:
    p = ed[pno]; c = (t0 + t1) / 2 + 0.3
    cover(p, (56.5, c - 9.0, x1 + 5.0, c + 8.2))
    pill(p, c - 9.0, n, s, h=18.0)

# B11 nomenklatura kartalari raqamlari; B13 kimyoviy xossalar raqamlari
for pno, org_y, n in ((13, 96.19, 4), (13, 444.01, 5),
                      (24, 284.41, 2), (24, 582.29, 3), (25, 160.02, 4), (25, 571.27, 5)):
    p = ed[pno]; c = fitz.Point(74.95, org_y - 3.55)
    sh = p.new_shape(); sh.draw_circle(c, 9.6); sh.finish(fill=MAROON, color=None); sh.commit()
    s = str(n); w = tlen(s, 'b', 10.96); text(p, c.x - w / 2, org_y, s, 'b', 10.96, (1, 1, 1))

# bo'lim raqamlari: izomeriya 2.2 bo'lgani uchun keyingilari +1
for pno, org_y, s in ((7, 96.05, '2.3-§ Alkanlar nomenklaturasi'), (15, 346.8, '2.4-§ Tabiatda uchrashi'),
                      (16, 368.38, '2.5-§ Alkanlarning olinishi'), (22, 434.25, '2.6-§ Alkanlarning fizik xossalari'),
                      (22, 622.8, '2.7-§ Alkanlarning kimyoviy xossalari'), (27, 95.79, '2.8-§ Alkanlarning ishlatilishi')):
    p = ed[pno]; top = org_y - 24.9
    cover(p, (53.0, top + 1.6, 542.3, top + 37.2), fill=BAND)
    w = tlen(s, 'b', BANDSZ); text(p, 297.64 - w / 2, org_y, s, 'b', BANDSZ)

# B12 takroriy "2 ta yangi misol" kartasi olib tashlanadi (25-bet)
op(12, 0.0, 800.0)      # ratsional kartalar (propan ... 3,3-dimetilpentan) va 2 ta yangi misol
op(11, 335.0, 800.0)    # ratsional kartalar: dimetilmetan ... dimetilpropilmetan
op(14, 0.0, 390.0)      # "Raqamlash qoidasi" jadvali
op(14, 448.0, 800.0); op(15, 0.0, 322.0)   # Struktura / IUPAK nomi / Formula jadvali
op(16, 551.0, 590.0)
op(13, 276.6, 276.6, newblock(lambda pg, y: y + 8.0, 'inner', pad=0))   # sistematik jadval 4-qoidadan keyin bo'linishi mumkin
op(9, 532.6, 532.6, newblock(lambda pg, y: y + 8.0, 'inner', pad=0))   # jadval 3-qoidadan keyin bo'linishi mumkin    # Al4C3 + H2SO4 tenglamasi

# B14 atamalar: karbonat angidrid -> uglerod(IV) oksid
for pno, y0, y1, xa, xb in ((25, 631.6, 642.6, 284.8, 371.3), (25, 675.9, 686.8, 287.6, 374.2), (25, 720.1, 731.1, 286.6, 373.2),
                            (26, 99.4, 110.4, 287.4, 373.9), (26, 143.7, 154.6, 289.8, 376.3)):
    p = ed[pno]; cover(p, (xa - 1, y0 - 0.5, xb + 1, y1 + 0.8))
    s = 'uglerod(IV) oksid'; w = tlen(s, 'r', SMALL); text(p, (xa + xb) / 2 - w / 2, y1 - 2.4, s, 'r', SMALL, GRAY)

# metanning bosqichma-bosqich xlorlanishi: tartib (mahsulot + HCl) va hν
STEP = [(22, 744.95, ('CH_4', 'metan'), ('CH_3[Cl]', 'xlormetan'), 'mono'),
        (23, 94.85, ('CH_3Cl', 'xlormetan'), ('CH_2[Cl_2]', 'dixlormetan'), 'di'),
        (23, 139.25, ('CH_2Cl_2', 'dixlormetan'), ('CH[Cl_3]', 'trixlormetan (xloroform)'), 'tri'),
        (23, 183.55, ('CHCl_3', 'xloroform'), ('C[Cl_4]', 'tetraxlormetan'), 'tetra')]
for pno, y, r, pr, tg in STEP:
    p = ed[pno]; cover(p, (65.6, y - 20.0, 529.9, y + 18.0))
    equation(p, y, [r, '+', ('Cl_2', 'xlor'), ('->', 'hν'), pr, '+', ('HCl', 'vodorod xlorid')], tg)

# C15 (37-bet) to'liq xlorlanish tenglamasi (HCl yorliq ostida qolgan edi)
p = ed[24]
cover(p, (65.6, 199.0, 529.9, 238.0))
equation(p, 219.25, [('C_nH_{2n+2}', 'alkan'), '+', ('(2n+2) Cl_2', 'xlor'), ('->', 'hν'), ('C_nCl_{2n+2}', 'perxloralkan'), '+',
                     ('(2n+2) HCl', 'vodorod xlorid')], 'to‘la xlorlanish', gap=7)

# C20 (21-bet) singan o'ng ramka
p = ed[8]
cover(p, (540.9, 103.0, 543.0, 231.5))
white(p, fitz.Rect(FX1 - 0.7, 100.0, FX1, 234.0), fill=TEAL)

# C21 (13-bet) 1-kartadagi ortiqcha bo'sh joy

# ---------------------------------------------------------------- D. yangi kartalar
# D1 fizik xossalar
def fiz(pg, y):
    pill(pg, y + 10, 2, 'Eruvchanlik, zichlik va qaynash harorati')
    yy = para(pg, y + 47, '<span class="t">Eruvchanligi:</span> alkanlar qutbsiz moddalar – suvda deyarli erimaydi, organik erituvchilarda (benzin, efir, CCl<sub>4</sub>) yaxshi eriydi.')
    yy = para(pg, yy + 16, '<span class="t">Zichligi:</span> suvnikidan kichik (0,6–0,8 g/sm<sup>3</sup>), shuning uchun suyuq alkanlar suv betida qalqib turadi.')
    yy = para(pg, yy + 16, '<span class="t">Gomologik qatorda</span> M<sub>r</sub> ortishi bilan molekulalararo ta’sir kuchayadi – <b>qaynash va suyuqlanish harorati ortadi</b>:')
    yt = table(pg, yy + 10, ['Alkan', 'CH_4', 'C_2H_6', 'C_3H_8', 'C_4H_{10}', 'C_5H_{12}', 'C_6H_{14}'],
               [['t_{qay}, °C', '−161,5', '−88,6', '−42,1', '−0,5', '36,1', '68,7']], [1.3, 1, 1, 1, 1, 1, 1])
    return Q.fig_tqay(pg, yt + 2)
op(22, 583.0, 583.0, newblock(fiz))

# D2 kimyoviy xossalar: yangi reaksiyalar
def izomer(pg, y):
    pill(pg, y + 10, 6, 'Izomerlanish')
    yy = para(pg, y + 47, '<span class="t">Izomerlanish:</span> normal alkanlar AlCl<sub>3</sub> ishtirokida qizdirilganda tarmoqlangan izomerga aylanadi. Bu benzinning oktan sonini oshirishda muhim.')
    equation(pg, yy + 30, [('CH_3–CH_2–CH_2–CH_3', 'butan'), ('->', 'AlCl_3, t°'), ('CH_3–CH(CH_3)–CH_3', 'izobutan')])
    return yy + 46


def brom(pg, y):
    pill(pg, y + 10, 7, 'Bromlanish va tanlanuvchanlik')
    yy = para(pg, y + 47, '<span class="t">Bromlanish:</span> brom xlorga qaraganda sustroq, lekin <b>tanlanuvchan</b> ta’sir qiladi: avvalo uchlamchi, so‘ng ikkilamchi uglerod atomidagi H almashadi (uchlamchi &gt; ikkilamchi &gt; birlamchi).')
    equation(pg, yy + 30, [('CH_3–CH_2–CH_3', 'propan'), '+', ('Br_2', 'brom'), ('->', 'hν'), ('CH_3–CHBr–CH_3', '2-brompropan'), '+', ('HBr', 'vodorod bromid')])
    equation(pg, yy + 74, [('(CH_3)_3CH', 'izobutan'), '+', ('Br_2', 'brom'), ('->', 'hν'), ('(CH_3)_3CBr', '2-brom-2-metilpropan'), '+', ('HBr', 'vodorod bromid')])
    return yy + 90


def metan(pg, y):
    pill(pg, y + 10, 8, 'Metanning sanoatda qayta ishlanishi')
    yy = para(pg, y + 47, '<span class="t">Metandan</span> atsetilen, sintez gaz (CO + H<sub>2</sub>), vodorod va qurum (texnik uglerod) olinadi:')
    equation(pg, yy + 30, [('2 CH_4', 'metan'), ('->', '1500 °C'), ('C_2H_2', 'atsetilen'), '+', ('3 H_2', 'vodorod')], 'piroliz')
    equation(pg, yy + 74, [('CH_4', 'metan'), '+', ('H_2O', 'suv bug‘i'), ('->', 'Ni, 800 °C'), ('CO', 'uglerod(II) oksid'), '+', ('3 H_2', 'vodorod')], 'konversiya')
    equation(pg, yy + 118, [('CH_4', 'metan'), ('->', '1000 °C'), ('C', 'qurum'), '+', ('2 H_2', 'vodorod')], 'parchalanish')
    return yy + 134


def oks(pg, y):
    pill(pg, y + 10, 9, 'Katalitik oksidlanish')
    yy = para(pg, y + 47, '<span class="t">Katalizator ishtirokida</span> alkanlar to‘liq yonmasdan, kislorodli organik moddalargacha oksidlanadi:')
    equation(pg, yy + 30, [('CH_4', 'metan'), '+', ('O_2', 'kislorod'), ('->', 'kat., t°'), ('HCHO', 'formaldegid'), '+', ('H_2O', 'suv')])
    equation(pg, yy + 74, [('2 C_4H_{10}', 'butan'), '+', ('5 O_2', 'kislorod'), ('->', 'kat., t°, p'), ('4 CH_3COOH', 'sirka kislota'), '+', ('2 H_2O', 'suv')])
    return yy + 90


Y26 = 503.0
for fn in (izomer, brom, metan, oks):
    op(26, Y26, Y26, newblock(fn))

# D4 ishlatilishi: suyuq va qattiq alkanlar
def neft(pg, y):
    pill(pg, y + 10, 2, 'Suyuq va qattiq alkanlar aralashmalari')
    yy = para(pg, y + 47, '<span class="t">Neftni qayta ishlashda</span> olinadigan alkanlar aralashmalari keng ishlatiladi:')
    return table(pg, yy + 10, ['Mahsulot', 'Tarkibi', 'Ishlatilishi'],
                 [['Benzin', 'C_5–C_{11}', 'avtomobil yoqilg‘isi, erituvchi'],
                  ['Kerosin', 'C_{12}–C_{16}', 'reaktiv (aviatsiya) yoqilg‘isi'],
                  ['Dizel yoqilg‘isi', 'C_{15}–C_{20}', 'dizel dvigatellari uchun yoqilg‘i'],
                  ['Vazelin (moyi)', 'C_{12}–C_{25}', 'tibbiyot, kosmetika, surtma dorilar asosi'],
                  ['Parafin', 'C_{19}–C_{35}', 'sham, gugurt, elektr izolyatsiyasi']],
                 [1.15, 0.85, 2.6], align=['l', 'c', 'l'])
op(27, 599.0, 599.0, newblock(neft))

# ---------------------------------------------------------------- E. qurtcha chizmalar (muallif namunalari)
def _nitro_b(pg, y): return Q.fig_nitro_izo(pg, y + 2)   # bo'linish nuqtasidan keyin
for pno, yy, fn in ((11, 154.6, Q.fig_turlar),
                    (13, 634.0, Q.fig_iupak), (20, 234.0, Q.fig_kolbe), (20, 234.0, lambda pg, y: y + 8.0), (20, 234.0, Q.fig_kolbe_b), (20, 596.5, Q.fig_vyurs),
                    (23, 206.0, Q.fig_xlor), (25, 116.0, Q.fig_nitro), (25, 116.0, lambda pg, y: y + 8.0), (25, 116.0, _nitro_b)):
    op(pno, yy, yy, newblock(fn, 'inner' if fn.__name__ == '<lambda>' else 'innerk', pad=0 if fn.__name__ == '<lambda>' else 2))

# ---------------------------------------------------------------- F. soddalashtirish (muallif so'rovi)
# 13-bet: "Formulani yasash tartibi", "Teskari masala", "Formula tuzish: 2 ta misol" olib tashlanadi;
# umumiy formula kartasi to'liq kenglikda
def umumiy(pg, y):
    yy = para(pg, y + 22, '<span class="t">Alkanlar</span> — to‘yingan uglevodorodlar (parafinlar); molekulasida faqat oddiy σ bog‘lar bor.')
    # CnH2n+2: ichki ramka tashqi ramka rangida (#00CCFF)
    fr = fitz.Rect(122.7, 221.1, 218.5, 252.3); t = yy + 8
    dx = 297.6 - (fr.x0 + fr.x1) / 2; dy = t - fr.y0
    inner = fitz.Rect(fr.x0 + 1.5, fr.y0 + 1.5, fr.x1 - 1.5, fr.y1 - 1.5)
    pg.show_pdf_page(inner + (dx, dy, dx, dy), ed, 0, clip=inner)
    rrect(pg, fr + (dx, dy, dx, dy), 5.0, color=(0.0, 0.8, 1.0), width=1.0, dashes='[1 2] 0')
    c2 = fitz.Rect(62.0, 256.0, 288.6, 273.0); t2 = fr.y1 + dy + 4
    pg.show_pdf_page(fitz.Rect(297.6 - c2.width / 2, t2, 297.6 + c2.width / 2, t2 + c2.height), ed, 0, clip=c2)
    return t2 + c2.height + 4
op(0, 146.0, 800.0, newblock(umumiy, 'closed', pad=4))   # + "Gomologik qator" kartasi olib tashlandi
# 16-bet: "Formulalar bo'yicha 2 ta misol"; 17-bet: "Tekshirish" va jadval
op(3, 223.5, 377.5)
op(4, 221.0, 374.5)
# 17-bet: butan/izobutan kartasi o'rniga zanjir izomeriyasi
op(4, 452.0, 679.0, newblock(Q.fig_izo_head, 'innerk', pad=2))
op(4, 679.0, 679.0, newblock(lambda pg, y: y + 8.0, 'inner', pad=0))   # bo'linish nuqtasi
op(4, 679.0, 679.0, newblock(Q.fig_izomer_b, 'innerk', pad=2))
# radikal izomerlari: jadvallar o'rniga sharcha ko'rinishi
for pno, a, b, fn in ((5, 536.0, 616.0, Q.fig_rad3), (6, 104.0, 272.0, Q.fig_rad4)):
    op(pno, a, b, newblock(fn, 'innerk', pad=2))
# pentan izomerlari kartasi olib tashlandi; C5H11 radikal kartalari (6, 7) ham
op(5, 0.0, 307.5)
op(6, 281.5, 800.0)
# nomenklatura: tarixiy nomlar jadvali, 2 ta misol, radikal jadvali, mono-galogenli hosilalar, ratsional jadval
op(7, 299.0, 460.0)
op(8, 0.0, 248.5)
op(8, 314.0, 691.0)
op(9, 606.0, 800.0)
op(10, 0.0, 263.0)
op(10, 649.5, 800.0)
op(11, 0.0, 137.0)
def _rats(pg, y):
    cover(pg, (48.0, y - 1, 56.0, y + 10)); cover(pg, (539.0, y - 1, 547.0, y + 10))   # blok yon chiziqlari burchakdan chiqmasin
    card(pg, y, y + 40, open_bot=True)
    pill(pg, y + 10, 3, 'Ratsional nomenklatura', h=18.0); return y + 32
op(11, 146.8, 154.5, newblock(_rats, 'inner', pad=0))
op(11, 226.0, 226.0, newblock(lambda pg, y: y + 8.0, 'inner', pad=0))   # bo'linish nuqtasi
op(11, 226.0, 226.0, newblock(Q.fig_ratsional, 'innerk', pad=2))
op(11, 226.0, 226.0, newblock(lambda pg, y: y + 8.0, 'inner', pad=0))   # bo'linish nuqtasi
op(11, 226.0, 226.0, newblock(Q.fig_ratsional_b, 'innerk', pad=2))   # muallif namunasi: markaziy C + radikallar
p = ed[8]; c = (265.0 + 277.5) / 2 + 0.3
cover(p, (56.5, c - 10.6, 260.0, c + 9.6)); pill(p, c - 9.0, 2, 'Radikal nomenklatura', h=18.0)
# karta raqamlari: 3..9 -> 2..8
for pno, org_y, n in ((1, 95.62, 2), (1, 229.97, 3), (1, 484.22, 4),
                      (2, 95.6, 5), (2, 229.59, 6), (2, 430.56, 7)):
    p = ed[pno]; c = fitz.Point(74.95, org_y - 3.55)
    sh = p.new_shape(); sh.draw_circle(c, 9.6); sh.finish(fill=MAROON, color=None); sh.commit()
    s_ = str(n); w = tlen(s_, 'b', 10.96); text(p, c.x - w / 2, org_y, s_, 'b', 10.96, (1, 1, 1))

# ichki punktir ramkalar (CnH2n+1, CH4): tashqi ramka rangida (#00CCFF)
for pno, (x0, y0) in ((1, (173.0, 266.4)), (16, (106.8, 234.8))):
    for dr in orig[pno].get_drawings():
        if '.99628' not in (dr.get('dashes') or '') or abs(dr['rect'].x0 - x0) > 1 or abs(dr['rect'].y0 - y0) > 1: continue
        for col, w, ds in (((1, 1, 1), 2.8, None), ((0.0, 0.8, 1.0), 1.0, '[1 2] 0')):
            sh = ed[pno].new_shape()
            for it in dr['items']:
                if it[0] == 'l': sh.draw_line(it[1], it[2])
                elif it[0] == 'c': sh.draw_bezier(*it[1:5])
            sh.finish(color=col, width=w, dashes=ds, closePath=False); sh.commit()
        break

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
# bob 28 betdan oshsa: yangi betlarga to'g'ri raqam (13 + k)
for k in range(N0, len(outd)):
    p = outd[k]
    cx = 564.2 if k % 2 == 0 else 31.4
    pm = p.get_pixmap(clip=fitz.Rect(cx + 7, 796, cx + 8, 797))
    col = tuple(v / 255 for v in pm.pixel(0, 0)[:3])
    sh = p.new_shape(); sh.draw_circle(fitz.Point(cx, 803.0), 9.2); sh.finish(fill=col, color=None); sh.commit()
    s_ = str(13 + k); w = tlen(s_, 'b', 13.0)
    p.insert_text(fitz.Point(cx - w / 2, 808.0), s_, fontname='pgnum', fontfile=FFILE['b'], fontsize=13.0, color=(0, 0, 0))
outd.save(OUT, garbage=4, deflate=True)
if os.environ.get('PRE'): outd.save(OUT + '.pre.pdf')
# ramkalar: Kimyo 1-5 qismlari uslubi (punktir #00CCFF)
import ramka
ramka.run(OUT, OUT + '.tmp')
import os; os.replace(OUT + '.tmp', OUT)
