"""Part 2, group 7: printed pages 249-267 (PDF index = printed page - 143).

All edits paint over the old spot and redraw it as vector text / drawings.
"""
import math, os, re
import pymupdf

LIB = '/usr/share/fonts/truetype/liberation/'
TEXDIR = '/usr/share/texmf/fonts/opentype/public/lm/'
FONTS = {
    'r': TEXDIR + 'lmroman10-regular.otf',
    'b': TEXDIR + 'lmroman10-bold.otf',
    'gr': LIB + 'LiberationSerif-Regular.ttf',
    'gb': LIB + 'LiberationSerif-Bold.ttf',
    'm': '/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf',
}
_F = {}


def col(h):
    return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)


INK, BODY, CINK = col(0x222222), col(0x222222), col(0x1c1c28)
PURPLE, TEAL, DTEAL, CTEAL, GREY = col(0x6a4fd6), col(0x15a0a3), col(0x0b7480), col(0x11898c), col(0x555555)
BLACK, WHITE = (0, 0, 0), (1, 1, 1)
YELLOW = (1, 1, 0.4)
BLUEBOX = (0.831, 0.925, 0.953)
MAROON = (0.482, 0.051, 0.165)
CYAN = (0.0, 0.8, 1.0)


def font(k):
    if k not in _F:
        _F[k] = pymupdf.Font(fontfile=FONTS[k])
    return _F[k]


def _glyphs(s, k, size):
    """split markup (_{sub} ^{sup}) into (char, fontkey, size, dy)"""
    out = []
    for m in re.finditer(r'_\{([^}]*)\}|\^\{([^}]*)\}|([^_^]+|[_^])', s):
        if m.group(1) is not None:
            part, sz, dy = m.group(1), size * 0.72, size * 0.17
        elif m.group(2) is not None:
            part, sz, dy = m.group(2), size * 0.72, -size * 0.36
        else:
            part, sz, dy = m.group(3), size, 0
        run, rk = '', None
        for ch in part:
            key = k if font(k).has_glyph(ord(ch)) else ('gb' if k == 'b' else 'gr')
            if key != rk and run:
                out.append((run, rk, sz, dy))
                run = ''
            rk = key
            run += ch
        if run:
            out.append((run, rk, sz, dy))
    return out


def width(s, k='r', size=10, sp=None):
    w = 0
    for t, key, sz, _ in _glyphs(s, k, size):
        w += font(key).text_length(t, sz)
        if sp is not None:
            w += t.count(' ') * (sp - font(key).text_length(' ', sz))
    return w


def tx(page, x, y, s, k='r', size=10, color=BLACK, sp=None):
    """draw at baseline (x,y); sp = forced word-space width. returns end x"""
    for t, key, sz, dy in _glyphs(s, k, size):
        words = [t] if sp is None else re.split('( )', t)
        for w in words:
            if not w:
                continue
            if w == ' ' and sp is not None:
                x += sp
                continue
            page.insert_text((x, y + dy), w, fontname='R7' + key, fontfile=FONTS[key], fontsize=sz,
                             color=color, overlay=True)
            x += font(key).text_length(w, sz)
    return x


def runs(page, x, y, parts, size, sp=None):
    """parts = [(text, fontkey, color), ...]"""
    for s, k, c in parts:
        x = tx(page, x, y, s, k, size, c, sp)
    return x


def ctr(page, cx, y, s, k='r', size=10, color=BLACK):
    return tx(page, cx - width(s, k, size) / 2, y, s, k, size, color)


def box(page, r, color=WHITE, rad=None):
    r = pymupdf.Rect(r)
    radius = None if not rad else min(0.5, rad / min(r.width, r.height))
    page.draw_rect(r, color=None, fill=color, width=0, radius=radius, overlay=True)


def ln(page, p1, p2, color=BLACK, w=0.9, dashes=None, cap=1):
    page.draw_line(p1, p2, color=color, width=w, dashes=dashes, lineCap=cap, overlay=True)


def circ(page, c, r, fill, color=None, w=0.5):
    page.draw_circle(c, r, color=color, fill=fill, width=w if color else 0, overlay=True)


