"""r08: 2-qism, 268-283-betlar (bet = sahifa indeksi + 143). XXI bob oxiri va XXII bob.

- 268, 271: 21.2 / 21.3 sarlavhalarining tushib qolgan ikkinchi qatori.
- 269-273: PVAc, oksikislota / neylon / fenolformaldegid tenglamalari, matn tuzatishlari.
- 273-276: takror misollar jadvali olib tashlandi, "Eslatma" (qoralama izohi) o'chirildi,
  bo'shagan joyga mazmun yuqoriga surildi (274 <- 275 dan 2 qator, 275 <- 276 dan sarlavha + 3 qator).
- 278-283: indekslar, o'nli vergul, o‘ belgisi, matn tuzatishlari.
"""
import re
import pymupdf

LMD = '/usr/share/texmf/fonts/opentype/public/lm/'
MATH = '/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf'
FF = {'r': LMD + 'lmroman10-regular.otf', 'b': LMD + 'lmroman10-bold.otf', 'm': MATH}
FONT = {k: pymupdf.Font(fontfile=v) for k, v in FF.items()}

INK = (0x1c / 255, 0x1c / 255, 0x28 / 255)
TEAL = (0x11 / 255, 0x89 / 255, 0x8c / 255)
LAB = (0x0b / 255, 0x74 / 255, 0x80 / 255)
GREY = (0x7a / 255, 0x7a / 255, 0x8c / 255)
PLUS = (0.48, 0.48, 0.50)
COND = (1 / 3, 1 / 3, 1 / 3)
BLACK = (0, 0, 0)
WHITE = (1, 1, 1)
BOXT = (0.804, 0.937, 0.953)
BOXP = (1.0, 0.851, 0.863)
CFILL = (1.0, 0.914, 0.816)
CRED = (0.753, 0.223, 0.169)
OVER = (0.71, 0.906, 0.914)
CYAN = (0.0, 0.8, 1.0)
YEL = (1.0, 1.0, 0.4)
WINE = (0.5, 0.0, 0.125)


def _pieces(s, font):
    """split a string by the font that really has each glyph"""
    out = []
    for ch in s:
        f = font if FONT[font].has_glyph(ord(ch)) else 'm'
        if out and out[-1][0] == f:
            out[-1][1] += ch
        else:
            out.append([f, ch])
    return out


def rich(page, x, y, s, size=11.0, color=INK, font='r', sub=0.745, drop=0.265, bold=TEAL, draw=True):
    """markup: *bold teal*, _{subscript}, ^{superscript}. returns end x."""
    on = False
    for tok in re.split(r'(\*|_\{[^}]*\}|\^\{[^}]*\})', s):
        if not tok:
            continue
        if tok == '*':
            on = not on
            continue
        sz, dy, t = size, 0.0, tok
        if tok[:2] == '_{':
            sz, dy, t = size * sub, size * drop, tok[2:-1]
        elif tok[:2] == '^{':
            sz, dy, t = size * sub, -size * 0.36, tok[2:-1]
        f0 = 'b' if on else font
        for f, part in _pieces(t, f0):
            if draw:
                page.insert_text((x, y + dy), part, fontname='r08' + f, fontfile=FF[f], fontsize=sz,
                                 color=bold if on else color, overlay=True)
            x += FONT[f].text_length(part, fontsize=sz)
    return x


def width(s, size, font='r', sub=0.745):
    return rich(None, 0, 0, s, size=size, font=font, sub=sub, draw=False)


def crich(page, cx, y, s, **kw):
    w = width(s, kw.get('size', 11.0), kw.get('font', 'r'), kw.get('sub', 0.745))
    return rich(page, cx - w / 2, y, s, **kw)


def fill(page, rect, color=WHITE):
    page.draw_rect(pymupdf.Rect(rect), color=None, fill=color, width=0, overlay=True)


def rbox(page, rect, color, r=4.5):
    q = pymupdf.Rect(rect)
    page.draw_rect(q, color=None, fill=color, width=0, radius=r / min(q.width, q.height), overlay=True)


def circle(page, x, base, s, size=9.92):
    """orange dotted circle around `s`, text starting at x+2.6; returns right edge"""
    w = width(s, size) + 5.6
    q = pymupdf.Rect(x, base - 10.7, x + w, base + 4.0)
    page.draw_rect(q, color=CRED, fill=CFILL, width=0.85, radius=0.42, dashes='[0.9 1.0] 0', overlay=True)
    rich(page, x + 2.8, base, s, size=size)
    return q.x1


