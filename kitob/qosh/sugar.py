"""Uglevod halqalari muallifning 4-rasmidagi dizaynda (Haworth): old bog'lar qalin ko'k, O qizil, OH ko'k,
tartib raqamlari to'q sariq. Har bir yorliqda bog'langan atom (OH da O, CH2OH da C) chiziq ustida turadi.

build(outdir) -> (pdf yo'li, {nom: bet indeksi})
"""
import os, subprocess

PRE = r'''\documentclass[multi=tikzpicture,border=0pt]{standalone}
\usepackage{fontspec,amsmath,xcolor,tikz}
\setmainfont{lmroman10}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold]
\definecolor{navy}{HTML}{0C2A72}
\definecolor{ored}{HTML}{C21A1A}
\definecolor{ob}{HTML}{1763E0}
\definecolor{num}{HTML}{F0902A}
\definecolor{mg}{HTML}{D13FB4}
\definecolor{nm}{HTML}{17255F}
\definecolor{gr}{HTML}{6B7280}
\tikzset{every node/.style={inner sep=0pt,outer sep=0pt}}
\begin{document}
'''

V6 = {1: (.5, 0), 2: (.224, -.196), 3: (-.229, -.196), 4: (-.5, 0), 5: (-.229, .206)}
O6 = (.219, .206)
V5 = {1: (.46, .02), 2: (.25, -.2), 3: (-.25, -.2), 4: (-.46, .02)}
O5 = (0, .25)
DY = .215


