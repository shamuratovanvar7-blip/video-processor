import pymupdf, os

MATH = '/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf'
CY = (0.0, 0.8, 1.0)        # ramka rangi
HDR = (0.706, 0.91, 0.91)   # jadval sarlavha foni
WHITE = (1, 1, 1)
GREY = (142 / 255,) * 3
TEAL = (0x13 / 255, 0x8f / 255, 0x94 / 255)


def _flen(L, font, s, size):
    return pymupdf.Font(fontfile=L.FILES[font]).text_length(s, fontsize=size)


def redact(page, rect):
    page.add_redact_annot(pymupdf.Rect(rect), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)


def equiv(page, x, base, size, color=(0, 0, 0), bold=False):
    """haqiqiy ≡ belgisi (Latin Modern Math), boshlanish x, shrift o'lchami size"""
    page.insert_text((x, base), '\u2261', fontname='FLMMath', fontfile=MATH, fontsize=size,
                     color=color, overlay=True,
                     render_mode=2 if bold else 0, border_width=0.02 if bold else 1)
    return 0.778 * size


def shift_tail(L, doc, pno, x0, x1, y0, y1, dx):
    L.move(doc, pno, (x0, y0, x1, y1), dx, 0, bg=WHITE)


def frame_top(page, y_old, dy, x0=51.02, x1=544.26, r=6.0, tab=(65.45, 529.8), hdr=(65.91, 529.36)):
    """ramkaning yuqori chizig'ini dy (manfiy) ga ko'taradi; jadval yuqori chizig'iga tegmasin"""
    yt = y_old + dy
    page.draw_rect(pymupdf.Rect(x0 - 1.7, y_old - 3.5, tab[0], y_old + 8.5), color=None, fill=WHITE, overlay=True)
    page.draw_rect(pymupdf.Rect(tab[1], y_old - 3.5, x1 + 1.7, y_old + 8.5), color=None, fill=WHITE, overlay=True)
    # eski yuqori chiziq (jadval ustida) - sarlavha fon rangi bilan yopiladi
    page.draw_rect(pymupdf.Rect(hdr[0], y_old - 0.13, hdr[1], y_old + 0.5), color=None, fill=HDR, overlay=True)
    page.draw_rect(pymupdf.Rect(tab[0], y_old - 0.13, hdr[0], y_old + 0.5), color=None, fill=WHITE, overlay=True)
    page.draw_rect(pymupdf.Rect(hdr[1], y_old - 0.13, tab[1], y_old + 0.5), color=None, fill=WHITE, overlay=True)
    sh = page.new_shape()
    k = 0.5523 * r
    ys = y_old + 8.5
    sh.draw_line((x0, ys), (x0, yt + r))
    sh.draw_bezier((x0, yt + r), (x0, yt + r - k), (x0 + r - k, yt), (x0 + r, yt))
    sh.draw_line((x0 + r, yt), (x1 - r, yt))
    sh.draw_bezier((x1 - r, yt), (x1 - r + k, yt), (x1, yt + r - k), (x1, yt + r))
    sh.draw_line((x1, yt + r), (x1, ys))
    sh.finish(color=CY, width=0.6, dashes='[3 2] 0', closePath=False, fill=None)
    sh.commit(overlay=True)


def frame_bottom(page, y_old, dy, y_start, x0=51.02, x1=544.26, r=6.0, tab=(65.45, 529.8), line_y=None):
    """ramkaning pastki chizig'ini dy (musbat) ga tushiradi; jadvalning pastki chizig'i qoladi"""
    yb = y_old + dy
    ys = y_start
    page.draw_rect(pymupdf.Rect(x0 - 1.7, ys, tab[0], y_old + 4), color=None, fill=WHITE, overlay=True)
    page.draw_rect(pymupdf.Rect(tab[1], ys, x1 + 1.7, y_old + 4), color=None, fill=WHITE, overlay=True)
    # jadval ostidagi eski ramka chizig'i (jadval chizig'idan pastroq qismi)
    page.draw_rect(pymupdf.Rect(tab[0], line_y + 0.40, tab[1], y_old + 0.5), color=None, fill=WHITE, overlay=True)
    sh = page.new_shape()
    k = 0.5523 * r
    sh.draw_line((x0, ys), (x0, yb - r))
    sh.draw_bezier((x0, yb - r), (x0, yb - r + k), (x0 + r - k, yb), (x0 + r, yb))
    sh.draw_line((x0 + r, yb), (x1 - r, yb))
    sh.draw_bezier((x1 - r, yb), (x1 - r + k, yb), (x1, yb - r + k), (x1, yb - r))
    sh.draw_line((x1, yb - r), (x1, ys))
    sh.finish(color=CY, width=0.6, dashes='[3 2] 0', closePath=False, fill=None)
    sh.commit(overlay=True)


