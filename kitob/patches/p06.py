"""p06: kitob betlari 51-60 (0-based 50..59) uchun sahifa-lokal tuzatishlar."""
import pymupdf

MATH = '/usr/share/texmf/fonts/opentype/public/tex-gyre-math/texgyretermes-math.otf'
WHITE = (1, 1, 1)
CYAN = (0.0, 0.8, 1.0)
BOXC = (0.86667, 0.9451, 0.94902)
_fonts = {}


def _ff(L, key):
    if key == 'math':
        return MATH
    return L.FILES['texgyretermes-%s.otf' % key]


def _font(ff):
    if ff not in _fonts:
        _fonts[ff] = pymupdf.Font(fontfile=ff)
    return _fonts[ff]


def tw(L, s, key, size):
    return _font(_ff(L, key)).text_length(s, fontsize=size)


def T(L, page, x, y, s, key='regular', size=11, color=(0, 0, 0)):
    """draw text (baseline-left at x,y); returns end x"""
    ff = _ff(L, key)
    fn = 'F' + ff.split('/')[-1].replace('.otf', '').replace('-', '')
    page.insert_text((x, y), s, fontname=fn, fontfile=ff, fontsize=size, color=color, overlay=True)
    return x + tw(L, s, key, size)


def hexc(h):
    return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)


def hit_near(page, old, x, y, tol=6):
    for r in page.search_for(old):
        if abs(r.x0 - x) < tol and abs(r.y0 - y) < tol:
            return r
    raise ValueError('not found %r near %s,%s' % (old, x, y))


def rt_near(L, page, old, new, x, y, **kw):
    """L.rt for the occurrence whose rect starts near (x, y)"""
    hits = page.search_for(old)
    for i, r in enumerate(hits):
        if abs(r.x0 - x) < 6 and abs(r.y0 - y) < 6:
            return L.rt(page, old, new, occ=i, **kw)
    raise ValueError('not found %r near %s,%s' % (old, x, y))


def kappa(r):
    return r * 0.5523


def bottom_path(page, x0, x1, ytop, yb, r, **fin):
    """open dashed path: left side down from ytop, rounded bottom, right side up to ytop"""
    sh = page.new_shape()
    k = kappa(r)
    sh.draw_line((x0, ytop), (x0, yb - r))
    sh.draw_bezier((x0, yb - r), (x0, yb - r + k), (x0 + r - k, yb), (x0 + r, yb))
    sh.draw_line((x0 + r, yb), (x1 - r, yb))
    sh.draw_bezier((x1 - r, yb), (x1 - r + k, yb), (x1, yb - r + k), (x1, yb - r))
    sh.draw_line((x1, yb - r), (x1, ytop))
    sh.finish(closePath=False, **fin)
    sh.commit(overlay=True)


def box_bottom_fill(page, x0, x1, ytop, yb, r, color):
    sh = page.new_shape()
    k = kappa(r)
    sh.draw_line((x0, ytop), (x0, yb - r))
    sh.draw_bezier((x0, yb - r), (x0, yb - r + k), (x0 + r - k, yb), (x0 + r, yb))
    sh.draw_line((x0 + r, yb), (x1 - r, yb))
    sh.draw_bezier((x1 - r, yb), (x1 - r + k, yb), (x1, yb - r + k), (x1, yb - r))
    sh.draw_line((x1, yb - r), (x1, ytop))
    sh.finish(fill=color, color=None, width=0, closePath=True)
    sh.commit(overlay=True)


DASH = "[2.25 1.8] 0"


def extend_frame_and_box(L, page, fx0, fx1, ycov0, ycov1, fyb, bx0, bx1, box_bot, box_new, rbox=7):
    """frame bottom moves to fyb; the tinted note box gets a rounded, padded bottom"""
    L.cover(page, (fx0 - 3.6, ycov0, fx1 + 3.6, ycov1), WHITE)
    bottom_path(page, fx0, fx1, ycov0 - 0.4, fyb, 6.0, color=CYAN, width=0.75, dashes=DASH)
    box_bottom_fill(page, bx0, bx1, box_bot - 0.4, box_new, rbox, BOXC)


PILLC = (0.70589, 0.9098, 0.9098)


