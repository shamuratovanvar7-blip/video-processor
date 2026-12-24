"""r01: 2-qism, 143-166-betlar (sahifa indeksi = bet - 143).

Korrektura tuzatishlari: matn va formulalar ustidan bo'yab qayta yoziladi (vektor),
sigma-bog' sxemalari, fenol kartochkalari va ramkalar qaytadan chiziladi.
"""
import math
import pymupdf

FDIR = '/usr/share/texmf/fonts/opentype/public/'
FONT = {
    'r': FDIR + 'lm/lmroman12-regular.otf',
    'b': FDIR + 'lm/lmroman12-bold.otf',
    'r10': FDIR + 'lm/lmroman10-regular.otf',
    'b10': FDIR + 'lm/lmroman10-bold.otf',
    'm': FDIR + 'lm-math/latinmodern-math.otf',
}
_F = {}


def rgb(h):
    return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)


BLACK = (0, 0, 0)
WHITE = (1, 1, 1)
TEAL = rgb(0x138f94)
CTEAL = rgb(0x15a0a3)
MAROON = rgb(0x7b0d2a)
NAVY = (0.106, 0.165, 0.42)
CYAN = (0.0, 0.8, 1.0)
YELLOW = (1.0, 1.0, 0.4)
GREY = rgb(0x7f807f)
RED = (1, 0, 0)
TBOX = (0.867, 0.945, 0.949)          # och havorang fon
HBOX = (0.812, 0.937, 0.937)          # formula foni
PBOX = (0.91, 0.851, 0.945)           # binafsha formula foni
THEAD = (0.706, 0.91, 0.91)           # jadval sarlavhasi
DASH = '[3.01 2.0067] 0'


def width(s, font, size):
    if font not in _F:
        _F[font] = pymupdf.Font(fontfile=FONT[font])
    return _F[font].text_length(s, size)


def put(p, x, y, s, font='r', size=11.5, color=BLACK):
    """s matnini chap tomoni x, tayanch chizig'i y bo'lgan joyga yozadi; o'ng chetini qaytaradi"""
    p.insert_text((x, y), s, fontname='R1' + font, fontfile=FONT[font], fontsize=size,
                  color=color, overlay=True)
    return x + width(s, font, size)


def putc(p, cx, y, s, font='r', size=11.5, color=BLACK):
    return put(p, cx - width(s, font, size) / 2, y, s, font, size, color)


def box(p, rect, color=WHITE, radius=0):
    r = pymupdf.Rect(rect)
    rad = None if not radius else min(radius / min(r.width, r.height), 0.5)
    p.draw_rect(r, color=None, fill=color, width=0, radius=rad, overlay=True)


def seg(p, a, b, color=BLACK, width_=0.7, dashes=None):
    p.draw_line(a, b, color=color, width=width_, dashes=dashes, overlay=True)


# ---------------------------------------------------------------- boyitilgan matn

def rich(src, size=11.5, color=BLACK, base='r'):
    """belgilash: **...** yashil qalin, __...__ qora qalin, _{..} indeks, ^{..} daraja,
    {..} matematik shrift.  So'zlar ro'yxati: har so'z = [(matn, font, size, rang, dy)]"""
    words, cur = [], []
    font, col = base, color
    buf, i = '', 0

    def flush():
        nonlocal buf
        if buf:
            cur.append((buf, font, size, col, 0.0))
            buf = ''

    while i < len(src):
        two = src[i:i + 2]
        ch = src[i]
        if two in ('**', '__'):
            flush()
            if font == base:
                font, col = 'b', (TEAL if two == '**' else color)
            else:
                font, col = base, color
            i += 2
        elif two in ('_{', '^{'):
            flush()
            j = src.index('}', i)
            s = src[i + 2:j]
            if two == '_{':
                cur.append((s, 'r10' if font == 'r' else 'b10', size * 0.905, col, size * 0.156))
            else:
                cur.append((s, 'r10' if font == 'r' else 'b10', size * 0.87, col, -size * 0.377))
            i = j + 1
        elif ch == '{':
            flush()
            j = src.index('}', i)
            cur.append((src[i + 1:j], 'm', size * 1.04, col, 0.0))
            i = j + 1
        elif ch == ' ':
            flush()
            if cur:
                words.append(cur)
                cur = []
            i += 1
        else:
            buf += ch
            i += 1
    flush()
    if cur:
        words.append(cur)
    return words