def poly(page, pts, fill, color=None, w=0.5):
    page.draw_polyline(list(pts) + [pts[0]], color=color, fill=fill, width=w if color else 0,
                       closePath=True, overlay=True)


def tri(page, x, y, s=7.0, color=(0.067, 0.537, 0.549)):
    poly(page, [(x, y - s), (x + s, y - s / 2), (x, y)], color)


def badge(page, c, label):
    circ(page, c, 10.4, MAROON)
    ctr(page, c[0], c[1] + 3.3, label, 'b', 9.6, WHITE)


# ---------------------------------------------------------------- 250
def p250(doc, L, pg):
    # treonin: remove the squashed blue blob, give OH its own highlight
    box(pg, (386.8, 186.5, 396.6, 213.2))
    box(pg, (393.0, 190.4, 422.4, 212.8), BLUEBOX, 5)
    ln(pg, (407.6, 209.2), (407.6, 220.6), col(0x085468), 1.02, cap=0)
    tx(pg, 397.8, 204.5, 'OH', 'r', 13.08, col(0x085468))


# ---------------------------------------------------------------- 251
def p251(doc, L, pg):
    box(pg, (56.0, 589.6, 540.0, 637.0))
    S = 11.36
    tri(pg, 57.4, 600.6, 7.6)
    runs(pg, 68.4, 600.6, [('4. Optik izomeriya:', 'b', PURPLE),
                           (' α-aminokislotalarda (glitsindan tashqari) α-uglerod ', 'r', BODY),
                           ('asimmetrik', 'b', BODY)], S)
    runs(pg, 57.5, 616.9, [('(4 xil o‘rinbosar), shuning uchun ', 'r', BODY), ('L-', 'b', PURPLE),
                           (' va ', 'r', BODY), ('D-', 'b', PURPLE),
                           (' shakllar — bir-birining ko‘zgudagi aksi.', 'r', BODY)], S)
    runs(pg, 57.5, 633.1, [('Oqsillar faqat ', 'r', BODY), ('L-aminokislotalardan', 'b', BODY),
                           (' tuziladi.', 'r', BODY)], S)


# ---------------------------------------------------------------- 252
def p252(doc, L, pg):
    box(pg, (70.5, 110.3, 535.0, 124.6))
    S, y = 11.36, 120.9
    x = tx(pg, 71.9, y, 'erimaydi; t', 'r', S, BODY)
    x = tx(pg, x + 0.4, y + 2.0, 'suyuq.', 'r', 8.0, BODY)
    runs(pg, x, y, [(' ', 'r', BODY), ('yuqori', 'b', PURPLE), (' (200–350°C, odatda ', 'r', BODY),
                    ('parchalanish bilan', 'b', PURPLE), ('). ', 'r', BODY), ('Mazasi:', 'b', PURPLE),
                    (' glitsin —', 'r', BODY)], S)


# ---------------------------------------------------------------- 253
def p253(doc, L, pg):
    # stray solid line under the frame top
    box(pg, (43.8, 72.6, 57.3, 75.6))
    box(pg, (341.4, 72.6, 541.4, 75.6))
    # oxygen coefficient in the combustion equation
    box(pg, (144.6, 195.3, 190.2, 207.3), (1.0, 0.855, 0.867))
    tx(pg, 145.5, 203.3, '(6n−3)O_{2}', 'r', 10.33, BODY)


# ---------------------------------------------------------------- 254
def p254(doc, L, pg):
    ctr(pg, 306.5, 147.5, 'oqsillar', 'b', 35.38, BLACK)
    box(pg, (58.3, 663.7, 554.8, 667.0))


# ---------------------------------------------------------------- 255 / 256 / 258
def digit(pg, x, y, d):
    box(pg, (x - 0.3, y - 10.6, x + width('4', 'b', 12.91) + 0.1, y + 0.8), YELLOW)
    tx(pg, x, y, d, 'b', 12.91, INK)


def p255(doc, L, pg):
    box(pg, (43.8, 481.8, 541.4, 485.0))
    digit(pg, 66.4, 504.0, '3')


