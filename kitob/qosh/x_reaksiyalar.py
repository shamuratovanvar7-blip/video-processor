"""X-bob (ko'p atomli spirtlar): etilenglikol va glitserin reaksiyalari tuzilma formulalar bilan.

usage: python3 x_reaksiyalar.py OUT_DIR   -> OUT_DIR/x_rx.pdf (har sahifa bitta qirqilgan reaksiya) va x_rx.json
Uslub kitobdagi "Natriy bilan - glikolyat hosil bo'ladi" namunasidek (TeX Gyre Termes, kulrang izohlar).
"""
import os, sys, json, subprocess

HEAD = r'''\documentclass[multi=rx,border=0pt]{standalone}
\usepackage{fontspec,amsmath,xcolor,tikz,array}
\setmainfont{texgyretermes}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold]
\usepackage{unicode-math}
\setmathfont{texgyretermes-math.otf}
\definecolor{cap}{HTML}{9A9A9A}
\definecolor{mark}{HTML}{1A1A6E}
\definecolor{arr}{HTML}{4D4D4D}
\setlength{\tabcolsep}{0pt}
\newenvironment{rx}{}{}
\newcommand\bnd{\rule[-1.2pt]{0.66pt}{10.6pt}}
% bir qator: {chap}{o'ng}
\newcommand\M[1]{$\vcenter{\hbox{\renewcommand\arraystretch{0.86}\begin{tabular}{rcl}#1\end{tabular}}}$}
\newcommand\T[1]{$\vcenter{\hbox{#1}}$}
\newcommand\C[1]{{\fontsize{9.6}{11}\selectfont\color{cap}#1}}
\newcommand\To[1]{$\vcenter{\hbox{$\color{arr}\xrightarrow{\hspace{8pt}\color{black}\textrm{\fontsize{9}{10}\selectfont #1}\hspace{8pt}}$}}$}
\newcommand\Too{$\vcenter{\hbox{\tikz\draw[arr,line width=0.66pt,-{stealth}](0,0)--(52pt,0);}}$}
\newcommand\Eq[1]{$\vcenter{\hbox{\tikz{\draw[arr,line width=0.66pt,-{stealth}](0,1.6pt)--(46pt,1.6pt);\draw[arr,line width=0.66pt,-{stealth}](46pt,-1.6pt)--(0,-1.6pt);\node[above,font=\fontsize{9}{10}\selectfont] at (23pt,2pt) {#1};}}}$}
\newcommand\Head[1]{{\color{mark}\tikz\fill(0,0)--(0,7pt)--(5.9pt,3.5pt)--cycle;}\hspace{2pt}{\bfseries\fontsize{10.8}{13}\selectfont #1}}
\begin{document}
\fontsize{12}{14}\selectfont
'''


def mol(*rows):
    """rows: ('H$_2$', 'OH') ... -> vertikal uglerod zanjiri"""
    out = []
    for i, (h, x) in enumerate(rows):
        if i:
            out.append(r'&\bnd&\\')
        out.append(r'%s&C&%s\\' % (h, x))
    return r'\M{' + ''.join(out) + '}'


def chain(*subs, o=''):
    """subs: har uglerodga o'rinbosar; etilenglikol (2) yoki glitserin (3)"""
    hs = ['H$_2$', 'H$_2$'] if len(subs) == 2 else ['H$_2$', 'H', 'H$_2$']
    return mol(*[(h, '--' + s) for h, s in zip(hs, subs)])


GLY = chain('OH', 'OH')
GLI = chain('OH', 'OH', 'OH')
ox_acid = mol(('', 'OOH'), ('', 'OOH'))
EPOX = (r'\T{\tikz[baseline=0pt]{\node[inner sep=1pt] (o) at (0,15pt) {O};\node[inner sep=1pt] (a) at (-19pt,-4pt) {CH$_2$};'
        r'\node[inner sep=1pt] (b) at (19pt,-4pt) {CH$_2$};\draw[line width=0.66pt] (a)--(o)--(b) (a)--(b);}}')
DIOX = (r'\T{\tikz[baseline=0pt]{\node[inner sep=1.5pt] (o1) at (0,30pt) {O};\node[inner sep=1.5pt] (a) at (-28pt,14pt) {H$_2$C};'
        r'\node[inner sep=1.5pt] (b) at (28pt,14pt) {CH$_2$};\node[inner sep=1.5pt] (c) at (-28pt,-14pt) {H$_2$C};'
        r'\node[inner sep=1.5pt] (d) at (28pt,-14pt) {CH$_2$};\node[inner sep=1.5pt] (o2) at (0,-30pt) {O};'
        r'\draw[line width=0.66pt] (o1)--(a) (o1)--(b) (a)--(c) (b)--(d) (c)--(o2) (d)--(o2);}}')