# ----------------------------------------------------------------- 91
def p91(doc, L):
    pno = 90
    p = doc[pno]
    chains = [dd for dd in p.get_drawings()
              if dd['fill'] is None and dd['color'] and abs(dd['color'][1] - 0.627) < 0.01
              and len(dd['items']) == 89 and dd['rect'].x0 > 300]
    xs = [333.404, 381.593, 429.783]
    # 1) eski S doiralarini olib tashlash
    for cx in xs:
        redact(p, (cx - 3.6, 212.0, cx + 3.6, 229.5))
    for cx in xs:
        p.draw_rect(pymupdf.Rect(cx - 7.6, 209.9, cx + 7.6, 248.2), color=None, fill=WHITE, overlay=True)
    # 2) zanjirlar (to'lqinli chiziq) bo'laklarini qayta chizish
    sh = p.new_shape()
    for dd in chains:
        for it in dd['items']:
            if it[0] != 'c':
                continue
            xa = min(pt.x for pt in it[1:])
            xb = max(pt.x for pt in it[1:])
            if any(xb >= cx - 8.2 and xa <= cx + 8.2 for cx in xs):
                sh.draw_bezier(*it[1:])
    sh.finish(color=(0.082, 0.627, 0.639), width=0.797, closePath=False, fill=None, lineCap=0)
    sh.commit(overlay=True)
    # 3) –S–S– ko'prik: 2- va 3-zanjir orasida, ikkita S (ustma-ust tushmaydi)
    red = (0.7, 0.0, 0.0)
    r = 3.95
    for cx in xs:
        p.draw_line((cx, 229.2), (cx, 245.0), color=red, width=0.797, overlay=True)
        for cy in (233.0, 240.9):
            p.draw_circle((cx, cy), r, color=red, fill=(1, 1, 0.4), width=0.4, overlay=True)
            sz = 6.4
            w = _flen(L, 'lmroman10-regular.otf', 'S', sz)
            L.text(p, (cx - w / 2, cy + 0.34 * sz), 'S', font='lmroman10-regular.otf', size=sz)
    # 4) mahsulot yozuvi: «sxematik» izohi
    s = 'rezina (sxematik: –S–S– ko‘prik)'
    p.draw_rect(pymupdf.Rect(386.5, 189.8, 495.8, 203.0), color=None, fill=WHITE, overlay=True)
    redact(p, (387.0, 190.5, 495.0, 202.0))
    w = _flen(L, 'lmroman10-regular.otf', s, 10.96)
    L.text(p, (441.1 - w / 2, 199.5), s, font='lmroman10-regular.otf', size=10.96, color=GREY)


# ----------------------------------------------------------------- 92
def p92(doc, L):
    pno = 91
    p = doc[pno]
    # (C≡C): oldin tailni suramiz
    col = TEAL
    dx = 0.778 * 11.457 - 3.2
    shift_tail(L, doc, pno, 126.7, 420.0, 220.6, 234.6, dx)
    p.draw_rect(pymupdf.Rect(93.4, 220.6, 127.0 + dx, 235.6), color=None, fill=WHITE, overlay=True)
    redact(p, (93.8, 221.0, 125.7, 232.4))
    L.text(p, (93.8, 230.2), '(C', font='lmroman12-bold.otf', size=11.457, color=col)
    wc = _flen(L, 'lmroman12-bold.otf', '(C', 11.457)
    wq = equiv(p, 93.8 + wc, 230.2, 11.457, color=col, bold=True)
    L.text(p, (93.8 + wc + wq, 230.2), 'C)', font='lmroman12-bold.otf', size=11.457, color=col)
    # jadval ramkaga tegib turibdi: ramka pastki chizig'i pastga
    frame_bottom(p, 758.6, 8.5, 750.0, line_y=758.0)


# ----------------------------------------------------------------- 93
def p93(doc, L):
    pno = 92
    p = doc[pno]
    frame_top(p, 71.4, -9.0)
    # H–C≡C–H
    dx = 0.778 * 11.457 - 3.2
    shift_tail(L, doc, pno, 279.0, 420.0, 381.0, 394.5, dx)
    equiv(p, 277.5, 391.2, 11.457)