def p256(doc, L, pg):
    digit(pg, 80.7, 95.5, '4')
    digit(pg, 80.7, 272.3, '5')
    box(pg, (266.0, 350.6, 342.0, 361.0))
    ctr(pg, 303.8, 358.2, 'fenilalanin (Fen)', 'b', 8.22, DTEAL)


def p258(doc, L, pg):
    box(pg, (317.0, 666.0, 393.0, 676.6))
    ctr(pg, 355.1, 673.9, 'fenilalanin (Fen)', 'b', 8.22, DTEAL)


# ---------------------------------------------------------------- 257
def p257(doc, L, pg):
    pno = pg.number
    src = L.orig(doc, pno)
    # heading
    box(pg, (84.0, 251.0, 320.0, 275.5))
    t = 'Peptidlarning gidrolizi'
    box(pg, (85.4, 252.4, 93.1 + width(t, 'b', 12.91) + 8, 274.0), YELLOW, 5)
    tx(pg, 93.1, 267.0, t, 'b', 12.91, CINK)
    # hydrolysis 1: the whole equation at 95% so the second product fits on the line
    box(pg, (50.0, 309.5, 536.0, 370.0))
    k, x0, y0 = 0.95, 53.5, 312.0
    clip = pymupdf.Rect(53.5, 309.5, 440.0, 352.0)
    y0 = 309.5 + 1.0
    pg.show_pdf_page(pymupdf.Rect(x0, y0, x0 + clip.width * k, y0 + clip.height * k), src, pno,
                     clip=clip, overlay=True)
    Y = lambda y: y0 + (y - clip.y0) * k
    ax = x0 + (436.6 - clip.x0) * k + 5.5
    s = 'H_{2}N–CH(CH_{3})–COOH'
    end = tx(pg, ax, Y(326.7), s, 'r', 9.92 * k, CINK)
    mid = (ax + end) / 2
    box(pg, (mid - 14, Y(338.4), mid + 14, Y(339.2)), (0.71, 0.906, 0.914))
    ctr(pg, mid, Y(347.6), 'alanin', 'b', 7.75 * k, DTEAL)
    # hydrolysis 2 moved up a little into the freed space
    r = pymupdf.Rect(50.0, 372.0, 480.0, 416.0)
    box(pg, r)
    pg.show_pdf_page(r + (0, -9, 0, -9), src, pno, clip=r, overlay=True)


# ---------------------------------------------------------------- 259
def p259(doc, L, pg):
    box(pg, (43.8, 80.2, 541.4, 83.4))
    box(pg, (56.5, 684.5, 540.0, 700.2))
    y, S = 695.6, 12.45
    parts = [('tabiiy ', 'r', BLACK), ('biopolimerlar', 'b', TEAL), ('. M', 'r', BLACK)]
    x = runs(pg, 58.1, y, parts, S, sp=3.5)
    x = tx(pg, x, y + 1.9, 'r', 'r', 9.1, BLACK)
    runs(pg, x, y, [(' ', 'r', BLACK), ('10 000', 'b', TEAL), (' dan ', 'r', BLACK),
                    ('millionlargacha', 'b', TEAL), ('. «Protos» — birinchi, asosiy.', 'r', BLACK)], S, sp=3.5)


# ---------------------------------------------------------------- 260
def p260(doc, L, pg):
    box(pg, (70.5, 477.6, 400.0, 491.8))
    tx(pg, 72.3, 488.5, 'oqsillarida ko‘p hollarda lizin va triptofan yetishmaydi).', 'r', 12.45, BLACK)


# ---------------------------------------------------------------- 261
def p261(doc, L, pg):
    box(pg, (53.0, 169.0, 535.0, 183.4))
    runs(pg, 54.3, 179.5, [('tuzilishning eng mustahkam bog‘i; ', 'r', CINK), ('insulin', 'b', CTEAL),
                           ('da 2 ta zanjirni 2 ta disulfid ko‘prik bog‘laydi.', 'r', CINK)], 11.36)
    box(pg, (383.0, 256.0, 536.0, 285.0))
    tx(pg, 384.6, 266.0, '2°, 3° va 4° tuzilish buziladi,', 'r', 10.85, CINK)
    tx(pg, 384.6, 281.5, '1° saqlanadi; qaytmas cho‘kma', 'r', 10.85, CINK)
    badge(pg, (67.0, 552.9), '2.1')


