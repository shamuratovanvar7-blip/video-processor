"""2-qism: muallif yuborgan uchta rasm vektor ko'rinishda joylanadi (xelatex patch paytida ishlaydi).

Kirish hujjati o2.pdf ga teng (bet raqami = 0-indeks + 143):
  146-bet  Vagner reaksiyasi: oksidlanish darajalari va KMnO4 probirkalari (ikki misol tenglama o'rniga)
  159-bet  spirtlarning ichki molekulyar degidratlanishi (bo'sh joyga)
  184-bet  alkenlarni KMnO4 + H2SO4 bilan kuchli oksidlash (bo'sh joyga)
"""
import os, subprocess, tempfile
import pymupdf

HEAD = r'''\documentclass[multi=tikzpicture,border=0pt]{standalone}
\usepackage{fontspec,amsmath,xcolor,tikz}
\usetikzlibrary{calc}
\setmainfont{texgyretermes}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold]
\usepackage{unicode-math}
\setmathfont{texgyretermes-math.otf}
\definecolor{cap}{HTML}{8C8C8C}
\definecolor{num}{HTML}{8A8A8A}
\definecolor{ox}{HTML}{D42A22}
\definecolor{dred}{HTML}{B02318}
\definecolor{arr}{HTML}{666666}
\definecolor{blu}{HTML}{3F7F99}
\definecolor{yel}{HTML}{FFF6B0}
\definecolor{peach}{HTML}{F8D3B5}
\definecolor{org}{HTML}{D9701F}
\definecolor{viol}{HTML}{D9609F}
\definecolor{brn}{HTML}{8A4F1D}
\definecolor{water}{HTML}{D5EEF5}
\definecolor{glass}{HTML}{9DBFD0}
\definecolor{frm}{rgb}{0,0.8,1}
\definecolor{pill}{HTML}{FFFF66}
\tikzset{every node/.style={inner sep=0pt,outer sep=0pt},
  t/.style={anchor=base west},
  bnd/.style={line width=0.66pt},
  ar/.style={draw=arr,line width=0.6pt,-{stealth}}}
\newcommand\N[1]{{\color{num}#1}}
\newcommand\db{{\color{ox}=}}
\newcommand\C[1]{{\fontsize{9}{10}\selectfont\color{cap}#1}}
% probirka: #1 = (x, asos chizig'i)
\newcommand\pinktube[1]{\begin{scope}[shift={#1}]
  \fill[viol!85] (0,4) -- (0,-1) arc(180:360:3) -- (6,4) -- cycle;
  \draw[glass,line width=0.7pt] (0,11.5) -- (0,-1) arc(180:360:3) -- (6,11.5);
  \fill[glass!70] (-0.8,11) rectangle (6.8,13);
  \draw[white,line width=0.6pt] (1.4,3) -- (1.4,-1);
\end{scope}}
\newcommand\browntube[1]{\begin{scope}[shift={#1}]
  \fill[water] (0,6) -- (0,-1) arc(180:360:3) -- (6,6) -- cycle;
  \fill[brn] (0,1.5) .. controls (2,3.6) and (4,0.4) .. (6,2) -- (6,-1) arc(360:180:3) -- cycle;
  \draw[glass,line width=0.7pt] (0,11.5) -- (0,-1) arc(180:360:3) -- (6,11.5);
  \fill[glass!70] (-0.8,11) rectangle (6.8,13);
\end{scope}}
% qaychi: #1 = qo'sh bog' o'qidagi nuqta
\newcommand\scissors[1]{\begin{scope}[shift={#1}]
  \draw[org!75!brn,line width=1.1pt] (-3.6,18.6) circle(1.9) (3.6,18.6) circle(1.9);
  \fill[org!75!brn] (-3,17) -- (-1.6,17.6) -- (2.8,9.6) -- (1.2,10.4) -- cycle;
  \fill[org!75!brn] (3,17) -- (1.6,17.6) -- (-2.8,9.6) -- (-1.2,10.4) -- cycle;
  \draw[org,line width=1.1pt,dash pattern=on 1.1pt off 1.4pt] (0,8.5) -- (0,-7);
\end{scope}}
\begin{document}
\fontsize{10.8}{13}\selectfont
'''