def label(page, cx, y, s, over_y):
    w = width(s, 7.75, 'b')
    fill(page, (cx - w / 2, over_y, cx + w / 2, over_y + 0.75), OVER)
    crich(page, cx, y, s, size=7.75, color=LAB, font='b')


def arrow(page, x0, x1, base, cond):
    fill(page, (x0, base - 0.0 + 3.05, x1 - 3.5, base + 3.8), (0.2, 0.2, 0.2))
    page.draw_polyline([(x1 - 5.5, base), (x1, base + 3.1), (x1 - 5.5, base + 6.2), (x1 - 5.5, base)],
                       color=None, fill=(0.2, 0.2, 0.2), width=0, closePath=True, overlay=True)
    crich(page, (x0 + x1) / 2 - 2, base - 1.5, cond, size=9.3, color=COND)


def badge(page, cx, cy, num, title, tx):
    """numbered section heading (wine circle + yellow label)"""
    base = cy + 4.3
    end = tx + width(title, 12.91, 'b')
    rbox(page, (tx - 8.0, cy - 10.8, end + 8.0, cy + 10.9), YEL, 4.5)
    page.draw_circle((cx, cy), 11.75, color=None, fill=WINE, width=0, overlay=True)
    crich(page, cx, base, num, size=12.91, color=WHITE, font='b')
    rich(page, tx, base, title, size=12.91, font='b')


def chars(page):
    for b in page.get_text('rawdict')['blocks']:
        for ln in b.get('lines', []):
            for s in ln['spans']:
                for c in s['chars']:
                    yield c, s


def span_x(page, needle, y):
    """x of the first char of `needle` on the baseline y"""
    for b in page.get_text('rawdict')['blocks']:
        for ln in b.get('lines', []):
            for s in ln['spans']:
                t = ''.join(c['c'] for c in s['chars'])
                if abs(s['origin'][1] - y) < 1 and needle in t:
                    return s['chars'][t.index(needle)]['origin'][0]
    raise ValueError('%r not found at y=%s on page %d' % (needle, y, page.number))


# ---------------------------------------------------------------- 268 .. 272

def p268(doc, L):
    # n1: sarlavhaning ikkinchi qatori
    crich(doc[268 - 143], 307.0, 334.0, 'polikondensatsiya', size=30.82, color=BLACK, font='b')


def p269(doc, L):
    # n2: PVA -> PVAc
    p = doc[269 - 143]
    hits = [r for r in p.search_for('polivinilatsetat (PVA)')]
    if not hits:
        raise ValueError('PVA label not found')
    r = hits[0]
    cx, base = (r.x0 + r.x1) / 2, None
    for c, s in chars(p):
        if pymupdf.Rect(s['bbox']).intersects(r) and c['c'] == 'P':
            base = c['origin'][1]
            break
    fill(p, (r.x0 - 3, base - 10.2, r.x1 + 3, base + 2.4))
    label(p, cx, base, 'polivinilatsetat (PVAc)', base - 8.6)