def eq(items, gap=5):
    """items: (formula, izoh) juftlari; izoh None bo'lsa belgi"""
    top, bot = [], []
    for f, c in items:
        if not f.startswith('\\'):
            f = r'\T{%s}' % f
        top.append(f)
        bot.append(r'\C{%s}' % c if c else '')
    sep = r'@{\hspace{%dpt}}' % gap
    cols = sep.join(['c'] * len(items))
    return r'\begin{tabular}{%s}%s\\[3pt]%s\end{tabular}' % (cols, '&'.join(top), '&'.join(bot))


def P():
    return ('+', None)


def rx(lines, head=None, note=None):
    body, ind = [], r'\hspace*{12pt}'
    if head:
        body.append(r'\Head{%s}\\[5pt]' % head)
    body.append(r'\\[9pt]'.join(ind + x for x in lines))
    if note:
        body.append(r'\\[3pt]' + ind + r'\C{%s}' % note)
    return r'\begin{rx}\begin{tabular}{@{}l@{}}' + ''.join(body) + r'\end{tabular}\end{rx}' + '\n'


H2 = 'H$_2\\!\\uparrow$'
H2O = 'H$_2$O'
ac = r'O--CO--CH$_3$'
st = r'O--CO--C$_{17}$H$_{35}$'
nit = r'O--NO$_2$'
R = 'O--CO--R'

# guruh -> reaksiyalar ro'yxati (har biri alohida qirqiladi, bet bo'linishi faqat ular orasida)
G = {}
G['vagner'] = [rx([eq([(r'3\,CH$_2$=CH$_2$', 'etilen'), P(), (r'2\,KMnO$_4$', None), P(), (r'4\,' + H2O, None),
                       (r'\Too', None), ('3', None), (GLY, 'etilenglikol'), P(), (r'2\,MnO$_2$', None), P(), (r'2\,KOH', None)], 4)])]
G['digal'] = [rx([eq([(chain('Cl', 'Cl'), '1,2-dixloretan'), P(), (r'2\,NaOH', 'ishqor (suvli)'), (r'\To{H$_2$O, t°}', None),
                      (GLY, 'etilenglikol'), P(), (r'2\,NaCl', 'tuz')])])]
G['oksid'] = [rx([eq([(EPOX, 'etilen oksid'), P(), (H2O, 'suv'), (r'\To{H$^+$, 150 °C, p}', None), (GLY, 'etilenglikol')])]),
              rx([eq([(r'CH$_2$=CH$_2$', 'etilen'), P(), (r'H$_2$O$_2$', 'vodorod peroksid'), (r'\To{kat.}', None), (GLY, 'etilenglikol')])])]
G['yog'] = [
    rx([eq([(chain(R, R, R), 'triglitserid (yog‘)'), P(), (r'3\,' + H2O, 'suv'), (r'\To{H$^+$, t°}', None),
            (GLI, 'glitserin'), P(), (r'3\,R--COOH', 'yuqori karbon kislotalar')])], note='kislotali gidroliz'),
    rx([eq([(chain(R, R, R), 'triglitserid (yog‘)'), P(), (r'3\,NaOH', 'ishqor'), (r'\To{t°}', None),
            (GLI, 'glitserin'), P(), (r'3\,R--COONa', 'sovun')])], note='ishqoriy gidroliz — sovunlanish (umumiy tenglama)'),
    rx([eq([(chain(st, st, st), 'tristearin (yog‘)'), P(), (r'3\,NaOH', 'ishqor'), (r'\To{t°}', None),
            (GLI, 'glitserin'), P(), (r'3\,C$_{17}$H$_{35}$COONa', 'natriy stearat (sovun)')], 4)])]
G['allil'] = [rx([eq([(r'CH$_2$=CH--CH$_2$--OH', 'allil spirt'), P(), (r'[O] + ' + H2O, 'oksidlovchi'), (r'\Too', None), (GLI, 'glitserin')])])]
G['trixlor'] = [rx([eq([(chain('Cl', 'Cl', 'Cl'), '1,2,3-trixlorpropan'), P(), (r'3\,NaOH', 'ishqor (suvli)'), (r'\To{H$_2$O, t°}', None),
                        (GLI, 'glitserin'), P(), (r'3\,NaCl', 'tuz')])])]

