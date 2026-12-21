"""p12: pages 111-120 (0-based 110..119)"""
import pymupdf, os

CYAN = (0.0, 0.8, 1.0)
DASH = '[3 2] 0'
GREY = (0x8e / 255,) * 3
TEAL = (0x13 / 255, 0x8f / 255, 0x94 / 255)


def _ff(L, key):
    return L.FILES[key]


def put(page, L, xy, s, key='lmroman12-regular.otf', size=11.46, color=(0, 0, 0)):
    ff = L.FILES[key] if key in L.FILES else key
    fn = 'F' + os.path.basename(ff).rsplit('.', 1)[0].replace('-', '')
    page.insert_text(xy, s, fontname=fn, fontfile=ff, fontsize=size, color=color, overlay=True)


def width(L, s, key='lmroman12-regular.otf', size=11.46):
    ff = L.FILES[key] if key in L.FILES else key
    return pymupdf.Font(fontfile=ff).text_length(s, fontsize=size)


def white(page, rect):
    page.draw_rect(pymupdf.Rect(rect), color=None, fill=(1, 1, 1), width=0, overlay=True)


def dline(page, p1, p2):
    page.draw_line(p1, p2, color=CYAN, width=0.6, dashes=DASH, overlay=True)


def retext(page, L, old, new, occ=0, dx=0.0, dy=0.0):
    """replace text without painting any background (the text glyphs only are removed)"""
    r, sp = L.find_span(page, old, occ)
    if r is None:
        raise ValueError('not found %r' % old)
    c = sp['color']
    col = ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)
    ff = L.fontfile(sp['font'])
    base = sp['origin'][1]
    size = sp['size']
    page.add_redact_annot(pymupdf.Rect(r.x0 + 0.2, r.y0 + 0.2, r.x1 - 0.2, r.y1 - 0.2), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    fn = 'F' + os.path.basename(ff).replace('.otf', '').replace('-', '')
    page.insert_text((r.x0 + dx, base + dy), new, fontname=fn, fontfile=ff, fontsize=size, color=col, overlay=True)


def p112(doc, L):
    pg = doc[110 + 1]
    # 'CH' (glyph drawn oddly) -> rewrite in normal text font
    # remove the duplicated 'Markovnikov qoidasi:' layers and set it once, evenly spaced
    pg.add_redact_annot(pymupdf.Rect(73.4, 700.0, 183.0, 714.2), fill=(1, 1, 1))
    pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    base = 711.3
    w1 = width(L, 'Markovnikov')
    w2 = width(L, 'qoidasi:')
    g = (187.9 - 73.6 - w1 - w2) / 2
    put(pg, L, (73.6, base), 'Markovnikov')
    put(pg, L, (73.6 + w1 + g, base), 'qoidasi:')
    L.rt(pg, 'CH ga', 'CH ga')


def ctext(page, L, cx, y, s, key='lmroman10-regular.otf', size=10.96, color=GREY):
    w = width(L, s, key, size)
    put(page, L, (cx - w / 2, y), s, key, size, color)


def p115(doc, L):
    pg = doc[114]
    # 10-band frame: remove the empty duplicate frame top (join into one frame)
    white(pg, (49, 88.7, 547, 97.4))
    white(pg, (49, 97.3, 62, 100.6))
    white(pg, (533, 97.3, 547, 100.6))
    dline(pg, (51.3, 88.4), (51.3, 99.2))
    dline(pg, (543.8, 88.4), (543.8, 99.2))
    # reaction 2: ring chlorination needs the catalyst -> "FeCl3," above "qorong'uda"
    cx = 190.2
    parts = [('FeCl', 'lmroman12-regular.otf', 11.46, 0), ('3', 'lmroman8-regular.otf', 8.0, 2.0),
             (',', 'lmroman12-regular.otf', 11.46, 0)]
    tw = sum(width(L, t, k, sz) for t, k, sz, _ in parts)
    x = cx - tw / 2
    for t, k, sz, up in parts:
        put(pg, L, (x, 263.3 + up), t, k, sz, TEAL)
        x += width(L, t, k, sz)
    # captions: remove the far-away left-bottom ones, put them next to the reaction arrow
    L.cover(pg, (64.5, 189.5, 160, 203), (1, 1, 1))
    L.cover(pg, (64.5, 320.5, 170, 334), (1, 1, 1))
    L.cover(pg, (64.5, 444.8, 172, 458), (1, 1, 1))
    put(pg, L, (143, 163.5), 'yon zanjir bo\u2018yicha', 'lmroman10-regular.otf', 9.0, GREY)
    put(pg, L, (143, 293.0), 'halqa bo\u2018yicha (orto)', 'lmroman10-regular.otf', 9.0, GREY)
    put(pg, L, (65.5, 390.5), 'halqa bo\u2018yicha (para)', 'lmroman10-regular.otf', 10.96, GREY)
    # reagent name 'toluol' under both reactants (as in the 3rd reaction)
    ctext(pg, L, 90.2, 184.5, 'toluol')
    ctext(pg, L, 90.2, 315.5, 'toluol')
    # product names: same style as 'p-xlortoluol' (grey, under the product)
    L.cover(pg, (305, 98.0, 382, 112.5), (1, 1, 1))
    L.cover(pg, (293.0, 227.5, 363, 241.5), (1, 1, 1))
    ctext(pg, L, 250.3, 184.5, 'benzilxlorid')
    ctext(pg, L, 254.3, 315.5, 'o-xlortoluol')


CMMI = '/usr/share/texlive/texmf-dist/fonts/type1/public/amsfonts/cm/cmmi10.pfb'


def px(page, x, y):
    pm = page.get_pixmap(dpi=72, clip=pymupdf.Rect(x, y, x + 1, y + 1))
    c = pm.pixel(0, 0)
    return tuple(v / 255 for v in c[:3])


def edge_clip(L, doc, pno, rect, dy):
    """re-show a clip of the ORIGINAL page, shifted by dy (used to move frame edges/corners)"""
    page = doc[pno]
    r = pymupdf.Rect(rect)
    page.show_pdf_page(r + (0, dy, 0, dy), L.orig(doc, pno), pno, clip=r, overlay=True)


def p118(doc, L):
    pno = 117
    pg = doc[pno]
    # '12' frame: 'geksaxloran' stray caption -> put it in brackets after the product name
    L.cover(pg, (64.5, 342.5, 123, 355.5), (1, 1, 1))
    L.cover(pg, (306.5, 329.0, 407, 341.5), (1, 1, 1))
    ctext(pg, L, 356.7, 338.5, 'geksaxlorsiklogeksan (geksaxloran)')
    # '13' frame: the formula-only equation duplicates the structural equation of the next
    # frame -> drop it, close the frame higher and pull the next frame up (no empty top box)
    dy = -35.0
    L.cover(pg, (48.5, 583.0, 547, 631.0), (1, 1, 1))
    L.cover(pg, (48.5, 631.0, 547, 746.0), (1, 1, 1))
    edge_clip(L, doc, pno, (49, 617.5, 62, 631.0), dy)
    edge_clip(L, doc, pno, (533, 617.5, 547, 631.0), dy)
    edge_clip(L, doc, pno, (62, 623.0, 533, 631.0), dy)
    edge_clip(L, doc, pno, (48.5, 631.0, 547, 746.0), dy)
    # join the empty top box with the equation frame: remove the frame top between them
    top = 653.9 + dy
    white(pg, (49, top - 0.8, 547, top + 1.0))
    white(pg, (49, top - 0.8, 62.5, top + 9.0))
    white(pg, (532.5, top - 0.8, 547, top + 9.0))
    dline(pg, (51.3, top - 2.0), (51.3, top + 9.0))
    dline(pg, (543.8, top - 2.0), (543.8, top + 9.0))


def p119(doc, L):
    pno = 118
    pg = doc[pno]
    # CH3 / COOK labels were touching the frame top: shift both reactions down
    L.move(doc, pno, (62, 64.6, 534, 224.0), 0, 6.0, bg=(1, 1, 1))
    # xylene block was split in two frames: join them
    white(pg, (49, 644.0, 547, 645.6))
    white(pg, (49, 634.5, 62.5, 646.0))
    white(pg, (532.5, 634.5, 547, 646.0))
    white(pg, (49, 652.0, 547, 653.4))
    white(pg, (49, 652.0, 62.5, 664.8))
    white(pg, (532.5, 652.0, 547, 664.8))
    dline(pg, (51.3, 634.0), (51.3, 665.0))
    dline(pg, (543.8, 634.0), (543.8, 665.0))


def p120(doc, L):
    pno = 119
    pg = doc[pno]
    # numbering: 8.4 -> 8.6 and band 14 -> 17 skip
    retext(pg, L, '8.6', '8.5')
    retext(pg, L, '17', '15')
    # (3n-3)/2: proper minus, italic n
    bg = px(pg, 225.4, 336.0)
    L.cover(pg, (226.3, 333.0, 249.7, 342.1), bg)
    L.cover(pg, (225.9, 342.1, 249.9, 343.3), bg)
    pg.draw_line((225.9, 342.7), (249.9, 342.7), color=(0, 0, 0), width=0.478, overlay=True)
    segs = [('3', 'lmroman10-regular.otf'), ('n', 'lmroman10-italic.otf'), ('\u2212', 'lmroman10-regular.otf'),
            ('3', 'lmroman10-regular.otf')]
    sz = 10.0
    tw = sum(width(L, t, k, sz) for t, k in segs)
    if tw > 23.6:
        sz = sz * 23.6 / tw
        tw = 23.6
    x = 237.9 - tw / 2
    for t, k in segs:
        put(pg, L, (x, 341.0), t, k, sz)
        x += width(L, t, k, sz)
    # nCO2: italic n
    L.cover(pg, (319.6, 336.0, 326.3, 349.0), (1, 1, 1))
    put(pg, L, (319.9, 345.7), 'n', 'lmroman12-italic.otf', 11.46)
    # (n-3) H2O -> (n-3) with minus and italic n
    L.cover(pg, (393.0, 335.5, 445.0, 350.5), (1, 1, 1))
    x = 394.0
    for t, k, sz, dy in [('(', 'lmroman12-regular.otf', 11.46, 0), ('n', 'lmroman12-italic.otf', 11.46, 0),
                         ('\u2212', 'lmroman12-regular.otf', 11.46, 0), ('3) H', 'lmroman12-regular.otf', 11.46, 0),
                         ('2', 'lmroman10-regular.otf', 10.36, 1.8), ('O', 'lmroman12-regular.otf', 11.46, 0)]:
        if t == '\u2212':
            x += 1.3
        put(pg, L, (x, 345.7 + dy), t, k, sz)
        x += width(L, t, k, sz)
        if t == '\u2212':
            x += 1.3
    # physical properties: keep 't_qayn = 145 C' together on line 2, re-justify line 1
    B, R = 'lmroman12-bold.otf', 'lmroman12-regular.otf'
    base1, base2 = 658.5, 672.0
    L.cover(pg, (73.2, 648.2, 531.5, 662.6), (1, 1, 1))
    L.cover(pg, (64.5, 662.7, 212.8, 676.0), (1, 1, 1))
    toks = [[('Fizik', B, 11.46, TEAL, 0)], [('xossalari:', B, 11.46, TEAL, 0)]]
    for w in ['rangsiz,', 'o\u2018ziga', 'xos', 'hidli', 'suyuqlik;', 'suvda', 'erimaydi.']:
        toks.append([(w, R, 11.46, (0, 0, 0), 0)])
    toks.append([('t', R, 11.46, (0, 0, 0), 0), ('suyuq', CMMI, 9.96, (0, 0, 0), 1.8)])
    toks += [[('=', R, 11.46, (0, 0, 0), 0)], [('\u221231', R, 11.46, (0, 0, 0), 0)], [('\u00b0C,', R, 11.46, (0, 0, 0), 0)]]
    tws = [sum(width(L, t, k, sz) for t, k, sz, c, d in tk) for tk in toks]
    gap = (529.8 - 73.7 - sum(tws)) / (len(toks) - 1)
    x = 73.7
    for tk, tw in zip(toks, tws):
        xx = x
        for t, k, sz, c, d in tk:
            put(pg, L, (xx, base1 + d), t, k, sz, c)
            xx += width(L, t, k, sz)
        x += tw + gap
    x = 65.5
    for t, k, sz, d in [('t', R, 11.46, 0), ('qayn', CMMI, 9.96, 1.8)]:
        put(pg, L, (x, base2 + d), t, k, sz)
        x += width(L, t, k, sz)
    put(pg, L, (x + 3.7, base2), '= 145 \u00b0C, zichligi 0,906 g/ml.', R, 11.46)
    # last frame: reaction touched the bottom line -> push the bottom edge down
    dy = 7.0
    ye = 769.2
    white(pg, (62, ye - 0.35, 533, ye + 1.0))
    white(pg, (49, ye - 8.0, 62.5, ye + 1.0))
    white(pg, (532.5, ye - 8.0, 547, ye + 1.0))
    edge_clip(L, doc, pno, (49, ye - 8.0, 62.5, ye + 1.0), dy)
    edge_clip(L, doc, pno, (532.5, ye - 8.0, 547, ye + 1.0), dy)
    dline(pg, (60.0, ye + dy), (535.0, ye + dy))
    dline(pg, (51.3, ye - 8.5), (51.3, ye - 0.3))
    dline(pg, (543.8, ye - 8.5), (543.8, ye - 0.3))


def cl_fix(doc, L):
    # p118: top and bottom 'Cl' labels sat too far right inside their highlight boxes
    pg = doc[117]
    for y in (232.6, 315.4):
        r = pymupdf.Rect(353.2, y, 365.0, y + 11.9)
        retext(pg, L, 'Cl', 'Cl', occ=[i for i, h in enumerate(pg.search_for('Cl')) if abs(h.y0 - y) < 3 and abs(h.x0 - 353.2) < 3][0], dx=-3.8)


def apply(doc, L):
    p112(doc, L)
    p115(doc, L)
    p118(doc, L)
    cl_fix(doc, L)
    p119(doc, L)
    p120(doc, L)