def wwidth(word):
    return sum(width(t, f, s) for t, f, s, c, d in word)


def draw_word(p, x, y, word):
    for t, f, s, c, d in word:
        put(p, x, y + d, t, f, s, c)
        x += width(t, f, s)
    return x


def line_words(p, x, y, words, x1=None, size=11.5):
    """bitta qator; x1 berilsa kenglikka tekislanadi"""
    sp = 0.326 * size
    if x1 is not None and len(words) > 1:
        sp = (x1 - x - sum(wwidth(w) for w in words)) / (len(words) - 1)
    for w in words:
        x = draw_word(p, x, y, w) + sp
    return x - sp


def para(p, words, x_first, x_rest, x1, y, lead=13.45, size=11.5):
    """so'zlarni qatorlarga bo'lib, oxirgisidan boshqalarini tekislab yozadi"""
    lines, cur = [], []
    for w in words:
        x0 = x_first if not lines else x_rest
        need = sum(wwidth(u) for u in cur + [w]) + len(cur) * 0.30 * size
        if cur and need > x1 - x0:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    for n, ln in enumerate(lines):
        line_words(p, x_first if not n else x_rest, y + n * lead, ln,
                   x1 if n < len(lines) - 1 else None, size)
    return len(lines)


def bullet(p, x, y):
    p.draw_polyline([(x, y - 5.8), (x + 6.3, y - 2.0), (x, y + 1.8), (x, y - 5.8)],
                    color=None, fill=NAVY, width=0, overlay=True)


def frame_bottom(p, x0, x1, ytop, ybot):
    """punktir ramkaning yon chiziqlari va yumaloq pastki qismi"""
    R, k = 9.73, 0.548
    sh = p.new_shape()
    sh.draw_line((x0, ytop), (x0, ybot - R))
    sh.draw_bezier((x0, ybot - R), (x0, ybot - R + R * k), (x0 + R - R * k, ybot), (x0 + R, ybot))
    sh.draw_line((x0 + R, ybot), (x1 - R, ybot))
    sh.draw_bezier((x1 - R, ybot), (x1 - R + R * k, ybot), (x1, ybot - R + R * k), (x1, ybot - R))
    sh.draw_line((x1, ybot - R), (x1, ytop))
    sh.finish(color=CYAN, width=0.6, dashes=DASH, closePath=False, fill=None)
    sh.commit(overlay=True)


# ---------------------------------------------------------------- sigma-bog' sxemalari

def atom(p, c, el, r=14.85, k=1.0):
    if el == 'C':
        p.draw_circle(c, r, color=CYAN, fill=TBOX, width=0.6, dashes='[2.0067 1.505] 0', overlay=True)
    else:
        p.draw_circle(c, r, color=(0.6, 0, 0), fill=(1, 1, 0.79), width=0.4, dashes='[2.999 2.999] 0',
                      overlay=True)
    x, y = c
    putc(p, x, y - 1.4 * k, el, 'b', 9.6 * k, BLACK)
    w = width('sp', 'b10', 8 * k) + width('3', 'r10', 5.6 * k)
    xx = put(p, x - w / 2, y + 6.55 * k, 'sp', 'b10', 8 * k, CTEAL)
    put(p, xx, y + 3.65 * k, '3', 'r10', 5.6 * k, CTEAL)


def blabel(p, x, y, kind, anchor='c', k=1.0):
    """bog' yozuvi: 's' -> s–sp3, 'p' -> sp3–sp3"""
    s, u = 8.8 * k, 8.0 * k
    parts = [('s–sp', 0), ('3', 1)] if kind == 's' else [('sp', 0), ('3', 1), ('–sp', 0), ('3', 1)]
    w = sum(width(t, 'r10' if sup else 'b10', u if sup else s) for t, sup in parts)
    if anchor == 'c':
        x -= w / 2
    elif anchor == 'r':
        x -= w
    for t, sup in parts:
        x = put(p, x, y - 3.17 * k if sup else y, t, 'r10' if sup else 'b10', u if sup else s, MAROON)


