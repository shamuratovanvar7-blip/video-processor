"""r05: tuzatishlar, 2-qism betlar 217-229 (0-based indeks 74..86).

Bet ustidan bo'yab, vektor matn/chiziq bilan qayta yoziladi; siljitiladigan
bo'laklar asl sahifaning kesmasi sifatida (show_pdf_page) joylanadi.
"""
import re
import pymupdf

L = None

WHITE = (1, 1, 1)
BLACK = (0, 0, 0)
GREY = (0x8e / 255,) * 3
GREY2 = (0x8c / 255,) * 3
TEAL = (0x13 / 255, 0x8f / 255, 0x94 / 255)
LABEL = (0x0b / 255, 0x74 / 255, 0x80 / 255)
FRAME = (0, 0.8, 1)
NAVY = (0.035, 0.15, 0.42)
BLUE = (0.07, 0.39, 0.9)
ORANGE = (0.945, 0.55, 0.13)
MAGENTA = (0.82, 0.22, 0.73)
CYANBOX = (0.812, 0.937, 0.937)
PURPLE = (0.910, 0.851, 0.945)
YELLOW = (1, 1, 0.4)

R12 = 'lmroman12-regular.otf'
B12 = 'lmroman12-bold.otf'
R10 = 'lmroman10-regular.otf'
B10 = 'lmroman10-bold.otf'
HB = 'texgyreheros-bold.otf'
MATH = 'latinmodern-math.otf'
MATH_PATH = '/usr/share/texmf/fonts/opentype/public/lm-math/' + MATH

_fonts = {}


def path(name):
    return MATH_PATH if name == MATH else L.FILES[name]


def font(name):
    if name not in _fonts:
        _fonts[name] = pymupdf.Font(fontfile=path(name))
    return _fonts[name]


def wid(s, fn, size):
    return font(fn).text_length(s, fontsize=size)


def txt(page, x, y, s, fn=R10, size=11.03, color=BLACK):
    page.insert_text((x, y), s, fontname='F' + fn.replace('.otf', '').replace('-', ''),
                     fontfile=path(fn), fontsize=size, color=color, overlay=True)
    return x + wid(s, fn, size)


def ctext(page, cx, y, s, fn=R10, size=11.03, color=BLACK):
    txt(page, cx - wid(s, fn, size) / 2, y, s, fn, size, color)


def box(page, rect, fill, r=3.0):
    rect = pymupdf.Rect(rect)
    page.draw_rect(rect, color=None, fill=fill, width=0,
                   radius=min(0.5, r / min(rect.width, rect.height)), overlay=True)


def cover(page, rect, color=WHITE):
    L.cover(page, rect, color)


def show(doc, pno, clip, dx=0, dy=0):
    """asl sahifaning clip bo'lagini (dx,dy) siljitib qo'yadi"""
    clip = pymupdf.Rect(clip)
    doc[pno].show_pdf_page(clip + (dx, dy, dx, dy), L.orig(doc, pno), pno, clip=clip, overlay=True)


# ---------------- formulalar: "C_{3}H_{5}", "H^{+}" ----------------
def fparts(s):
    for m in re.finditer(r'_\{([^}]*)\}|\^\{([^}]*)\}|([^_^]+)', s):
        if m.group(1) is not None:
            yield m.group(1), 'sub'
        elif m.group(2) is not None:
            yield m.group(2), 'sup'
        else:
            yield m.group(3), ''


def chem(page, x, y, s, size=11.5, fn=R12, color=BLACK, draw=True, subfn=R10):
    for t, k in [(u, k) for t, k in fparts(s) for u, k in ((v, k) for v in re.split('([αβ])', t) if v)]:
        if t in ('α', 'β') and not k:
            f, sz, yy = MATH, size, y
        elif k:
            big = fn == R12
            f, sz = subfn, size * (0.9 if big else 0.75)
            yy = y + (size * (0.155 if big else 0.21) if k == 'sub' else -size * 0.38)
        else:
            f, sz, yy = fn, size, y
        if draw:
            txt(page, x, yy, t, f, sz, color)
        x += wid(t, f, sz)
    return x


def chemw(s, size=11.5, fn=R12, subfn=R10):
    return chem(None, 0, 0, s, size, fn, draw=False, subfn=subfn)