def rbox(page, x0, y0, x1, y1, r, fill=None, color=None, width=0.5, dashes=None):
    k = 0.5523 * r
    sh = page.new_shape()
    sh.draw_line((x0 + r, y0), (x1 - r, y0))
    sh.draw_bezier((x1 - r, y0), (x1 - r + k, y0), (x1, y0 + r - k), (x1, y0 + r))
    sh.draw_line((x1, y0 + r), (x1, y1 - r))
    sh.draw_bezier((x1, y1 - r), (x1, y1 - r + k), (x1 - r + k, y1), (x1 - r, y1))
    sh.draw_line((x1 - r, y1), (x0 + r, y1))
    sh.draw_bezier((x0 + r, y1), (x0 + r - k, y1), (x0, y1 - r + k), (x0, y1 - r))
    sh.draw_line((x0, y1 - r), (x0, y0 + r))
    sh.draw_bezier((x0, y0 + r), (x0, y0 + r - k), (x0 + r - k, y0), (x0 + r, y0))
    sh.finish(color=color, fill=fill, width=width, dashes=dashes, closePath=True)
    sh.commit(overlay=True)


# ----------------------------------------------------------------- 94
def p94(doc, L):
    pno = 93
    p = doc[pno]
    lab = '3-vakil: butin-2'
    fb = 'lmroman10-bold.otf'
    w = _flen(L, fb, lab, 10.96)
    box_r = 68.0 + w + 3.3
    dy = -18.0
    base = 472.5 + dy
    dx = box_r + 5.2 - 117.6
    # eski yorliq (sariq quti + yozuv) olib tashlanadi
    redact(p, (67.5, 463.3, 111.0, 475.0))
    p.draw_rect(pymupdf.Rect(64.8, 461.8, 113.4, 475.9), color=None, fill=WHITE, overlay=True)
    # tuzilma + izoh matni siljiydi
    L.move(doc, pno, (113.5, 422.0, 497.0, 479.0), dx, dy, bg=WHITE)
    # yangi yorliq
    rbox(p, 65.514, base - 9.95, box_r, base + 4.77, 4.0, fill=(1, 1, 0.4))
    L.text(p, (68.0, base), lab, font=fb, size=10.96)


# ----------------------------------------------------------------- 95
def p95(doc, L):
    pno = 94
    p = doc[pno]
    clip = pymupdf.Rect(60, 72.5, 545, 86.0)
    raw = p.get_text('rawdict', clip=pymupdf.Rect(60, 74.0, 545, 85.6))
    items = []   # (char, font, size, color, x, word_index)
    wi = 0
    for b in raw['blocks']:
        for l in b['lines']:
            if abs(l['bbox'][1] - 74.0) > 1:
                continue
            for s in l['spans']:
                col = s['color']
                col = ((col >> 16 & 255) / 255, (col >> 8 & 255) / 255, (col & 255) / 255)
                for c in s['chars']:
                    if c['c'] == ' ':
                        wi += 1
                        continue
                    items.append((c['c'], s['font'], s['size'], col, c['origin'][0], wi, s['origin'][1]))
    nw = wi          # bo'shliqlar soni
    # «o‘rnini» -> «o‘rni» : oxirgi 'ni' (so'z) olib tashlanadi
    kword = max(i[5] for i in items if i[0] == 'o' and abs(i[4] - 389.6) < 0.5)
    cut = 9.4
    new = []
    for it in items:
        if it[5] == kword and it[4] > 410:
            continue
        off = it[5] * (cut / nw) - (cut if it[5] > kword else 0)
        new.append((it[0], it[1], it[2], it[3], it[4] + off, it[5], it[6]))
    redact(p, clip)
    p.draw_rect(pymupdf.Rect(72.0, 74.4, 531.0, 85.2), color=None, fill=WHITE, overlay=True)
    # so'zlarni (bir xil shrift/rang/so'z) guruhlab qayta yozish
    runs = []
    for it in new:
        if runs and runs[-1]['key'] == (it[1], it[3], it[5]) and abs(runs[-1]['end'] - it[4]) < 12:
            runs[-1]['t'] += it[0]
            runs[-1]['end'] = it[4]
        else:
            runs.append(dict(key=(it[1], it[3], it[5]), t=it[0], x=it[4], end=it[4], size=it[2], y=it[6], font=it[1], col=it[3]))
    for r in runs:
        ff = L.fontfile(r['font'])
        fn = 'F' + os.path.basename(ff).replace('.otf', '').replace('-', '')
        p.insert_text((r['x'], r['y']), r['t'], fontname=fn, fontfile=ff, fontsize=r['size'],
                      color=r['col'], overlay=True)
    # jadval pastki chizig'i ramkaga tegib turibdi
    frame_bottom(p, 761.1, 8.5, 751.0, line_y=760.5)