def bond(p, a, b, ra, rb):
    """a dan b gacha; uchlari ra, rb ga qisqartiriladi"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    seg(p, (a[0] + ux * ra, a[1] + uy * ra), (b[0] - ux * rb, b[1] - uy * rb), BLACK, 0.9)


def hatom(p, c, size=10.4):
    putc(p, c[0], c[1] + size * 0.35, 'H', 'r', size)


def vert_h(p, c, sign, r, dist=45.0, k=1.0):
    """c atomidan tik H (sign -1 yuqoriga), yozuvi bog'ning o'ng tomonida"""
    x, y = c
    h = (x, y + sign * dist)
    bond(p, c, h, r, 6.0 * k)
    hatom(p, h, 10.4 * k)
    mid = y + sign * (r + dist - 6.0 * k) / 2
    blabel(p, x + 3.2, mid + 3.0 * k, 's', 'l', k)


def side_h(p, c, sign, r, dist=52.0, k=1.0):
    """gorizontal H (sign -1 chapga), yozuvi bog' ustida"""
    x, y = c
    h = (x + sign * dist, y)
    bond(p, c, h, r, 6.0 * k)
    hatom(p, h, 10.4 * k)
    blabel(p, x + sign * (r + dist - 6.0 * k) / 2, y - 3.6, 's', 'c', k)


def diag_h(p, c, h, r, k=1.0, t=0.5):
    """qiya H bog'i, yozuvi tashqi tomonda"""
    bond(p, c, h, r, 6.5 * k)
    hatom(p, h, 10.4 * k)
    dx, dy = h[0] - c[0], h[1] - c[1]
    n = math.hypot(dx, dy)
    a, b = r, n - 6.5 * k
    m = a + (b - a) * t
    mx, my = c[0] + dx / n * m, c[1] + dy / n * m
    # yozuv bog'ning tashqi tomonida: yozuv balandligi bo'ylab chiziqqa tegmasin
    base = my + 3.0 * k
    xs = [mx + (yy - my) * dx / dy for yy in (base - 10.0 * k, base + 1.0)]
    if dx < 0:
        blabel(p, min(xs) - 3.6, base, 's', 'r', k)
    else:
        blabel(p, max(xs) + 2.5, base, 's', 'l', k)


def hbond_cc(p, a, b, r, k=1.0):
    bond(p, a, b, r, r)
    blabel(p, (a[0] + b[0]) / 2, a[1] - 5.6 * k, 'p', 'c', k)


def vbond_co(p, a, b, r):
    bond(p, a, b, r, r)
    blabel(p, a[0] + 3.2, (a[1] + b[1]) / 2 + 3.0, 'p', 'l')


def diagrams144(p):
    r = 14.85
    box(p, (72, 205.3, 540, 323))
    y = 259.7
    o1, c1, c2, o2 = (189.05, y), (266.7, y), (344.3, y), (421.95, y)
    for a, b in ((o1, c1), (c1, c2), (c2, o2)):
        hbond_cc(p, a, b, r)
    for c in (c1, c2):
        vert_h(p, c, -1, r)
        vert_h(p, c, 1, r)
    diag_h(p, o1, (156.0, 298.0), r)
    diag_h(p, o2, (455.0, 298.0), r)
    for c, el in ((o1, 'O'), (c1, 'C'), (c2, 'C'), (o2, 'O')):
        atom(p, c, el)

    box(p, (72, 344, 540, 560))
    cy, oy = 458.2, 525.0
    c1, c2, c3 = (227.9, cy), (305.5, cy), (383.1, cy)
    o1, o2, o3 = (227.9, oy), (305.5, 392.0), (383.1, oy)
    hbond_cc(p, c1, c2, r)
    hbond_cc(p, c2, c3, r)
    vbond_co(p, c2, o2, r)
    vbond_co(p, c1, o1, r)
    vbond_co(p, c3, o3, r)
    vert_h(p, c1, -1, r)
    vert_h(p, c3, -1, r)
    vert_h(p, c2, 1, r)
    side_h(p, c1, -1, r)
    side_h(p, c3, 1, r)
    diag_h(p, o2, (340.0, 361.0), r, t=0.55)
    diag_h(p, o1, (195.0, 551.0), r)
    diag_h(p, o3, (416.0, 551.0), r)
    for c, el in ((c1, 'C'), (c2, 'C'), (c3, 'C'), (o1, 'O'), (o2, 'O'), (o3, 'O')):
        atom(p, c, el)