# ---------------------------------------------------------------- 262 (pictures)
def atom(pg, c, el, r=6.2):
    fill, ink, edge = {'N': ((0.11, 0.25, 0.62), WHITE, None), 'C': ((0.76, 0.76, 0.79), BLACK, None),
                       'O': ((0.84, 0.16, 0.13), WHITE, None), 'H': (WHITE, BLACK, (0.25, 0.25, 0.25)),
                       'R': ((0.52, 0.80, 0.58), BLACK, None)}[el]
    circ(pg, c, r, fill, edge, 0.7)
    ctr(pg, c[0], c[1] + r * 0.47, el, 'b', r * 1.33, ink)


def hbond(pg, p1, p2):
    ln(pg, p1, p2, (0.85, 0.1, 0.1), 1.8, dashes='[0.1 3.2] 0')


def double(pg, p1, p2, gap=1.5):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    d = math.hypot(dx, dy)
    ox, oy = -dy / d * gap, dx / d * gap
    for s in (1, -1):
        ln(pg, (p1[0] + s * ox, p1[1] + s * oy), (p2[0] + s * ox, p2[1] + s * oy), BLACK, 0.9)


def helix(pg):
    cx, y0, a, b, p, w = 212.0, 360.0, 40.0, 8.0, 50.0, 13.0

    def pt(th, off):
        return (cx + a * math.sin(th), y0 + p * th / (2 * math.pi) + b * math.cos(th) + off)

    def seg(t0, t1, fill):
        ts = [t0 + (t1 - t0) * i / 30 for i in range(31)]
        poly(pg, [pt(t, -w / 2) for t in ts] + [pt(t, w / 2) for t in ts[::-1]], fill,
             (0.05, 0.36, 0.66), 0.5)

    h = math.pi / 2
    for i in range(3):                                  # back halves
        seg(h + 4 * h * i, 3 * h + 4 * h * i, (0.10, 0.45, 0.76))
    for i in range(3):                                  # front halves
        seg(-h + 4 * h * i, h + 4 * h * i, (0.42, 0.74, 0.95))
    mids = []
    for gap, dx in ((0, -24), (0, 8), (1, -10), (1, 24)):
        th = math.asin(dx / a) + 4 * h * gap
        x = cx + dx
        top = pt(th, w / 2)[1]
        bot = pt(th + 4 * h, -w / 2)[1]
        c, o = (x, top - 3.5), (x, top + 7.5)
        n, hh = (x, bot + 3.5), (x, bot - 7.5)
        double(pg, c, o, 1.3)
        ln(pg, n, hh, BLACK, 0.9)
        hbond(pg, (x, o[1] + 6.5), (x, hh[1] - 6.0))
        for c_, el in ((c, 'C'), (o, 'O'), (n, 'N'), (hh, 'H')):
            atom(pg, c_, el, 4.9)
        mids.append((x, (o[1] + hh[1]) / 2))
    return mids