class Pic:
    def __init__(self, W):
        self.W, self.c = W, []
        self.fs = max(5.6, .122 * W)

    def p(self, x, y):
        return '(%.2f,%.2f)' % (x, y)

    def font(self, k=1.0, bold=True):
        return r'\fontsize{%.2f}{%.2f}\selectfont%s' % (self.fs * k, self.fs * k * 1.2, r'\bfseries' if bold else '')

    def node(self, x, y, s, color='black', k=1.0, anchor='center', extra=''):
        self.c.append(r'\node[anchor=%s,text=%s,font=%s%s] at %s {%s};' % (anchor, color, self.font(k), extra, self.p(x, y), s))

    def line(self, pts, w=None, color='black'):
        w = w or max(.45, .0085 * self.W)
        self.c.append(r'\draw[%s,line width=%.2fpt,line join=round] %s;' % (color, w, ' -- '.join(self.p(*q) for q in pts)))

    def fill(self, pts):
        self.c.append(r'\fill[navy] %s -- cycle;' % ' -- '.join(self.p(*q) for q in pts))

    def label(self, x, y, s, left=False):
        """y: yorliq markazi. Bog'langan atom (O yoki C) aynan x ustida."""
        base = y - .36 * self.fs
        if s == 'H':
            self.node(x, base, 'H', anchor='base')
            return
        nid = 'a%d' % len(self.c)
        if s in ('OH', 'HO'):
            self.c.append(r'\node[anchor=base,text=ob,font=%s] (%s) at %s {O};' % (self.font(), nid, self.p(x, base)))
            if left:
                self.c.append(r'\node[anchor=base east,text=ob,font=%s] at (%s.base west) {H};' % (self.font(), nid))
            else:
                self.c.append(r'\node[anchor=base west,text=ob,font=%s] at (%s.base east) {H};' % (self.font(), nid))
            return
        self.c.append(r'\node[anchor=base,font=%s] (%s) at %s {C};' % (self.font(), nid, self.p(x, base)))
        if s == 'CH2':
            self.c.append(r'\node[anchor=base west,font=%s] at (%s.base east) {H\textsubscript{2}};' % (self.font(), nid))
        elif s == 'HOCH2':
            self.c.append(r'\node[anchor=base east,font=%s] at (%s.base west) {{\color{ob}HO}};' % (self.font(), nid))
            self.c.append(r'\node[anchor=base west,font=%s] at (%s.base east) {H\textsubscript{2}};' % (self.font(), nid))
        else:                                                    # CH2OH
            self.c.append(r'\node[anchor=base west,font=%s] at (%s.base east) {H\textsubscript{2}{\color{ob}OH}};' % (self.font(), nid))

    def sub(self, vx, vy, up, s, left):
        """vertikal o'rinbosar; s=None bo'lsa chizilmaydi"""
        if s is None:
            return
        d = DY * self.W * (1 if up else -1)
        gap = .62 * self.fs * (1 if up else -1)
        self.line([(vx, vy), (vx, vy + d - gap)])
        self.label(vx, vy + d, s, left)

    def ring6(self, cx, cy, subs, nums=True, start=1):
        """subs: {uglerod: (yuqori, quyi)}; start=2 -> ketoza (o'ng uchi C2, yuqori chap uchi C6)"""
        W = self.W
        v = {k: (cx + x * W, cy + y * W) for k, (x, y) in V6.items()}
        o = (cx + O6[0] * W, cy + O6[1] * W)
        h = .042 * W
        self.fill([v[4], (v[3][0], v[3][1] + h), (v[3][0], v[3][1] - h)])
        self.fill([(v[3][0], v[3][1] + h), (v[2][0], v[2][1] + h), (v[2][0], v[2][1] - h), (v[3][0], v[3][1] - h)])
        self.fill([(v[2][0], v[2][1] + h), v[1], (v[2][0], v[2][1] - h)])
        r = .62 * self.fs
        self.line([v[4], v[5]])
        self.line([v[5], (o[0] - r, o[1])])
        self.line([(o[0] + .7 * r, o[1] - .7 * r * (O6[1] / (.5 - O6[0]))), v[1]])
        self.line([v[4], v[3]]); self.line([v[2], v[1]])
        self.node(o[0], o[1], 'O', 'ored')
        for k, (up, dn) in subs.items():
            x, y = v[k]
            left = x < cx
            self.sub(x, y, True, up, left)
            self.sub(x, y, False, dn, left)
        if nums:
            n = {k: k + start - 1 for k in range(1, 6)}
            k_ = .88
            self.node(v[1][0] + .085 * W, v[1][1], str(n[1]), 'num', k_)
            self.node(v[2][0] + .13 * W, v[2][1] - .135 * W, str(n[2]), 'num', k_)
            self.node(v[3][0] - .1 * W, v[3][1] - .135 * W, str(n[3]), 'num', k_)
            self.node(v[4][0] - .085 * W, v[4][1], str(n[4]), 'num', k_)
            self.node(v[5][0] - .075 * W, v[5][1] + .055 * W, str(n[5]), 'num', k_)
            if start == 1 and 5 in subs and subs[5][0] == 'CH2OH':
                self.node(v[5][0] - .1 * W, v[5][1] + DY * W + .01 * W, '6', 'num', k_)
        return v

    def ring5(self, cx, cy, subs, nums=None):
        W = self.W
        v = {k: (cx + x * W, cy + y * W) for k, (x, y) in V5.items()}
        o = (cx + O5[0] * W, cy + O5[1] * W)
        h = .042 * W
        self.fill([v[4], (v[3][0], v[3][1] + h), (v[3][0], v[3][1] - h)])
        self.fill([(v[3][0], v[3][1] + h), (v[2][0], v[2][1] + h), (v[2][0], v[2][1] - h), (v[3][0], v[3][1] - h)])
        self.fill([(v[2][0], v[2][1] + h), v[1], (v[2][0], v[2][1] - h)])
        self.line([v[4], v[3]]); self.line([v[2], v[1]])
        r = .7 * self.fs
        for end in (v[4], v[1]):
            dx, dy = end[0] - o[0], end[1] - o[1]
            L = (dx * dx + dy * dy) ** .5
            self.line([(o[0] + dx / L * r, o[1] + dy / L * r), end])
        self.node(o[0], o[1], 'O', 'ored')
        for k, (up, dn) in subs.items():
            x, y = v[k]
            left = x < cx
            self.sub(x, y, True, up, left)
            self.sub(x, y, False, dn, left)
        if nums:
            self.node(v[1][0] + .085 * W, v[1][1], nums[0], 'num', .88)
            self.node(v[2][0] + .13 * W, v[2][1] - .09 * W, nums[1], 'num', .88)
            self.node(v[3][0] - .11 * W, v[3][1] - .09 * W, nums[2], 'num', .88)
            self.node(v[4][0] - .085 * W, v[4][1], nums[3], 'num', .88)
        return v

    def tex(self, w, h):
        return ('\\begin{tikzpicture}[x=1pt,y=1pt]\n\\path[use as bounding box] (0,0) rectangle (%.2f,%.2f);\n' % (w, h)
                + '\n'.join(self.c) + '\n\\end{tikzpicture}\n')