def diagrams155(p):
    # dimetil efir
    k, r = 1.06, 15.77
    box(p, (58, 128.6, 526, 242))
    y = 182.0
    c1, o, c2 = (215.3, y), (291.3, y), (367.3, y)
    hbond_cc(p, c1, o, r, k)
    hbond_cc(p, o, c2, r, k)
    for c, s in ((c1, -1), (c2, 1)):
        side_h(p, c, s, r, 54.0, k)
        diag_h(p, c, (c[0] + s * 30, y - 43), r, k, t=0.6)
        diag_h(p, c, (c[0] + s * 30, y + 45), r, k, t=0.65)
    for c, el in ((c1, 'C'), (o, 'O'), (c2, 'C')):
        atom(p, c, el, r, k)
    # dietil efir
    r = 14.85
    box(p, (58, 262, 526, 374))
    y = 316.0
    xs = [291.3 + d for d in (-152, -76, 0, 76, 152)]
    for a, b in zip(xs, xs[1:]):
        hbond_cc(p, (a, y), (b, y), r)
    for i in (0, 1, 3, 4):
        vert_h(p, (xs[i], y), -1, r)
        vert_h(p, (xs[i], y), 1, r)
    side_h(p, (xs[0], y), -1, r)
    side_h(p, (xs[4], y), 1, r)
    for x, el in zip(xs, 'CCOCC'):
        atom(p, (x, y), el)


# ---------------------------------------------------------------- aromatik halqalar

def ring(p, cx, cy, R):
    v = {a: (cx + R * math.cos(math.radians(a)), cy - R * math.sin(math.radians(a)))
         for a in (90, 30, -30, -90, -150, 150)}
    pts = [v[a] for a in (90, 30, -30, -90, -150, 150)]
    p.draw_polyline(pts + [pts[0], pts[1]], color=NAVY, fill=None, width=0.9, overlay=True)
    p.draw_circle((cx, cy), R * 0.622, color=NAVY, fill=None, width=0.9, overlay=True)


def subst(p, cx, cy, R, ang, label, bl=7.8, color=BLACK):
    a = math.radians(ang)
    ux, uy = math.cos(a), -math.sin(a)
    s = (cx + R * ux, cy + R * uy)
    e = (cx + (R + bl) * ux, cy + (R + bl) * uy)
    seg(p, s, e, BLACK, 0.7)
    parts = [(label, 'r10', 11.0, 0.0)]
    if label == 'CH3':
        parts = [('CH', 'r10', 11.0, 0.0), ('3', 'r10', 9.9, 1.65)]
    elif label == 'd-':
        parts = [('\U0001D6FF', 'm', 11.0, 0.0), ('−', 'm', 11.0, 0.0)]
    w = sum(width(t, f, z) for t, f, z, d in parts)
    if ang == 90:
        x, y = cx - w / 2, e[1] - 1.7
    elif ang == -90:
        x, y = cx - w / 2, e[1] + 9.1
        if label == 'CH3':
            x = cx - width('C', 'r10', 11.0) / 2 - 1
    else:
        x = e[0] + 0.9 if ux > 0 else e[0] - 0.9 - w
        y = e[1] - 1.5 if uy < 0 else e[1] + 8.8
    for t, f, z, d in parts:
        x = put(p, x, y + d, t, f, z, color)