def p270(doc, L):
    p = doc[270 - 143]
    # n3 (+ n4 uslubida): oksikislota tenglamasi
    fill(p, (60.5, 197.0, 552.0, 248.0))
    y = 223.05
    x = 72.3
    w_in = width('n ', 9.92) + width('H', 9.92) + 5.6 + 1 + width('O–R–CO', 9.92) + 1 + width('OH', 9.92) + 5.6
    rbox(p, (x - 3.8, y - 11.6, x + w_in + 3.8, y + 5.4), BOXT)
    cx = x + w_in / 2
    x = rich(p, x, y, 'n ', size=9.92)
    x = circle(p, x, y, 'H') + 1
    x = rich(p, x, y, 'O–R–CO', size=9.92) + 1
    x = circle(p, x, y, 'OH')
    label(p, cx, y + 17, 'oksikislota', y + 8.45)
    a0 = x + 16
    arrow(p, a0, a0 + 56, y, 't°')
    x = a0 + 66
    w = width('H–[O–R–CO]n–OH', 9.92)
    rich(p, x, y, 'H–[O–R–CO]n–OH', size=9.92)
    label(p, x + w / 2, y + 17, 'poliefir', y + 8.45)
    x += w + 3
    x = rich(p, x, y + 6.2, '+ ', size=9.92, color=PLUS) + 2
    w = width('(n–1)H_{2}O', 9.92, sub=0.833)
    rich(p, x, y, '(n–1)H_{2}O', size=9.92, sub=0.833, drop=0.276)
    label(p, x + w / 2, y + 17, 'suv', y + 8.45)

    # n4: neylon-6,6 -- suv bitta H va OH dan hosil bo'ladi
    fill(p, (62.0, 314.0, 363.0, 353.0))
    y = 328.36
    kw = dict(size=9.92, sub=0.833, drop=0.276)
    s1 = 'n H_{2}N–(CH_{2})_{6}–NH'
    x0 = 70.3
    x = x0 + width(s1, 9.92, sub=0.833)
    end1 = x + 1.2 + width('H', 9.92) + 5.6
    rbox(p, (x0 - 2.8, y - 11.6, end1 + 2.4, y + 5.4), BOXT)
    rich(p, x0, y, s1, **kw)
    circle(p, x + 1.2, y, 'H')
    label(p, (x0 + end1) / 2, y + 20.85, 'geksametilendiamin', y + 12.4)
    x = end1 + 4.6
    rich(p, x, y + 7.7, '+', size=9.92, color=PLUS)
    b0 = x + 9.6
    x = b0 + 3.2
    s2 = 'OC–(CH_{2})_{4}–COOH'
    tot = width('n ', 9.92) + width('HO', 9.92) + 5.6 + 1 + width(s2, 9.92, sub=0.833)
    rbox(p, (b0, y - 11.6, x + tot + 3.0, y + 5.4), BOXP)
    x = rich(p, x, y, 'n ', size=9.92)
    x = circle(p, x, y, 'HO') + 1
    x = rich(p, x, y, s2, **kw)
    label(p, (b0 + x + 3) / 2, y + 20.85, 'adipin kislota', y + 12.4)
    arrow(p, x + 6.0, 361.8, y, 't°, –2nH_{2}O')


def p271(doc, L):
    p = doc[271 - 143]
    # n9 + n5: fenolformaldegid
    fill(p, (45.5, 95.6, 539.5, 153.6))
    y = 111.2
    x = 58.0
    frag = '–C_{6}H_{3}(OH)–'
    kw = dict(size=9.92, sub=0.833, drop=0.276)
    cw = width('H', 9.92) + 5.6
    w_in = width('n ', 9.92) + 2 * cw + width(frag, 9.92, sub=0.833) + 2
    rbox(p, (x - 3.8, y - 11.6, x + w_in + 3.8, y + 5.4), BOXT)
    cx = x + w_in / 2
    x = rich(p, x, y, 'n ', size=9.92)
    x = circle(p, x, y, 'H') + 1
    x = rich(p, x, y, frag, **kw) + 1
    x = circle(p, x, y, 'H')
    label(p, cx, y + 20.0, 'fenol', y + 11.8)
    x = x + 7.0
    rich(p, x, y + 7.0, '+', size=9.92, color=PLUS)
    b0 = x + 11.0
    x = b0 + 3.8
    w_in = width('n CH_{2}', 9.92, sub=0.833) + 1 + width('O', 9.92) + 5.6
    rbox(p, (b0, y - 11.6, x + w_in + 3.0, y + 5.4), BOXP)
    cx = x + w_in / 2
    x = rich(p, x, y, 'n CH_{2}', **kw) + 1
    x = circle(p, x, y, 'O')
    label(p, cx, y + 20.0, 'formaldegid', y + 11.8)
    a0 = x + 8.0
    arrow(p, a0, a0 + 78, y, 'H^{+} yoki OH^{−}, t°')
    x = a0 + 82
    s = '[–C_{6}H_{3}(OH)–CH_{2}–]n'
    w = width(s, 9.92, sub=0.833)
    rich(p, x, y, s, **kw)
    label(p, x + w / 2, y + 20.0, 'fenolformaldegid smola', y + 11.8)
    x += w + 3
    x = rich(p, x, y + 7.0, '+ ', size=9.92, color=PLUS)
    w = width('nH_{2}O', 9.92, sub=0.833)
    rich(p, x, y, 'nH_{2}O', **kw)
    label(p, x + w / 2, y + 20.0, 'suv', y + 11.8)
    cap = ('novolak (kislotali) + urotropin yoki rezol (ishqoriy), t° → '
           'bakelit (to‘rsimon): elektr detallar')
    assert 55.67 + width(cap, 10.33) < 538, width(cap, 10.33)
    rich(p, 55.67, 147.61, cap, size=10.33, color=GREY)

    # n6: sarlavhaning ikkinchi qatori
    crich(p, 292.9, 428.8, 'va tolalar', size=30.82, color=BLACK, font='b')

    # n7 + n8: kauchuk ta'rifi
    fill(p, (68.3, 508.6, 552.0, 529.3))
    fill(p, (50.0, 529.3, 552.0, 564.0))
    kw = dict(size=11.36, sub=0.727, drop=0.266)
    lines = [(70.16, 520.41, '*Kauchuklar* — *elastik* polimerlar, mexanik ta’sirdan keyin dastlabki shaklini tiklaydi.'),
             (54.28, 538.66, 'Tabiiy kauchuk — *poliizopren* [–CH_{2}–C(CH_{3})=CH–CH_{2}–]n (*cis-1,4-poliizopren*;'),
             (54.28, 557.4, 'geveya daraxti sutidan lateks; n ≈ 1000–3000).')]
    for x, yy, s in lines:
        assert x + width(s, 11.36, sub=0.727) < 549, s
        rich(p, x, yy, s, **kw)


