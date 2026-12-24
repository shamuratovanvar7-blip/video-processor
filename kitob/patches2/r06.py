"""r06: 2-qism, 230-248 betlar tuzatishlari (base indeksi = bet - 143).

Rasm (raster) bo'lib, kesilgan yoki buzilgan chizmalar TikZ'da vektor qilib
qayta chiziladi (xelatex patch ishlaganda vaqtinchalik papkada ishlaydi).
"""
import math, os, shutil, subprocess, tempfile
import pymupdf

LM = '/usr/share/texmf/fonts/opentype/public/lm/'
W = (1, 1, 1)
CYAN = (0.0, 0.8, 1.0)
YEL = (1.0, 1.0, 0.4)
INK = (0, 0, 0)
RED = (0xd0 / 255, 0x3a / 255, 0x4c / 255)
T_GREY = (0x22 / 255,) * 3
VIOLET = (0x6a / 255, 0x4f / 255, 0xd6 / 255)

_F = {k: pymupdf.Font(fontfile=LM + 'lmroman10-%s.otf' % k) for k in ('regular', 'bold')}


def pg(doc, bet):
    return doc[bet - 143]


# ---------------------------------------------------------------- matn
def put(page, x, base, runs, size=11.03, color=INK):
    """runs: [(matn, uslub)], uslub: 'r' | 'b' | '_' (indeks) | '_b' | '^'."""
    for item in runs:
        s, st = item[0], item[1]
        col = item[2] if len(item) > 2 else color
        kind = 'bold' if 'b' in st else 'regular'
        fs, dy = size, 0
        if '_' in st:
            fs, dy = size * 0.73, size * 0.21
        if '^' in st:
            fs, dy = size * 0.73, -size * 0.36
        page.insert_text((x, base + dy), s, fontname='r06' + kind, fontfile=LM + 'lmroman10-%s.otf' % kind,
                         fontsize=fs, color=col)
        x += _F[kind].text_length(s, fs)
    return x


def width(s, size, kind='regular'):
    return _F[kind].text_length(s, size)


def chem(s, st='r', col=None):
    """'C2H5NH2' -> indeksli runs"""
    out, buf, sub = [], '', False
    for ch in s:
        d = ch.isdigit()
        if d != sub and buf:
            out.append((buf, st + ('_' if sub else '')))
            buf = ''
        sub = d
        buf += ch
    out.append((buf, st + ('_' if sub else '')))
    return [o + (col,) for o in out] if col else out


def retitle(page, x, base, new, x_end, size=11.03, pill=YEL):
    """sariq tasmadagi sarlavha matnini almashtirish"""
    page.draw_rect(pymupdf.Rect(x - 0.6, base - 10.2, x_end, base + 3.4), color=None, fill=pill, width=0)
    put(page, x, base, new if isinstance(new, list) else [(new, 'b')], size)


def rrect(page, r, rad, fill=None, color=None, width_=0.55, dashes=None):
    x0, y0, x1, y1 = r
    k = rad * 0.45
    sh = page.new_shape()
    sh.draw_line((x0 + rad, y0), (x1 - rad, y0))
    sh.draw_bezier((x1 - rad, y0), (x1 - k, y0), (x1, y0 + k), (x1, y0 + rad))
    sh.draw_line((x1, y0 + rad), (x1, y1 - rad))
    sh.draw_bezier((x1, y1 - rad), (x1, y1 - k), (x1 - k, y1), (x1 - rad, y1))
    sh.draw_line((x1 - rad, y1), (x0 + rad, y1))
    sh.draw_bezier((x0 + rad, y1), (x0 + k, y1), (x0, y1 - k), (x0, y1 - rad))
    sh.draw_line((x0, y1 - rad), (x0, y0 + rad))
    sh.draw_bezier((x0, y0 + rad), (x0, y0 + k), (x0 + k, y0), (x0 + rad, y0))
    sh.finish(color=color, fill=fill, width=width_ if color else 0, dashes=dashes, closePath=False)
    sh.commit(overlay=True)


# ---------------------------------------------------------------- TikZ
PRE = r"""\documentclass[multi=tikzpicture,border=0pt]{standalone}
\usepackage{fontspec}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,decorations.pathreplacing}
\newfontfamily\heros{texgyreheros}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold]
\definecolor{card}{RGB}{205,239,241}
\definecolor{teal}{RGB}{17,115,128}
\definecolor{ink}{RGB}{28,28,40}
\definecolor{pinkbox}{RGB}{255,217,220}
\definecolor{hbox}{RGB}{255,255,102}
\definecolor{dotred}{RGB}{170,60,40}
\definecolor{mag}{RGB}{214,51,184}
\definecolor{navy}{RGB}{35,45,120}
\definecolor{sky}{RGB}{52,165,215}
\definecolor{redl}{RGB}{211,47,47}
\definecolor{grn}{RGB}{30,130,80}
\definecolor{bx1}{RGB}{214,237,240}
\definecolor{bx2}{RGB}{222,243,219}
\begin{document}
"""


def F(size):
    return r'\fontsize{%.2f}{%.2f}\selectfont ' % (size, size * 1.2)


def node(x, y, text, anchor='base', size=10.5, extra=''):
    return r'\node[anchor=%s,inner sep=0pt%s] at (%.2f,%.2f) {%s%s};' % (anchor, extra, x, y, F(size), text)


def line(*pts, w=1.3, col='ink', extra=''):
    return r'\draw[line width=%.2fpt,%s%s] %s;' % (w, col, extra, ' -- '.join('(%.2f,%.2f)' % p for p in pts))


