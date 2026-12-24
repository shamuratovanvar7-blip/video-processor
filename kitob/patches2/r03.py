"""r03: 2-qism, 183-202-betlar korrektura tuzatishlari (bet -> indeks = bet-143).

Hamma o'zgarish vektorli: eski matn oq/fon rang bilan yopilib, o'sha Latin Modern
shriftida qayta yoziladi yoki asl sahifa bo'lagi siljitib ko'rsatiladi.
"""
import pymupdf

CYAN = (0.0, 0.8, 1.0)
W = (1, 1, 1)


def rgb(h):
    return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)


TEAL = rgb(0x138f94)
GREY = rgb(0x8e8e8e)
BLACK = (0, 0, 0)
TEAL_BOX = (0.8117, 0.9373, 0.9373)
LILAC_BOX = (0.9098, 0.851, 0.9451)
HDR_FILL = (0.706, 0.91, 0.91)

FONTS = {'r': 'lmroman12-regular.otf', 'b': 'lmroman12-bold.otf', 'i': 'lmroman12-italic.otf',
         'r10': 'lmroman10-regular.otf', 'i10': 'lmroman10-italic.otf', 'b10': 'lmroman10-bold.otf',
         'bi10': 'lmroman10-bolditalic.otf', 'r9': 'lmroman9-regular.otf',
         'm': 'latinmodern-math.otf'}
_L = None
_cache = {}


def ffile(key):
    name = FONTS[key]
    if key == 'm':
        return '/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf'
    return _L.FILES[name]


def font(key):
    if key not in _cache:
        _cache[key] = pymupdf.Font(fontfile=ffile(key))
    return _cache[key]


def pg(doc, bet):
    return doc[bet - 143]


def white(page, rect, color=W):
    page.draw_rect(pymupdf.Rect(rect), color=None, fill=color, width=0, overlay=True)


def put(page, x, y, s, key='r', size=11.5, color=BLACK):
    page.insert_text((x, y), s, fontname='R3' + key, fontfile=ffile(key), fontsize=size,
                     color=color, overlay=True)
    return x + font(key).text_length(s, fontsize=size)


# ------------------------------------------------------------------ kimyoviy formula yozuvi
def chem(page, x, y, s, size=11.5, color=BLACK, bold=False, draw=True):
    """belgilar: _{..} indeks, ^{..} daraja, ~n~ kursiv, '¬' bog', '§' qo'shbog', '|' ingichka
    bo'shliq.  Qaytaradi: oxirgi x."""
    base = 'b' if bold else 'r'
    sub = 'b10' if bold else 'r10'
    i = 0
    ital = False

    def out(x, t, key, sz, yy):
        if draw:
            put(page, x, yy, t, key, sz, color)
        return x + font(key).text_length(t, fontsize=sz)

    while i < len(s):
        c = s[i]
        if c in '_^' and i + 1 < len(s) and s[i + 1] == '{':
            j = s.index('}', i)
            body = s[i + 2:j]
            sz = size * 0.905
            yy = y + size * 0.235 if c == '_' else y - size * 0.375
            k = 0
            it = False
            buf = ''
            for ch in body + '~':
                if ch in '~–':
                    if buf:
                        key = ('bi10' if bold else 'i10') if it else sub
                        x = out(x, buf, key, sz, yy)
                    buf = ''
                    if ch == '~':
                        it = not it
                    else:                       # indeksdagi minus
                        x = out(x + sz * 0.13, '–', sub, sz, yy) + sz * 0.13
                else:
                    buf += ch
            i = j + 1
            continue
        if c == '~':
            ital = not ital
        elif c == '|':
            x += size * 0.17
        elif c in '≥≡':
            x = out(x, c, 'm', size, y)
        elif c in '¬§':
            x += size * 0.12
            if c == '¬':
                x = out(x, '–', base, size, y)
            else:
                d = size * 0.078
                out(x, '–', base, size, y - d)
                x = out(x, '–', base, size, y + d)
            x += size * 0.12
        else:
            x = out(x, c, 'i' if ital else base, size, y)
        i += 1
    return x


def chem_w(s, size=11.5, bold=False):
    return chem(None, 0, 0, s, size=size, bold=bold, draw=False)


def label(page, cx, y, s, size=11.0, color=GREY, key='r10'):
    w = font(key).text_length(s, fontsize=size)
    put(page, cx - w / 2, y, s, key, size, color)