def sheet(pg):
    x0, dx, yt, yb, v = 292.0, 28.0, 393.0, 459.0, 20.0
    xs = [x0 + dx * i for i in range(9)]
    gold, edge = (1.0, 0.86, 0.38), (0.86, 0.66, 0.1)
    l, r = x0 - 14, xs[-1] + 9
    poly(pg, [(l, yt - 9), (r, yt - 9), (r, yt - 15), (r + 17, yt), (r, yt + 15), (r, yt + 9), (l, yt + 9)],
         gold, edge, 0.6)
    l2, r2 = x0 - 9, xs[-1] + 14
    poly(pg, [(r2, yb - 9), (l2, yb - 9), (l2, yb - 15), (l2 - 17, yb), (l2, yb + 15), (l2, yb + 9), (r2, yb + 9)],
         gold, edge, 0.6)
    for y in (yt, yb):
        ln(pg, (xs[0], y), (xs[-1], y), BLACK, 1.0)
    # residues alternate: both N-H and C=O point to the partner strand, then both away
    top = [('N', 'Ca', 'C')] * 3
    bot = [('C', 'Ca', 'N')] * 3          # antiparallel strand, N -> C from right to left
    for strand, y, inward in ((top, yt, 1), (bot, yb, -1)):
        for res in range(3):
            d = inward if res != 1 else -inward
            for j, kind in enumerate(strand[res]):
                x = xs[3 * res + j]
                if kind == 'N':
                    ln(pg, (x, y), (x, y + d * v), BLACK, 0.9)
                    atom(pg, (x, y + d * v), 'H')
                    atom(pg, (x, y), 'N')
                elif kind == 'C':
                    double(pg, (x, y), (x, y + d * v))
                    atom(pg, (x, y + d * v), 'O')
                    atom(pg, (x, y), 'C')
                else:
                    out = -inward
                    ln(pg, (x, y), (x, y + out * v), BLACK, 0.9)
                    atom(pg, (x, y + out * v), 'R')
                    atom(pg, (x, y), 'C')
    for i in (0, 2, 6, 8):
        hbond(pg, (xs[i], yt + v + 8), (xs[i], yb - v - 7.5))


def p262(doc, L, pg):
    badge(pg, (80.9, 249.0), '2.2')
    badge(pg, (80.9, 554.8), '2.3')
    box(pg, (126.6, 339.0, 546.0, 500.5))
    box(pg, (447.0, 500.0, 546.0, 516.5))
    box(pg, (118.0, 416.9, 128.0, 420.4))                 # stub of the old pointer
    box(pg, (168.0, 500.0, 447.0, 527.0))
    ln(pg, (168.0, 523.1), (447.0, 523.1), CYAN, 0.68, dashes='[3.42 2.28] 0', cap=0)
    mids = helix(pg)
    # "vodorod bog'i" pointer
    mx, my = mids[0]
    a0, a1 = (128.0, 416.5), (mx - 5.0, my + 0.6)
    ln(pg, a0, a1, MAROON, 1.1)
    ang = math.atan2(a1[1] - a0[1], a1[0] - a0[0])
    for s in (0.45, -0.45):
        ln(pg, a1, (a1[0] - 6 * math.cos(ang + s), a1[1] - 6 * math.sin(ang + s)), MAROON, 1.1)
    sheet(pg)
    for cx, g, t in ((212.0, '\U0001d6fc', '-spiral'), (403.0, '\U0001d6fd', '-qatlam')):
        wg = width(g, 'm', 12.45)
        wd = wg + width(t, 'b', 11.94)
        box(pg, (cx - wd / 2 - 11, 500.5, cx + wd / 2 + 11, 519.5), BLUEBOX, 5)
        tx(pg, cx - wd / 2, 514.0, g, 'm', 12.45, TEAL)
        tx(pg, cx - wd / 2 + wg, 514.0, t, 'b', 11.94, TEAL)