def card(p, rect):
    r = pymupdf.Rect(rect)
    p.draw_rect(r, color=CYAN, fill=WHITE, width=0.6, dashes=DASH,
                radius=9.0 / min(r.width, r.height), overlay=True)


def cards160(p):
    box(p, (56.0, 479.5, 556.0, 712.0))
    box(p, (428.0, 475.8, 541.0, 480.0))
    R, BL = 25.0, 8.5
    rows = [
        (483.0, [(71.8, 'fenol', None, ()),
                 (190.6, 'pirokatexin', 'benzoldiol-1,2', (30,)),
                 (309.4, 'rezorsin', 'benzoldiol-1,3', (-30,)),
                 (428.2, 'gidroxinon', 'benzoldiol-1,4', (-90,))]),
        (608.0, [(71.8, 'pirogallol', 'benzoltriol-1,2,3', (30, -30)),
                 (227.6, 'oksigidroxinon', 'benzoltriol-1,2,4', (30, -90)),
                 (383.4, 'floroglyutsin', 'benzoltriol-1,3,5', (-30, -150))]),
    ]
    for T, cards in rows:
        for x, title, name, subs in cards:
            cx = x + 55.5
            card(p, (x, T, x + 111, T + 120))
            putc(p, cx, T + (13 if name else 24), title, 'b10', 11)
            if name:
                putc(p, cx, T + 25.3, name, 'r10', 11)
            cy = T + (72 if name else 78)
            ring(p, cx, cy, R)
            subst(p, cx, cy, R, 90, 'OH', BL)
            for a in subs:
                subst(p, cx, cy, R, a, 'OH', BL)
    for x in (57.4, 553.3):
        seg(p, (x, 479.0), (x, 481.0), CYAN, 0.6)
    frame_bottom(p, 57.4, 553.3, 479.5, 737.0)


def cards161(p):
    box(p, (56.0, 608.0, 500.0, 722.3))
    R, BL, T = 22.0, 7.5, 609.4
    for x, title, name, ang in ((57.6, 'o-krezol', '2-metilfenol', 30),
                                (213.4, 'm-krezol', '3-metilfenol', -30),
                                (369.2, 'p-krezol', '4-metilfenol', -90)):
        cx = x + 55.5
        card(p, (x, T, x + 111, T + 112.4))
        putc(p, cx, T + 12.2, title, 'b10', 11)
        putc(p, cx, T + 24.0, name, 'r10', 11)
        cy = T + 66.3
        ring(p, cx, cy, R)
        subst(p, cx, cy, R, 90, 'OH', BL)
        subst(p, cx, cy, R, ang, 'CH3', BL)


def card163(p):
    box(p, (170.0, 270.0, 420.0, 415.4))
    T, cx, R = 283.5, 291.3, 25.0
    card(p, (cx - 85, T, cx + 85, T + 124))
    putc(p, cx, T + 13.5, 'fenol: elektron zichligi', 'b10', 11)
    ws = rich('2, 4, 6 da yuqori ({\U0001D6FF−})', 11, base='r10')
    total = sum(wwidth(w) for w in ws) + 3.6 * (len(ws) - 1)
    line_words(p, cx - total / 2, T + 26.8, ws, size=11)
    cy = T + 75.5
    ring(p, cx, cy, R)
    subst(p, cx, cy, R, 90, 'OH', 8.5)
    for a in (150, 30, -90):
        subst(p, cx, cy, R, a, 'd-', 8.5, RED)


# ---------------------------------------------------------------- sahifalar