G['na'] = [
    rx([eq([(GLY, 'etilenglikol'), P(), ('2Na', None), (r'\Too', None), (chain('O--Na', 'O--Na'), 'natriy glikolyat'), P(), (H2, None)])],
       head='Natriy bilan — glikolyat hosil bo‘ladi'),
    rx([eq([(GLY, 'etilenglikol'), P(), ('Na', 'natriy'), (r'\To{xona t°}', None), (chain('OH', 'O--Na'), 'natriy monoglikolyat'), P(),
            (r'0{,}5\,' + H2, 'vodorod')])], note='pog‘onali almashinish: birinchi H oson, ikkinchisi faqat qizdirilganda (t°) almashinadi'),
    rx([eq([('2', None), (GLI, 'glitserin'), P(), ('6Na', 'natriy'), (r'\Too', None), ('2', None),
            (chain('O--Na', 'O--Na', 'O--Na'), 'trinatriy glitserat'), P(), (r'3\,' + H2, 'vodorod')])],
       head='Natriy bilan — glitserat hosil bo‘ladi'),
    rx([eq([(GLI, 'glitserin'), P(), ('Na', 'natriy'), (r'\Too', None), (chain('OH', 'OH', 'O--Na'), 'mononatriy glitserat'), P(),
            (r'0{,}5\,' + H2, 'vodorod')])], note='pog‘onali almashinish: mono-, di- va triglitseratlar (to‘liq almashinish — trinatriy glitserat)')]
G['naoh'] = [
    rx([eq([(GLY, 'etilenglikol'), P(), (r'2\,NaOH', 'ishqor'), (r'\Eq{t°}', None), (chain('O--Na', 'O--Na'), 'natriy glikolyat'), P(),
            (r'2\,' + H2O, 'suv')])]),
    rx([eq([(GLI, 'glitserin'), P(), (r'3\,NaOH', 'ishqor'), (r'\Eq{t°}', None), (chain('O--Na', 'O--Na', 'O--Na'), 'trinatriy glitserat'), P(),
            (r'3\,' + H2O, 'suv')])],
       note='reaksiya qaytar, muvozanat chapga siljigan: glikolyat va glitseratlar suvda gidrolizlanadi')]
G['hal'] = [
    rx([eq([(GLY, 'etilenglikol'), P(), (r'2\,HBr', 'vodorod bromid'), (r'\To{H$_2$SO$_4$, t°}', None), (chain('Br', 'Br'), '1,2-dibrometan'), P(),
            (r'2\,' + H2O, 'suv')])], head='Etilenglikol bilan'),
    rx([eq([(GLY, 'etilenglikol'), P(), (r'2\,HCl', 'vodorod xlorid'), (r'\To{t°}', None), (chain('Cl', 'Cl'), '1,2-dixloretan'), P(),
            (r'2\,' + H2O, 'suv')])]),
    rx([eq([(GLY, 'etilenglikol'), P(), ('HCl', 'vodorod xlorid'), (r'\To{t°}', None), (chain('Cl', 'OH'), 'etilenxlorgidrin'), P(),
            (H2O, 'suv')])], note='bitta OH almashinsa — xlorgidrin hosil bo‘ladi'),
    rx([eq([(GLI, 'glitserin'), P(), (r'3\,HCl', 'vodorod xlorid'), (r'\To{t°}', None), (chain('Cl', 'Cl', 'Cl'), '1,2,3-trixlorpropan'), P(),
            (r'3\,' + H2O, 'suv')])], head='Glitserin bilan'),
    rx([eq([(GLI, 'glitserin'), P(), ('HCl', 'vodorod xlorid'), (r'\To{t°}', None), (chain('Cl', 'OH', 'OH'), 'monoxlorgidrin'), P(),
            (H2O, 'suv')])]),
    rx([eq([(GLI, 'glitserin'), P(), (r'2\,HCl', 'vodorod xlorid'), (r'\To{t°}', None), (chain('Cl', 'OH', 'Cl'), 'dixlorgidrin'), P(),
            (r'2\,' + H2O, 'suv')])], note='pog‘onali almashinish: mono- va dixlorgidrinlar (to‘liq almashinish — 1,2,3-trixlorpropan)')]