# ---------------- abzats ----------------
def para(page, markup, x_first, x0, x1, baselines, size=11.03, color=BLACK,
         reg=R10, bold=B10, accent=None):
    """*qalin*, !rangli qalin!; '~' - ajralmas bo'sh joy; _{..} ^{..} - indekslar"""
    words, cur = [], []
    st_b = st_a = False
    for tok in re.split(r'(\*|!| )', markup):
        if tok == '*':
            st_b = not st_b
        elif tok == '!':
            st_a = not st_a
        elif tok == ' ':
            if cur:
                words.append(cur)
                cur = []
        elif tok:
            fn = bold if (st_b or st_a) else reg
            cur.append((tok.replace('~', ' '), fn, accent if st_a else color))
    if cur:
        words.append(cur)
    def nat(w):
        return sum(chemw(t.replace('|', ''), size, f) for t, f, c in w)
    ww = [nat(w) for w in words]
    sp = wid(' ', reg, size)
    lines, line, lw = [], [], 0
    queue = list(zip(words, ww))
    while queue:
        w, n = queue.pop(0)
        avail = x1 - (x_first if not lines else x0)
        if line and lw + 0.85 * sp + n > avail:
            if len(w) == 1 and '|' in w[0][0]:
                t, f, c = w[0]
                bits = t.split('|')
                for i in range(len(bits) - 1, 0, -1):
                    head = ''.join(bits[:i])
                    head += '' if head.endswith('-') else '-'
                    hn = nat([(head, f, c)])
                    if lw + 0.85 * sp + hn <= avail:
                        line.append(([(head, f, c)], hn))
                        w = [('|'.join(bits[i:]), f, c)]
                        n = nat(w)
                        break
            lines.append(line)
            line, lw = [], 0
        lw += (0.85 * sp if line else 0) + n
        line.append((w, n))
    lines.append(line)
    assert len(lines) <= len(baselines), ('para', len(lines), markup[:40])
    for i, ln in enumerate(lines):
        x = x_first if i == 0 else x0
        tot = sum(n for w, n in ln)
        g = sp
        if len(ln) > 1:
            fill = (x1 - x - tot) / (len(ln) - 1)
            g = fill if i < len(lines) - 1 else min(sp, fill)
        for w, n in ln:
            xx = x
            for t, f, c in w:
                xx = chem(page, xx, baselines[i], t.replace('|', ''), size, f, c)
            x += n + g
    return len(lines)


def frame_bottom(page, x0, x1, y_from, y_bot, r=9.0, width=0.6, dashes='[3.01 2.007] 0'):
    """punktir ramkaning pastki qismi (yon chiziqlar y_from dan boshlab)"""
    k = 0.5523 * r
    sh = page.new_shape()
    sh.draw_line((x0, y_from), (x0, y_bot - r))
    sh.draw_bezier((x0, y_bot - r), (x0, y_bot - r + k), (x0 + r - k, y_bot), (x0 + r, y_bot))
    sh.draw_line((x0 + r, y_bot), (x1 - r, y_bot))
    sh.draw_bezier((x1 - r, y_bot), (x1 - r + k, y_bot), (x1, y_bot - r + k), (x1, y_bot - r))
    sh.draw_line((x1, y_bot - r), (x1, y_from))
    sh.finish(color=FRAME, width=width, dashes=dashes, closePath=False, fill=None)
    sh.commit(overlay=True)