def p272(doc, L):
    # n10
    p = doc[272 - 143]
    fill(p, (66.0, 596.6, 552.0, 630.5))
    for yy, s in ((607.31, 'shu shaklni saqlovchi materiallar. Tarkibi: *polimer* (bog‘lovchi), *to‘ldiruvchi*,'),
                  (626.08, '*plastifikator*, *bo‘yoq*, *stabilizator*.')):
        assert 68.29 + width(s, 11.36) < 546, s
        rich(p, 68.29, yy, s, size=11.36)


def p273(doc, L):
    p = doc[273 - 143]
    # n11
    fill(p, (68.0, 324.5, 546.0, 340.6))
    fill(p, (50.0, 340.6, 546.0, 376.0))
    lines = [(70.17, 335.61, 'Tola hosil qilish: polimer *eritmasi yoki suyuqlanmasi filyera* (teshikchali'),
             (54.28, 354.14, 'qalpoqcha) orqali *bosim ostida* o‘tkaziladi, so‘ng cho‘ziladi — makromolekulalar'),
             (54.28, 371.9, '*tola o‘qi bo‘ylab* yo‘naladi, mustahkamlik oshadi.')]
    for x, yy, s in lines:
        assert x + width(s, 11.36) < 536, (s, x + width(s, 11.36))
        rich(p, x, yy, s, size=11.36)
    # n12 + n13
    fill(p, (50.0, 532.5, 552.0, 569.5))
    for yy, s in ((544.28, 'va *yuqori elastik* holatda. *Aniq suyuqlanish harorati* yo‘q — yumshash oralig‘i;'),
                  (562.6, '*shishalanish harorati* T_{g} va oqish harorati T_{o} bor.')):
        assert 54.28 + width(s, 11.36) < 540, (s, 54.28 + width(s, 11.36))
        rich(p, 54.28, yy, s, size=11.36, sub=0.727, drop=0.2)
    # n14: formulalar qoladi, takror misollar 274-betdan olib tashlandi
    fill(p, (316.0, 723.6, 420.0, 741.8), (0.867, 0.941, 0.949))
    rich(p, 318.19, 733.15, 'n ni topish', size=10.85, font='b')
    p.draw_line((54.1, 766.4), (530.6, 766.4), color=CYAN, width=0.775, dashes='[2.27 1.65] 0', overlay=True)


# ---------------------------------------------------------------- 274 .. 276

def mover(doc, L, dst):
    page = doc[dst - 143]

    def paste(src_page, y0, y1, dy, dx=0.0, x0=40.0, x1=562.0):
        r = pymupdf.Rect(x0, y0, x1, y1)
        page.show_pdf_page(r + (dx, dy, dx, dy), L.orig(doc, src_page - 143), src_page - 143, clip=r,
                           overlay=True)
    fill(page, (28.0, 56.0, 570.0, 776.0))
    return page, paste