# ---------------------------------------------------------------- 1-rasm (146-bet)
VAGNER = r'''\begin{tikzpicture}[x=1pt,y=1pt]
\path[use as bounding box] (0,0) rectangle (480,106);
% oksidlanish darajalari
\def\y{75}
\node[t] (a) at (66,\y) {CH$_2$};
\node[t] (e) at (a.base east) {=};
\node[t] (b) at (e.base east) {CH};
\node[t] (c) at (b.base east) {--CH$_3$};
\node[t] (p) at (230,\y) {CH$_2$};
\node[t] (d1) at ($(p.base east)+(1,0)$) {--};
\node[t] (q) at ($(d1.base east)+(1,0)$) {CH};
\node[t] (r) at (q.base east) {--CH$_3$};
\begin{scope}
  \fill[yel,rounded corners=2pt] ($(a.base west)+(-2,-3)$) rectangle ($(a.base east)+(0.6,9.5)$);
  \fill[yel,rounded corners=2pt] ($(b.base west)+(-0.6,-3)$) rectangle ($(b.base east)+(1,9.5)$);
  \fill[yel,rounded corners=2pt] ($(p.base west)+(-2.5,-21)$) rectangle ($(p.base east)+(0.4,9.5)$);
  \fill[yel,rounded corners=2pt] ($(q.base west)+(-0.6,-21)$) rectangle ($(q.base east)+(2,9.5)$);
\end{scope}
\node[t] at (a.base west) {CH$_2$}; \node[t] at (b.base west) {CH};
\node[t] at (p.base west) {CH$_2$}; \node[t] at (q.base west) {CH};
\coordinate (xa) at ($(a.base west)+(8,0)$);
\coordinate (xb) at ($(b.base west)+(7,0)$);
\coordinate (xp) at ($(p.base west)+(7,0)$);
\coordinate (xq) at ($(q.base west)+(7,0)$);
\foreach \n in {p,q}{\draw[bnd] ($(\n.base west)+(4,-2.6)$) -- ($(\n.base west)+(4,-8.6)$); \node[t] at ($(\n.base west)+(0.2,-18.5)$) {OH};}
\foreach \n/\v in {xa/{-2},xb/{-1},xp/{-1},xq/0}{\node[anchor=base,font=\fontsize{10}{11}\selectfont,text=ox] at ($(\n)+(0,13)$) {$\v$};}
\draw[ar] ($(c.base east)+(8,3.5)$) -- ($(p.base west)+(-8,3.5)$);
\draw[ar,rounded corners=5pt] ($(xa)+(0,21)$) -- ($(xa)+(0,26.5)$) -- ($(xp)+(0,26.5)$) -- ($(xp)+(0,21)$);
\draw[ar,rounded corners=5pt] ($(xb)+(0,21)$) -- (xb|-0,105.6) -- (xq|-0,105.6) -- ($(xq)+(0,21)$);
% etilen
\def\y{44}
\node[t] (a) at (10,\y) {\N{3}CH$_2$\db CH$_2$};
\node[t] (b) at ($(a.base east)+(3,0)$) {+ \N{2}KMnO$_4$};
\pinktube{($(b.base east)+(2,0)$)}
\node[t] (c) at ($(b.base east)+(11,0)$) {+ \N{4}H$_2$O};
\draw[ar] ($(c.base east)+(5,3.5)$) -- ++(40,0) node[pos=0.45,anchor=south,yshift=2pt,font=\fontsize{9}{10}\selectfont,text=dred] {0--5\,$^\circ$C};
\node[t] (n) at ($(c.base east)+(50,0)$) {\N{3}};
\node[t] (p) at (n.base east) {CH$_2$};
\node[t] (d) at (p.base east) {--};
\node[t] (q) at (d.base east) {CH$_2$};
\node[t] (m) at ($(q.base east)+(3,0)$) {+ \N{2}MnO$_2${\color{brn}$\downarrow$}};
\browntube{($(m.base east)+(2,0)$)}
\node[t] (k) at ($(m.base east)+(11,0)$) {+ \N{2}KOH};
\foreach \n in {p,q}{\draw[bnd] ($(\n.base west)+(4,-2.4)$) -- ($(\n.base west)+(4,-7.4)$); \node[t] at ($(\n.base west)+(0.2,-16)$) {OH};}
\node[t] at ($(a.base west)+(14,-13.5)$) {\C{etilen}};
\node[t] at ($(q.base east)+(9,-13.5)$) {\C{etilenglikol}};
% propen
\def\y{17}
\node[t] (a) at (10,\y) {\N{3}CH$_2$\db CH--CH$_3$};
\node[t] (b) at ($(a.base east)+(3,0)$) {+ \N{2}KMnO$_4$};
\pinktube{($(b.base east)+(2,0)$)}
\node[t] (c) at ($(b.base east)+(11,0)$) {+ \N{4}H$_2$O};
\draw[ar] ($(c.base east)+(5,3.5)$) -- ++(34,0) node[pos=0.45,anchor=south,yshift=2pt,font=\fontsize{9}{10}\selectfont,text=dred] {0--5\,$^\circ$C};
\node[t] (n) at ($(c.base east)+(43,0)$) {\N{3}};
\node[t] (p) at (n.base east) {CH$_2$};
\node[t] (d) at (p.base east) {--};
\node[t] (q) at (d.base east) {CH};
\node[t] (r) at (q.base east) {--CH$_3$};
\node[t] (m) at ($(r.base east)+(3,0)$) {+ \N{2}MnO$_2${\color{brn}$\downarrow$}};
\browntube{($(m.base east)+(2,0)$)}
\node[t] (k) at ($(m.base east)+(11,0)$) {+ \N{2}KOH};
\foreach \n in {p,q}{\draw[bnd] ($(\n.base west)+(4,-2.4)$) -- ($(\n.base west)+(4,-7.4)$); \node[t] at ($(\n.base west)+(0.2,-16)$) {OH};}
\node[t] at ($(a.base west)+(22,-11)$) {\C{propen}};
\node[t] at ($(q.base east)+(12,-11)$) {\C{propandiol-1,2}};
\end{tikzpicture}
'''