def justified(page, x0, x1, y, words, size=11.5, justify=True):
    """words: so'zlar ro'yxati; har so'z = [(matn, uslub)], uslub r | t (teal qalin) | B"""
    def seg(x, t, st, draw):
        col = TEAL if st == 't' else BLACK
        return chem(page, x, y, t, size=size, color=col, bold=st in 'tB', draw=draw)

    widths = []
    for w in words:
        x = 0
        for t, st in w:
            x = seg(x, t, st, False)
        widths.append(x)
    sp = size * 0.333
    if justify and len(words) > 1:
        sp = (x1 - x0 - sum(widths)) / (len(words) - 1)
    x = x0
    for w, wd in zip(words, widths):
        cx = x
        for t, st in w:
            cx = seg(cx, t, st, True)
        x += wd + sp
    return x - sp


def words(s, st='r'):
    return [[(t, st)] for t in s.split()]


def clip_move(doc, L, bet, rect, dx, dy=0.0):
    """asl sahifaning bo'lagini (dx,dy) siljitib ko'rsatadi (tozalash alohida qilinadi)"""
    pno = bet - 143
    r = pymupdf.Rect(rect)
    doc[pno].show_pdf_page(r + (dx, dy, dx, dy), L.orig(doc, pno), pno, clip=r, overlay=True)


def box(page, rect, fill, radius=3.0):
    r = pymupdf.Rect(rect)
    page.draw_rect(r, color=None, fill=fill, width=0, radius=radius / min(r.width, r.height), overlay=True)


def raised_minus_to_bond(page, x, y_norm, bg, size=11.5):
    """yuqoriga ko'tarilgan '−' (anionga o'xshab qolgan) o'rniga satr o'rtasidagi bog'"""
    y_up = y_norm - 4.34
    white(page, (x - 0.15, y_up - size * 0.36, x + 5.6, y_up - size * 0.12), bg)
    w = font('r').text_length('–', fontsize=size)
    put(page, x + (5.4 - w) / 2, y_norm, '–', 'r', size)


# ------------------------------------------------------------------ 183
def p183(doc, L):
    p = pg(doc, 183)
    # 1: 13-doira ustidagi yoy qoldig'i
    white(p, (57.0, 69.0, 78.5, 74.35))
    # 2: "etin dan" -> "etindan"
    white(p, (56.0, 283.9, 527.5, 297.0))
    ws = [[('beqaror', 'r')], [('—', 'r')], [('Eltekov', 't')], [('qoidasi', 't')]] \
        + words('bo‘yicha karbonil birikmaga o‘tadi:') \
        + [[('etin', 't'), ('dan', 'r')], [('faqat', 'r')], [('aldegid', 't'), (',', 'r')]]
    justified(p, 57.6, 525.0, 293.4, ws)
    # 3: umumiy tenglamada "2,2-" o'rniga "gem-"
    white(p, (112.0, 545.0, 208.0, 556.6))
    label(p, 159.6, 553.5, 'gem-digalogenalkan')


# ------------------------------------------------------------------ 187 / 188 / 189
def p187(doc, L):
    p = pg(doc, 187)
    # 4: ortiqcha "va" — qolgan qism chapga suriladi
    dx = 273.0 - 287.7
    white(p, (272.0, 537.0, 463.0, 551.8))
    clip_move(doc, L, 187, (287.2, 537.0, 462.6, 551.8), dx)


def p188(doc, L):
    p = pg(doc, 188)
    # 5: asetil, benzoil — bog' chizig'i
    for x in (371.56, 528.98):
        raised_minus_to_bond(p, x, 677.08, W)


def p189(doc, L):
    p = pg(doc, 189)
    # 7: C4-C9 / C10 va yuqorisi
    white(p, (56.0, 569.8, 527.5, 597.2))
    ws = [[('C_{4}–C_{9}', 't')]] + words('— yog‘simon suyuqliklar (C_{4} suvda yaxshi eriydi, yuqorilari kam).') \
        + [[('C_{10}', 't')]] + words('va')
    justified(p, 57.6, 525.0, 580.5, ws)
    ws = words('undan yuqorilari —') + [[('qattiq', 't')]] + words('moddalar, suvda erimaydi.')
    justified(p, 57.6, 525.0, 594.0, ws, justify=False)
    # 6: "qoraygan" -> "achigan"
    white(p, (238.0, 614.0, 451.0, 626.3))
    ws = [[('achigan', 't')], [('sariyog‘', 't'), (',', 'r')]] + words('kapron — echki hidi.')
    justified(p, 238.8, 0, 622.8, ws, justify=False)