ANG = (90, 30, -30, -90, -150, 150)


def pol(cx, cy, r, a):
    return (cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))


def ring(cx, cy, R=18, subs=None, nums=None, blen=10, size=10.5):
    """benzol halqasi; subs: {orin(0=tepa, soat yo'nalishida): yozuv yoki ('H',)}"""
    subs = subs or {}
    v = [pol(cx, cy, R, a) for a in ANG]
    out = [r'\draw[line width=1.3pt,ink,line join=round] ' + ' -- '.join('(%.2f,%.2f)' % p for p in v) + ' -- cycle;',
           r'\draw[line width=1.2pt,ink] (%.2f,%.2f) circle (%.2fpt);' % (cx, cy, R * 0.57)]
    for k, lab in subs.items():
        a = ANG[k]
        if lab == 'H':
            out.append(line(v[k], pol(cx, cy, R + 6, a)))
            hx, hy = pol(cx, cy, R + 11.5, a)
            out.append(r'\filldraw[fill=hbox,draw=dotred,line width=0.6pt,dash pattern=on 1pt off 1pt,rounded corners=2pt]'
                       r' (%.2f,%.2f) rectangle (%.2f,%.2f);' % (hx - 5.6, hy - 5.6, hx + 5.6, hy + 5.6))
            out.append(node(hx, hy, 'H', 'center', size - 1))
            continue
        e = pol(cx, cy, R + blen, a)
        out.append(line(v[k], e))
        first = lab.split('$')[0]
        half = 0.37 * size if first else 0
        if k == 0:
            out.append(node(e[0] - half, e[1] - 2.2, lab, 'base west', size))
        elif k == 3:
            out.append(node(e[0] - half, e[1] + 9.2, lab, 'base west', size))
        elif k in (1, 2):
            out.append(node(e[0] + 0.8, e[1] + 3.4, lab, 'base west', size))
        else:
            out.append(node(e[0] - 0.8, e[1] + 3.4, lab, 'base east', size))
    for k, n in (nums or {}).items():
        a = ANG[k]
        if k in subs:
            a -= 22
        x, y = pol(cx, cy, R + 7.5, a)
        out.append(node(x, y, r'\bfseries\color{teal}%s' % n, 'center', 8))
    return '\n'.join(out)


def card(x0, y0, x1, y1):
    return r'\fill[card,rounded corners=5pt] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x0, y0, x1, y1)


def label(x, y, text, size=9.5):
    """tagidagi nom: ustida ingichka chiziq"""
    half = width(text.replace('~', ' ').replace('`', "'"), size, 'bold') / 2 + 2
    return (line((x - half, y - 10.5), (x + half, y - 10.5), w=0.6, col='card') +
            node(x, y, r'\bfseries\color{teal}' + text, 'base', size))


def tikz(rect, body):
    x0, y0, x1, y1 = rect
    return (r'\begin{tikzpicture}[x=1bp,y=-1bp]' + '\n' +
            r'\useasboundingbox (%.2f,%.2f) rectangle (%.2f,%.2f);' % rect + '\n' + body +
            '\n' + r'\end{tikzpicture}' + '\n')


# ---------- 237: nitrobirikmalar kartalari ----------
def fig237():
    rect = (54.6, 70.7, 527.3, 317.5)
    N, C = r'NO$_2$', r'CH$_3$'
    b = []

    def cell(x, y, name, **kw):
        b.append(card(x, y, x + 100, y + 96))
        b.append(ring(x + 46, y + 49, R=18, **kw))
        b.append(label(x + 50, y + 109, name))
    six = lambda start, step: {(start + step * i) % 6: i + 1 for i in range(6)}
    xs = [69.5 + 114 * i for i in range(4)]
    cell(xs[0], 77, 'nitrobenzol', subs={0: N})
    cell(xs[1], 77, '2-nitrotoluol (o-)', subs={0: C, 1: N}, nums=six(0, 1))
    cell(xs[2], 77, '4-nitrotoluol (p-)', subs={0: C, 3: N}, nums=six(0, 1))
    cell(xs[3], 77, '1,3-dinitrobenzol', subs={0: N, 2: N}, nums=six(0, 1))
    cell(183.5, 198, '2,4,6-trinitrotoluol (TNT)', subs={0: C, 1: N, 3: N, 5: N})
    cell(297.5, 198, 'pikrin kislota', subs={0: 'OH', 1: N, 3: N, 5: N})
    return rect, '\n'.join(b)


# ---------- 238: C7H7NO2 ----------
def fig238():
    rect = (68.8, 233.5, 541.4, 352.0)
    N, C = r'NO$_2$', r'CH$_3$'
    b = []
    data = [('2-nitrotoluol', {0: C, 1: N}), ('3-nitrotoluol', {0: C, 2: N}),
            ('4-nitrotoluol', {0: C, 3: N}), ('fenilnitrometan', {0: r'CH$_2$NO$_2$'})]
    for i, (name, subs) in enumerate(data):
        x = 86 + 113 * i
        b.append(card(x, 236, x + 99, 332))
        b.append(ring(x + 42, 285, R=18, subs=subs))
        b.append(label(x + 49.5, 345, name))
    return rect, '\n'.join(b)