GLC = {1: ('H', 'OH'), 2: ('H', 'OH'), 3: ('HO', 'H'), 4: ('H', 'HO'), 5: ('CH2OH', None)}
PERIOD = 1.77


def monos():
    """222-bet: pentozalar va geksozalar (357 x 176 pt)"""
    w, h = 357.0, 177.0
    g = Pic(52)
    xs = (62, 180, 298)
    g.node(180, h - 6, 'Pentozalar', k=1.45)
    pent = [({1: ('OH', 'H'), 2: ('H', 'H'), 3: ('H', 'OH'), 4: ('HOCH2', 'H')}, 'Dezoksiriboza', '5}H\\textsubscript{10}O\\textsubscript{4'),
            ({1: ('OH', 'H'), 2: ('H', 'OH'), 3: ('H', 'OH'), 4: ('HOCH2', 'H')}, 'Riboza', '5}H\\textsubscript{10}O\\textsubscript{5'),
            ({1: ('CH2OH', 'OH'), 2: ('H', 'OH'), 3: ('H', 'OH'), 4: ('H', 'H')}, 'Ribuloza', '5}H\\textsubscript{10}O\\textsubscript{5')]
    for x, (s, name, f) in zip(xs, pent):
        g.ring5(x, h - 39, s)
        g.node(x, h - 69, name, 'mg', 1.3)
        g.node(x, h - 80, r'C\textsubscript{%s}' % f, 'mg', 1.15)
    g.node(180, h - 90, 'Geksozalar', k=1.45)
    y = h - 128
    g.ring6(xs[0], y, GLC)
    g.ring6(xs[1], y, GLC | {4: ('HO', 'H')})
    g.ring5(xs[2], y, {1: ('OH', 'CH2OH'), 2: ('HO', 'H'), 3: ('H', 'OH'), 4: ('HOCH2', 'H')})
    for x, name in zip(xs, ('Glyukoza', 'Galaktoza', 'Fruktoza')):
        g.node(x, h - 162, name, 'nm', 1.45)
        g.node(x, h - 173, r'C\textsubscript{6}H\textsubscript{12}O\textsubscript{6}', 'gr', 1.25)
    return g.tex(w, h), w, h


def furanozalar():
    w, h = 226.0, 82.0
    g = Pic(60)
    g.ring5(58, 39, {1: ('CH2OH', 'OH'), 2: ('OH', 'H'), 3: ('H', 'OH'), 4: ('HOCH2', 'H')}, ('2', '3', '4', '5'))
    g.ring5(168, 39, {1: ('OH', 'CH2OH'), 2: ('OH', 'H'), 3: ('H', 'OH'), 4: ('HOCH2', 'H')}, ('2', '3', '4', '5'))
    return g.tex(w, h), w, h


def piranozalar():
    w, h = 250.0, 78.0
    g = Pic(62)
    for x, c2 in ((64, ('CH2OH', 'OH')), (184, ('OH', 'CH2OH'))):
        g.ring6(x, 38, {1: c2, 2: ('OH', 'H'), 3: ('H', 'OH'), 4: ('H', 'OH')}, start=2)
    return g.tex(w, h), w, h