# =============== 217 ===============
def p217(doc):
    pno = 74
    pg = doc[pno]

    # 1) "umumiy" yorlig'i 3R-COOH ustiga chiqmasin: tenglama chapga
    cover(pg, (62, 208, 536, 253))
    show(doc, pno, (80, 208, 400, 240), dx=-24)
    show(doc, pno, (80, 240.6, 505, 252.6), dx=-24)
    bits = ('3', 'R', '–', 'COOH')
    thin = (58.8 - sum(wid(t, R12, 11.5) for t in bits)) / 3
    x = 417.2 - 24
    for t in bits:
        x = txt(pg, x, 234.7, t, R12, 11.5) + thin
    show(doc, pno, (472.8, 341.2, 526, 358.2), dy=-117.6)

    # pastki qism: umumiy tenglama va kichik sarlavha uchun joy
    d1 = 12
    x_l, x_r = 43.3, 539.1
    cover(pg, (46, 500, 537, 724))
    cover(pg, (40, 723.9, 543, 749))
    show(doc, pno, (46, 502, 537, 711.8), dy=d1)

    # 2) gidrogenlashning umumiy tenglamasi
    y = 502.3
    lhs = 'C_{3}H_{5}(OCO–C_{n}H_{2n−1})_{3}'
    rhs = 'C_{3}H_{5}(OCO–C_{n}H_{2n+1})_{3}'
    w_l, w_h, w_r = chemw(lhs, 12), chemw('3 H_{2}', 12), chemw(rhs, 11.5)
    plus_w = wid('+', R12, 11.5)
    arrow_w = 34.3
    total = w_l + 8 + 8 + plus_w + 16 + w_h + 12 + arrow_w + 4 + w_r
    x = 265 - total / 2
    box(pg, (x - 4, y - 11.4, x + w_l + 4, y + 5.5), CYANBOX)
    chem(pg, x, y, lhs, 12)
    ctext(pg, x + w_l / 2, y + 15.3, 'to‘yinmagan yog‘', R10, 11, GREY)
    x += w_l + 4 + 9
    x = txt(pg, x, y, '+', R12, 11.5) + 12
    box(pg, (x - 4, y - 11.4, x + w_h + 4, y + 5.5), PURPLE)
    chem(pg, x, y, '3 H_{2}', 12)
    ctext(pg, x + w_h / 2, y + 15.3, 'vodorod', R10, 11, GREY)
    x += w_h + 9
    # strelka va "Ni, t°" trilinolein qatoridan
    clip = pymupdf.Rect(306.2, 509, 341.4, 529)
    dy = y - 528.9
    pg.show_pdf_page(clip + (x - clip.x0, dy, x - clip.x0, dy), L.orig(doc, pno), pno,
                     clip=clip, overlay=True)
    x += arrow_w + 5
    chem(pg, x, y, rhs, 11.5)
    ctext(pg, x + w_r / 2, y + 15.3, 'to‘yingan yog‘', R10, 11, GREY)
    clip = pymupdf.Rect(472.8, 341.2, 526, 358.2)
    pg.show_pdf_page(clip + (0, y - 352.3, 0, y - 352.3), L.orig(doc, pno), pno, clip=clip,
                     overlay=True)

    # 3, 4) geksayod / geksabrom
    for cx, base, x0, x1, new in ((378.9, 669.5 + d1, 345, 413, 'tri(diyodstearin)'),
                                  (383.2, 707.6 + d1, 345, 421, 'tri(dibromstearin)')):
        cover(pg, (x0, base - 8.6, x1, base + 2.8))
        ctext(pg, cx, base, new, R10, 11, GREY)

    # 5) achish - alohida sarlavha bilan
    title = 'Achish (oksidlanish)'
    box(pg, (57.1, 726.5, 62.7 + wid(title, B10, 11), 742.5), YELLOW, 4)
    txt(pg, 60.1, 737.8, title, B10, 11)
    pg.draw_polyline([(57.6, 748.9), (63.9, 752.75), (57.6, 756.6)], color=None,
                     fill=(0.106, 0.165, 0.42), closePath=True, width=0)
    para(pg, 'Havodagi kislorod, namlik va mikroorganizmlar ta’sirida aldegidlar, kislotalar hosil '
             'bo‘lib, yog‘ !achiydi! (hidi va mazasi o‘zgaradi). !Antioksidantlar! (E~vitamin) buni '
             'sekinlashtiradi.',
         65.8, 57.6, 525, [756.3, 769.8], size=11.5, reg=R12, bold=B12, accent=TEAL)
    frame_bottom(pg, x_l, x_r, 723.9, 779.5)


# =============== 218 ===============
def p218(doc):
    pno = 75
    pg = doc[pno]
    # 7) 4-bo'limdagi bilan bir xil triolein + 3Br2 takrori olib tashlanadi
    d = 43
    cover(pg, (62, 644, 549, 738))
    cover(pg, (52, 684.5, 560, 738))
    show(doc, pno, (62, 689, 549, 714.5), dy=-d)
    ctext(pg, 305.4, 724.4 - d, 'trilinolein → tri(tetrabromstearin); bromli suv rangsizlanadi',
          R10, 9.6, GREY2)
    frame_bottom(pg, 57.4, 553.3, 683.5, 734 - d)
    title = '7) Galogen birikishi — davomi (brom va yod soni)'
    cover(pg, (71.8, 621.5, 302, 638.4))
    box(pg, (72, 622, 78 + wid(title, B10, 10.95) + 6, 638), YELLOW, 4)
    txt(pg, 77, 632.7, title, B10, 10.95)