# ---------------------------------------------------------------- 263
def heme(pg, cx, cy, bl):
    """iron protoporphyrin IX (heme b), standard Fischer numbering"""
    def P(x, y):
        return (cx + x * bl, cy - y * bl)

    r2 = math.sqrt(0.5)
    at, ct = {}, {}
    dirs = {'A': (-1, 1), 'B': (1, 1), 'C': (1, -1), 'D': (-1, -1)}
    side = {'A': ('t', 'l'), 'B': ('t', 'r'), 'C': ('b', 'r'), 'D': ('b', 'l')}
    d = 1.38
    for k, (sx, sy) in dirs.items():
        u = (sx * r2, sy * r2)
        v = (-u[1], u[0])
        at[k + 'N'] = (d * u[0], d * u[1])
        for s in (1, -1):
            ca = ((d + 0.588) * u[0] + s * 0.809 * v[0], (d + 0.588) * u[1] + s * 0.809 * v[1])
            cb = ((d + 1.539) * u[0] + s * 0.5 * v[0], (d + 1.539) * u[1] + s * 0.5 * v[1])
            nm = side[k][0] if abs(ca[1]) > abs(ca[0]) else side[k][1]
            at[k + 'a' + nm], at[k + 'b' + nm] = ca, cb
        ct[k] = ((d + 0.69) * u[0], (d + 0.69) * u[1])
    at.update({'Mt': (0, 2.5), 'Mr': (2.5, 0), 'Mb': (0, -2.5), 'Ml': (-2.5, 0)})

    def bond(i, j, order=1, toward=(0, 0)):
        p, q = at[i], at[j]
        ln(pg, P(*p), P(*q), BLACK, 0.95)
        if order == 2:
            dx, dy = q[0] - p[0], q[1] - p[1]
            n = math.hypot(dx, dy)
            ox, oy = -dy / n, dx / n
            if ox * (toward[0] - p[0]) + oy * (toward[1] - p[1]) < 0:
                ox, oy = -ox, -oy
            g = 0.17
            ln(pg, P(p[0] + 0.14 * dx + g * ox, p[1] + 0.14 * dy + g * oy),
               P(q[0] - 0.14 * dx + g * ox, q[1] - 0.14 * dy + g * oy), BLACK, 0.95)

    dbl = {'A': {('a0', 'b0'), ('a1', 'b1')}, 'B': {('N', 'a1'), ('b0', 'b1')},
           'C': {('b0', 'b1')}, 'D': {('N', 'a0'), ('b0', 'b1')}}
    for k in 'ABCD':
        s0, s1 = side[k]                       # s0 = top/bottom side, s1 = left/right side
        for i, j, tag in (('N', 'a' + s0, ('N', 'a0')), ('a' + s0, 'b' + s0, ('a0', 'b0')),
                          ('b' + s0, 'b' + s1, ('b0', 'b1')), ('b' + s1, 'a' + s1, ('a1', 'b1')),
                          ('a' + s1, 'N', ('N', 'a1'))):
            bond(k + i, k + j, 2 if tag in dbl[k] else 1, ct[k])
    # meso bridges
    for m, i, j, di in (('Mt', 'Aat', 'Bat', 'Bat'), ('Mr', 'Bar', 'Car', 'Car'),
                        ('Mb', 'Cab', 'Dab', 'Cab'), ('Ml', 'Dal', 'Aal', 'Dal')):
        bond(m, i, 2 if i == di else 1)
        bond(m, j, 2 if j == di else 1)
    for k in 'AC':
        ln(pg, P(*at[k + 'N']), P(0, 0), BLACK, 0.95)
    for k in 'BD':
        ln(pg, P(*at[k + 'N']), P(0, 0), BLACK, 0.95, dashes='[2.2 2] 0', cap=0)
    for k in 'ABCD':
        c = P(*at[k + 'N'])
        circ(pg, c, 5.4, WHITE)
        ctr(pg, c[0], c[1] + 3.0, 'N', 'b', 9.0, col(0x1c3f9e))
    circ(pg, P(0, 0), 10.2, col(0xd35400))
    ctr(pg, cx, cy + 3.0, 'Fe^{2+}', 'b', 8.8, WHITE)

    fs = 8.4
    subs = [('Aal', 'Abl', 'CH_{3}', 'l'), ('Aat', 'Abt', 'CH=CH_{2}', 't'),
            ('Bat', 'Bbt', 'CH_{3}', 't'), ('Bar', 'Bbr', 'CH=CH_{2}', 'r'),
            ('Car', 'Cbr', 'CH_{3}', 'r'), ('Cab', 'Cbb', 'CH_{2}CH_{2}COOH', 'bR'),
            ('Dab', 'Dbb', 'CH_{2}CH_{2}COOH', 'bL'), ('Dal', 'Dbl', 'CH_{3}', 'l')]
    for _, cb, label, where in subs:
        k = cb[0]
        p = at[cb]
        vx, vy = p[0] - ct[k][0], p[1] - ct[k][1]
        n = math.hypot(vx, vy)
        q = (p[0] + 0.78 * vx / n, p[1] + 0.78 * vy / n)
        ln(pg, P(*p), P(*q), BLACK, 0.95)
        X, Y = P(*q)
        w = width(label, 'r', fs)
        if where == 'l':
            tx(pg, X - w - 1.0, Y + 2.8, label, 'r', fs, BLACK)
        elif where == 'r':
            tx(pg, X + 1.0, Y + 2.8, label, 'r', fs, BLACK)
        elif where == 't':
            tx(pg, X - 8, Y - 2.2, label, 'r', fs, BLACK)
        elif where == 'bR':
            tx(pg, X - 11, Y + 7.6, label, 'r', fs, BLACK)
        else:
            tx(pg, X - w + 11, Y + 7.6, label, 'r', fs, BLACK)