def frame(w, h, title):
    return (r'''\path[use as bounding box] (0,0) rectangle (%(w)s,%(h)s);
\draw[frm,line width=0.6pt,dash pattern=on 3pt off 2pt,rounded corners=10pt] (0.3,0.3) rectangle (%(w)s-0.3,%(h)s-0.3);
\node[anchor=west,fill=pill,rounded corners=4pt,inner xsep=5pt,inner ysep=3pt,font=\bfseries\fontsize{11}{13}\selectfont] at (14,%(h)s-15) {%(t)s};
''' % {'w': w, 'h': h, 't': title})


# ---------------------------------------------------------------- 2-rasm (159-bet)
def dehyd(y, left, carbons, product, pname, rname):
    """left: uglevodorod boshi; carbons: H va OH turgan ikki uglerod"""
    s = [r'\def\y{%s}' % y]
    s.append(r'\node[t] (s) at (92,\y) {%s};' % left)
    s.append(r'\node[t] (p) at (s.base east) {%s};' % carbons)
    s.append(r'\node[t] (d) at (p.base east) {--};')
    s.append(r'\node[t] (q) at (d.base east) {CH$_2$};')
    s.append(r'''\fill[peach,rounded corners=3pt] ($(p.base west)+(-3,-24)$) rectangle ($(q.base west)+(18,-7)$);
\foreach \n/\g in {p/H,q/OH}{\draw[bnd] ($(\n.base west)+(4,-2.6)$) -- ($(\n.base west)+(4,-10)$); \node[t,text=org] at ($(\n.base west)+(0.2,-20)$) {\g};}''')
    s.append(r'''\draw[ar] ($(q.base east)+(7,3.5)$) -- ++(62,0)
  node[midway,anchor=south,yshift=2.5pt,font=\fontsize{9.6}{11}\selectfont,text=cap] {H$_2$SO$_4$ {\fontsize{8}{9}\selectfont kons.}}
  node[midway,anchor=north,yshift=-2.5pt,font=\fontsize{9.6}{11}\selectfont] {\color{cap}t\,{\color{dred}$>$ 140\,$^\circ$C}};''')
    s.append(r'\node[t] (r) at ($(q.base east)+(77,0)$) {%s};' % product)
    s.append(r'\node[t] at ($(r.base east)+(3,0)$) {+ {\color{org}H$_2$O}};')
    s.append(r'\node[t] at ($(r.base west)+(0,-16)$) {\C{%s}};' % pname)
    s.append(r'\node[t] at (92,\y-33) {\C{%s}};' % rname)
    return '\n'.join(s) + '\n'