# =============== 220 ===============
def p220(doc):
    pno = 77
    pg = doc[pno]
    # 8) zaytun moyi
    cover(pg, (74, 115.5, 520, 156.5))
    para(pg, 'Zig‘ir moyi (linolenin, linolein ko‘p) havoda O_{2} ta’sirida C=C bog‘lar orqali '
             'polimerlanib qattiq plyonka hosil qiladi — «quriydi» (olifa, bo‘yoq). Zaytun moyi '
             'asosan oleindan iborat (linolein va linolenin kam), shuning uchun u qurimaydi.',
         80.2, 80.2, 512.5, [125.9, 138.8, 151.8, 164.8], size=10.95)
    # 9) takror triolein yonishi olib tashlanadi
    d = 51
    cover(pg, (62, 430, 549, 630))
    cover(pg, (52, 574, 560, 640))
    show(doc, pno, (62, 482.5, 549, 625), dy=-d)
    frame_bottom(pg, 57.4, 553.3, 573, 635 - d)


# =============== 221 ===============
def p221(doc):
    pno = 78
    pg = doc[pno]
    # 11) 17.1 sarlavha ramkasi balandligi matnga mos, pasti yuqoriga
    d = 31.5
    cover(pg, (40, 125, 545, 782))
    pg.draw_rect(pymupdf.Rect(42.5, 127.7, 538.6, 173.5), color=None, fill=(0.71, 0.906, 0.914),
                 width=0, radius=16 / 45.8, overlay=True)
    show(doc, pno, (95, 130, 486, 171))
    show(doc, pno, (40, 209, 545, 782), dy=-d)
    # 10) fruktoza (ketoza)
    cover(pg, (64, 492 - d, 520, 536 - d))
    para(pg, '*Qaytaruvchi* uglevodlarda erkin yarim atsetal –OH (ochiq shaklda –CHO yoki '
             'α-|gidrok|siketon guruhi) bor: kumush ko\'zgu va Cu(OH)_{2} (qizdirilganda) '
             'reaksiyalariga kirishadi. *Qaytarmaydigan* uglevodlarda anomer uglerod bog\'langan.',
         66.4, 66.4, 513, [502.7 - d, 517 - d, 532 - d])
    # 12) (C6H10O5)n
    pink = L.sample(pg, pymupdf.Rect(405, 397 - d, 408, 405 - d), margin=2)
    cover(pg, (400, 393 - d, 512, 406.3 - d), pink)
    ink = (0.12, 0.12, 0.16)
    s = '(C_{6}H_{10}O_{5})_{n} · ko‘p qoldiq'
    size = 9.4
    w = chemw(s, size, R10)
    chem(pg, 455.8 - w / 2, 402.3 - d, s, size, R10, ink)


# =============== 222 ===============
def locant6(pg, rem, label_left, label_top, size):
    """CH2OH ustidagi kesilgan '6' qoldig'ini yopib, to'liq '6' ni chapiga qo'yadi"""
    cover(pg, rem)
    h = 0.72 * size
    x = label_left - 0.9 - wid('6', HB, size)
    txt(pg, x, label_top + 0.62 * h, '6', HB, size, MAGENTA)


def p222(doc):
    pno = 79
    pg = doc[pno]
    # 13)
    for dx in (0, 137.25):
        locant6(pg, (145.8 + dx, 672.0, 149.8 + dx, 673.9), 140.8 + dx, 674.5, 4.9)
    # 14)
    cover(pg, (288, 357.2, 441.5, 376))
    s = 'riboza, dezoksiriboza (C_{5}H_{10}O_{4})'
    w = chemw(s, 10.6, R10)
    chem(pg, 364.75 - w / 2, 369.2, s, 10.6, R10)