def rrect(page, rect, r, **fin):
    x0, y0, x1, y1 = rect
    k = kappa(r)
    sh = page.new_shape()
    sh.draw_line((x0 + r, y0), (x1 - r, y0))
    sh.draw_bezier((x1 - r, y0), (x1 - r + k, y0), (x1, y0 + r - k), (x1, y0 + r))
    sh.draw_line((x1, y0 + r), (x1, y1 - r))
    sh.draw_bezier((x1, y1 - r), (x1, y1 - r + k), (x1 - r + k, y1), (x1 - r, y1))
    sh.draw_line((x1 - r, y1), (x0 + r, y1))
    sh.draw_bezier((x0 + r, y1), (x0 + r - k, y1), (x0, y1 - r + k), (x0, y1 - r))
    sh.draw_line((x0, y1 - r), (x0, y0 + r))
    sh.draw_bezier((x0, y0 + r), (x0, y0 + r - k), (x0 + r - k, y0), (x0 + r, y0))
    sh.finish(closePath=True, **fin)
    sh.commit(overlay=True)


def draw_chars(L, doc, page, pno, clip, dx, dy):
    """re-typeset every glyph inside `clip` of the ORIGINAL page at its original position shifted by (dx, dy)"""
    src = L.orig(doc, pno)
    clip = pymupdf.Rect(clip)
    for b in src[pno].get_text('rawdict', clip=clip)['blocks']:
        for l in b.get('lines', []):
            for sp in l['spans']:
                ff = L.fontfile(sp['font'])
                fn = 'F' + ff.split('/')[-1].replace('.otf', '').replace('-', '')
                c = sp['color']
                col = ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)
                for ch in sp['chars']:
                    if ch['c'].strip() == '':
                        continue
                    page.insert_text((ch['origin'][0] + dx, ch['origin'][1] + dy), ch['c'], fontname=fn,
                                     fontfile=ff, fontsize=sp['size'], color=col, overlay=True)


def respan(L, doc, page, pno, clip, dx, dy, bg=WHITE):
    L.cover(page, clip, bg)
    draw_chars(L, doc, page, pno, clip, dx, dy)


def move_pill(L, doc, page, pno, pill, dy):
    px0, py0, px1, py1 = pill
    L.cover(page, (px0 - 0.9, py0 - 0.9, px1 + 0.9, py1 + 0.9), WHITE)
    rrect(page, (px0, py0 + dy, px1, py1 + dy), 3.98, color=CYAN, fill=PILLC, width=0.6, dashes="[2 1.5] 0")
    draw_chars(L, doc, page, pno, (px0, py0, px1, py1), 0, dy)


def fix_cell(L, doc, page, pno, xl, xr, yU, yL, pill, dy_pill, cap=None, dy_cap=0.0):
    """remove the duplicated (pale) lower border of a cell, lift the IUPAK pill off the border"""
    L.cover(page, (xl - 0.9, yU - 7.6, xr + 0.9, yL + 0.8), WHITE)
    bottom_path(page, xl + 0.36, xr - 0.37, yU - 7.7, yU, 7.0, color=CYAN, width=0.75, dashes=DASH)
    if cap is not None and dy_cap:
        respan(L, doc, page, pno, cap, 0, dy_cap)
    px0, py0, px1, py1 = pill
    move_pill(L, doc, page, pno, pill, dy_pill)
    if dy_pill:
        if py1 + 0.9 > yU - 0.5:
            page.draw_line((px0 - 1.0, yU), (px1 + 1.0, yU), color=CYAN, width=0.75, dashes=DASH, overlay=True)