def p274(doc, L):
    p, paste = mover(doc, L, 274)
    d1, d2, d3 = -123.5, -123.5, -110.5
    paste(274, 185.0, 300.0, d1)            # ikki band
    paste(274, 305.0, 553.0, d2)            # "Har bir polimer uchun n" jadvali
    paste(274, 590.0, 745.5, d3)            # 7-bo'lim matni
    paste(275, 60.0, 95.0, 740.13 + d3 + 18.2 - 71.3, dx=14.18, x0=50.0, x1=530.0)
    # n16: bitta doira, sarlavha oldida bo'sh joy
    badge(p, 80.0, 577.37 + d3 - 4.3, '7', 'Ishlatilishi va ekologiya', 107.15)
    # n15
    y1, y2 = 239.28 + d1, 257.81 + d1
    src = L.orig(doc, 274 - 143)[274 - 143]
    x = span_x(src, 'monomer nazariy', 239.28)
    fill(p, (x - 0.5, y1 - 10.5, 552.0, y1 + 4.0))
    fill(p, (66.0, y2 - 11.0, 552.0, y2 + 4.5))
    s1 = 'sarflanadigan monomer massasi ='
    assert x + width(s1, 11.36) < 548, x + width(s1, 11.36)
    rich(p, x, y1, s1, size=11.36)
    rich(p, 68.29, y2, 'm(polimer) ÷ η (polimerlanishda monomerning nazariy massasi = polimer massasi).',
         size=11.36)


def p275(doc, L):
    p, paste = mover(doc, L, 275)
    paste(275, 127.0, 317.5, -63.5)                       # raqam jadvali
    # n17
    badge(p, 66.0, 278.0, '8', 'Asosiy polimerlar nomi va formulalari', 93.15)
    paste(275, 402.0, 731.0, -103.5)                      # sintetik polimerlar
    paste(276, 58.0, 171.9, 578.0, dx=-14.18, x0=60.0, x1=560.0)   # polikondensatlanish: 3 qator


def p276(doc, L):
    p, paste = mover(doc, L, 276)
    paste(276, 84.6, 106.8, -21.0)                        # jadval boshi takrorlanadi
    d = -85.9
    paste(276, 171.7, 279.4, d)                           # Fenolformaldegid .. Poliuretan
    d3 = -69.5
    paste(276, 298.6, 772.0, d3)                          # qolgan jadvallar
    dash = dict(color=CYAN, width=0.569, dashes='[3.41 3.41] 0', overlay=True)
    p.draw_line((68.4, 279.6 + d), (544.9, 279.6 + d), **dash)

    def formula(x, y, s, **kw):
        return rich(p, x, y, s, size=12.45, color=BLACK, sub=0.731, drop=0.15, **kw)

    n = '\U0001D45B'
    # n19: poliuretan
    y = 273.21 + d
    fill(p, (70.0, y - 12.0, 543.0, y + 5.0))
    rich(p, 75.54, y, 'Poliuretan (poliqo‘shilish)', size=12.45, color=BLACK)
    formula(251.93, y - 1.0, '[–O–R–O–CO–NH–R′–NH–CO–]_{%s}' % n)
    # n20: epoksid halqa chizmasi
    base = 279.6 + d + 25.0
    rich(p, 75.54, base, 'Epoksid smola', size=12.45, color=BLACK)
    x = formula(251.93, base, '–CH_{2}–')
    c1 = x + 4.5                                          # CH dagi C markazi
    x = formula(x, base, 'CH')
    b0 = x + 2.0
    b1 = b0 + 17.0
    p.draw_line((b0, base - 4.2), (b1, base - 4.2), color=BLACK, width=0.65, overlay=True)
    c2 = b1 + 2.0 + 4.5
    x = formula(b1 + 2.0, base, 'CH_{2}')
    ox = (c1 + c2) / 2
    wo = width('O', 12.45)
    oy = base - 15.0
    formula(ox - wo / 2, oy, 'O')
    p.draw_line((c1 + 1.0, base - 10.0), (ox - wo / 2 - 0.8, oy - 1.2), color=BLACK, width=0.65, overlay=True)
    p.draw_line((c2 - 1.0, base - 10.0), (ox + wo / 2 + 0.8, oy - 1.2), color=BLACK, width=0.65, overlay=True)
    formula(x + 9.0, base, '(epoksid halqa)')

    # n21: pektin
    y = 534.76 + d3
    fill(p, (250.0, y - 10.5, 360.0, y + 4.6))
    formula(252.1, y, '(C_{6}H_{8}O_{6})_{%s}' % n)
    # n22: "baza" -> "azot asosi"
    for y, sugar in ((469.91 + d3, 'dezoksiriboza'), (491.53 + d3, 'riboza')):
        fill(p, (250.0, y - 10.8, 544.0, y + 4.8))
        s = '[–O–P(O)(OH)–O–CH_{2}–%s(azot asosi)–]_{%s}' % (sugar, n)
        assert 252.1 + width(s, 12.45, sub=0.731) < 545, s
        formula(252.1, y, s)


# ---------------------------------------------------------------- 278 .. 283