def p263(doc, L, pg):
    pno = pg.number
    src = L.orig(doc, pno)
    badge(pg, (66.9, 276.4), '2.4')
    # yellow label: widen
    t = 'Bir nechta polipeptid zanjiri'
    w = width(t, 'b', 11.37)
    box(pg, (340.0, 263.0, 540.5, 290.0))
    box(pg, (527.3 - w - 18, 263.9, 527.3, 288.9), YELLOW, 5)
    tx(pg, 527.3 - w - 9, 279.6, t, 'b', 11.37, BLACK)
    # haemoglobin picture + chain labels 14 pt higher, so the caption fits inside the frame
    dy = -14.0
    old = pymupdf.Rect(56.0, 405.0, 376.0, 590.0)
    box(pg, (46.0, 396.0, 540.0, 598.5))
    pg.show_pdf_page(old + (0, dy, 0, dy), src, pno, clip=old, overlay=True)
    box(pg, (134.0, 401.0, 306.0, 405.4))
    patch = pymupdf.Rect(322.0, 594.0, 482.0, 608.0)       # clean piece of the frame bottom
    box(pg, (172.0, 594.0, 332.0, 608.0))
    pg.show_pdf_page(patch + (-150, 0, -150, 0), src, pno, clip=patch, overlay=True)
    ctr(pg, 219.2, 602.6 + dy, 'Gemoglobin', 'b', 12.45, BLACK)
    # heme b
    ctr(pg, 455.0, 418.3 + dy, 'Gem guruhi', 'b', 12.45, BLACK)
    heme(pg, 449.0, 491.5, 17.0)


# ---------------------------------------------------------------- 264
def p264(doc, L, pg):
    S = 11.37
    box(pg, (437.5, 69.8, 505.0, 82.0))
    tx(pg, 438.8, 79.4, 'Mioglobin,', 'r', S, BLACK)

    def cell(old, new, k='r'):
        hit = pg.search_for(old)[0]
        base = None
        for b in pg.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                for s in l['spans']:
                    if pymupdf.Rect(s['bbox']).intersects(hit) and old[:3] in s['text']:
                        base = (s['origin'][1], s['size'], col(s['color']))
        y, size, c = base
        box(pg, (hit.x0 - 0.3, y - 10, 540.0, y + 3.4))
        tx(pg, hit.x0, y, new, k, size, c)

    cell('(Phe, Tyr,', '(Fen, Tir,')
    cell('(Cys, Met)', '(Sis, sistin)')