# ------------------------------------------------------------------ 190
def p190(doc, L):
    p = pg(doc, 190)
    # 10: CnH2n+1–CH2–OH,  CnH2n+1–COOH
    raised_minus_to_bond(p, 135.02, 120.68, TEAL_BOX, 11.77)
    raised_minus_to_bond(p, 409.72, 120.68, W, 11.77)
    # 8, 9: "karboksilat kislota" -> "karbon kislota"
    white(p, (376.0, 126.6, 473.2, 139.0))
    label(p, 418.0, 135.6, 'karbon kislota')
    # 11: tenglamani kesib o'tgan ortiqcha punktir chiziq
    white(p, (514.85, 184.0, 515.8, 222.0))
    # 12: nitril gidrolizi — H+ reagent sifatida
    DX = -40.0
    white(p, (136.0, 505.0, 270.6, 535.5))
    white(p, (272.0, 493.5, 311.5, 509.5))
    clip_move(doc, L, 190, (137.0, 505.5, 269.0, 535.5), DX)
    x = put(p, 232.6, 517.3, '+', 'r', 11.5)
    bx = x + 4.2
    tw = chem_w('H^{+}', 12.0)
    box(p, (bx, 506.6, bx + tw + 6.4, 521.3), LILAC_BOX)
    chem(p, bx + 3.2, 517.3, 'H^{+}', 12.0)
    w = font('r10').text_length('t°', fontsize=11.0)
    put(p, 291.5 - w / 2, 506.5, 't°', 'r10', 11.0, TEAL)


# ------------------------------------------------------------------ 191 / 192: qaytarlik belgisi
def revarrow(page, cx, ybase):
    white(page, (cx - 10.2, ybase - 16.0, cx + 10.2, ybase - 0.6))
    s = '\u21c4'
    size = 17.0
    w = font('m').text_length(s, fontsize=size)
    put(page, cx - w / 2, ybase + 0.9, s, 'm', size)


def p191(doc, L):
    p = pg(doc, 191)
    revarrow(p, 251.2, 625.6)
    revarrow(p, 259.2, 666.3)


def p192(doc, L):
    p = pg(doc, 192)
    revarrow(p, 311.1, 672.7)
    # 14: izoh ramka ichiga
    white(p, (17.0, 566.0, 41.0, 579.6))
    white(p, (64.0, 566.0, 252.0, 579.6))
    put(p, 72.0, 575.3, 'CO', 'r10', 11.0, GREY)
    x = 72.0 + font('r10').text_length('CO', fontsize=11.0)
    x2 = put(p, x, 577.0, '2', 'r10', 9.9, GREY)
    put(p, x2 + 0.5 + font('r10').text_length(' ', fontsize=11.0), 575.3,
        'ajraladi — kislotalarni aniqlash', 'r10', 11.0, GREY)