# ---------- 242: aromatik aminlar ----------
def fig242():
    rect = (68.8, 541.0, 541.4, 762.0)
    A, C = r'NH$_2$', r'CH$_3$'
    b = []

    def cell(x, y, name, subs):
        b.append(card(x, y, x + 101, y + 88))
        b.append(ring(x + 44, y + 46, R=17, subs=subs, blen=9))
        b.append(label(x + 50.5, y + 101, name, 8.8))
    xs = [75.8 + 119 * i for i in range(4)]
    cell(xs[0], 545, 'anilin (benzolamin)', {0: A})
    cell(xs[1], 545, 'o-toluidin (2-metilanilin)', {0: A, 1: C})
    cell(xs[2], 545, 'p-toluidin (4-metilanilin)', {0: A, 3: C})
    cell(xs[3], 545, 'benzilamin', {0: r'CH$_2$NH$_2$'})
    cell(135.3, 654, 'N-metilanilin', {0: r'NH–CH$_3$'})
    cell(254.3, 654, 'N,N-dimetilanilin', {0: r'N(CH$_3$)$_2$'})
    cell(373.3, 654, 'difenilamin', {0: r'NH–C$_6$H$_5$'})
    return rect, '\n'.join(b)


# ---------- 239: aromatik nitrolash ----------
def rxn(y, left, lname, lsubs, three, cond, prod, psubs):
    b = [card(56, y, 140, y + 83), ring(98, y + 43, R=16, subs=lsubs, blen=8, size=10), label(98, y + 95, lname)]
    b.append(node(152, y + 46, r'\color{black!45}+', 'base', 13))
    cx = 203
    b.append(r'\fill[pinkbox,rounded corners=5pt] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (cx - 39, y + 31, cx + 39, y + 54))
    t = ('3' if three else '') + 'HO'
    tx = cx - 27 if three else cx - 23
    hx = tx + (9.2 if three else 0)
    b.append(r'\filldraw[fill=yellow!18!white,draw=dotred,line width=0.7pt,dash pattern=on 1pt off 1.2pt,rounded corners=5pt]'
             r' (%.2f,%.2f) rectangle (%.2f,%.2f);' % (hx - 1.6, y + 36, hx + 17.6, y + 50))
    b.append(node(tx, y + 46.5, (r'3\,\,' if three else '') + r'HO\,–NO$_2$', 'base west', 11))
    b.append(label(cx, y + 67, 'nitrat kislota'))
    b.append(line((249, y + 43), (352, y + 43), w=1.0, extra=r',-{Latex[length=7pt,width=6pt]}'))
    b.append(node(299, y + 37, r'\color{black!55}' + cond, 'base', 9.8))
    px = 404
    b.append(ring(px, y + 43, R=16, subs=psubs, blen=8, size=10))
    b.append(label(px, y + 95, prod))
    b.append(node(461, y + 46, r'\color{black!45}+', 'base', 13))
    b.append(node(493, y + 45, (r'3' if three else '') + r'H$_2$O', 'base', 12))
    b.append(label(493, y + 62, 'suv'))
    return '\n'.join(b)


def fig239a():
    N, C = r'NO$_2$', r'CH$_3$'
    rect = (50, 96, 532, 400)
    b = [rxn(99, None, 'benzol', {0: 'H'}, False, r'H$_2$SO$_4$ (k.), 50–60°C', 'nitrobenzol', {0: N}),
         rxn(199, None, 'toluol', {0: C, 1: 'H'}, False, r'H$_2$SO$_4$ (k.), 30°C', '2-nitrotoluol', {0: C, 1: N}),
         rxn(299, None, 'toluol', {0: C, 3: 'H'}, False, r'H$_2$SO$_4$ (k.), 30°C', '4-nitrotoluol', {0: C, 3: N})]
    return rect, '\n'.join(b)


def fig239b():
    N, C = r'NO$_2$', r'CH$_3$'
    rect = (50, 505, 532, 710)
    b = [rxn(508, None, 'toluol', {0: C, 1: 'H', 3: 'H', 5: 'H'}, True, r'H$_2$SO$_4$ (k.), t°',
             '2,4,6-trinitrotoluol (TNT)', {0: C, 1: N, 3: N, 5: N}),
         rxn(610, None, 'fenol', {0: 'OH', 1: 'H', 3: 'H', 5: 'H'}, True, r'H$_2$SO$_4$ (k.)',
             'pikrin kislota', {0: 'OH', 1: N, 3: N, 5: N})]
    return rect, '\n'.join(b)


# ---------- qand halqalari ----------
def H(x, y, t, anchor='base', size=10.5, col='black'):
    return node(x, y, r'\heros\color{%s}%s' % (col, t), anchor, size)


def num(x, y, n, s):
    return node(x, y, r'\heros\bfseries\color{mag}%s' % n, 'center', 8.6 * s)


def sugar(cx, cy, s, beta=False, c6=True, branch=False):
    """Haworth halqasi; qaytaradi: (kod, C1, C4, C5)"""
    P = lambda dx, dy: (cx + dx * s, cy + dy * s)
    C4, C5, O, C1, C2, C3 = P(-47, 0), P(-20, -27), P(19, -27), P(47, 0), P(20, 27), P(-20, 27)
    lw = 1.6 * s
    fs = 10.8 * s
    up = lambda p, d=12: (p[0], p[1] - d * s)
    dn = lambda p, d=12: (p[0], p[1] + d * s)
    b = [line(C3, C4, C5, (O[0] - 5.2 * s, O[1]), w=lw, col='black', extra=',line join=miter'),
         line((O[0] + 5 * s, O[1] + 3 * s), C1, C2, w=lw, col='black'),
         line(C2, C3, w=3.4 * s, col='black', extra=',line cap=round'),
         H(O[0], O[1] + 3.8 * s, 'O', size=fs)]

    def vert(p, top, bot):
        if top is not None:
            b.append(line(p, up(p), w=lw, col='black'))
            b.append(H(p[0], up(p)[1] - 2 * s, top, size=fs))
        if bot is not None:
            b.append(line(p, dn(p), w=lw, col='black'))
            b.append(H(p[0], dn(p)[1] + 9.6 * s, bot, size=fs))
    # C1
    if beta:
        vert(C1, None, 'H')
    else:
        vert(C1, 'H', None)
    vert(C2, 'H', 'OH')
    vert(C3, 'OH', 'H')
    vert(C4, 'H', None)
    vert(C5, None, 'H')
    if not branch:
        b.append(line(C5, up(C5, 13), w=lw, col='black'))
        cw = width('C', fs) / 2
        b.append(H(C5[0] - cw - 0.3, C5[1] - 15.5 * s, r'CH\textsubscript{2}OH', 'base west', fs))
        b.append(num(C5[0], C5[1] - 28.5 * s, 6, s))
    b += [num(C1[0] + 6 * s, C1[1] + (3 if beta else 0) * s, 1, s), num(C2[0] - 5.5 * s, C2[1] - 4.6 * s, 2, s),
          num(C3[0] + 5.5 * s, C3[1] - 4.6 * s, 3, s), num(C4[0] - 5.6 * s, C4[1] - 1 * s, 4, s),
          num(C5[0] + 5.8 * s, C5[1] + 6.5 * s, 5, s)]
    return '\n'.join(b), C1, C4, C5


def link_a(p1, p2, s, ocol='black'):
    """alfa (1->4) bog': C1 pastga - O - C4 ga yuqoriga"""
    y = p1[1] + 14 * s
    m = (p1[0] + p2[0]) / 2
    return '\n'.join([line(p1, (p1[0] + 2 * s, y), (m - 5.5 * s, y), w=1.6 * s, col='black'),
                      line((m + 5.5 * s, y), (p2[0] - 2 * s, y), p2, w=1.6 * s, col='black'),
                      H(m, y + 3.8 * s, 'O', size=10.8 * s)]), (m, y)


def dots(x, y):
    return H(x, y, r'\bfseries ...', size=11)


def left_end_a(C4, s):
    y = C4[1] + 14 * s
    x = C4[0] - 2 * s
    return '\n'.join([line(C4, (x, y), (x - 14 * s, y), w=1.6 * s, col='black'), H(x - 20 * s, y + 3.8 * s, 'O', size=10.8 * s),
                      line((x - 26 * s, y), (x - 38 * s, y), w=1.6 * s, col='black'), dots(x - 47 * s, y + 2)])


def right_end_a(C1, s):
    y = C1[1] + 14 * s
    x = C1[0] + 2 * s
    return '\n'.join([line(C1, (x, y), (x + 14 * s, y), w=1.6 * s, col='black'), H(x + 20 * s, y + 3.8 * s, 'O', size=10.8 * s),
                      line((x + 26 * s, y), (x + 38 * s, y), w=1.6 * s, col='black'), dots(x + 47 * s, y + 2)])


def bracket(x, y0, y1, d):
    return line((x + 8 * d, y0), (x, y0), (x, y1), (x + 8 * d, y1), w=1.3, col='black')


def brace_zveno(x0, x1, y):
    return (r'\draw[mag,line width=1.1pt,decorate,decoration={brace,amplitude=8pt}] (%.2f,%.2f) -- (%.2f,%.2f);'
            % (x1, y, x0, y)) + node((x0 + x1) / 2, y + 23, r'\bfseries\color{mag}zveno', 'base', 11.5)


def bond_box(x0, y0, x1, y1, lx, ly):
    return (r'\draw[mag,line width=1.1pt] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x0, y0, x1, y1) +
            line(((x0 + x1) / 2 - 6, y1), (lx, ly - 10), w=1.1, col='mag') +
            node(lx, ly, r'\bfseries\color{mag}1,4-bog‘lanish', 'base', 11.5))


def fig231a():
    rect = (128.6, 398.5, 453.3, 531.0)
    s, cy = 1.0, 471
    k1, a1, a4, _ = sugar(219, cy, s)
    k2, b1, b4, _ = sugar(363, cy, s)
    ln, _ = link_a(a1, b4, s)
    y = cy + 14
    b = [k1, k2, ln,
         line(a4, (a4[0] - 2, y), (a4[0] - 26, y), w=1.6, col='black'),
         line(b1, (b1[0] + 2, y), (b1[0] + 26, y), w=1.6, col='black'),
         dots(a4[0] - 36, y + 2), dots(b1[0] + 36, y + 2),
         bracket(a4[0] - 18, 409, 527, 1), bracket(b1[0] + 18, 409, 527, -1),
         node(291, 410, r'\heros\color{sky}(C\textsubscript{6}H\textsubscript{10}O\textsubscript{5})\textsubscript{n}', 'base', 11.5)]
    return rect, '\n'.join(b)


def fig231b():
    rect = (54.6, 571.0, 527.3, 719.5)
    s, cy = 0.86, 628
    xs = (167, 291, 415)
    rs = [sugar(x, cy, s) for x in xs]
    b = [r[0] for r in rs]
    l1, m1 = link_a(rs[0][1], rs[1][2], s)
    l2, m2 = link_a(rs[1][1], rs[2][2], s)
    b += [l1, l2, left_end_a(rs[0][2], s), right_end_a(rs[2][1], s)]
    xl, xr = m1[0] + 7.5, m2[0] + 7.5
    b += [bracket(xl, 577, 682, 1), bracket(xr, 577, 682, -1),
          H(xr + 8, 682, r'\bfseries n', 'base west', 11),
          bond_box(rs[0][1][0] - 3, cy - 12, rs[1][2][0] + 6, cy + 21, 190, 710),
          brace_zveno(xl + 6, xr - 6, 687)]
    return rect, '\n'.join(b)


def fig232():
    rect = (71.8, 317.5, 537.7, 548.0)
    s = 0.85
    y1, y2 = 369, 498
    mid = 326
    c5x = mid - 20 * s
    x_b = c5x - 47 * s            # yuqori o'ng halqa: C1 tarmoqlanish ustida
    a = sugar(x_b - 122, y1, s)
    bb = sugar(x_b, y1, s)
    c = sugar(mid - 122, y2, s)
    d = sugar(mid, y2, s, branch=True)
    e = sugar(mid + 122, y2, s)
    b = [a[0], bb[0], c[0], d[0], e[0]]
    b += [link_a(a[1], bb[2], s)[0], left_end_a(a[2], s).split('\n')[0]]
    # chap uchi
    ya = y1 + 14 * s
    b += [line(a[2], (a[2][0] - 2, ya), (a[2][0] - 17, ya), w=1.6 * s, col='black'), dots(a[2][0] - 27, ya + 2)]
    ye = y2 + 14 * s
    b += [line(c[2], (c[2][0] - 2, ye), (c[2][0] - 17, ye), w=1.6 * s, col='black'), dots(c[2][0] - 27, ye + 2),
          line(e[1], (e[1][0] + 2, ye), (e[1][0] + 13, ye), w=1.6 * s, col='black')]
    for p, q in ((c, d), (d, e)):
        ln, m = link_a(p[1], q[2], s)
        b += [ln, H(m[0], m[1] + 15.5, r'\bfseries\color{redl}α(1$\to$4)', size=8.8)]
    # alfa(1->6)
    C1, C5 = bb[1], d[3]
    x = C5[0]
    yo = 423
    b += [line(C1, (x, yo - 5.5), w=1.6 * s, col='black'),
          H(x, yo + 3.6, r'\bfseries\color{grn}O', size=10.5),
          line((x, yo + 5.5), (x, 446.5), w=1.6 * s, col='black'),
          H(x - width('C', 10.8 * s) / 2 - 0.3, 456.5, r'CH\textsubscript{2}', 'base west', 10.8 * s),
          line((x, 459.5), C5, w=1.6 * s, col='black'),
          num(x - 9, 451, 6, s),
          H(x + 16, yo + 3.2, r'\bfseries\color{redl}α(1$\to$6)', 'base west', 9.4)]
    return rect, '\n'.join(b)


def fig233():
    rect = (54.6, 349.0, 527.3, 502.0)
    s, cy = 0.86, 408
    xs = (164, 291, 418)
    rs = [sugar(x, cy, s, beta=True) for x in xs]
    b = [r[0] for r in rs]
    yu, yd = cy - 15 * s, cy + 15 * s
    lw = 1.6 * s

    def into_c4(x0, C4):
        xv = C4[0] - 12.5
        return line((x0, yu), (xv, yu), (xv + 1.5, yd), (C4[0] - 1.5, yd), C4, w=lw, col='black')

    links = []
    for p, q in ((rs[0], rs[1]), (rs[1], rs[2])):
        C1, C4 = p[1], q[2]
        ox = C1[0] + 13
        b += [line(C1, (C1[0], yu), (ox - 5, yu), w=lw, col='black'), H(ox, yu + 3.4, 'O', size=10.8 * s),
              into_c4(ox + 5, C4)]
        links.append(ox)
    C4 = rs[0][2]
    ox = C4[0] - 30
    b += [into_c4(ox + 5, C4), H(ox, yu + 3.4, 'O', size=10.8 * s),
          line((ox - 16, yu), (ox - 5, yu), w=lw, col='black'), dots(ox - 25, yu + 2)]
    C1 = rs[2][1]
    ox = C1[0] + 16
    b += [line(C1, (C1[0], yu), (ox - 5, yu), w=lw, col='black'), H(ox, yu + 3.4, 'O', size=10.8 * s),
          line((ox + 5, yu), (ox + 16, yu), w=lw, col='black'), dots(ox + 25, yu + 2)]
    xl, xr = links[0] + 7.5, links[1] + 7.5
    b += [bracket(xl, 355, 461, 1), bracket(xr, 355, 461, -1),
          H(xr + 8, 461, r'\bfseries n', 'base west', 11),
          bond_box(rs[0][1][0] - 3, cy - 25, rs[1][2][0] + 6, cy + 23, 190, 492),
          brace_zveno(xl + 6, xr - 6, 466)]
    return rect, '\n'.join(b)


# ---------- 247: anilinni himoyalab nitrolash ----------
def fig247():
    rect = (55.4, 343.0, 526.5, 486.0)
    b = []

    def term(x, y, f, name, fill=None):
        if fill:
            b.append(r'\node[fill=%s,rounded corners=4pt,inner xsep=4pt,inner ysep=2.5pt,anchor=base] at (%.2f,%.2f) {%s%s};'
                     % (fill, x, y, F(10.6), f))
        else:
            b.append(node(x, y, f, 'base', 10.6))
        if name:
            b.append(node(x, y + 14, r'\bfseries\color{teal}' + name, 'base', 9))

    def row(y, l1, l2, cond, p1, p2):
        term(l1[0], y, l1[1], l1[2], 'bx1')
        term(l2[0], y, l2[1], l2[2], 'bx2')
        b.append(line((287, y - 3.5), (321, y - 3.5), w=0.9, extra=r',-{Latex[length=6pt,width=5pt]}'))
        if cond:
            b.append(node(303, y - 8, r'\color{black!55}' + cond, 'base', 8.6))
        term(p1[0], y, p1[1], p1[2])
        term(p2[0], y, p2[1], p2[2])

    def plus(x, y):
        b.append(node(x, y, r'\color{black!45}+', 'base', 11))

    y = 359
    row(y, (132, r'C$_6$H$_5$–NH$_2$', 'anilin'), (233, r'(CH$_3$CO)$_2$O', 'sirka angidrid'), '',
        (384, r'C$_6$H$_5$–NH–COCH$_3$', 'atsetanilid'), (482, r'CH$_3$COOH', 'sirka kislota'))
    plus(181, y)
    plus(445, y)
    y = 399
    row(y, (132, r'C$_6$H$_5$–NH–COCH$_3$', 'atsetanilid'), (241, r'HO–NO$_2$', 'nitrat kislota'), r'H$_2$SO$_4$',
        (391, r'O$_2$N–C$_6$H$_4$–NH–COCH$_3$', r'\textit{p}-nitroatsetanilid'), (493, r'H$_2$O', 'suv'))
    plus(198, y)
    plus(466, y)
    y = 439
    row(y, (132, r'O$_2$N–C$_6$H$_4$–NH–COCH$_3$', r'\textit{p}-nitroatsetanilid'), (248, r'H$_2$O', 'suv'), r'H$^+$, t°',
        (384, r'O$_2$N–C$_6$H$_4$–NH$_2$', r'\textit{p}-nitroanilin'), (482, r'CH$_3$COOH', 'sirka kislota'))
    plus(215, y)
    plus(440, y)
    b.append(node(291, 468, r'Anilin to‘g‘ridan-to‘g‘ri nitrolansa oksidlanadi, shuning uchun –NH$_2$ guruhi avval asillab', 'base', 10))
    b.append(node(291, 481, r'himoyalanadi; nitrolashda asosan \textit{p}-izomer hosil bo‘ladi, so‘ng himoya gidroliz bilan olinadi.', 'base', 10))
    return rect, '\n'.join(b)


FIGS = {'237': fig237, '238': fig238, '242': fig242, '239a': fig239a, '239b': fig239b,
        '231a': fig231a, '231b': fig231b, '232': fig232, '233': fig233, '247': fig247}


def build():
    tmp = tempfile.mkdtemp(prefix='r06_')
    rects, src = {}, PRE
    for k, f in FIGS.items():
        rect, body = f()
        rects[k] = (len(rects), rect)
        src += tikz(rect, body)
    with open(os.path.join(tmp, 'f.tex'), 'w', encoding='utf-8') as fh:
        fh.write(src + r'\end{document}' + '\n')
    p = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', 'f.tex'], cwd=tmp,
                       capture_output=True, text=True, errors='replace')
    if p.returncode:
        raise RuntimeError('xelatex (%s): %s' % (tmp, p.stdout[-2000:]))
    with open(os.path.join(tmp, 'f.pdf'), 'rb') as fh:
        figs = pymupdf.open('pdf', fh.read())
    shutil.rmtree(tmp, ignore_errors=True)
    return figs, rects