# =============== 224 ===============
def p224(doc):
    pno = 81
    pg = doc[pno]
    k = 7.573
    ox, oy = 68.8, 355.0
    P = lambda X, Y: (ox + X / k, oy + Y / k)
    # 15) 2H2O
    cover(pg, (381, 470, 500, 489.5))
    chem(pg, P(2390, 980)[0], P(2390, 980)[1], '+ 2H_{2}O + Cu_{2}O↓', 13.1, R10, subfn=R10)
    # 16) glyukonat kislota
    orange = (0.91, 0.47, 0.11)
    cover(pg, (204, 522.5, 310, 538.2))
    base = P(0, 1355)[1]
    size = 85.6 / wid('glukon kislota', R10, 1)
    ctext(pg, P(1411, 0)[0], base, 'glyukonat kislota', R10, size, orange)
    # 17) probirka: tubi pastga qavariq, cho'kma tubida
    cover(pg, (506, 354.5, 542, 413))
    x0, x1 = 514.6, 536.2
    r = (x1 - x0) / 2
    cx, yb = x0 + r, 410.4
    kk = 0.5523 * r
    ys = yb - r
    sh = pg.new_shape()
    sh.draw_line((x0, 393.5), (x0, ys))
    sh.draw_bezier((x0, ys), (x0, ys + kk), (cx - kk, yb), (cx, yb))
    sh.draw_bezier((cx, yb), (cx + kk, yb), (x1, ys + kk), (x1, ys))
    sh.draw_line((x1, ys), (x1, 393.5))
    sh.draw_line((x1, 393.5), (x0, 393.5))
    sh.finish(color=None, fill=(0.953, 0.58, 0.42), width=0)
    sh.draw_line((x0, 358), (x0, ys))
    sh.draw_bezier((x0, ys), (x0, ys + kk), (cx - kk, yb), (cx, yb))
    sh.draw_bezier((cx, yb), (cx + kk, yb), (x1, ys + kk), (x1, ys))
    sh.draw_line((x1, ys), (x1, 358))
    sh.finish(color=(0.47, 0.585, 0.745), width=0.95, closePath=False)
    sh.draw_line((x0 - 2.6, 357.7), (x1 + 2.6, 357.7))
    sh.finish(color=(0.47, 0.585, 0.745), width=0.95)
    sh.commit(overlay=True)


# =============== 225 ===============
def p225(doc):
    pg = doc[82]
    # 18)
    cover(pg, (64, 96.5, 530, 125.5))
    para(pg, '*Bijg\'ish* — fermentlar (mikroorganizmlar) ta\'sirida glyukozaning parchalanishi: bu '
             'jarayonlar *spirt, sut kislota, qatiq, pishloq, silos* ishlab chiqarishda ishlatiladi.',
         66.4, 66.4, 522.7, [107.5, 121.7])
    # 19) "–OH" bo'linmaydi
    cover(pg, (64, 469, 520, 498.5))
    para(pg, '*Fruktoza* C_{6}H_{12}O_{6} — *ketogeksoza*: karbonil guruhi C_{2} da joylashgan (keto '
             'guruh), 5~ta~–OH bor. Glyukozaning izomeri; eng shirin tabiiy uglevod (meva, asal).',
         66.4, 66.4, 511.3, [479.5, 494.5])


def glyu(doc, pno, base, bg, top=None, bottom=None):
    """'glukoza' -> 'glyukoza' (α-/β- belgilari asl sahifadan olinadi)"""
    src = L.orig(doc, pno)[pno]
    pg = doc[pno]
    found = []
    for b in src.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            chars = [c for s in l['spans'] for c in s['chars']]
            if not chars or abs(chars[0]['origin'][1] - base) > 0.6:
                continue
            chars.sort(key=lambda c: c['origin'][0])
            # bir qatordagi alohida yorliqlar
            groups = [[chars[0]]]
            for c in chars[1:]:
                if c['origin'][0] - groups[-1][-1]['bbox'][2] > 20:
                    groups.append([])
                groups[-1].append(c)
            for g in groups:
                t = ''.join(c['c'] for c in g)
                i = t.find('glukoza')
                if i >= 0 and not any(abs(g[0]['bbox'][0] - f[0]) < 1 for f in found):
                    found.append((g[0]['bbox'][0], g[i]['origin'][0], g[i + 6]['bbox'][2],
                                  g[-1]['bbox'][2], l['spans'][0]['size']))
    assert found, ('glukoza', pno, base)
    for x0, xg, xe, x1, size in found:
        d = wid('glyukoza', B10, size) - wid('glukoza', B10, size)
        top_, bot_ = base - size * 0.82, base + size * 0.27
        cover(pg, (x0 - 0.5, top_, x1 + 0.5, bot_), bg)
        show(doc, pno, (x0 - 0.5, top_, xg - 0.15, bot_), dx=-d / 2)
        txt(pg, xg - d / 2, base, 'glyukoza', B10, size)
        if x1 - xe > 1:
            show(doc, pno, (xe + 0.3, top_, x1 + 0.5, bot_), dx=d / 2)