def oligo(n, w, W):
    """maltotrioza / -tetraoza / -pentaoza: alfa(1->4)"""
    h = 1.02 * W
    g = Pic(W)
    total = (n - 1) * PERIOD * W + W
    x0 = (w - total) / 2 + W / 2
    cy = .52 * W
    for i in range(n):
        s = dict(GLC)
        if i:
            s[4] = ('H', None)
        if i < n - 1:
            s[1] = ('H', None)
        g.ring6(x0 + i * PERIOD * W, cy, s)
        if i < n - 1:
            c1 = (x0 + i * PERIOD * W + .5 * W, cy)
            o = (c1[0] + .385 * W, cy - .196 * W)
            c4 = (x0 + (i + 1) * PERIOD * W - .5 * W, cy)
            r = .66 * g.fs
            k = r / ((.385 ** 2 + .196 ** 2) ** .5 * W)
            g.line([c1, (o[0] - (o[0] - c1[0]) * k, o[1] - (o[1] - c1[1]) * k)])
            g.line([(o[0] + (c4[0] - o[0]) * k, o[1] + (c4[1] - o[1]) * k), c4])
            g.node(o[0], o[1], 'O', 'ored')
            g.node(o[0], o[1] - .155 * W, r'$\boldsymbol{\alpha}$(1$\to$4)', 'ored', .82)
    return g.tex(w, h), w, h


def amilopektin():
    w, W = 478.0, 77.0
    h = 2.12 * W + 4
    g = Pic(W)
    P = PERIOD * W
    l2 = w / 2 + .43 * W
    u2 = l2 - .729 * W
    yu, yl = h - .46 * W, .47 * W

    def link(x1, x2, cy):
        c1, c4 = (x1 + .5 * W, cy), (x2 - .5 * W, cy)
        o = (c1[0] + .385 * W, cy - .196 * W)
        r = .66 * g.fs
        k = r / ((.385 ** 2 + .196 ** 2) ** .5 * W)
        g.line([c1, (o[0] - (o[0] - c1[0]) * k, o[1] - (o[1] - c1[1]) * k)])
        g.line([(o[0] + (c4[0] - o[0]) * k, o[1] + (c4[1] - o[1]) * k), c4])
        g.node(o[0], o[1], 'O', 'ored')
        g.node(o[0], o[1] - .15 * W, r'$\boldsymbol{\alpha}$(1$\to$4)', 'ored', .82)

    def dots(x, cy, right):
        if right:
            g.line([(x + .5 * W, cy), (x + .68 * W, cy - .12 * W)])
            g.node(x + .8 * W, cy - .12 * W, r'\dots', k=1.2)
        else:
            g.line([(x - .5 * W, cy), (x - .68 * W, cy - .12 * W)])
            g.node(x - .8 * W, cy - .12 * W, r'\dots', k=1.2)

    mid = {4: ('H', None), 1: ('H', None)}
    g.ring6(u2 - P, yu, GLC | {1: ('H', None), 4: ('H', None)})
    g.ring6(u2, yu, GLC | mid)
    link(u2 - P, u2, yu)
    dots(u2 - P, yu, False)
    g.ring6(l2 - P, yl, GLC | {1: ('H', None), 4: ('H', None)})
    g.ring6(l2, yl, GLC | mid | {5: (None, None)})
    g.ring6(l2 + P, yl, GLC | {4: ('H', None), 1: ('H', None)})
    link(l2 - P, l2, yl)
    link(l2, l2 + P, yl)
    dots(l2 - P, yl, False)
    dots(l2 + P, yl, True)
    # alfa(1->6): yuqori halqaning C1 idan pastki halqaning C6 (CH2) siga
    x = u2 + .5 * W
    c5y = yl + .206 * W
    ch2 = c5y + .23 * W
    o = (yu + ch2) / 2
    g.line([(x, c5y), (x, ch2 - .6 * g.fs)])
    g.label(x, ch2, 'CH2')
    g.node(x - .11 * W, ch2, '6', 'num', .88)
    g.node(x - .075 * W, c5y + .055 * W, '5', 'num', .88)
    g.line([(x, ch2 + .6 * g.fs), (x, o - .62 * g.fs)])
    g.line([(x, o + .62 * g.fs), (x, yu)])
    g.node(x, o, 'O', 'ored')
    g.node(x + .36 * W, o, r'$\boldsymbol{\alpha}$(1$\to$6)', 'ored', 1.0)
    return g.tex(w, h), w, h