# ---------------------------------------------------------------- sahifalar
def apply(doc, L):
    figs, rects = build()

    def fig(bet, key, clear=None):
        page = pg(doc, bet)
        i, rect = rects[key]
        L.cover(page, clear or rect, W)
        page.show_pdf_page(pymupdf.Rect(rect), figs, i, keep_proportion=False, overlay=True)
        return page

    # 1, 2: 231 amiloza chizmalari
    fig(231, '231a', (128.0, 398.0, 454.0, 531.3))
    fig(231, '231b', (54.0, 570.6, 528.0, 719.8))

    # 3: 232 spiral
    p = pg(doc, 232)
    L.cover(p, (90.0, 107.0, 425.0, 144.6), W)
    pitch, rx, ry, cy, x0, n = 49.0, 14.0, 13.5, 126.0, 120.0, 6
    pts = []
    for i in range(int(n * 72) + 37):
        t = math.pi + 2 * math.pi * i / 72
        pts.append((x0 + pitch * (t - math.pi) / (2 * math.pi) + rx * math.sin(t), cy - ry * math.cos(t)))
    for front in (False, True):
        sh = p.new_shape()
        for a, b in zip(pts, pts[1:]):
            # orqa yarim: x kamayadigan qism
            if (b[0] >= a[0]) == front:
                sh.draw_line(a, b)
        sh.finish(color=(0.42, 0.42, 0.42) if front else (0.70, 0.70, 0.70), width=2.0 if front else 1.2,
                  closePath=False, lineCap=1)
        sh.commit(overlay=True)
    # yordamchi chiziqlarning uzilgan uchlari
    for q0, q1 in (((134.6, 141.3), (130.3, 144.8)), ((412.3, 141.7), (422.4, 144.85))):
        p.draw_line(q0, q1, color=(0.49, 0.78, 0.75), width=0.9)

    # 4: amilopektin, 5: sellyuloza
    fig(232, '232', (71.0, 318.0, 538.3, 547.3))
    fig(233, '233', (54.0, 348.6, 528.0, 502.4))

    # 6: sellyuloza yozilishi (234, 235)
    for bet, items in ((234, [(150.3, 313.0, 'sellyuloza'), (379.35, 313.0, 'mononitrosellyuloza'),
                              (150.3, 395.5, 'sellyuloza'), (379.35, 395.5, 'dinitrosellyuloza'),
                              (150.3, 478.0, 'sellyuloza'), (379.35, 478.0, 'trinitrosellyuloza'),
                              (150.3, 608.5, 'sellyuloza'), (379.35, 608.5, 'atsetilsellyuloza'),
                              (150.3, 685.0, 'sellyuloza'), (379.35, 685.0, 'diatsetilsellyuloza')]),
                       (235, [(136.15, 75.0, 'sellyuloza'), (365.15, 75.0, 'triatsetilsellyuloza')])):
        p = pg(doc, bet)
        for cx, base, s in items:
            old = s.replace('selly', 'sellu')
            hw = width(old, 12.54) / 2 + 1.0
            L.cover(p, (cx - hw, base - 9.6, cx + hw, base + 3.3), W)
            put(p, cx - width(s, 12.54) / 2, base, [(s, 'r')], 12.54, RED)

    # 7: 236 bob sarlavhasi
    p = pg(doc, 236)
    put(p, 304.85 - width('aminlar', 30.1, 'bold') / 2, 129.5, [('aminlar', 'b')], 30.1)

    # 8, 9: 237
    fig(237, '237', (52.5, 70.0, 529.0, 318.5))
    # 10: 238
    fig(238, '238', (65.0, 232.6, 542.0, 352.4))
    # 11: 238 usullar soni
    p = pg(doc, 238)
    L.cover(p, (159.5, 550.6, 512.0, 564.0), W)
    put(p, 159.9, 560.5, [('ikki usulda', 'b'), (" olinadi; har birida avval umumiy tenglama, so'ng misollar", 'r')])

    # 12-16: 239 aromatik nitrolash
    p = pg(doc, 239)
    for box, key, top in (((42.9, 63.6, 538.2, 461.8), '239a', True), ((42.9, 498.6, 538.2, 768.6), '239b', False)):
        L.cover(p, (18.0, box[1] - 1.5, 568.0, box[3] + 1.5), W)
        rrect(p, box, 9.0, color=CYAN, width_=0.55, dashes='[2.26 1.5] 0')
        i, rect = rects[key]
        p.show_pdf_page(pymupdf.Rect(rect), figs, i, keep_proportion=False, overlay=True)
    title = '2) Aromatik birikmalarni nitrolash (elektrofil almashinish)'
    rrect(p, (53.0, 76.0, 63.6 + width(title, 11.03, 'bold') + 10, 93.0), 8.5, fill=YEL)
    put(p, 63.6, 87.2, [(title, 'b')])

    # 17: 240 suv mahsulot tomonda
    p = pg(doc, 240)
    ip = [i for i in p.get_image_info(xrefs=True) if abs(i['bbox'][0] - 97.5) < 2 and abs(i['bbox'][1] - 643.7) < 2]
    if not ip:
        raise ValueError('240-bet sxemasi topilmadi')
    ib = pymupdf.Rect(ip[0]['bbox'])
    k = ib.width / 862.0
    L.cover(p, (ib.x0 + 290 * k, ib.y0 + 127 * k, ib.x0 + 385 * k, ib.y0 + 154 * k), W)
    fs = 10.6
    cx = ib.x0 + 335.5 * k
    tw = width('− 2H', fs) + width('2', fs * 0.73) + width('O', fs)
    put(p, cx - tw / 2, ib.y0 + 145 * k, [('− 2H', 'r'), ('2', '_'), ('O', 'r')], fs, (0.45, 0.45, 0.45))

    # 18: 241 raqam; 19: aralash amin
    p = pg(doc, 241)
    L.cover(p, (63.0, 77.5, 72.6, 90.2), YEL)
    put(p, 63.6, 87.2, [('2)', 'b')])
    L.cover(p, (197.6, 694.8, 537.0, 708.4), W)
    put(p, 197.4, 705.2, [(' alifatik, aromatik (N bevosita halqada), aralash (N-metilanilin).', 'r')])

    # 20: 242
    fig(242, '242', (68.0, 541.0, 542.0, 762.0))

    # 21: 243
    p = pg(doc, 243)
    L.cover(p, (417.4, 97.0, 500.0, 110.8), W)
    put(p, 417.1, 107.5, [(' (metameriya:', 'r')])

    # 23, 24: 244 asoslik tartibi
    p = pg(doc, 244)
    L.cover(p, (80.0, 534.2, 532.0, 562.4), W)
    put(p, 80.5, 544.7, [('pK', 'r'), ('b', '_'), (" kichik bo'lsa — asos kuchli. Suvli eritmada asoslik tartibi: ", 'r'),
                         ('(C', 'r'), ('2', '_'), ('H', 'r'), ('5', '_'), (')', 'r'), ('2', '_'), ('NH > (CH', 'r'), ('3', '_'),
                         (')', 'r'), ('2', '_'), ('NH >', 'r')])
    put(p, 80.5, 559.0, chem('C2H5NH2 > CH3NH2 > (CH3)3N > NH3 >> C6H5NH2') +
        [('. Elektron tortuvchi (–NO', 'r'), ('2', '_'), (', –Cl)', 'r')])
    # 22: rasm sarlavhasi
    L.cover(p, (200.0, 579.8, 410.0, 594.6), W)
    t = 'Aminlarning asoslik xossasi'
    put(p, 305.1 - width(t, 11.2, 'bold') / 2, 591.0, [(t, 'b')], 11.2, (0.33, 0.33, 0.68))

    # 25: 245
    p = pg(doc, 245)
    L.cover(p, (109.9, 200.0, 512.0, 213.8), W)
    put(p, 109.7, 210.2, [('ikki usulda', 'b'), (" olinadi; har birida avval umumiy tenglama, so'ng misollar beriladi.", 'r')])
    L.cover(p, (63.0, 456.2, 72.6, 469.0), YEL)
    put(p, 63.6, 466.0, [('2)', 'b')])

    # 27, 28, 26: 246
    p = pg(doc, 246)
    for x0, x1, y in ((246.0, 292.5, 178.3), (250.0, 296.5, 212.1)):
        L.cover(p, (x0, y - 13.6, x1, y + 3.6), W)
        a, b = (x0 + x1) / 2 - 20, (x0 + x1) / 2 + 20
        sh = p.new_shape()
        sh.draw_line((a, y - 1.7), (b, y - 1.7))
        sh.draw_line((a, y + 1.7), (b, y + 1.7))
        sh.finish(color=(0.13, 0.13, 0.13), width=0.8, closePath=False)
        sh.draw_polyline([(b, y - 1.7), (b - 6.5, y - 4.6), (b - 4.6, y - 1.7), (b, y - 1.7)])
        sh.draw_polyline([(a, y + 1.7), (a + 6.5, y + 4.6), (a + 4.6, y + 1.7), (a, y + 1.7)])
        sh.finish(color=(0.13, 0.13, 0.13), fill=(0.13, 0.13, 0.13), width=0.3, closePath=True)
        sh.commit(overlay=True)
    L.cover(p, (150.0, 245.0, 460.0, 257.8), W)
    t = 'Aminlar eritmasining indikatorlarga ta’siri'
    put(p, 304.9 - width(t, 12.2) / 2, 254.6, [(t, 'r')], 12.2, (0.70, 0.13, 0.13))
    L.cover(p, (77.0, 640.0, 86.6, 652.8), YEL)
    put(p, 77.8, 649.7, [('4)', 'b')])

    # 29, 30, 26: 247
    p = pg(doc, 247)
    retitle(p, 63.6, 87.2, [('5)', 'b')], 72.8)
    ip = [i for i in p.get_image_info(xrefs=True) if abs(i['bbox'][0] - 55.4) < 2 and abs(i['bbox'][1] - 191.5) < 2]
    if not ip:
        raise ValueError('247-bet sxemasi topilmadi')
    L.cover(p, (62.0, 283.5, 185.0, 299.0), W)
    t = 'fenilammoniy xlorid'
    put(p, 123.4 - width(t, 11, 'bold') / 2, 295.0, [(t, 'b')], 11, (0.47, 0.05, 0.2))
    retitle(p, 63.6, 334.0, [('6)', 'b')], 72.8)
    fig(247, '247', (55.0, 342.6, 527.0, 486.5))
    L.cover(p, (63.0, 514.0, 251.6, 526.8), YEL)
    put(p, 63.6, 523.7, [('7) Polikondensatsiya (diaminlar)', 'b')])
    L.cover(p, (63.0, 628.6, 123.4, 641.6), YEL)
    put(p, 63.6, 638.5, [('8) Yonish', 'b')])

    # 31, 32, 33: 248
    p = pg(doc, 248)
    D = 24.0
    src = L.orig(doc, 0)
    clip = pymupdf.Rect(40.0, 136.8, 575.0, 712.0)
    L.cover(p, (40.0, 136.8, 575.0, 712.0 + D), W)
    p.show_pdf_page(clip + (0, D, 0, D), src, 248 - 143, clip=clip, overlay=True)
    for x in (57.3, 556.8):
        p.draw_line((x, 136.6), (x, 136.8 + D + 0.3), color=CYAN, width=0.62, dashes='[3.1 2.07] 0')
    t = '1. Aminokislotalarning ta’rifi va turlari'
    rrect(p, (71.9, 137.0, 80.7 + width(t, 12.91, 'bold') + 9, 158.0), 6.0, fill=YEL)
    put(p, 80.7, 151.8, [(t, 'b')], 12.91, T_GREY)
    # 32: asosli aminokislotalar (3 qator)
    L.cover(p, (70.0, 376.0 + D, 545.0, 423.5 + D), W)
    g, v = T_GREY, VIOLET
    put(p, 71.9, 387.6 + D, [('kislotali', 'b', v), (' (2 COOH — asparagin va glutamin kislotalar), ', 'r'),
                             ('asosli', 'b', v), (' (qo‘shimcha', 'r')], 11.36, g)
    put(p, 71.9, 403.8 + D, [('asosli guruhli — lizin, arginin, gistidin). ', 'r'), ('Almashtirib bo‘lmaydigan', 'b', v),
                             ], 11.36, g)
    put(p, 71.9, 420.0 + D, [('aminokislotalar organizmda sintez qilinmaydi — oziq bilan tushadi.', 'r')], 11.36, g)
    # 33
    L.cover(p, (81.0, 601.6 + D, 545.0, 614.4 + D), W)
    put(p, 82.8, 610.8 + D, [('2. Tarixiy (empirik) nomenklatura:', 'b', v), (' ko‘pchilik aminokislotalar trivial nom bilan', 'r')], 11.36, g)