def degid(w, h):
    return (r'\begin{tikzpicture}[x=1pt,y=1pt]' + '\n'
            + frame(w, h, r'Spirtlarning ichki molekulyar degidratlanishi (t $>$ 140\,$^\circ$C)')
            + dehyd(h - 39, '', 'CH$_2$', r'CH$_2$=CH$_2$', 'Eten, etilen', 'Etanol')
            + dehyd(h - 87, 'CH$_3$--', 'CH', r'CH$_3$--CH\db CH$_2$', 'Propen, propilen', 'Propanol-1')
            + dehyd(h - 135, r'CH$_3$--CH$_2$--', 'CH', r'CH$_3$--CH$_2$--CH\db CH$_2$', r'But{\color{dred}en-1}', 'Butanol-1')
            + r'\end{tikzpicture}' + '\n')


# ---------------------------------------------------------------- 3-rasm (184-bet)
def cleave(y, left, right, rest, prods, under):
    """left--(qo'sh bog')--right; qaychi qo'sh bog' ustida"""
    s = [r'\def\y{%s}' % y,
         r'\node[t] (a) at (10,\y) {%s};' % left,
         r'\node[t] (e) at (a.base east) {=};',
         r'\node[t] (b) at (e.base east) {%s};' % right,
         r'\node[t] (c) at ($(b.base east)+(2.5,0)$) {%s};' % rest,
         r'\scissors{($(e.base west)!0.5!(e.base east)+(0,3.5)$)}',
         r'\draw[ar,draw=blu] ($(c.base east)+(5,3.5)$) -- ++(26,0);',
         r'\coordinate (s) at ($(c.base east)+(36,0)$);',
         prods,
         under]
    return '\n'.join(s) + '\n'