# =============== 226 ===============
def p226(doc):
    pno = 83
    pg = doc[pno]
    # 20)
    glyu(doc, pno, 597.2, WHITE)
    lab = L.sample(pg, pymupdf.Rect(125, 713, 135, 723), margin=1)
    glyu(doc, pno, 721.0, lab)
    # 21) fruktoza C5 dagi CH2OH halqa bog'idan o'ngga
    sx, sy = 7.946, 8.016
    P = lambda X, Y: pymupdf.Point(118.6 + X / sx, 603.2 + Y / sy)
    cover(pg, pymupdf.Rect(P(2468, 478), P(2885, 577)))
    cover(pg, pymupdf.Rect(P(2893, 562), P(2958, 634)))
    sh = pg.new_shape()
    sh.draw_polyline([P(2445, 570), P(2573, 350), P(2445, 627)])
    sh.finish(color=BLACK, fill=NAVY, width=0.3, closePath=False)
    sh.commit(overlay=True)
    size = 379 / sx / (chemw('CH_{2}', 1, B10) + wid('OH', B10, 1))
    y = P(0, 544)[1]
    x = P(2553, 0)[0]
    x = chem(pg, x, y, 'CH_{2}', size, B10, BLACK)
    x = txt(pg, x, y, 'OH', B10, size, BLUE)
    txt(pg, x + 0.6, P(0, 628)[1], '6', B10, size, ORANGE)


# =============== 227, 228: β(1→4) ko'prigi ===============
def beta_bridge(pg, bbox, four_dx=0):
    """O dan C4 ga yuqoridan kelgan bog'ni pastdan keladigan siniq chiziqqa almashtiradi"""
    k = 3100 / (bbox[2] - bbox[0])
    P = lambda X, Y: pymupdf.Point(bbox[0] + X / k, bbox[1] + Y / k)
    yl = lambda X: 326.5 + (X - 1550) * 0.3145
    pg.draw_line(P(1392, yl(1392)), P(1816, yl(1816)), color=WHITE, width=26 / k,
                 lineCap=0, overlay=True)
    # "4" raqami qayta yoziladi
    cover(pg, pymupdf.Rect(P(1700, 362), P(1767, 442)))
    size = 74 / k / 0.69
    txt(pg, P(1709, 0)[0], P(0, 433)[1], '4', B10, size, ORANGE)
    pg.draw_polyline([P(1394, 279), P(1824, 516), P(1824, 410)], color=(0.05, 0.05, 0.05),
                     width=4.0 / k, lineJoin=1, lineCap=1, closePath=False, overlay=True)


# =============== 227 ===============
def p227(doc):
    pno = 84
    pg = doc[pno]
    # 23) Ca(OH)2 tenglamasiga + H2O
    d = 55
    cover(pg, (66, 221, 294, 252))
    show(doc, pno, (120, 221, 293, 252), dx=-d)
    show(doc, pno, (189, 224, 206, 240), dx=38.5)
    # H2O qutisi va "suv" yorlig'i 1-qatordan
    show(doc, pno, (209, 188.5, 246, 219), dx=249 - 210.1, dy=223.0 - 189.2)
    # 24) Tollens tenglamasi
    cover(pg, (62, 409, 532, 441.5))
    y, ly = 423.2, 437.5
    arrow = 30
    items = [('box', 'C_{12}H_{22}O_{11}', CYANBOX, 'maltoza'), ('+',),
             ('box', '2[Ag(NH_{3})_{2}]OH', (0.867, 0.957, 0.863), 'Tollens reaktivi'), ('->',),
             ('f', 'C_{11}H_{21}O_{10}–COONH_{4}', 'ammoniy maltobionat'), ('+',),
             ('f', '2Ag↓', 'kumush ko\'zgu', 24), ('+',), ('f', '3NH_{3}', ''), ('+',),
             ('f', 'H_{2}O', '')]
    size = 11.0

    def total(gap):
        t = 0
        for it in items:
            if it[0] == 'box':
                t += chemw(it[1], size, R10) + 9
            elif it[0] == '+':
                t += wid('+', R10, size)
            elif it[0] == '->':
                t += arrow
            else:
                t += chemw(it[1], size, R10)
        return t + gap * (len(items) - 1)

    gap = min(6.0, (477 - total(0)) / (len(items) - 1))
    assert gap > 2.5, gap
    x = 297.6 - total(gap) / 2
    for it in items:
        if it[0] == 'box':
            w = chemw(it[1], size, R10)
            box(pg, (x, y - 12, x + w + 9, y + 5.3), it[2], 4)
            chem(pg, x + 4.5, y, it[1], size, R10)
            ctext(pg, x + (w + 9) / 2, ly, it[3], B10, 10.03, LABEL)
            x += w + 9
        elif it[0] == '+':
            x = txt(pg, x, y, '+', R10, size, (0.5, 0.5, 0.5))
        elif it[0] == '->':
            ink = (0.133,) * 3
            pg.draw_line((x, y - 3.8), (x + arrow - 3, y - 3.8), color=ink, width=0.75, overlay=True)
            pg.draw_polyline([(x + arrow, y - 3.8), (x + arrow - 4.5, y - 6.8),
                              (x + arrow - 4.5, y - 0.8)], color=None, fill=ink, width=0,
                             closePath=True, overlay=True)
            ctext(pg, x + arrow / 2 - 1, y - 6, 't°', R10, 10.03, (0.27,) * 3)
            x += arrow
        else:
            w = chemw(it[1], size, R10)
            chem(pg, x, y, it[1], size, R10)
            if it[2]:
                ctext(pg, x + w / 2 + (it[3] if len(it) > 3 else 0), ly, it[2], B10, 10.03, LABEL)
            x += w
        x += gap
    # 25)
    green = L.sample(pg, pymupdf.Rect(122, 602, 126, 612), margin=1)
    glyu(doc, pno, 609.2, green)
    # 22) laktoza
    beta_bridge(pg, (75.7, 647.5, 506.1, 753.2))