# ---------------------------------------------------------------- 265
def p265(doc, L, pg):
    pno = pg.number
    src = L.orig(doc, pno)
    box(pg, (43.6, 73.4, 541.0, 76.8))
    # solid overlay on the left edge of the dashed frame
    box(pg, (41.6, 218.6, 44.6, 286.5))
    ln(pg, (43.0, 219.0), (43.0, 286.0), CYAN, 0.65, dashes='[3.4 2.3] 0', cap=0)
    # biuret product: no invented charge
    box(pg, (255.5, 185.5, 325.0, 202.0))
    box(pg, (252.0, 204.0, 325.0, 218.0))
    end = tx(pg, 258.3, 196.8, 'Cu(II)–peptid kompleksi', 'r', 10.33, BODY)
    mid = (258.3 + end) / 2
    box(pg, (258.3, 205.3, end, 206.1), (0.71, 0.906, 0.914))
    ctr(pg, mid, 215.4, 'binafsha kompleks', 'b', 7.44, DTEAL)
    # cysteine heading
    t = '3. Sistein (Fol) reaksiyasi (oltingugurt: Sis, sistin)'
    box(pg, (56.0, 433.0, 530.0, 459.0))
    box(pg, (57.4, 434.5, 66.4 + width(t, 'b', 12.91) + 9, 457.6), YELLOW, 5)
    tx(pg, 66.4, 451.4, t, 'b', 12.91, INK)
    # Ruhemann
    name = 'Ruhemann binafshasi'
    shift = width(name, 'r', 10.33) - width('Ruemann binafshasi', 'r', 10.33)
    rest = pymupdf.Rect(370.0, 657.0, 536.0, 678.0)
    box(pg, (272.0, 659.0, 540.0, 676.0))
    tx(pg, 275.9, 670.7, name, 'r', 10.33, BODY)
    pg.show_pdf_page(rest + (shift, 0, shift, 0), src, pno, clip=rest, overlay=True)


# ---------------------------------------------------------------- 266
def p266(doc, L, pg):
    pno = pg.number
    src = L.orig(doc, pno)
    # smell note refers to the whole combustion, not to SO2
    box(pg, (290.0, 117.5, 382.0, 133.0))
    tri(pg, 71.8, 133.2, 6.4)
    tx(pg, 81.0, 133.0, 'oqsil kuyganda kuygan pat/soch hidi chiqadi', 'r', 9.8, GREY)
    # close the gap left by the wide underline that was under SO2
    box(pg, (297.0, 101.0, 348.0, 117.0))
    tx(pg, 298.5, 111.7, 'SO_{2}', 'r', 10.33, BODY)
    # bullets after "Katalitik" one line down, editor's note removed, frame shortened
    d = 18.2
    rest = pymupdf.Rect(60.0, 270.0, 552.0, 372.0)
    box(pg, (60.0, 249.5, 552.0, 433.5))
    tx(pg, 68.6, 261.9, 'pepsin, katalaza); ', 'r', 11.36, CINK)
    runs(pg, 68.6 + width('pepsin, katalaza); ', 'r', 11.36), 261.9,
         [('substratga o‘ta maxsus', 'b', CTEAL), (', past haroratda va ma’lum pH da', 'r', CINK)], 11.36)
    tx(pg, 68.6, 261.9 + d, 'ishlaydi (ko‘pchiligi pH ≈ 7; pepsin pH ≈ 1,5–2).', 'r', 11.36, CINK)
    pg.show_pdf_page(rest + (0, d, 0, d), src, pno, clip=rest, overlay=True)
    bottom = pymupdf.Rect(40.0, 415.0, 572.0, 434.0)
    box(pg, (40.0, 391.0, 572.0, 436.0))
    pg.show_pdf_page(bottom + (0, -27.0, 0, -27.0), src, pno, clip=bottom, overlay=True)


# ---------------------------------------------------------------- 267
def p267(doc, L, pg):
    ctr(pg, 292.6, 210.5, 'ma’lumot', 'b', 30.82, BLACK)
    hit = pg.search_for('Mr(monomer)')[0]
    box(pg, (388.0, hit.y0 - 0.5, 527.0, hit.y1 + 0.5))
    y = None
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if 'monomer)' in s['text'] and pymupdf.Rect(s['bbox']).intersects(hit):
                    y, size, c, x = s['origin'][1], s['size'], col(s['color']), 0
    start = pg.search_for('Mr = n')[0].x0
    box(pg, (start - 0.5, y - 9.5, 527.0, y + 3.4))
    tx(pg, start, y, 'Mr = n · Mr(bo‘g‘in)', 'r', size, c)


PAGES = {250: p250, 251: p251, 252: p252, 253: p253, 254: p254, 255: p255, 256: p256, 257: p257,
         258: p258, 259: p259, 260: p260, 261: p261, 262: p262, 263: p263, 264: p264, 265: p265,
         266: p266, 267: p267}


def apply(doc, L):
    for printed, fn in sorted(PAGES.items()):
        fn(doc, L, doc[printed - 143])