def oksid(w, h):
    r1 = cleave(h - 48, r'\N{5}CH$_3$--CH', r'CH--CH$_3$', r'+ \N{8}KMnO$_4$ + \N{12}H$_2$SO$_4$',
                r'\node[t] (f) at (s) {\N{10}CH$_3$--COOH}; \node[t] at ($(f.base east)+(2.5,0)$) {+ \N{8}MnSO$_4$ + \N{4}K$_2$SO$_4$ + \N{12}H$_2$O};',
                r'\node[t] at (10,\y-14) {\C{buten-2}}; \node[t] at ($(f.base west)+(6,-14)$) {\C{etan (sirka) kislota}};')
    r2 = cleave(h - 98, r'CH$_3$--CH$_2$--CH', r'CH$_2$', r'+ \N{2}KMnO$_4$ + \N{3}H$_2$SO$_4$',
                r'\node[t] (f) at (s) {CH$_3$--CH$_2$--COOH}; \node[t] at ($(f.base east)+(2.5,0)$) {+ CO$_2$\N{$\uparrow$} + \N{2}MnSO$_4$ + K$_2$SO$_4$ + \N{4}H$_2$O};',
                r'\node[t] at (10,\y-14) {\C{buten-1}}; \node[t] at (f.base west|-0,\y-14) {\C{propan kislota}};')
    r3 = cleave(h - 160, r'\N{5}CH$_3$--C', r'CH--CH$_3$', r'+ \N{6}KMnO$_4$ + \N{9}H$_2$SO$_4$',
                r'''\node[t] (f) at (s) {\N{5}CH$_3$--}; \node[t] (k) at (f.base east) {C}; \node[t] (g) at (k.base east) {--CH$_3$};
\node[t] at ($(k.base west)+(-0.3,20)$) {O};
\draw[bnd] ($(k.base west)+(2.6,9.4)$) -- ++(0,8) ($(k.base west)+(5.2,9.4)$) -- ++(0,8);
\node[t] (h) at ($(g.base east)+(2.5,0)$) {+ \N{5}CH$_3$--COOH + \N{6}MnSO$_4$ + \N{3}K$_2$SO$_4$ + \N{9}H$_2$O};''',
                r'''\coordinate (m) at ($(a.base east)+(-4,0)$);
\draw[bnd] ($(m)+(0,-2.6)$) -- ++(0,-7); \node[t] at ($(m)+(-4,-19)$) {CH$_3$};
\node[t] at (10,\y-30) {\C{2-metilbuten-2}}; \node[t] at ($(f.base west)+(12,-17)$) {\C{aseton}};''')
    return (r'\begin{tikzpicture}[x=1pt,y=1pt,every node/.append style={font=\fontsize{10.3}{12}\selectfont}]' + '\n'
            + frame(w, h, r'Alkenlarni KMnO$_4$ + H$_2$SO$_4$ bilan oksidlash (C=C bog‘ uziladi)')
            + r1 + r2 + r3 + r'\end{tikzpicture}' + '\n')


# bet indeksi -> (joy, tex)
W2, H2 = 497.0, 175.0     # 159-bet: ramka x = 42.7..539.7
W3, H3 = 496.8, 204.0     # 184-bet: ramka x = 57..553.8
JOY = [
    (3, pymupdf.Rect(62, 241.3, 542, 347.5)),
    (16, pymupdf.Rect(42.7, 610.5, 42.7 + W2, 610.5 + H2)),
    (41, pymupdf.Rect(57, 567, 57 + W3, 567 + H3)),
]


def compile_tex(tmp):
    tex = HEAD + VAGNER + degid(W2, H2) + oksid(W3, H3) + r'\end{document}'
    with open(os.path.join(tmp, 'q2.tex'), 'w') as f:
        f.write(tex)
    r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', 'q2.tex'], cwd=tmp,
                       capture_output=True, text=True, timeout=200)
    if r.returncode:
        raise RuntimeError('xelatex xato:\n' + r.stdout[-2500:])
    return os.path.join(tmp, 'q2.pdf')


def apply(doc, L):
    with tempfile.TemporaryDirectory() as tmp:
        src = pymupdf.open(compile_tex(tmp))
        assert len(src) == 3
        # 146-bet: eski ikki misol tenglama o'chiriladi (umumiy tenglama va ramka qoladi)
        # (redaction ishlatilmaydi: u sahifaning barcha XObject'larini nusxalab, faylni ~0,6 MB shishiradi)
        L.cover(doc[3], (61, 240.0, 546, 347.4), (1, 1, 1))
        for k, (pno, rect) in enumerate(JOY):
            r = src[k].rect
            assert r.width <= rect.width + 0.5 and r.height <= rect.height + 0.5, (k, r, rect)
            x0 = rect.x0 + (rect.width - r.width) / 2
            doc[pno].show_pdf_page(pymupdf.Rect(x0, rect.y0, x0 + r.width, rect.y0 + r.height), src, k, overlay=True)
        src.close()