# =============== 228 ===============
def p228(doc):
    pno = 85
    pg = doc[pno]
    # 26) sellobioza
    beta_bridge(pg, (109.5, 91.0, 499.9, 187.7))
    # 27) maltotrioza
    s = 'Trisaxaridlar (3 ta glyukoza qoldig\'i): maltotrioza'
    cover(pg, (67.5, 319.3, 355, 337.4))
    box(pg, (68, 319.7, 77.8 + wid(s, B10, 11.03) + 10.3, 337), YELLOW, 8)
    txt(pg, 77.8, 331.0, s, B10, 11.03)
    # 28) barcha halqalardagi "6"
    for rcs, off, top, size, ry in (
            ((136.6, 278.2, 419.8), 12.8, 348.1, 8.3, (341.5, 347.2)),
            ((124.3, 231.4, 338.4, 445.5), 9.6, 539.5, 6.2, (534.2, 538.9)),
            ((116.8, 202.75, 288.7, 374.65, 460.6), 7.85, 695.5, 4.7, (692.8, 694.8))):
        for rc in rcs:
            half = size * 0.45
            locant6(pg, (rc - half, ry[0], rc + half, ry[1]), rc - off, top, size)


# =============== 229 ===============
def p229(doc):
    pno = 86
    pg = doc[pno]
    # 32) mahsulot: 3C6H12O6 (quti keyingi qatordan)
    cover(pg, (349, 144.5, 455, 164))
    show(doc, pno, (347.8, 197, 410.8, 214.5), dx=401.5 - 379.25, dy=145.7 - 197.5)
    # 30)
    cover(pg, (64, 395, 532, 439.5))
    para(pg, '*Glyukoza:* tibbiyot (infuziya, quvvat), oziq-ovqat, konditer, bijg\'ish (etanol, sut '
             'kislota); *fruktoza* — diabetga chalinganlar uchun shirinlik (cheklangan miqdorda), '
             'asal; *saxaroza* — oziq-ovqat, konservalash, sun\'iy asal.',
         66.4, 66.4, 524, [406, 421, 436])
    # 31)
    cover(pg, (159, 607, 313, 640))
    ctext(pg, 235.8, 619.0, 'ko\'p atomli (qo\'shni –OH li):', R10, 11.03)
    ctext(pg, 235.8, 633.2, 'glyukoza, saxaroza', R10, 11.03)
    # 29) ichki ishchi eslatma olib tashlanadi, ramka qisqaradi
    cover(pg, (38, 716.5, 545, 776))
    frame_bottom(pg, 42.8, 538.3, 716, 727, width=0.45, dashes='[2.26 1.5] 0')


def apply(doc, patchlib):
    global L
    L = patchlib
    for f in (p217, p218, p220, p221, p222, p224, p225, p226, p227, p228, p229):
        f(doc)