def apply(doc, L):
    # ---------------- 52-bet ----------------
    pg = doc[51]
    # (1) s-orbitallar qatori: aniqlashtirish
    L.rt(pg, 'faqat H atomlarida s-orbital bor', 'valent s-orbital faqat H da')
    wnew = tw(L, 'valent s-orbital faqat H da', 'regular', 11.5)
    shift = -(452.7 - (294.2 + wnew + 6.5))
    L.move(doc, 51, (451.0, 145.6, 499.5, 160.6), shift, 0, bg=WHITE)
    # (2) gibridlanish strelkasi ostidagi yozuv: "1 ta s + 2 ta p -> 3 ta sp2"
    gr = hexc(0x8a8a8a)
    L.cover(pg, (299.0, 494.4, 338.0, 509.0), WHITE)
    cx = 318.4
    s1 = '1 ta s + 2 ta p'
    w1 = tw(L, s1, 'regular', 5.6)
    T(L, pg, cx - w1 / 2, 499.6, s1, 'regular', 5.6, gr)
    wa = tw(L, '\u2192 3 ta sp', 'regular', 5.6)
    w2 = wa + tw(L, '2', 'regular', 3.92)
    x = cx - w2 / 2
    x = T(L, pg, x, 506.2, '\u2192 3 ta sp', 'regular', 5.6, gr)
    T(L, pg, x, 504.3, '2', 'regular', 3.92, gr)
    # (3) sigma/pi yozuvlari: kattaroq, pi-yozuv gibridlanmagan p qutisi ostida
    L.cover(pg, (355.5, 525.8, 406.0, 533.6), WHITE)
    L.cover(pg, (413.5, 533.8, 452.5, 541.6), WHITE)
    c1 = hexc(0x2fa37a)
    c2 = hexc(0x14a3a3)
    fs = 7.6
    tot = tw(L, '3 ta ', 'regular', fs) + tw(L, '\U0001d70e', 'math', fs) + tw(L, '-bog\u2018 uchun', 'regular', fs)
    x = 380.6 - tot / 2
    x = T(L, pg, x, 531.6, '3 ta ', 'regular', fs, c1)
    x = T(L, pg, x, 531.6, '\U0001d70e', 'math', fs, c1)
    T(L, pg, x, 531.6, '-bog\u2018 uchun', 'regular', fs, c1)
    tot = tw(L, '\U0001d70b', 'math', fs) + tw(L, '-bog\u2018', 'regular', fs)
    x = 431.0 - tot / 2
    x = T(L, pg, x, 498.8, '\U0001d70b', 'math', fs, c2)
    T(L, pg, x, 498.8, '-bog\u2018', 'regular', fs, c2)
    T(L, pg, 431.0 - tw(L, 'uchun', 'regular', fs) / 2, 506.6, 'uchun', 'regular', fs, c2)

    # ---------------- 53-bet ----------------
    pg = doc[52]
    # (4) "sp2-gibridlangan uglerod atomi"
    gc = hexc(0x666666)
    L.cover(pg, (382.5, 509.0, 458.5, 535.0), WHITE)
    fs = 10.76
    l1 = tw(L, 'sp', 'regular', fs) + tw(L, '2', 'regular', 7.17) + tw(L, '-gibridlangan', 'regular', fs)
    x = 420.1 - l1 / 2
    x = T(L, pg, x, 518.5, 'sp', 'regular', fs, gc)
    x = T(L, pg, x, 514.8, '2', 'regular', 7.17, gc)
    T(L, pg, x, 518.5, '-gibridlangan', 'regular', fs, gc)
    l2 = tw(L, 'uglerod atomi', 'regular', fs)
    T(L, pg, 420.1 - l2 / 2, 531.6, 'uglerod atomi', 'regular', fs, gc)
    # (5) sarlavhada "pi -bog'larning": ortiqcha oraliqni yopish
    L.rt(pg, '-bog\u2018larning hosil bo\u2018lishi', '-bog\u2018larning hosil bo\u2018lishi',
         dx=-1.7, bg=(1.0, 1.0, 0.4), pad=0)

    # ---------------- 54-bet ----------------
    pg = doc[53]
    # (6) sp2-sp3 yozuvi C2-C3 bog'i yoniga, "sigma:" belgisi bilan
    L.cover(pg, (402.0, 162.4, 443.5, 179.2), WHITE)
    mc = hexc(0x7b0d2a)
    x = 467.0
    x = T(L, pg, x, 173.4, '\U0001d70e', 'math', 11.5, mc)
    x = T(L, pg, x, 173.4, ': sp', 'bold', 11.5, mc)
    x = T(L, pg, x, 169.6, '2', 'bold', 8.1, mc)
    x = T(L, pg, x, 173.4, '\u2013sp', 'bold', 11.5, mc)
    T(L, pg, x, 169.6, '3', 'bold', 8.1, mc)

    # ---------------- 55-bet ----------------
    pg = doc[54]
    # (7) tetrametiletilen qutisi tepasidagi ortiqcha xira chiziq
    L.cover(pg, (185.0, 566.75, 410.0, 567.2), WHITE)
    # (8) pastki izoh qutisi: yumaloq burchak va pastdan bo'shliq
    extend_frame_and_box(L, pg, 51.1, 543.75, 731.8, 741.5, 743.3, 65.5, 529.8, 731.3, 736.4, rbox=7)

    # ---------------- 56-bet ----------------
    pg = doc[55]
    pn = 55
    LX = (65.5, 290.7)
    RX = (304.6, 529.8)
    # 1-qator
    fix_cell(L, doc, pg, pn, *LX, 343.4, 347.8, (128.5, 321.9, 227.7, 336.1), 0)
    fix_cell(L, doc, pg, pn, *RX, 343.1, 347.8, (367.6, 321.9, 466.8, 336.1), 0)
    # 2-qator
    fix_cell(L, doc, pg, pn, *LX, 458.1, 462.5, (110.5, 444.0, 245.7, 460.2), -4.5)
    fix_cell(L, doc, pg, pn, *RX, 457.7, 462.5, (347.8, 445.0, 486.6, 459.1), -3.8)
    # 3-qator
    fix_cell(L, doc, pg, pn, *LX, 609.4, 614.2, (108.7, 596.7, 247.5, 610.8), -3.8)
    fix_cell(L, doc, pg, pn, *RX, 609.4, 614.2, (353.1, 602.5, 481.2, 616.7), -9.8,
             cap=(350.5, 583.0, 484.0, 598.8), dy_cap=-9.5)
    # 4-qator
    fix_cell(L, doc, pg, pn, *LX, 760.2, 764.6, (98.3, 744.4, 257.9, 760.6), -2.8)
    fix_cell(L, doc, pg, pn, *RX, 759.9, 764.6, (337.4, 744.4, 497.0, 760.6), -3.1)

    # ---------------- 57-bet ----------------
    pg = doc[56]
    pn = 56
    # 1-qator
    fix_cell(L, doc, pg, pn, *LX, 191.6, 196.0, (95.4, 173.2, 260.8, 189.4), 0)
    fix_cell(L, doc, pg, pn, *RX, 191.2, 196.0, (334.4, 173.9, 499.9, 190.1), -1.5)
    # 2-qator: ikkala quti pastga cho'ziladi, yozuv va IUPAK chizig'idan yuqoriga
    yb = 337.6
    for (xl, xr, yU, yL) in ((65.5, 290.7, 328.9, 333.4), (304.6, 529.8, 328.9, 333.4)):
        L.cover(pg, (xl - 0.9, yU - 7.6, xr + 0.9, yL + 0.8), WHITE)
    # chap quti: tavsif va pill 6 pt yuqoriga
    respan(L, doc, pg, pn, (119.0, 305.0, 238.0, 321.0), 0, -6.0)
    move_pill(L, doc, pg, pn, (89.2, 324.9, 267.0, 341.1), -6.0)
    # o'ng quti: pill qayta chiziladi (yangi chiziq ostida qolmasligi uchun)
    move_pill(L, doc, pg, pn, (344.8, 310.6, 489.5, 326.8), 0.0)
    for (xl, xr) in ((65.86, 290.33), (305.0, 529.4)):
        bottom_path(page=pg, x0=xl, x1=xr, ytop=328.9 - 7.7, yb=yb, r=7.0, color=CYAN, width=0.75, dashes=DASH)
    # (16) vinil formulasi: "CH2=CH-," (tushib qolgan chiziqcha)
    pg = doc[56]
    L.cover(pg, (129.5, 551.5, 141.2, 569.2), BOXC)
    x = T(L, pg, 129.6, 564.0, '\u2013', 'regular', 11.95)
    T(L, pg, x, 564.0, ',', 'regular', 11.95)

    # ---------------- 59-bet ----------------
    pg = doc[58]
    # (21) rasmlar tartibi: sis chapda, trans o'ngda; yozuvlar kichik harfda
    src = L.orig(doc, 58)
    dx = 233.0
    ya, yb2 = 383.0, 531.0
    A = pymupdf.Rect(70.0, ya, 303.0, yb2)
    B = pymupdf.Rect(303.0, ya, 536.0, yb2)
    L.cover(pg, A, WHITE)
    L.cover(pg, B, WHITE)
    pg.show_pdf_page(A + (dx, 0, dx, 0), src, 58, clip=A, overlay=True)
    pg.show_pdf_page(B + (-dx, 0, -dx, 0), src, 58, clip=B, overlay=True)
    cg = hexc(0x9a9a9a)
    L.cover(pg, (150.5, 534.5, 222.0, 549.5), WHITE)
    L.cover(pg, (389.5, 534.5, 449.5, 549.5), WHITE)
    for s, cxm in (('sis-buten-2', 186.3), ('trans-buten-2', 419.5)):
        w = tw(L, s, 'regular', 11.96)
        T(L, pg, cxm - w / 2, 545.1, s, 'regular', 11.96, cg)

    # ---------------- 60-bet ----------------
    pg = doc[59]
    # (24) 3-metilpenten-2: o'rinbosarlar 4 xil emas
    L.cover(pg, (97.0, 311.9, 229.9, 326.6), BOXC)
    words = ['ikkalasida', 'ham', 'turlicha']
    fs = 12.1
    ws = [tw(L, w, 'bold', fs) for w in words]
    gap = (229.4 - 97.7 - sum(ws)) / (len(words) - 1)
    x = 97.7
    for w, wd in zip(words, ws):
        T(L, pg, x, 322.1, w, 'bold', fs)
        x += wd + gap
    # (25) Z/E qoidasi: ustunlik (sodda holda Mr bo'yicha)
    L.cover(pg, (72.5, 214.0, 531.5, 231.8), WHITE)
    L.cover(pg, (64.8, 231.9, 531.5, 245.8), WHITE)
    R, B_, Bt = ('regular', 11.7, (0, 0, 0)), ('bold', 12.0, (0, 0, 0)), ('bold', 11.8, hexc(0x138f94))
    toks = [('Ustun', B_), ('(sodda', B_), ('holda', B_), ('Mr', B_), ('katta)', B_),
            ('radikallar', R), ('bir', B_), ('tomonda', B_), ('bo\u2018lsa', R), ('\u2014', R),
            ('Z', Bt), ('izomer,', R), ('har', B_), ('xil', B_), ('tomonda', B_), ('bo\u2018lsa', R),
            ('\u2014', R), ('E', Bt), ('izomer', R), ('hisoblanadi.', R)]
    W1 = 529.7 - 73.7
    spc = 3.4
    line, wsum = [], 0.0
    i = 0
    while i < len(toks):
        w = tw(L, toks[i][0], toks[i][1][0], toks[i][1][1])
        add = w + (spc if line else 0)
        if wsum + add > W1:
            break
        line.append(toks[i]); wsum += add; i += 1
    rest = toks[i:]
    n = len(line)
    glyphw = sum(tw(L, t[0], t[1][0], t[1][1]) for t in line)
    gap = (W1 - glyphw) / (n - 1)
    x = 73.7
    for t, (fk, sz, col) in line:
        x = T(L, pg, x, 227.6, t, fk, sz, col) + gap
    x = 65.9
    for t, (fk, sz, col) in rest:
        x = T(L, pg, x, 241.0, t, fk, sz, col) + 3.9
    # (27) C5H10: sikloalkanlar 6 ta (1,2-dimetilsiklopropanning sis/trans shakllari), jami 12
    L.rt(pg, '5', '6', occ=[i for i, r in enumerate(pg.search_for('5')) if abs(r.x0 - 409.4) < 3 and abs(r.y0 - 659.7) < 3][0])
    L.rt(pg, '11', '12', occ=[i for i, r in enumerate(pg.search_for('11')) if abs(r.x0 - 500.0) < 3 and abs(r.y0 - 659.7) < 3][0])
    src60 = L.orig(doc, 59)
    for (sx0, sx1) in ((404.0, 421.0), (496.0, 516.0)):
        strip = pymupdf.Rect(sx0, 658.4, sx1, 661.2)
        pg.show_pdf_page(strip, src60, 59, clip=strip, overlay=True)
    L.cover(pg, (271.8, 690.6, 299.0, 708.0), WHITE)
    x = T(L, pg, 272.4, 703.8, '6 ta', 'bold', 12.12)
    T(L, pg, x, 703.8, ' (sis- va trans-1,2-dimetilsiklopropan bilan).', 'regular', 11.8)
    # (26) pastki izoh qutisi (Z/E): yumaloq burchak va bo'shliq
    extend_frame_and_box(L, pg, 51.1, 543.75, 339.6, 346.2, 348.8, 65.5, 529.8, 338.8, 343.3, rbox=7)