# ----------------------------------------------------------------- 96
def p96(doc, L):
    pno = 95
    p = doc[pno]
    frame_top(p, 71.4, -9.0)
    # 1-reaksiya: o'q 2H2O katagi va Ca(OH)2 o'rtasiga (2-reaksiyadagidek markazda)
    L.move(doc, pno, (282.5, 410.5, 297.0, 425.0), 7.3, 0, bg=WHITE)


# ----------------------------------------------------------------- 97
def p97(doc, L):
    pno = 96
    p = doc[pno]
    # ramka chizig'idagi siljish/uzilishlar: chap va o'ng tomon qayta chiziladi
    for (xa, xb, xl) in ((50.5, 51.8, 51.02), (543.3, 544.8, 544.26)):
        for (ya, yb) in ((270.2, 320.8), (371.2, 421.8)):
            p.draw_rect(pymupdf.Rect(xa, ya, xb, yb), color=None, fill=WHITE, overlay=True)
            p.draw_line((xl, ya), (xl, yb), color=CY, width=0.6, dashes='[3 2] 0', overlay=True)
    # reaksiya qatorlari orasini tenglashtirish
    for rect, dy in (((60, 268.5, 536, 317.0), -8.0), ((60, 325.5, 536, 366.0), -8.0),
                     ((60, 369.5, 536, 417.0), -3.0), ((60, 427.0, 536, 467.5), -4.6)):
        L.move(doc, pno, rect, 0, dy, bg=WHITE)


# ----------------------------------------------------------------- 98
def p98(doc, L):
    pno = 97
    L.move(doc, pno, (60, 651.0, 536, 694.0), 0, -15.8, bg=WHITE)


# ----------------------------------------------------------------- 99
def p99(doc, L):
    pno = 98
    p = doc[pno]
    # CnH2n–2 + HBr -> CnH2n–1Br
    redact(p, (393.0, 701.0, 417.0, 714.0))
    redact(p, (386.0, 704.5, 391.3, 713.4))
    p.draw_rect(pymupdf.Rect(385.9, 704.4, 419.2, 714.2), color=None, fill=WHITE, overlay=True)
    p.draw_rect(pymupdf.Rect(391.6, 699.6, 419.2, 713.8), color=None, fill=WHITE, overlay=True)
    L.text(p, (386.22, 712.5), '1', font='lmroman10-regular.otf', size=10.36)
    w = _flen(L, 'lmroman12-regular.otf', 'Br', 11.96)
    rbox(p, 392.354, 700.557, 394.35 + w + 1.95, 712.707, 3.0, fill=(1, 1, 0.4), color=(0.7, 0, 0),
         width=0.8966, dashes='[.89664 1.99255] 0')
    L.text(p, (394.35, 712.5), 'Br', font='lmroman12-regular.otf', size=11.96)
    # «bromalken» yozuvi yangi mahsulot ostida markazlanadi
    L.move(doc, pno, (355.0, 716.0, 407.5, 729.0), -4.5, 0, bg=WHITE)


# ----------------------------------------------------------------- 100
def p100(doc, L):
    pno = 99
    p = doc[pno]
    # CH2=CH–OH: ko'tarilib ketgan bog' chizig'i tekis chiziqqa
    redact(p, (374.5, 608.0, 380.0, 619.5))
    p.draw_rect(pymupdf.Rect(374.4, 612.4, 380.2, 616.0), color=None, fill=WHITE, overlay=True)
    L.text(p, (374.73, 623.1), '–', font='lmroman10-regular.otf', size=10.36)


def apply(doc, L):
    p91(doc, L)
    p92(doc, L)
    p93(doc, L)
    p94(doc, L)
    p95(doc, L)
    p96(doc, L)
    p97(doc, L)
    p98(doc, L)
    p99(doc, L)
    p100(doc, L)