def p278(doc, L):
    # n23: C3H6, C4H8, C5H10
    p = doc[278 - 143]
    for cx, y, old, new in ((371.72, 544.72, 'C3H6', 'C_{3}H_{6}'), (378.4, 578.47, 'C4H8', 'C_{4}H_{8}'),
                            (374.23, 612.22, 'C5H10', 'C_{5}H_{10}')):
        hit = [r for r in p.search_for(old)]
        if not hit:
            raise ValueError(old)
        cx = (hit[0].x0 + hit[0].x1) / 2
        fill(p, (hit[0].x0 - 1.5, y - 8.2, hit[0].x1 + 1.5, y + 3.0))
        crich(p, cx, y, new, size=10.03, color=LAB, font='b', sub=0.75, drop=0.2, bold=LAB)


def replace_char(page, c, s, new, bg=None):
    """paint over one glyph and draw `new` at the same origin"""
    ox, oy = c['origin']
    size = s['size']
    bold = 'Bold' in s['font']
    font = 'b' if bold else 'r'
    if bg is None:
        pm = page.get_pixmap(dpi=144, clip=pymupdf.Rect(ox, oy - size * 0.95, ox + 2, oy - size * 0.85))
        bg = tuple(v / 255 for v in pm.pixel(1, 0)[:3])
    if c['c'] == "'":
        fill(page, (ox + 0.15, oy - size * 0.80, c['bbox'][2] - 0.1, oy - size * 0.32), bg)
    else:                                   # decimal point
        fill(page, (ox + 0.25, oy - size * 0.17, c['bbox'][2] - 0.25, oy + size * 0.06), bg)
    col = s['color']
    col = ((col >> 16 & 255) / 255, (col >> 8 & 255) / 255, (col & 255) / 255)
    page.insert_text((ox, oy), new, fontname='r08' + font, fontfile=FF[font], fontsize=size,
                     color=col, overlay=True)


def apostrophes(doc, L):
    # n24: o' g' -> o‘ g‘
    skip = {281: (575.32, 629.32)}          # bu qatorlar butunlay qayta teriladi
    total = 0
    for bet in (278, 280, 281, 282, 283):
        pno = bet - 143
        src = L.orig(doc, pno)[pno]
        prev = ''
        todo = []
        for c, s in chars(src):
            if c['c'] == "'" and not any(abs(c['origin'][1] - y) < 1 for y in skip.get(bet, ())):
                if prev.lower() not in ('o', 'g'):
                    raise ValueError('unexpected apostrophe after %r on %d' % (prev, bet))
                todo.append((c, s))
            prev = c['c']
        for c, s in todo:
            replace_char(doc[pno], c, s, '‘')
        total += len(todo)
    return total


def p280(doc, L):
    p = doc[280 - 143]
    src = L.orig(doc, 280 - 143)[280 - 143]
    # n25: o'nli vergul
    done = 0
    prev = []
    for c, s in chars(src):
        prev.append((c, s))
        if len(prev) >= 3 and prev[-2][0]['c'] == '.' and prev[-3][0]['c'].isdigit() and c['c'].isdigit():
            replace_char(p, prev[-2][0], prev[-2][1], ',')
            done += 1
    if done != 2:
        raise ValueError('expected 2 decimal points, got %d' % done)
    # n26
    fill(p, (100.0, 177.0, 280.0, 190.5))
    crich(p, (113.13 + 263.3) / 2, 186.07, 'bromalken (dibromalkan − HBr)', size=11.03, color=BLACK)


def p281(doc, L):
    p = doc[281 - 143]
    kw = dict(size=11.03, color=BLACK, sub=0.751, drop=0.209)
    # n27
    fill(p, (50.0, 565.0, 522.0, 579.2))
    rich(p, 53.54, 575.32, 'Birikmadagi O atomlari o‘zining kislorodi hisobiga yonishda qatnashadi, '
         'shuning uchun O_{2} soni', **kw)
    # n28
    fill(p, (50.0, 619.0, 510.0, 634.0))
    rich(p, 53.54, 629.32, 'Azot N_{2} gazi ko‘rinishida ajraladi. Kasrlardan qutulish uchun tenglama '
         '4 ga ko‘paytiriladi.', **kw)


def apply(doc, L):
    p268(doc, L)
    p269(doc, L)
    p270(doc, L)
    p271(doc, L)
    p272(doc, L)
    p273(doc, L)
    p274(doc, L)
    p275(doc, L)
    p276(doc, L)
    p278(doc, L)
    apostrophes(doc, L)
    p280(doc, L)
    p281(doc, L)