def p143(p):
    # 1) xloralgidrat
    box(p, (56.8, 377.5, 527.0, 421.0))
    bullet(p, 57.1, 388.87)
    line_words(p, 65.8, 388.87, rich('Butlerov nazariyasiga ko‘ra birinchi vakil HO–CH_{2}–OH bo‘lishi '
                                     'kerak edi, lekin bitta C da'), 525.0)
    line_words(p, 57.6, 402.32, rich('2 ta OH beqaror — bu birikma erkin holda olinmagan. Bitta C da '
                                     '2 ta OH tutgan ayrim'), 525.0)
    line_words(p, 57.6, 415.77, rich('moddalar esa barqaror (masalan, **xloralgidrat** CCl_{3}–CH(OH)_{2}: '
                                     'CCl_{3} elektronni tortadi).'))
    # 3) IUPAC
    box(p, (281.0, 621.6, 362.0, 635.6), THEAD)
    put(p, 282.0, 631.92, 'IUPAC nomi', 'b')
    # 2) izomeriya (ramka tagi uzaytiriladi)
    box(p, (40.0, 742.0, 542.0, 754.0))
    bullet(p, 57.1, 755.6)
    line_words(p, 65.8, 755.6, rich('Izomeriyasi: uglerod **zanjiri**, –OH guruhlar **holati** (propandiol-1,2 '
                                    'va propandiol-1,3) hamda'), 525.0)
    line_words(p, 57.6, 769.0, rich('**sinflararo** izomeriya (masalan, propandiollarga '
                                    'CH_{3}–O–CH_{2}–CH_{2}–OH efir-spirt izomer).'))
    frame_bottom(p, 43.0, 539.6, 741.8, 779.0)


def p144(p):
    diagrams144(p)
    # 5) oksidlanish darajalari yig'indisi
    box(p, (79.0, 694.6, 541.0, 709.0))
    box(p, (70.0, 709.0, 541.0, 723.0))
    line_words(p, 80.0, 705.33, rich('Har bir uglerodning oksidlanish darajasi: −(C–H soni) + (C–O soni). '
                                     'Molekuladagi'), 539.2)
    line_words(p, 71.8, 718.78, rich('barcha atomlarning (C, H, O) oksidlanish darajalari yig‘indisi nolga '
                                     'teng.'))


def p145(p):
    box(p, (72.0, 292.0, 524.0, 321.0), TBOX)
    bullet(p, 74.5, 303.23)
    line_words(p, 82.7, 303.23, rich('Spirt guruhi tutgan har bir uglerodning oksidlanish darajasi (−1 yoki 0) '
                                     'oksidlanganda'), 508.1)
    line_words(p, 74.5, 316.68, rich('ortadi: etilenglikol → oksalat kislota (C: −1 → +3).'))


def p146(p):
    box(p, (71.0, 350.0, 272.0, 367.0))
    w = width('2) Digalogenalkanlarni gidrolizlash', 'b10', 11)
    box(p, (71.8, 350.6, 74.3 + w + 2.5, 366.5), YELLOW, 4)
    put(p, 74.3, 361.26, '2) Digalogenalkanlarni gidrolizlash', 'b10', 11)
    box(p, (137.0, 403.0, 213.0, 416.3))
    putc(p, 174.6, 413.23, 'digalogenalkan', 'r10', 11, GREY)


def p148(p):
    box(p, (70.5, 354.0, 541.0, 395.5))
    bullet(p, 71.8, 364.85)
    words = rich('Ko‘p atomli spirtlar bir atomli spirtlarning barcha xossalarini namoyon qiladi, lekin '
                 'reaksiyalar –OH guruhlari soniga ko‘ra bir necha marta takrorlanadi; ularning '
                 'qo‘shimcha xossalari ham bor. Har bir reaksiyada avval __umumiy__ __tenglama__, so‘ng '
                 'misol beriladi.')
    para(p, words, 80.0, 71.8, 539.2, 364.85)


def p149(p):
    s = '2) Ishqorlar bilan (NaOH)'
    box(p, (57.0, 165.4, 230.0, 182.0))
    box(p, (57.6, 165.8, 60.1 + width(s, 'b10', 11) + 2.5, 181.7), YELLOW, 4)
    put(p, 60.1, 176.52, s, 'b10', 11)
    box(p, (349.0, 422.0, 424.0, 434.8))
    putc(p, 386.25, 431.85, 'digalogenalkan', 'r10', 11, GREY)


def p151(p):
    box(p, (65.3, 280.0, 527.0, 293.9))
    line_words(p, 65.8, 290.74, rich('Yangi cho‘ktirilgan **mis(II)** **gidroksid**ning ko‘k cho‘kmasi **ko‘p** '
                                     '**atomli** **spirtlar** bilan eriydi'), 525.0)