def sellyuloza():
    w, W = 440.0, 80.0
    h = 1.34 * W
    g = Pic(W)
    P = PERIOD * W
    xs = [w / 2 - P, w / 2, w / 2 + P]
    cy = h - .48 * W

    def bend(c1, c4):
        o = (c1[0] + .385 * W, cy + .196 * W)
        r = .66 * g.fs
        k = r / ((.385 ** 2 + .196 ** 2) ** .5 * W)
        low = (c4[0], cy - .2 * W)
        L = ((low[0] - o[0]) ** 2 + (low[1] - o[1]) ** 2) ** .5
        g.line([c1, (o[0] - (o[0] - c1[0]) * k, o[1] - (o[1] - c1[1]) * k)])
        g.line([(o[0] + (low[0] - o[0]) * r / L, o[1] + (low[1] - o[1]) * r / L), low, c4])
        g.node(o[0], o[1], 'O', 'ored')
        g.node(o[0] - .02 * W, cy - .36 * W, r'$\boldsymbol{\beta}$(1$\to$4)', 'ored', .82)

    for x in xs:
        g.ring6(x, cy, GLC | {1: (None, 'H'), 4: ('H', None)})
    for a, b in zip(xs, xs[1:]):
        bend((a + .5 * W, cy), (b - .5 * W, cy))
    # zanjir uchlari
    xl, xr = xs[0] - .5 * W, xs[2] + .5 * W
    g.line([(xl, cy), (xl, cy - .2 * W), (xl - .16 * W, cy - .2 * W)])
    g.node(xl - .27 * W, cy - .2 * W, r'\dots', k=1.2)
    g.line([(xr, cy), (xr + .17 * W, cy + .16 * W)])
    g.node(xr + .28 * W, cy + .17 * W, r'\dots', k=1.2)
    # o'rtadagi zveno
    a, b = xs[1] - .6 * W, xs[1] + .66 * W
    top, bot = cy + .46 * W, cy - .46 * W
    for x, d in ((a, 1), (b, -1)):
        g.line([(x + d * 5, top), (x, top), (x, bot), (x + d * 5, bot)], w=.9)
    g.node(b + 6, bot, 'n', k=1.1)
    g.node(xs[1], bot - .16 * W, 'zveno', 'mg', 1.05)
    return g.tex(w, h), w, h


FIGS = {
    'monos': monos, 'furan': furanozalar, 'piran': piranozalar,
    'tri': lambda: oligo(3, 420.0, 80), 'tetra': lambda: oligo(4, 440.0, 64),
    'penta': lambda: oligo(5, 456.0, 52), 'pektin': amilopektin, 'sellyuloza': sellyuloza,
}


def build(outdir):
    body, idx = [], {}
    for i, (name, f) in enumerate(FIGS.items()):
        body.append(f()[0])
        idx[name] = i
    tex = os.path.join(outdir, 'sugar.tex')
    open(tex, 'w').write(PRE + '\n'.join(body) + '\\end{document}\n')
    subprocess.run(['xelatex', '-interaction=batchmode', '-halt-on-error', '-output-directory', outdir, tex],
                   check=True, stdout=subprocess.DEVNULL)
    return os.path.join(outdir, 'sugar.pdf'), idx


if __name__ == '__main__':
    import sys
    print(build(sys.argv[1]))