G['kislota'] = [
    rx([eq([(GLY, 'etilenglikol'), P(), (r'2\,CH$_3$--COOH', 'sirka kislota'), (r'\To{H$_2$SO$_4$ (k.), t°}', None),
            (chain(ac, ac), 'etilenglikol diatsetat'), P(), (r'2\,' + H2O, 'suv')])], head='Karbon kislotalar bilan'),
    rx([eq([(GLI, 'glitserin'), P(), (r'3\,C$_{17}$H$_{35}$--COOH', 'stearin kislota'), (r'\To{H$^+$}', None),
            (chain(st, st, st), 'tristearin (yog‘)'), P(), (r'3\,' + H2O, 'suv')], 4)]),
    rx([eq([(GLI, 'glitserin'), P(), (r'3\,CH$_3$--COOH', 'sirka kislota'), (r'\To{H$^+$}', None),
            (chain(ac, ac, ac), 'glitserin triatsetat'), P(), (r'3\,' + H2O, 'suv')])]),
    rx([eq([(GLI, 'glitserin'), P(), (r'3\,HO--NO$_2$', 'nitrat kislota'), (r'\To{H$_2$SO$_4$ (k.)}', None),
            (chain(nit, nit, nit), 'nitroglitserin'), P(), (r'3\,' + H2O, 'suv')])], head='Nitrat kislota bilan'),
    rx([eq([(GLY, 'etilenglikol'), P(), (r'2\,HO--NO$_2$', 'nitrat kislota'), (r'\To{H$_2$SO$_4$ (k.)}', None),
            (chain(nit, nit), 'etilenglikol dinitrat'), P(), (r'2\,' + H2O, 'suv')])]),
    rx([eq([(GLI, 'glitserin'), P(), (r'HO--NO$_2$', 'nitrat kislota'), (r'\To{H$_2$SO$_4$ (k.)}', None),
            (chain('OH', 'OH', nit), 'mononitroglitserin'), P(), (H2O, 'suv')])],
       note='pog‘onali nitrolash: mono- va dinitroglitserin (to‘liq nitrolash — nitroglitserin)')]
G['aldegid'] = [rx([eq([(GLY, 'etilenglikol'), (r'\To{H$_2$SO$_4$ (k.), yuqori t°}', None), (r'CH$_3$--CHO', 'sirka aldegid'), P(), (H2O, 'suv')])],
                   note='ichki molekulyar degidratlanish (yuqori harorat)')]
G['dioksan'] = [rx([eq([('2', None), (GLY, 'etilenglikol'), (r'\To{H$_2$SO$_4$ (k.), t°}', None), (DIOX, '1,4-dioksan (siklik efir)'), P(),
                        (r'2\,' + H2O, 'suv')])], note='molekulalararo degidratlanish: siklik efir — dioksan'),
                rx([eq([(GLI, 'glitserin'), (r'\To{KHSO$_4$, t°}', None), (r'CH$_2$=CH--CHO', 'akrolein'), P(), (r'2\,' + H2O, 'suv')])],
                   note='akrolein — o‘tkir hidli, glitserinni aniqlash reaksiyasi')]
G['kmno4'] = [rx([eq([('5', None), (GLY, 'etilenglikol'), P(), (r'8\,KMnO$_4$', None), P(), (r'12\,H$_2$SO$_4$', None), (r'\Too', None)]),
                  eq([('5', None), (ox_acid, 'oksalat kislota'), P(), (r'8\,MnSO$_4$', None), P(), (r'4\,K$_2$SO$_4$', None), P(),
                      (r'22\,' + H2O, None)])], note='kuchli oksidlovchi — oksalat (shavel) kislotagacha')]
G['yonish'] = [rx([eq([('2', None), (GLY, 'etilenglikol'), P(), (r'5\,O$_2$', 'kislorod'), (r'\To{t°}', None), (r'4\,CO$_2$', None), P(),
                       (r'6\,' + H2O, 'suv')])]),
               rx([eq([('2', None), (GLI, 'glitserin'), P(), (r'7\,O$_2$', 'kislorod'), (r'\To{t°}', None), (r'6\,CO$_2$', None), P(),
                       (r'8\,' + H2O, 'suv')])])]


def build(outdir):
    os.makedirs(outdir, exist_ok=True)
    tex, index, n = HEAD, {}, 0
    for name, lst in G.items():
        index[name] = list(range(n, n + len(lst)))
        n += len(lst)
        tex += ''.join(lst)
    tex += r'\end{document}'
    open(os.path.join(outdir, 'x_rx.tex'), 'w').write(tex)
    r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', 'x_rx.tex'], cwd=outdir,
                       capture_output=True, text=True, timeout=100)
    if r.returncode:
        print(r.stdout[-2500:])
        raise SystemExit('xelatex xato')
    json.dump(index, open(os.path.join(outdir, 'x_rx.json'), 'w'))


if __name__ == '__main__':
    build(sys.argv[1])