def p153(p):
    box(p, (210.0, 445.5, 470.0, 458.9))
    line_words(p, 210.6, 455.01, rich('(E422), tamaki va to‘qimachilik, alkid smolalar va'))


def p155(p):
    diagrams155(p)
    # 14) doira rangi
    box(p, (57.0, 113.6, 405.0, 128.4))
    line_words(p, 57.6, 124.75, rich('(havorang doira) sp^{3} gibridlangan; kislorodda **2** **ta** **yolg‘iz** '
                                     '**juft** bor.'))
    # 13) dietil efirdagi sigma-bog'lar soni
    box(p, (56.8, 410.0, 527.0, 442.0))
    bullet(p, 57.1, 422.85)
    words = rich('**Dietil** **efirda** jami 14 ta {\U0001D70E}-bog‘: 10 ta C–H (s–sp^{3}), 2 ta C–C va 2 ta C–O '
                 '(sp^{3}–sp^{3}); 5 ta atom (4 ta C va 1 ta O) sp^{3}-gibridlangan.')
    para(p, words, 65.8, 57.6, 525.0, 422.85, lead=14.63)


def p156(p):
    box(p, (84.0, 376.3, 259.8, 390.6))
    box(p, (259.0, 376.3, 400.0, 390.6))
    seg(p, (260.4, 374.0), (260.4, 392.1), CYAN, 0.4, '[2 2] 0')
    line_words(p, 86.7, 387.15, rich('CH_{3}CH_{2}CH_{2}–O–CH_{2}CH_{2}CH_{3}'))
    put(p, 275.1, 387.15, '1-propoksipropan')


def p157(p):
    box(p, (65.3, 522.0, 527.0, 536.3))
    words = rich('Oddiy efirlar **ikki** usulda olinadi; har birida avval **umumiy** **tenglama** (R, R{′} — '
                 'radikallar),')
    line_words(p, 65.8, 533.24, words, 525.0)


def p158(p):
    box(p, (79.5, 619.5, 541.0, 634.3))
    line_words(p, 80.0, 630.7, rich('Ular **kuchli** **kislotalar** (HI, HBr) va **havo** **kislorodi** bilan '
                                    'reaksiyaga kirishadi hamda **yonadi**.'), 539.2)


def p159(p):
    box(p, (199.0, 579.6, 523.8, 599.0))
    line_words(p, 221.1, 588.9, rich('yoqilg‘i (dizel)'))
    seg(p, (197.8, 579.6), (197.8, 597.0), CYAN, 0.4, '[2 2] 0')
    for x in (57.8, 524.8):
        seg(p, (x, 592.0), (x, 597.0), CYAN, 0.4)
    box(p, (58.1, 591.6, 197.5, 593.6))
    box(p, (198.1, 591.6, 524.5, 593.6))
    seg(p, (57.6, 597.0), (525.0, 597.0), CYAN, 0.4)


def p160(p):
    # 19) bob sarlavhasi ikki qatorda (ramka o'lchami saqlanadi)
    box(p, (60.0, 68.0, 551.0, 134.0), (0.706, 0.91, 0.91))
    cx = (71.3 + 538.7) / 2
    size = 22.0
    for y, s in ((95.0, 'XII-bob. Fenollar va'), (124.0, 'aromatik spirtlar')):
        putc(p, cx, y, s, 'b', size)
    cards160(p)


def p161(p):
    box(p, (81.5, 477.5, 500.0, 491.8), TBOX)
    line_words(p, 82.7, 488.01, rich('Jami bog‘lar soni 3{\U0001D45B} − 2 ta: {\U0001D70E} (3{\U0001D45B} − 5) va '
                                     '{\U0001D70B} (3); har bir {\U0001D70B}-bog‘ alohida sanalgan.'))
    cards161(p)


def p163(p):
    card163(p)
    # 23) qatlamlar
    box(p, (474.0, 501.0, 527.0, 514.4))
    box(p, (56.8, 514.6, 527.0, 527.8))
    line_words(p, 478.0, 511.1, rich('pastki —'), 525.0)
    line_words(p, 57.6, 524.55, rich('suvning fenoldagi eritmasi, yuqori — fenolning suvdagi eritmasi; '
                                     'qizdirilsa qatlamlar **qo‘shilib**'), 525.0)


