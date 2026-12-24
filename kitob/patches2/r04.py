"""r04: kitob (2-qism) 203-216 betlari tuzatishlari.  Sahifa indeksi = bet - 143."""
import math
import pymupdf

W = (1, 1, 1)
CYAN = (0.0, 0.8, 1.0)
GRAY = (0.557, 0.557, 0.557)
TEAL = (0.075, 0.561, 0.580)
TEAL2 = (0.082, 0.627, 0.639)
MAROON = (0.482, 0.051, 0.165)
BLACK = (0, 0, 0)

BG_C = (0.812, 0.937, 0.937)     # kulrang-ko'k (chap reagent)
BG_P = (0.910, 0.851, 0.945)     # binafsha (o'ng reagent)
BG_Y = (1.0, 1.0, 0.4)           # sariq (ajraladigan guruh)
HEAD = (0.706, 0.910, 0.910)     # jadval sarlavhasi

MATH = '/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf'


def apply(doc, L):
    fonts = {'r12': 'lmroman12-regular.otf', 'r10': 'lmroman10-regular.otf',
             'b12': 'lmroman12-bold.otf', 'b10': 'lmroman10-bold.otf',
             'i12': 'lmroman12-italic.otf', 'r9': 'lmroman9-regular.otf',
             'r8': 'lmroman8-regular.otf'}
    paths = {k: L.FILES[v] for k, v in fonts.items()}
    paths['m'] = MATH
    objs = {k: pymupdf.Font(fontfile=v) for k, v in paths.items()}

    def page_of(bet):
        return doc[bet - 143]

    def put(page, x, y, s, font='r12', size=12, color=BLACK):
        page.insert_text((x, y), s, fontname='Q' + font, fontfile=paths[font],
                         fontsize=size, color=color, overlay=True)
        return x + objs[font].text_length(s, size)

    def tl(s, font='r12', size=12):
        return objs[font].text_length(s, size)

    def rich(page, x, y, s, size=12, color=BLACK, font='r12', draw=True, sub='r10', ratio=0.9):
        """_{..} indeks, ^{..} daraja, '–' bog' (ikki yonida ingichka oraliq), '~' ingichka oraliq"""
        i = 0
        buf = ''

        def flush(x):
            nonlocal buf
            if buf:
                if draw:
                    put(page, x, y, buf, font, size, color)
                x += tl(buf, font, size)
                buf = ''
            return x

        while i < len(s):
            c = s[i]
            if c in '_^' and i + 1 < len(s) and s[i + 1] == '{':
                x = flush(x)
                j = s.index('}', i)
                t = s[i + 2:j]
                ss = size * ratio
                dy = size * 0.15 if c == '_' else -size * 0.36
                if draw:
                    put(page, x, y + dy, t, sub, ss, color)
                x += tl(t, sub, ss) + size * 0.04
                i = j + 1
                continue
            if c == '–':
                x = flush(x)
                x += size * 0.13
                if draw:
                    put(page, x, y, '–', font, size, color)
                x += tl('–', font, size) + size * 0.13
                i += 1
                continue
            if c == '~':
                x = flush(x)
                x += size * 0.167
                i += 1
                continue
            buf += c
            i += 1
        return flush(x)

    def width(s, size=12, font='r12', ratio=0.9):
        return rich(None, 0, 0, s, size, font=font, draw=False, ratio=ratio)

    def box(page, r, fill, dashed=False):
        r = pymupdf.Rect(r)
        rad = min(0.5, 2.6 / min(r.width, r.height))
        if dashed:
            page.draw_rect(r, color=(0.7, 0, 0), fill=fill, width=0.9,
                           dashes='[0.9 2] 0', radius=rad, overlay=True)
        else:
            page.draw_rect(r, color=None, fill=fill, width=0, radius=rad, overlay=True)

    def term(page, x, y, parts, size=12):
        """parts: (matn, fon | None).  Qaytaradi: (x_chap, x_oxiri)"""
        x0 = x
        for k, (s, bg) in enumerate(parts):
            w = width(s, size)
            if bg is None:
                x = rich(page, x, y, s, size)
                continue
            if bg == BG_Y:
                if k:
                    x += 0.5
                box(page, (x, y - 10.4, x + w + 4, y + 2.4), BG_Y, True)
                rich(page, x + 2, y, s, size)
                x += w + 4.5
            else:
                box(page, (x, y - 11.2, x + w + 5, y + 5.0), bg)
                rich(page, x + 2.5, y, s, size)
                x += w + 5
        return x0, x

    def label(page, x0, x1, y, s, size=11, color=GRAY, font='r10'):
        put(page, (x0 + x1) / 2 - tl(s, font, size) / 2, y, s, font, size, color)

    def clipmove(page, pno, clip, dx, dy=0):
        c = pymupdf.Rect(clip)
        page.show_pdf_page(c + (dx, dy, dx, dy), L.orig(doc, 0), pno, clip=c, overlay=True)

    def fix_bond(page, x0, raised, dsize, bg=None):
        """yuqoriga ko'tarilib qolgan '–' ni satr o'rtasiga tushiradi"""
        size = dsize / 0.9
        L.cover(page, (x0 - 0.2, raised - 4.4, x0 + 5.6, raised - 1.2), bg or W)
        put(page, x0 - 0.2, raised + size * 0.36, '–', 'r12', size)

    def nodot(page, x, y):
        L.cover(page, (x - 0.4, y - 0.4, x + 5.2, y + 5.3), W)

    def dline(page, p1, p2, width=0.6, dashes='[3 2] 0'):
        page.draw_line(p1, p2, color=CYAN, width=width, dashes=dashes, overlay=True)

    # ------------------------------------------------------------- struktura yordamchilari
    def ring_clear(page, cx, cy, r):
        # eski punktir aylana yangisi bilan qo'shilib tutash chiziqqa aylanmasligi uchun
        page.draw_circle((cx, cy), r + 0.05, color=W, width=0.8, overlay=True)

    def circle(page, cx, cy, sp='2'):
        ring_clear(page, cx, cy, 12.95)
        page.draw_circle((cx, cy), 12.95, color=CYAN, fill=(0.867, 0.945, 0.949),
                         width=0.6, dashes='[2 1.5] 0', overlay=True)
        put(page, cx - 3.4, cy - 1.2, 'C', 'b12', 8.4)
        x = put(page, cx - 5.4, cy + 5.8, 'sp', 'b10', 7.0, TEAL2)
        put(page, x, cy + 3.2, sp, 'r8', 4.9, TEAL2)

    def ch_bond(page, c, ang, dist, lab_at, sup, k=1.0, r=12.95, hsize=9.1, lsize=7.7):
        """C doirasidan (markaz c) ang gradus yo'nalishda H ga bog' + yorliq"""
        ux, uy = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
        hx, hy = c[0] + dist * ux, c[1] + dist * uy
        gap = 5.2 * k
        page.draw_line((c[0] + r * ux, c[1] + r * uy), (hx - gap * ux, hy - gap * uy),
                       color=BLACK, width=0.9, overlay=True)
        put(page, hx - tl('H', 'r12', hsize) / 2, hy + hsize * 0.35, 'H', 'r12', hsize)
        lx, ly = c[0] + lab_at * ux, c[1] + lab_at * uy
        w1 = tl('s–sp', 'b10', lsize)
        w = w1 + tl(sup, 'r8', lsize * 0.9)
        L.cover(page, (lx - w / 2 - 0.8, ly - 4.6 * k, lx + w / 2 + 0.8, ly + 4.4 * k), W)
        base = ly + 2.4 * k
        x = put(page, lx - w / 2, base, 's–sp', 'b10', lsize, MAROON)
        put(page, x, base - 2.7 * k, sup, 'r8', lsize * 0.9, MAROON)

    def bubble(page, cx, cy, fill, s):
        page.draw_circle((cx, cy), 9.45, color=None, fill=fill, width=0, overlay=True)
        put(page, cx - tl(s, 'r10', 9.85) / 2, cy + 3.3, s, 'r10', 9.85, W)

    # ================================================================== 203
    p = page_of(203)
    D = -16.0
    L.move(doc, 60, (44.0, 508.0, 537.0, 766.0), 0, D, bg=W)
    ring = {'T': (277.7, 612.3), 'RT': (327.9, 641.1), 'RB': (327.9, 698.7),
            'B': (277.7, 727.4), 'LB': (227.5, 698.7), 'LT': (227.5, 641.1)}
    for r in ((333.0, 618.0, 364.0, 637.5), (333.0, 702.0, 364.0, 722.0),
              (191.0, 702.0, 222.5, 722.0), (191.0, 618.0, 222.5, 637.5)):
        L.cover(p, (r[0], r[1] + D, r[2], r[3] + D), W)
    for k, (x, y) in ring.items():
        circle(p, x, y + D)
    for k, a in (('RT', 30), ('RB', -30), ('LB', 210), ('LT', 150)):
        ch_bond(p, (ring[k][0], ring[k][1] + D), a, 50.0, 30.0, '2')
    for x, y in ((256.5, 617.4), (319.7, 653.9), (256.5, 690.4)):    # halqa ichidagi mayda nuqtalar
        L.cover(p, (x - 1.3, y - 1.3, x + 1.3, y + 1.3), W)
    # nom: 204-bet boshidan shu yerga
    lab = pymupdf.Rect(281.0, 64.5, 401.0, 75.5)
    p.show_pdf_page(pymupdf.Rect(217.7, 753.2, 337.7, 764.2), L.orig(doc, 0), 61, clip=lab, overlay=True)

    # ================================================================== 204
    p = page_of(204)
    L.cover(p, (279.0, 63.5, 403.0, 76.5), W)
    ring = {'T': (261.4, 172.0), 'RT': (311.6, 200.8), 'RB': (311.6, 258.4),
            'B': (261.4, 287.1), 'LB': (211.2, 258.4), 'LT': (211.2, 200.8)}
    for r in ((316.0, 178.0, 348.0, 197.5), (316.0, 262.0, 348.0, 281.5),
              (175.0, 262.0, 206.5, 281.5), (175.0, 178.0, 206.5, 197.5),
              (214.0, 112.0, 249.6, 132.5), (234.0, 85.0, 262.5, 123.8)):
        L.cover(p, r, W)
    for k, (x, y) in ring.items():
        circle(p, x, y)
    circle(p, 261.4, 136.3, '3')
    for x, y in ((240.2, 193.1), (303.3, 229.5), (240.2, 265.9)):    # halqa ichidagi mayda nuqtalar
        L.cover(p, (x - 1.3, y - 1.3, x + 1.3, y + 1.3), W)
    for k, a in (('RT', 30), ('RB', -30), ('LB', 210), ('LT', 150)):
        ch_bond(p, ring[k], a, 50.0, 30.0, '2')
    ch_bond(p, (261.4, 136.3), 90, 50.0, 29.0, '3')
    ch_bond(p, (261.4, 136.3), 180, 56.0, 31.0, '3')

    # ---- oksidlanish darajalari
    teal_b, purple, orange = (0.078, 0.627, 0.639), (0.427, 0.247, 0.788), (0.941, 0.549, 0.0)
    for r in ((141.0, 404.5, 162.0, 425.2), (194.0, 411.8, 214.5, 432.5),
              (439.5, 404.3, 460.5, 425.0), (492.5, 411.5, 513.3, 432.2),
              (519.3, 379.3, 540.2, 400.0)):
        L.cover(p, r, W)
    L.cover(p, (115.0, 396.5, 150.0, 407.7), W)
    put(p, 116.6, 406.6, 'COOH', 'r12', 10.8)
    L.cover(p, (419.5, 396.0, 443.0, 410.2), W)
    x = put(p, 420.8, 405.2, 'CH', 'r12', 10.8)
    put(p, x, 407.8, '2', 'r10', 9.85)
    bubble(p, 162.5, 403.0, purple, '+3')
    bubble(p, 146.8, 427.5, teal_b, '0')
    bubble(p, 459.5, 367.0, purple, '+3')
    bubble(p, 453.5, 402.0, orange, '−2')
    bubble(p, 446.0, 427.0, teal_b, '0')
    # ---- 1-vakil izohi
    L.cover(p, (60.0, 552.5, 230.0, 564.5), W)
    s = 'halqa C: 0 (1 ta), −1 (5 ta); COOH: +3'
    put(p, 151.0 - tl(s, 'r10', 9.9) / 2, 561.1, s, 'r10', 9.9, GRAY)

    # ================================================================== 205
    p = page_of(205)
    # 5 koeffitsiyentlari (organik modda va mahsulot oldida)
    for x, y, sz in ((57.5, 113.4, 11.5), (273.8, 113.4, 11.5),
                     (48.8, 218.7, 10.86), (258.0, 218.7, 10.86),
                     (48.8, 310.5, 11.5), (276.3, 310.5, 11.5),
                     (48.6, 437.1, 10.97)):
        put(p, x, y, '5', 'r12', sz)
    L.cover(p, (55.0, 153.6, 347.0, 168.5), W)          # '5 mol toluol uchun ...'
    # etilbenzol: o'ng tomon
    L.cover(p, (314.5, 172.0, 537.0, 241.0), W)
    L.cover(p, (323.0, 240.5, 537.0, 255.0), W)
    L.cover(p, (288.0, 254.6, 306.0, 263.0), W)         # ortiqcha belgi qoldig'i
    sz = 10.86
    x = 316.5
    for t in ('+ 5~CO_{2}', None, ' + 6~K_{2}SO_{4}', ' + 12~MnSO_{4}', ' + 28~H_{2}O'):
        if t is None:
            x = put(p, x, 218.7, '↑', 'm', sz)
        else:
            x = rich(p, x, 218.7, t, sz)
    # o-ksilol: ftal kislota halqasi biroz o'ngga, o'ng tomon qayta
    L.cover(p, (283.4, 390.0, 537.0, 475.0), W)
    clipmove(p, 62, (283.4, 390.0, 361.5, 475.0), 9.5)
    put(p, 285.0, 437.1, '5', 'r12', 10.97)
    x = 371.5
    for t in ('+ 6~K_{2}SO_{4}', ' + 12~MnSO_{4}', ' + 28~H_{2}O'):
        x = rich(p, x, 437.1, t, 10.5)

    # ================================================================== 206
    p = page_of(206)
    # 4-bo'limga ftal kislota qatori sig'ishi uchun yuqoridagi bloklar ko'tariladi
    L.move(doc, 63, (62.0, 298.0, 548.0, 493.0), 0, -13.0, bg=W)
    L.move(doc, 63, (62.0, 499.0, 548.0, 588.0), 0, -20.0, bg=W)
    L.move(doc, 63, (62.0, 589.0, 548.0, 723.0), 0, -22.0, bg=W)
    for x, y in ((179.7, 516.2), (209.5, 562.8)):
        nodot(p, x, y - 20.0)
    d = -22.0
    fix_bond(p, 169.8, 630.43 + d, 10.8, BG_C)
    fix_bond(p, 392.4, 630.43 + d, 10.4)
    fix_bond(p, 178.2, 675.99 + d, 10.8, BG_C)
    # sarlavha: faqat dekarboksillash
    L.cover(p, (68.0, 589.0 + d, 300.0, 607.5 + d), W)
    s = '3) Dekarboksillash'
    box(p, (71.8, 590.3 + d, 74.3 + tl(s, 'b10', 11) + 2.5, 606.2 + d), BG_Y)
    put(p, 74.3, 601.0 + d, s, 'b10', 11)
    # ftal kislota -> ftal angidrid
    y = 714.0
    bgc, bgp = (0.804, 0.925, 0.925), (0.906, 0.839, 0.949)

    def plain(x, s, y=y):
        return rich(p, x, y, s, 10.95, font='r10', sub='r8', ratio=0.73)

    a0 = 110.0
    w = width('o-C_{6}H_{4}(COOH)_{2}', 10.95, 'r10', 0.73)
    box(p, (a0 - 2.6, y - 10.7, a0 + w + 2.6, y + 4.4), bgc)
    a1 = plain(a0, 'o-C_{6}H_{4}(COOH)_{2}')
    label(p, a0, a1, y + 14.0, 'ftal kislota', 9.2, (0.549, 0.549, 0.549), 'r9')
    q0 = a1 + 16
    p.draw_line((q0, y - 3.1), (q0 + 42, y - 3.1), color=BLACK, width=0.3, overlay=True)
    p.draw_polyline([(q0 + 42, y - 4.7), (q0 + 45.6, y - 3.1), (q0 + 42, y - 1.5), (q0 + 42, y - 4.7)],
                    color=BLACK, fill=BLACK, width=0.3, overlay=True)
    label(p, q0, q0 + 45, y - 6.0, 't°', 9.2, TEAL, 'r9')
    b0 = q0 + 58
    b1 = plain(b0, 'C_{6}H_{4}(CO)_{2}O')
    label(p, b0, b1, y + 14.0, 'ftal angidrid', 9.2, (0.549, 0.549, 0.549), 'r9')
    c0 = plain(b1 + 9, '+') + 8
    c1 = plain(c0, 'H_{2}O')
    label(p, c0, c1, y + 14.0, 'suv', 9.2, (0.549, 0.549, 0.549), 'r9')
    # chap ramka chizig'idagi uzilish
    dline(p, (57.3, 494.0), (57.3, 524.0))

    # ================================================================== 207
    p = page_of(207)
    # lavsan: 2n H2O
    L.cover(p, (488.6, 87.8, 525.0, 100.2), W)
    x = put(p, 491.2, 96.1, '2', 'r12', 9.25)
    x = put(p, x, 96.1, 'n', 'i12', 9.25)
    rich(p, x + 0.6, 96.1, 'H_{2}O', 9.25)
    L.cover(p, (445.3, 74.0, 446.35, 111.0), W)         # ortiqcha punktir chiziq
    # gidroksi kislotalar jadvali: ustunlar kengaytiriladi
    L.cover(p, (57.2, 380.3, 525.4, 501.9), W)
    p.draw_rect((58.0, 381.1, 524.6, 397.9), color=None, fill=HEAD, width=0, overlay=True)
    for yy in (398.1, 415.3, 432.5, 449.7, 466.9, 484.1):
        dline(p, (57.8, yy), (524.8, yy), 0.4, '[2 2] 0')
    for xx in (196.0, 441.0):
        dline(p, (xx, 381.0), (xx, 501.3), 0.4, '[2 2] 0')
    p.draw_rect((57.8, 380.9, 524.8, 501.3), color=CYAN, width=0.4, overlay=True)
    for x, s in ((74.9, 'Turi'), (208.0, 'Formula'), (449.0, 'Nomi')):
        put(p, x, 392.8, s, 'b12', 11.5)
    rows = (('bir asosli, bir atomli', 'HO–CH_{2}–COOH', 'glikol kislota'),
            ('bir asosli, bir atomli', 'CH_{3}–CH(OH)–COOH', 'sut kislota'),
            ('ikki asosli, bir atomli', 'HOOC–CH(OH)–CH_{2}–COOH', 'olma kislota'),
            ('ikki asosli, ikki atomli', 'HOOC–CH(OH)–CH(OH)–COOH', 'vino kislota'),
            ('uch asosli, bir atomli', 'HOOC–CH_{2}–C(OH)(COOH)–CH_{2}–COOH', 'limon kislota'),
            ('aromatik', 'HO–C_{6}H_{4}–COOH', 'salitsil kislota'))
    for i, (a, b, c) in enumerate(rows):
        yy = 410.0 + 17.22 * i
        put(p, 74.9, yy, a, 'r12', 11.5)
        rich(p, 208.0, yy, b, 11.5)
        put(p, 449.0, yy, c, 'r12', 11.5)

    dline(p, (43.1, 519.0), (43.1, 546.5))             # chap ramka chizig'idagi uzilish

    # ================================================================== 208
    p = page_of(208)
    c = (263.2, 154.55)
    for r in ((212.0, 126.0, 250.2, 152.0), (276.2, 126.0, 314.0, 152.0)):
        L.cover(p, r, W)
    ring_clear(p, c[0], c[1], 14.5)
    p.draw_circle(c, 14.5, color=CYAN, fill=(0.867, 0.945, 0.949), width=0.6,
                  dashes='[2 1.5] 0', overlay=True)
    put(p, 259.4, 153.2, 'C', 'b12', 9.36)
    x = put(p, 257.2, 161.0, 'sp', 'b10', 7.8, TEAL2)
    put(p, x, 158.1, '3', 'r8', 5.46, TEAL2)
    for a in (155, 25):
        ch_bond(p, c, a, 62.0, 36.0, '3', k=1.1, r=14.5, hsize=10.14, lsize=8.58)
    # sut kislota: mushaklardagi hosil bo'lishi bakteriyalardan emas
    L.cover(p, (66.0, 452.0, 545.0, 479.5), W)
    words = 'sut kislotali bakteriyalar (Lactobacillus): sut achishi, sabzavotlarni tuzlash. Sut'.split()
    total = sum(tl(w, 'r10', 11) for w in words)
    gap = (539.2 - 71.8 - total) / (len(words) - 1)
    x = 71.8
    for w in words:
        put(p, x, 462.4, w, 'r10', 11)
        x += tl(w, 'r10', 11) + gap
    put(p, 71.8, 475.9, 'kislota mushaklarda ham anaerob glikolizda hosil bo‘ladi.', 'r10', 11)

    # ================================================================== 209
    p = page_of(209)
    fix_bond(p, 171.7, 261.2, 10.8, BG_C)
    nodot(p, 220.8, 263.1)

    # ================================================================== 210
    p = page_of(210)
    # izoamilasetat qatori ikki satrli bo'ladi: undan pastdagi hamma narsa 13.5 pt suriladi
    D = 13.5
    L.move(doc, 67, (40.0, 145.8, 570.0, 760.0), 0, D, bg=W)
    for xx in (57.3, 553.4):
        dline(p, (xx, 145.0), (xx, 160.0))
    for xx in (72.05, 538.95):
        p.draw_line((xx, 145.0), (xx, 160.0), color=CYAN, width=0.4, overlay=True)
    for xx in (220.3, 321.9, 423.4):
        dline(p, (xx, 145.0), (xx, 160.0), 0.4, '[2 2] 0')
    L.cover(p, (74.0, 130.2, 218.0, 145.8), W)
    L.cover(p, (228.0, 130.2, 318.0, 145.8), W)
    rich(p, 83.1, 141.1, 'CH_{3}–COO–CH_{2}–CH_{2}–', 11.5)
    rich(p, 83.1, 154.6, 'CH(CH_{3})_{2}', 11.5)
    put(p, 231.4, 141.1, '3-metilbutil', 'r12', 11.5)
    put(p, 231.4, 154.6, 'etanoat', 'r12', 11.5)
    # jadval davomining sarlavhasi
    p.draw_rect((72.0, 63.45, 539.0, 80.25), color=None, fill=HEAD, width=0, overlay=True)
    for xx in (220.3, 321.9, 423.4):
        dline(p, (xx, 63.4), (xx, 80.3), 0.4, '[2 2] 0')
    for x, s in ((83.1, 'Formula'), (231.4, 'IUPAC nomi'), (332.9, 'Trivial nomi'),
                 (434.5, 'Hidi / qo‘llanishi')):
        put(p, x, 75.2, s, 'b12', 11.5)
    dline(p, (72.0, 80.4), (539.0, 80.4), 0.4, '[2 2] 0')

    # ================================================================== 211
    p = page_of(211)
    L.cover(p, (151.5, 330.5, 525.0, 344.0), W)
    x = put(p, 152.7, 340.7, 'olti', 'b12', 11.5, TEAL)
    for s, f, col in ((' usulda olinadi; har birida avval ', 'r12', BLACK),
                      ('umumiy tenglama', 'b12', TEAL), (', so‘ng misollar.', 'r12', BLACK)):
        x = put(p, x, 340.7, s, f, 11.5, col)
    fix_bond(p, 173.3, 668.98, 10.8, BG_C)
    fix_bond(p, 156.9, 706.59, 10.8, BG_C)
    for x, y in ((208.7, 391.6), (193.8, 438.3), (189.4, 485.0), (184.1, 531.6),
                 (189.5, 578.3), (216.2, 670.8), (199.7, 708.4)):
        nodot(p, x, y)

    # ================================================================== 212
    p = page_of(212)
    fix_bond(p, 258.6, 234.3, 10.8, BG_P)
    fix_bond(p, 257.9, 294.03, 10.8, BG_P)
    fix_bond(p, 192.4, 648.32, 10.8, BG_C)

    # ================================================================== 213
    p = page_of(213)
    fix_bond(p, 189.6, 212.92, 10.8, BG_C)
    L.cover(p, (250.5, 213.6, 260.9, 222.0), W)       # NH3 oldidagi nuqta va yulduzcha
    nodot(p, 223.0, 703.0)
    fix_bond(p, 173.9, 701.12, 10.8, BG_C)
    # nitrat efiri: suv = spirtdagi H + kislotadagi OH
    for y, alc, a0 in ((614.5, 'R–O', 146.0), (661.2, 'C_{2}H_{5}–O', 123.9)):
        L.cover(p, (120.0, y - 12.5, 191.5, y + 5.6), W)
        L.cover(p, (204.0, y - 12.5, 273.5, y + 5.6), W)
        w = width(alc) + 5 + 4.5 + width('H') + 0.5
        start = (146.0 + 188.9) / 2 - w / 2 if alc == 'R–O' else 189.0 - w
        term(p, start, y, [(alc, BG_C), ('H', BG_Y)])
        term(p, 209.0, y, [('HO', BG_Y), ('–NO_{2}', BG_P)])

    # ================================================================== 215
    p = page_of(215)
    y, yl = 257.7, 272.8
    L.cover(p, (80.0, 236.0, 472.8, 277.0), W)
    x0, x1 = term(p, 86.0, y, [('C_{3}H_{5}(O', BG_C), ('H', BG_Y), (')_{3}', BG_C)])
    label(p, x0, x1, yl, 'glitserin')
    x = put(p, x1 + 6, y, '+', 'r12', 11.5) + 12
    a0, a1 = term(p, x + 6, y, [('3~R–CO', BG_P), ('OH', BG_Y)])
    label(p, a0, a1, yl, 'yuqori yog‘ kislotalar')
    ar = max(a1 + 6, a1 / 2 + a0 / 2 + 50) + 2
    clipmove(p, 72, (303.0, 236.0, 343.3, 258.0), ar - 303.3)
    x = ar + 39.5 + 4
    e = rich(p, x, y, 'C_{3}H_{5}(OCO–R)_{3}', 11.5)
    label(p, x, e, yl, 'triglitserid (yog‘)')
    x = put(p, e + 4, y, '+', 'r12', 11.5) + 4
    e = rich(p, x, y, '3~H_{2}O', 11.5)
    label(p, x, e, yl, 'suv')
    assert e < 473.5, e
    # tuzilish sxemasi: R, R', R'' va + 3 H2O
    L.cover(p, (233.0, 372.0, 300.0, 385.5), W)
    for yy, pr, rx in ((336.4, '', None), (381.8, '′', 455.0), (427.2, '″', 455.0)):
        x = put(p, 244.0, yy, 'R', 'r10', 11)
        if pr:
            x = put(p, x + 0.2, yy, pr, 'm', 11)
            put(p, rx + 0.2, yy, pr, 'm', 11)
        rich(p, x, yy, '–COOH', 11, font='r10')
    put(p, 476.0, 381.9, '+', 'r12', 11.5)
    put(p, 489.5, 381.9, '3 H', 'r10', 11)
    x = 489.5 + tl('3 H', 'r10', 11)
    put(p, x, 383.6, '2', 'r8', 9.0)
    put(p, x + tl('2', 'r8', 9.0) + 0.4, 381.9, 'O', 'r10', 11)

    # ================================================================== 216
    p = page_of(216)
    # Mr qiymatlari
    for yy, v in ((103.3, '890'), (120.5, '806'), (137.7, '884'), (155.0, '878'), (172.2, '872')):
        L.cover(p, (477.0, yy - 9.3, 500.0, yy + 2.6), W)
        put(p, 478.3, yy, v, 'r12', 11.5)
    # umumiy sintez tenglamasi
    y, yl = 356.5, 371.6
    L.cover(p, (80.0, 332.0, 486.8, 376.0), W)
    x0, x1 = term(p, 96.0, y, [('C_{3}H_{5}(O', BG_C), ('H', BG_Y), (')_{3}', BG_C)])
    label(p, x0, x1, yl, 'glitserin')
    x = put(p, x1 + 6, y, '+', 'r12', 11.5) + 12
    a0, a1 = term(p, x + 6, y, [('3~R–CO', BG_P), ('OH', BG_Y)])
    label(p, a0, a1, yl, 'yuqori yog‘ kislotalar')
    ar = max(a1 + 6, a1 / 2 + a0 / 2 + 50) + 2
    clipmove(p, 73, (317.0, 332.0, 357.5, 357.5), ar - 317.3)
    x = ar + 39.5 + 4
    e = rich(p, x, y, 'C_{3}H_{5}(OCO–R)_{3}', 11.5)
    label(p, x, e, yl, 'triglitserid (yog‘)')
    x = put(p, e + 4, y, '+', 'r12', 11.5) + 4
    e = rich(p, x, y, '3~H_{2}O', 11.5)
    label(p, x, e, yl, 'suv')
    assert e < 487.5, e
    # gidrogenlash: qator chapga suriladi (umumiy yorlig'i mahsulotni yopmasin)
    y = 583.7
    L.cover(p, (80.0, 553.0, 487.3, 603.0), W)
    clipmove(p, 73, (100.0, 553.0, 373.0, 603.0), -22.0)
    x = 375.6 - 22.0
    e = rich(p, x, y, 'C_{3}H_{5}(OCO–C_{17}H_{35})_{3}', 11.5)
    label(p, x, e, 598.6, 'qattiq yog‘')
    assert e < 487.5, e