# ------------------------------------------------------------------ 16: eterifikatsiyadagi ortiqcha nuqta
def dots(page):
    done = []
    for g in page.get_drawings():
        r, f = g['rect'], g.get('fill')
        if not f or not (3.5 < r.width < 6.0 and 3.5 < r.height < 6.0):
            continue
        if not (abs(f[0] - 0.91) < 0.01 and abs(f[1] - 0.851) < 0.01):
            continue
        if not (0 < r.x0 < 560 and 60 < r.y0 < 780):
            continue
        pm = page.get_pixmap(matrix=pymupdf.Matrix(4, 4), clip=r + (-1.2, -1.2, 0, 0))
        c = pm.pixel(pm.width // 2 + 2, pm.height // 2 + 2)
        k = pm.pixel(1, 1)                      # chap-yuqori: fon oq bo'lishi kerak
        if abs(c[0] - 232) > 4 or abs(c[1] - 217) > 4 or min(k[:3]) < 250:
            continue
        if not any(abs(r.x0 - q.x0) < 1.5 and abs(r.y0 - q.y0) < 1.5 for q in done):
            done.append(r)
    for r in done:
        white(page, (r.x0 - 0.35, r.y0 - 0.35, r.x1 + 0.2, r.y1 + 0.35))
    return len(done)


def p193(doc, L):
    p = pg(doc, 193)
    # 15: CnH2n+1–CO–NH2
    raised_minus_to_bond(p, 350.6, 85.91, W, 12.0)
    n = dots(p)
    if n != 4:
        raise ValueError('p193: %d nuqta' % n)


def p194(doc, L):
    p = pg(doc, 194)
    # 17: dekarboksillash
    raised_minus_to_bond(p, 171.75, 216.74, TEAL_BOX, 12.0)
    raised_minus_to_bond(p, 177.21, 262.29, TEAL_BOX, 12.0)


def p198(doc, L):
    n = dots(pg(doc, 198))
    if n != 3:
        raise ValueError('p198: %d nuqta' % n)


# ------------------------------------------------------------------ jadval yordamchilari
def dashed(page, p1, p2):
    page.draw_line(p1, p2, color=CYAN, width=0.4, dashes='[2.0067 2.0067] 0', overlay=True)


def table(page, xs, ys, pads, rows):
    """xs: ustun chegaralari, ys: qator chegaralari, rows[0] — sarlavha.
    katak = matn yoki [satr1, satr2]; ichki qism to'liq qayta chiziladi"""
    white(page, (xs[0] + 0.25, ys[0] + 0.25, xs[-1] - 0.25, ys[-1] - 0.25))
    white(page, (xs[0] + 0.25, ys[0] + 0.2, xs[-1] - 0.2, ys[1]), HDR_FILL)
    for y in ys[1:-1]:
        dashed(page, (xs[0], y), (xs[-1], y))
    for x in xs[1:-1]:
        dashed(page, (x, ys[0]), (x, ys[-1]))
    for i, row in enumerate(rows):
        y = ys[i] + 12.0
        for j, cell in enumerate(row):
            if cell is None:
                continue
            x = xs[j] + pads[j]
            lines = cell if isinstance(cell, list) else [cell]
            for k, s in enumerate(lines):
                if i == 0:
                    end = chem(page, x, y + k * 13.6, s, size=11.5, bold=True)
                else:
                    end = chem(page, x, y + k * 13.6, s, size=11.5)
                if end > xs[j + 1] - 2.0:
                    raise ValueError('jadval: sig\'madi %r %.1f > %.1f' % (s, end, xs[j + 1]))


# ------------------------------------------------------------------ 195
def p195(doc, L):
    p = pg(doc, 195)

    def relines(y, s, x1=505.0):
        white(p, (213.0, y - 9.8, x1, y + 3.6))
        chem(p, 214.1, y, s)

    # 18, 19: E236 / E260 / E280 oddiy raqam; "mog‘orlashining"
    relines(156.8, 'asalarichilik, konservant (E236), erituvchi; murakkab')
    relines(187.4, 'oziq-ovqat (sirka, konservant E260), sirka angidrid, atsetat', 522.0)
    relines(231.5, 'konservant (E280) — non va pishloqning mog‘orlashining', 510.0)
    # 20: n chegaralari
    white(p, (64.2, 533.0, 531.0, 546.0))
    white(p, (55.5, 545.6, 531.0, 560.4))
    ws = [[('Bir', 't')], [('qo‘sh', 't')], [('bog‘li', 't')]] + words('kislotalarning umumiy formulasi') \
        + [[('C_{~n~}H_{2~n~–2}O_{2}', 't')]] + words('(~n~||≥||3) yoki')
    justified(p, 65.8, 525.0, 542.8, ws)
    ws = [[('C_{~n~}H_{2~n~–1}¬COOH', 'r')]] + words('(~n~||≥||2). Eng oddiy vakili —') \
        + [[('akril', 't')], [('kislota', 't')], [('CH_{2}§CH¬COOH.', 'r')]]
    justified(p, 57.6, 525.0, 556.2, ws, justify=False)
    # 21: 1-ustun kengaytiriladi
    xs = [57.81, 245.5, 326.38, 423.25, 524.81]
    ys = [627.44, 644.62, 661.88, 679.06, 696.31, 713.5]
    rows = [['Misol', 'C–C bog‘i', 'Brutto', 'Umumiy'],
            ['CH_{2}§CH¬COOH', 'bitta C=C', 'C_{3}H_{4}O_{2}', 'C_{~n~}H_{2~n~–2}O_{2}'],
            ['CH_{3}¬CH§CH¬CH§CH¬COOH', 'ikkita C=C', 'C_{6}H_{8}O_{2}', 'C_{~n~}H_{2~n~–4}O_{2}'],
            ['C_{17}H_{29}¬COOH', 'uchta C=C', 'C_{18}H_{30}O_{2}', 'C_{~n~}H_{2~n~–6}O_{2}'],
            ['HC≡C¬COOH', 'bitta C≡C', 'C_{3}H_{2}O_{2}', 'C_{~n~}H_{2~n~–4}O_{2}']]
    table(p, xs, ys, [11.1, 9.0, 11.0, 11.0], rows)


# ------------------------------------------------------------------ 196: metakril kislota nomi
def p196(doc, L):
    p = pg(doc, 196)
    pno = 196 - 143
    src = L.orig(doc, pno)
    # 22: nom CH3 guruhi ustidan olib tashlanadi (faqat matn redaksiya qilinadi)
    r = pymupdf.Rect(266.0, 401.5, 412.0, 403.2)
    p.add_redact_annot(r, fill=False)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                       graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    # CH3 guruhining "C" harfi redaksiyaga tushgan bo'lsa qayta yoziladi
    if not any(c['c'] == 'C' and abs(c['origin'][0] - 268.3) < 0.6 and abs(c['origin'][1] - 411.4) < 0.8
               for b in p.get_text('rawdict', clip=(266, 402, 280, 414))['blocks']
               for l in b.get('lines', []) for s in l['spans'] for c in s['chars']):
        put(p, 268.3, 411.4, 'C', 'b', 9.36)
    # izoh paragrafi 5 pt pastga, nom butun tuzilma ostiga
    white(p, (60.0, 470.8, 550.0, 500.0))
    c = pymupdf.Rect(60.0, 470.8, 550.0, 499.0)
    p.show_pdf_page(c + (0, 5.0, 0, 5.0), src, pno, clip=c, overlay=True)
    s = '2-metilpropen kislota (metakril)'
    w = font('b').text_length(s, fontsize=8.97)
    put(p, 338.9 - w / 2, 470.6, s, 'b', 8.97, rgb(0x15a0a3))


# ------------------------------------------------------------------ 197
def p197(doc, L):
    p = pg(doc, 197)
    # 23: 1-ustun kengaytiriladi
    xs = [57.81, 248.0, 372.0, 436.06, 524.81]
    ys = [138.56, 155.75, 172.94, 203.62, 220.81, 238.06, 268.69, 299.31, 330.0, 360.69]
    rows = [['Formula', 'IUPAC nomi', 'Trivial', 'Qoldig‘i'],
            ['CH_{2}§CH¬COOH', 'propen kislota', 'akril', 'akrilat'],
            ['CH_{2}§C(CH_{3})¬COOH', ['2-metilpropen', 'kislota'], 'metakril', 'metakrilat'],
            ['CH_{3}¬CH§CH¬COOH', 'buten-2 kislota', 'kroton', 'krotonat'],
            ['CH_{2}§CH¬CH_{2}¬COOH', 'buten-3 kislota', 'vinilsirka', '—'],
            ['CH_{3}¬CH§CH¬CH§CH¬COOH', ['geksadien-2,4', 'kislota'], 'sorbin', 'sorbat'],
            ['C_{17}H_{33}¬COOH', ['oktadesen-9', 'kislota'], 'olein', 'oleat'],
            ['C_{17}H_{31}¬COOH', ['oktadekadien-9,12', 'kislota'], 'linol', 'linolat'],
            ['C_{17}H_{29}¬COOH', ['oktadekatrien-9,12,15', 'kislota'], 'linolen', 'linolenat']]
    table(p, xs, ys, [16.0, 10.0, 10.0, 12.0], rows)


# ------------------------------------------------------------------ 199
def p199(doc, L):
    p = pg(doc, 199)
    # 24: izoh ramka ichiga; chap ramka chizig'i tiklanadi
    white(p, (29.0, 120.8, 252.0, 133.2))
    put(p, 57.6, 129.8, 'bromli suv rangsizlanadi — C=C ni aniqlash', 'r10', 11.0, GREY)
    y = 117.0
    while y < 137.0:
        p.draw_line((43.0, y), (43.0, min(y + 3.0, 137.0)), color=CYAN, width=0.6, overlay=True)
        y += 5.0
    # 25: "(n−1) H2O" — "umumiy" bilan ustma-ust tushmasin
    white(p, (402.0, 613.0, 476.0, 628.5))
    white(p, (440.0, 629.0, 462.0, 641.5))
    x = put(p, 398.0, 623.7, '+', 'r', 11.5) + 3.8
    x2 = chem(p, x, 623.7, '(~n~|−|1)|H_{2}O', 11.5)
    k = x + chem_w('(~n~|−|1)|', 11.5)
    label(p, (k + x2) / 2, 638.5, 'suv')


# ------------------------------------------------------------------ 201
def p201(doc, L):
    p = pg(doc, 201)
    # 26: HO–CH2–CH2–OH + 4[O] -> HOOC–COOH + 2H2O
    Y0, Y1 = 537.5, 579.5
    white(p, (100.0, Y0, 472.5, Y1))
    clip_move(doc, L, 201, (112.0, Y0, 243.0, Y1), -54.0)
    s = '4|[O]'
    tw = chem_w(s, 12.0)
    cx = 219.5
    box(p, (cx - tw / 2 - 3.3, 547.0, cx + tw / 2 + 3.3, 564.5), LILAC_BOX)
    chem(p, cx - tw / 2, 560.3, s, 12.0)
    label(p, cx, 575.6, 'oksidlovchi')
    clip_move(doc, L, 201, (299.0, Y0, 470.5, Y1), -52.0)
    x = put(p, 420.4, 560.3, '+', 'r', 11.5) + 3.0
    x2 = chem(p, x, 560.3, '2|H_{2}O', 11.5)
    label(p, (x + x2) / 2 + 3, 575.2, 'suv')
    # 27: "t°" sharti olib tashlanadi; kesib o'tgan punktir chiziq ham
    white(p, (288.0, 586.0, 300.5, 598.2))
    white(p, (479.75, 584.0, 480.85, 628.0))


# ------------------------------------------------------------------ 202
def p202(doc, L):
    p = pg(doc, 202)
    # 31
    white(p, (68.0, 406.5, 440.0, 421.5))
    x = put(p, 71.8, 418.1, 'KMnO', 'r10', 11.0, GREY)
    x = put(p, x, 419.7, '4', 'r10', 9.9, GREY)
    x += font('r10').text_length(' ', fontsize=11.0)
    s = 'rangsizlanadi — permanganatometriyada KMnO'
    x = put(p, x, 418.1, s, 'r10', 11.0, GREY)
    x = put(p, x, 419.7, '4', 'r10', 9.9, GREY)
    put(p, x, 418.1, ' eritmasi titrini aniqlash uchun', 'r10', 11.0, GREY)
    # 28, 29: neylon-6,6 — 2n H2O, punktir chiziqsiz
    white(p, (317.8, 437.0, 537.6, 463.8))
    s = '(¬OC¬(CH_{2})_{4}¬CO¬NH¬(CH_{2})_{6}¬NH¬)_{~n~}|+|2~n~|H_{2}O'
    size = 9.67
    x0 = 319.5
    while x0 + chem_w(s, size) > 536.0:
        size -= 0.05
    chem(p, x0, 447.2, s, size)
    head = chem_w('(¬OC¬(CH_{2})_{4}¬CO¬NH¬(CH_{2})_{6}¬NH¬)_{~n~}', size)
    label(p, x0 + head / 2, 459.2, 'neylon-6,6', 8.9)
    w_water = chem_w('H_{2}O', size)
    end = x0 + chem_w(s, size)
    label(p, end - w_water / 2 - 1.5, 458.4, 'suv', 8.9)
    # kesib o'tgan punktir chiziqning qator ustidagi qoldig'i
    white(p, (460.0, 426.5, 461.5, 437.2))
    # 30
    white(p, (79.0, 624.9, 543.0, 638.6))
    white(p, (68.0, 638.6, 543.0, 652.8))
    ws1 = words('Bir asosli benzoy qatorining umumiy formulasi:') + [[('C_{~n~}H_{2~n~–8}O_{2}', 't')]] \
        + words('(~n~||≥||7) yoki')
    justified(p, 80.0, 539.2, 635.8, ws1)
    ws2 = [[('C_{~n~}H_{2~n~–7}¬COOH', 'r')]] + words('(~n~||≥||6). Eng oddiy vakili —') \
        + [[('benzoy', 't')], [('kislota', 't')], [('C_{6}H_{5}¬COOH.', 'r')]]
    justified(p, 71.8, 539.2, 649.2, ws2, justify=False)


def apply(doc, L):
    global _L
    _L = L
    L.orig(doc, 0)
    for f in (p183, p187, p188, p189, p190, p191, p192, p193, p194, p195, p196, p197, p198,
              p199, p201, p202):
        f(doc, L)
