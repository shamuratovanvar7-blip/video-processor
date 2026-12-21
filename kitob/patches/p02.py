"""p02: kitob betlari 11-20 (0-based 10..19)"""
import pymupdf

CY = (0.0, 0.8, 1.0)          # ramka rangi
WHITE = (1, 1, 1)


def _int2rgb(c):
    return ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)


def _rm_text(page, rect):
    """faqat matnni olib tashlaydi (fonni bo'yamaydi, chiziq/rasmga tegmaydi)"""
    page.add_redact_annot(pymupdf.Rect(rect), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)


def _retext(page, L, clip, dx=0.0, dy=0.0):
    """clip ichidagi matnni (harfma-harf) siljitib qayta yozadi; chiziqlar o'zgarmaydi"""
    clip = pymupdf.Rect(clip)
    items = []
    for b in page.get_text('rawdict', clip=clip)['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    cx = (c['bbox'][0] + c['bbox'][2]) / 2
                    cy = (c['bbox'][1] + c['bbox'][3]) / 2
                    if c['c'].strip() and clip.contains(pymupdf.Point(cx, cy)):
                        items.append((c['c'], c['origin'], s['font'], s['size'], s['color']))
    if not items:
        raise ValueError('retext: bo\'sh clip %r' % (clip,))
    _rm_text(page, clip)
    import os
    for ch, org, font, size, col in items:
        ff = L.fontfile(font)
        fn = 'F' + os.path.basename(ff).replace('.otf', '').replace('-', '')
        page.insert_text((org[0] + dx, org[1] + dy), ch, fontname=fn, fontfile=ff,
                         fontsize=size, color=_int2rgb(col), overlay=True)


def _prime(page, x, base, size, color, w):
    """to'g'ri minut belgisi (') -- ingichka, qiya xanjar; x = oldingi raqam oxiri"""
    top = base - 0.69 * size
    h = 0.30 * size
    pts = [(x + 0.55 + w, top), (x + 0.55, top), (x + 0.55 - 0.9 * w + 0.15, top + h),
           (x + 0.55 - 0.9 * w + 0.15 + 0.35 * w, top + h)]
    page.draw_polyline(pts, color=None, fill=color, closePath=True, width=0, overlay=True)


def _sub_text(page, L, x, y, parts, size=10.909):
    """kimyoviy formula: parts = [(matn, pastki_indeks_mi)]"""
    for t, sub in parts:
        fnt = 'lmroman8-regular.otf' if sub else 'lmroman10-regular.otf'
        sz = 7.97 if sub else size
        yy = y + (1.7 if sub else 0)
        L.text(page, (x, yy), t, font=fnt, size=sz, color=(0, 0, 0))
        x += pymupdf.Font(fontfile=L.FILES[fnt]).text_length(t, sz)
    return x


def apply(doc, L):
    # ------------------------------------------------------------ 11-bet
    p = doc[10]
    # (in02 #1) jadval ramkaning yuqori chizig'iga tegib turgan edi: ramka tepasini ~9 pt
    # yuqoriga ko'taramiz, jadvalga o'z yuqori chizig'ini (qator tepasi) chizamiz
    L.cover(p, (63.5, 61.9, 546.5, 62.9), WHITE)                  # eski yuqori chiziq (jadval ustidan)
    L.cover(p, (56.0, 61.8, 63.5, 69.2), WHITE)                   # eski chap burchak
    L.cover(p, (546.5, 61.8, 554.0, 69.2), WHITE)                 # eski o'ng burchak
    L.text(p, (368.39, 66.42), 'AlCl', font='lmroman8-regular.otf', size=7.97)   # oqlangan yozuv ustini tiklash
    L.text(p, (385.55, 67.42), '3', font='lmroman6-regular.otf', size=5.98)
    sh = p.new_shape()
    xl, xr, yt, r = 56.92, 552.99, 53.8, 6.0
    sh.draw_line((xl, 70.0), (xl, yt + r))
    sh.draw_bezier((xl, yt + r), (xl, yt + r * 0.4477), (xl + r * 0.4477, yt), (xl + r, yt))
    sh.draw_line((xl + r, yt), (xr - r, yt))
    sh.draw_bezier((xr - r, yt), (xr - r * 0.4477, yt), (xr, yt + r * 0.4477), (xr, yt + r))
    sh.draw_line((xr, yt + r), (xr, 70.0))
    sh.finish(color=CY, width=0.6, dashes='[3 2] 0', closePath=False)
    sh.commit()
    yr = 59.229
    for xv in (103.25, 248.80, 506.65):
        L.line(p, (xv, yr), (xv, 63.2), color=CY, width=0.498)
    L.line(p, (103.0, yr), (506.9, yr), color=CY, width=0.498)

    # (in02 #2) diagramma tartibi: Alkillash, Galogenlash, Gidroliz (kichik bandlar tartibi)
    L.rt(p, 'Galogenlash', 'Gidroliz', occ=0, dx=10.958)
    L.rt(p, 'Gidroliz', 'Galogenlash', occ=0, dx=-10.958)

    # (in02 #5) atamalar: eterifikatsiya (13-bet) va polikondensatlanish (14-bet) bilan bir xil
    L.rt(p, 'Kondensatsiya (esterlanish)', 'Kondensatsiya (eterifikatsiya)', size=10.2, bg=WHITE)
    L.move(doc, 10, (178.4, 273.0, 531.0, 288.0), 12.0, 0, bg=WHITE)   # ": ko'p bosqichli ... ajraladi."
    L.rt(p, 'Polikondensatsiya', 'Polikondensatlanish', bg=WHITE, pad=0.1)

    # ------------------------------------------------------------ 14-bet
    p = doc[13]
    # (in02 #6) Hal (Cl) reaksiyasi to'liqroq: CuO + R-Cl -> CuCl2 + CO2 + H2O (sxema)
    xe = 437.2
    _sub_text(p, L, xe, 583.3, [(' +', False)])
    _sub_text(p, L, 317.1, 596.9, [('CO', False), ('2', True), (' + H', False), ('2', True), ('O', False)])

    # ------------------------------------------------------------ 16-bet
    p = doc[15]
    # (in02 #9) 4-band (3-banddagi ta'rifning takrori) olib tashlanadi, pastki qism 13.7 pt yuqoriga
    D = 13.7
    L.cover(p, (60.0, 351.4, 535.0, 368.0), WHITE)
    L.move(doc, 15, (52.6, 368.0, 543.0, 701.0), 0, -D, bg=WHITE)
    # ramkaning pastki qismini yuqoriga qayta chizish
    L.cover(p, (49.5, 676.0, 52.4, 706.0), WHITE)
    L.cover(p, (543.0, 676.0, 546.0, 706.0), WHITE)
    L.cover(p, (49.5, 684.0, 546.0, 706.0), WHITE)
    yb = 702.5 - D
    xl, xr, r = 51.125, 543.875, 6.75
    sh = p.new_shape()
    sh.draw_line((xl, 676.0), (xl, yb - r))
    sh.draw_bezier((xl, yb - r), (xl, yb - r + 3.7279), (xl + 3.0221, yb), (xl + r, yb))
    sh.draw_line((xl + r, yb), (xr - r, yb))
    sh.draw_bezier((xr - r, yb), (xr - r + 3.7279, yb), (xr, yb - 3.0221), (xr, yb - r))
    sh.draw_line((xr, yb - r), (xr, 676.0))
    sh.finish(color=CY, width=0.75, dashes='[2.25 1.8] 0', closePath=False)
    sh.commit()

    # ------------------------------------------------------------ 17-bet
    p = doc[16]
    # (in02 #10) burchak yozuvi punktir yoy bilan chalkashgan: yozuvni chapga suramiz,
    #            minut belgisi (') ni to'g'ri joyga chizamiz
    _rm_text(p, (125.45, 409.9, 128.6, 425.6))                     # noto'g'ri (ko'tarilgan) belgi
    _retext(p, L, (93.0, 414.0, 125.4, 429.5), dx=-4.5)
    _prime(p, 125.31 - 4.5, 426.0, 10.91, _int2rgb(1417379), 0.95)
    # (in02 #11) ko'k paneldagi "Burchak 109°28'" -- minut belgisi qutidan chiqib ketgan
    _rm_text(p, (157.3, 528.0, 161.0, 543.7))
    _prime(p, 157.1, 544.2, 11.7, (0, 0, 0), 1.25)

    # ------------------------------------------------------------ 18-bet
    p = doc[17]
    # (in02 #12) etan: chap va o'ng "s-sp3" yozuvlari H bilan tegib turardi
    _retext(p, L, (315.8, 143.0, 344.6, 157.6), dx=4.0, dy=-0.8)
    _retext(p, L, (454.7, 143.0, 483.4, 157.6), dx=-4.0, dy=-0.8)
    # (retext H harflarining yuqori chetiga tegib, ularni ham o'chirgan -- qayta yoziladi)
    L.text(p, (308.7, 166.6), 'H', font='texgyretermes-regular.otf', size=13.06)
    L.text(p, (481.6, 166.6), 'H', font='texgyretermes-regular.otf', size=13.06)

    # ------------------------------------------------------------ 19-bet
    p = doc[18]
    # (in02 #13) "neopentan  tqay = 9,5 °C" -- ovalning pastki qirrasi yozuvga tegardi
    _retext(p, L, (386.0, 716.8, 490.0, 732.0), dy=5.0)

    # ------------------------------------------------------------ 20-bet
    p = doc[19]
    # (in02 #14) jadval sarlavhasi: "undekan" va "dodekan" ustun chizig'iga tegib turardi
    hb = (0.706, 0.91, 0.91)
    L.rt(p, 'undekan', 'undekan', size=10.4, dx=1.9, bg=hb)
    L.rt(p, 'dodekan', 'dodekan', size=10.4, dx=1.85, bg=hb)