def p164(p):
    s = 'σ-bog‘lar va gibridlanish'
    words = rich('{\U0001D70E}-bog‘lar va gibridlanish', 12.5, base='b')
    w = sum(wwidth(u) for u in words) + 4.1 * (len(words) - 1)
    end = 103.6 + w + 9
    box(p, (91.2, 166.3, 481.0, 189.2))
    box(p, (84.0, 167.0, end, 188.4), YELLOW, 10.7)
    box(p, (84.0, 167.0, 100.0, 188.4), YELLOW)
    p.draw_circle((81.35, 177.7), 9.55, color=None, fill=(0.482, 0.051, 0.165), width=0, overlay=True)
    putc(p, 81.35, 181.24, '6', 'b10', 11, WHITE)
    line_words(p, 103.6, 180.81, words, size=12.5)


def p165(p):
    # 26) aniq tenglamadagi "umumiy" yorlig'i
    box(p, (472.0, 205.8, 527.0, 224.6))
    # 27) Cl2 foni
    box(p, (222.6, 207.2, 250.0, 222.6))
    box(p, (226.9, 207.6, 249.4, 222.0), PBOX, 4)
    x = put(p, 230.1, 217.92, 'Cl', 'r', 11.5)
    put(p, x, 219.71, '2', 'r10', 10.4)
    # 29) asetonga
    box(p, (226.8, 273.8, 315.0, 288.3))
    put(p, 227.0, 284.72, 'ga parchalanadi.')
    # 25) 3 NaOH
    box(p, (135.6, 430.6, 141.7, 440.8), PBOX)
    put(p, 136.0, 439.28, '3', 'r10', 10.95)
    # 28) strelka ustidagi yozuv
    box(p, (180.6, 422.6, 271.0, 437.4))
    put(p, 184.5, 431.6, 'suyuqlantirish, t°', 'r10', 10.95, CTEAL)
    seg(p, (181.8, 436.3), (268.6, 436.3), BLACK, 0.45)
    p.draw_polyline([(266.0, 434.2), (269.9, 436.3), (266.0, 438.4), (267.2, 436.3), (266.0, 434.2)],
                    color=None, fill=BLACK, width=0, overlay=True)


def p166(p):
    # 31) Misol 1
    box(p, (73.5, 149.0, 297.0, 197.5))
    cx = 185.15

    def eq(y, items):
        sp = 3.4
        parts = [(rich(s), bg) for s, bg in items]
        ws = [sum(wwidth(u) for u in w) + 3.75 * (len(w) - 1) for w, bg in parts]
        x = cx - (sum(ws) + sp * (len(ws) - 1)) / 2
        for (w, bg), wd in zip(parts, ws):
            if bg:
                box(p, (x - 1.6, y - 10.6, x + wd + 1.6, y + 3.4), HBOX, 4)
            line_words(p, x, y, w)
            x += wd + sp

    eq(160.6, [('C_{6}H_{5}Cl', True), ('+', False), ('2 NaOH', True), ('→', False)])
    eq(175.6, [('C_{6}H_{5}ONa', True), ('+ NaCl + H_{2}O', False)])
    putc(p, cx, 190.4, '300 °C, 300 atm, Cu; so‘ng HCl bilan fenol', 'r10', 10.6)
    # 30) tuzilish formulali tenglamada koeffitsiyentlar
    put(p, 174.0, 527.81, '2')
    put(p, 298.5, 527.81, '2')


PAGES = {143: p143, 144: p144, 145: p145, 146: p146, 148: p148, 149: p149, 151: p151, 153: p153,
         155: p155, 156: p156, 157: p157, 158: p158, 159: p159, 160: p160, 161: p161, 163: p163,
         164: p164, 165: p165, 166: p166}


def apply(doc, L):
    for bet, fn in PAGES.items():
        fn(doc[bet - 143])
