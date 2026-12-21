import pymupdf

WHITE = (1, 1, 1)
CYAN = (0.0, 0.8, 1.0)
ORANGE = (242 / 255, 140 / 255, 0.0)
GRAY = (0x8e / 255, 0x8e / 255, 0x8e / 255)
FR = 'texgyretermes-regular.otf'
FI = 'texgyretermes-italic.otf'
FB = 'texgyretermes-bold.otf'


# ---------------------------------------------------------------- helpers
def _tw(L, font, s, size):
    return pymupdf.Font(fontfile=L.FILES[font]).text_length(s, size)


def _vprime(page, xc, top, h, wt=0.62, wb=0.20, sl=0.55, color=(0, 0, 0)):
    pts = [(xc + sl - wt, top), (xc + sl + wt, top), (xc + wb, top + h), (xc - wb, top + h)]
    page.draw_polyline(pts, color=None, fill=color, closePath=True, overlay=True)


def fix_primes(page):
    """Libertinus '′'/'″' glyphs are detached and too high -> delete, draw small vector primes after the letter."""
    items = []
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if 'Libertinus' not in s['font']:
                    continue
                txt = ''.join(c['c'] for c in s['chars'])
                if txt.strip() and set(txt) <= {'′'}:
                    items.append((txt, pymupdf.Rect(s['bbox']), s['origin'][1]))
    for txt, bb, oy in items:
        page.add_redact_annot(pymupdf.Rect(bb.x0 + 0.05, bb.y0, bb.x1 - 0.05, bb.y1), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    for txt, bb, oy in items:
        base = oy + 4.0
        size = 11.8
        top = base - 0.665 * size - 0.2
        h = 0.33 * size
        xs = [bb.x0 + 1.55] if len(txt) == 1 else [bb.x0 + 1.75, bb.x0 + 4.45]
        for xc in xs:
            _vprime(page, xc, top, h)


def retext(L, page, old, new, occ=0, size=None, font=None, center=None, color=None):
    """replace text `old` -> `new` (redaction removes only the glyphs, no background paint)."""
    r, s = L.find_span(page, old, occ)
    if r is None:
        raise ValueError('not found %r p%d' % (old, page.number + 1))
    fname = font or s['font']
    fsize = size or s['size']
    c = s['color']
    col = color or ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)
    page.add_redact_annot(pymupdf.Rect(r.x0, r.y0 + 0.5, r.x1, r.y1 - 0.5), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    ff = L.fontfile(fname)
    fn = 'F' + ff.split('/')[-1].replace('.otf', '').replace('-', '')
    x = r.x0
    if center is not None:
        x = center - pymupdf.Font(fontfile=ff).text_length(new, fsize) / 2
    page.insert_text((x, s['origin'][1]), new, fontname=fn, fontfile=ff, fontsize=fsize, color=col, overlay=True)


def run(L, page, x0, x1, base, segs, rect_top=10.6, rect_bot=4.3):
    """cover [x0,x1] at baseline `base` and write a run of segments centred on the old range.
    segs = (text, fontkey, size, color, dy)"""
    wid = sum(_tw(L, f, t, s) for t, f, s, c, dy in segs)
    cx = (x0 + x1) / 2
    L.cover(page, (x0 - 0.4, base - rect_top, x1 + 0.4, base + rect_bot), WHITE)
    x = cx - wid / 2
    for t, f, s, c, dy in segs:
        L.text(page, (x, base + dy), t, font=f, size=s, color=c)
        x += _tw(L, f, t, s)


def dashed(page, p1, p2, width, dashes, color=CYAN):
    ds = ('[%s] 0' % ' '.join(str(x) for x in dashes)) if dashes else None
    page.draw_line(p1, p2, color=color, width=width, dashes=ds, overlay=True)


def fix_n_runs(L, page, base, spec):
    """spec: list of (x0, x1, kind)"""
    R, I = FR, FI
    for x0, x1, kind in spec:
        if kind == '(3n+1)O2':
            segs = [('(3', R, 11.8, (0, 0, 0), 0), ('n', I, 11.8, (0, 0, 0), 0), (' + 1) O', R, 11.8, (0, 0, 0), 0),
                    ('2', R, 10.36, (0, 0, 0), 1.8)]
        elif kind == '(2n+1)O2':
            segs = [('(2', R, 11.8, (0, 0, 0), 0), ('n', I, 11.8, (0, 0, 0), 0), (' + 1) O', R, 11.8, (0, 0, 0), 0),
                    ('2', R, 10.36, (0, 0, 0), 1.8)]
        elif kind == '(n+1)O2':
            segs = [('(', R, 11.8, (0, 0, 0), 0), ('n', I, 11.8, (0, 0, 0), 0), (' + 1) O', R, 11.8, (0, 0, 0), 0),
                    ('2', R, 10.36, (0, 0, 0), 1.8)]
        elif kind == '2nCO2':
            segs = [('2', R, 11.8, (0, 0, 0), 0), ('n', I, 11.8, (0, 0, 0), 0), ('CO', R, 11.8, ORANGE, 0),
                    ('2', R, 10.36, ORANGE, 1.8)]
        elif kind == '2nCO':
            segs = [('2', R, 11.8, (0, 0, 0), 0), ('n', I, 11.8, (0, 0, 0), 0), ('CO', R, 11.8, (0, 0, 0), 0)]
        elif kind == '2nC':
            segs = [('2', R, 11.8, (0, 0, 0), 0), ('n', I, 11.8, (0, 0, 0), 0), ('C', R, 11.8, (0, 0, 0), 0)]
        elif kind == '(2n+2)H2O':
            segs = [('(2', R, 11.8, (0, 0, 0), 0), ('n', I, 11.8, (0, 0, 0), 0), (' + 2) H', R, 11.8, (0, 0, 0), 0),
                    ('2', R, 10.36, (0, 0, 0), 1.8), ('O', R, 11.8, (0, 0, 0), 0)]
        run(L, page, x0, x1, base, segs)


# ---------------------------------------------------------------- patch
def apply(doc, L):
    # ===== p32, p33: detached primes in R'-R' labels
    fix_primes(doc[31])
    fix_primes(doc[32])

    # ===== p33: duplicated box title
    p = doc[32]
    r, s = L.find_span(p, 'Alkanlarning fizik xossalari', 0)
    assert r is not None and r.y0 > 370
    p.add_redact_annot(pymupdf.Rect(r.x0, 382.4, r.x1, 401.1), fill=False)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    L.text(p, (97.1, 394.9), 'Alkanlarning agregat holati', font=FB, size=13.1, color=(0, 0, 0))

    # ===== p34: table touches the top border of the frame -> move frame content 5 pt down
    L.move(doc, 33, (52.6, 67.4, 542.4, 267.0), 0, 5.0, bg=WHITE)

    # ===== p36
    p = doc[35]
    # bond drawn as raised superscript minus -> normal en dash on the baseline
    for (x0, x1, y0, y1, box_x0, base) in [
        (348.6, 356.9, 209.0, 224.6, 357.46, 222.4),
        (375.2, 384.0, 253.5, 269.0, 384.41, 266.9),
        (391.6, 399.6, 296.0, 312.8, 399.86, 311.4),
        (370.0, 379.0, 340.5, 357.0, 379.52, 355.9),
    ]:
        L.cover(p, (x0, y0, x1, y1), WHITE)
        L.text(p, (box_x0 - 7.0, base), '–', font=FR, size=12.0, color=(0, 0, 0))
    # missing label under the starting material of the lower row
    t = 'propan (2° C–H)'
    wid = _tw(L, FR, 'propan (2° ', 8.7) + _tw(L, FR, 'C–H)', 8.7)
    L.text(p, (130.2 - wid / 2, 660.6), 'propan (2° C–H)', font=FR, size=8.7, color=GRAY)

    # ===== p37: coefficient style  3n, 2n  (italic n, no gaps)
    p = doc[36]
    fix_n_runs(L, p, 651.2, [(207.9, 265.7, '(3n+1)O2'), (314.9, 350.7, '2nCO2'), (392.5, 459.2, '(2n+2)H2O')])

    # ===== p38
    p = doc[37]
    fix_n_runs(L, p, 128.9, [(210.8, 268.6, '(2n+1)O2'), (317.7, 348.4, '2nCO'), (389.6, 456.3, '(2n+2)H2O')])
    fix_n_runs(L, p, 303.4, [(239.3, 289.5, '(n+1)O2'), (318.3, 340.2, '2nC'), (361.2, 427.8, '(2n+2)H2O')])
    # 'sintez gaz' -> 'sintez gazi'
    r, s = L.find_span(p, 'gaz (CO', 0)
    assert r is not None and r.y0 > 680
    p.add_redact_annot(pymupdf.Rect(213.6, 690.5, 229.6, 703.5), fill=False)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    dxi = _tw(L, FR, 'i', 11.4)
    L.move(doc, 37, (229.7, 688.6, 512.0, 706.8), dxi, 0, bg=WHITE)
    L.text(p, (213.6, 701.3), 'gazi', font=FR, size=11.4, color=(0, 0, 0))

    # ===== p39
    p = doc[38]
    # pill title duplicated
    r, s = L.find_span(p, 'Alkanlarning ishlatilishi', 0)
    assert r is not None and r.y0 > 390
    p.add_redact_annot(pymupdf.Rect(r.x0, 394.6, r.x1, 413.4), fill=False)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    L.text(p, (97.1, 407.1), 'Asosiy qo‘llanish sohalari', font=FB, size=13.2, color=(0, 0, 0))
    # chloroform: systematic name in the table (trivial name kept in the usage column)
    r, sp = L.find_span(p, 'xloroform', 0)
    assert r is not None and r.y0 > 700
    p.add_redact_annot(pymupdf.Rect(r.x0, r.y0 + 0.5, r.x1, r.y1 - 0.5), fill=False)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    new = 'trixlormetan'
    L.text(p, ((155.82 + 270.17) / 2 - _tw(L, FR, new, 11.57) / 2, 751.9), new, font=FR, size=11.57)
    r, sp = L.find_span(p, 'erituvchi, laboratoriya reaktivi', 0)
    assert r is not None and r.y0 > 700
    p.add_redact_annot(pymupdf.Rect(r.x0, r.y0 + 0.5, r.x1, r.y1 - 0.5), fill=False)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    L.text(p, (290.7, 751.9), 'erituvchi (xloroform), laboratoriya reaktivi', font=FR, size=11.8)

    # table is closed on this page, frame bottom moved down so that the table no longer touches it
    TB = 756.6            # row boundary line = bottom edge of the table on this page
    NB = 764.5            # new frame bottom
    L.cover(p, (50.3, 757.05, 544.9, 761.0), WHITE)
    L.cover(p, (50.3, 752.7, 58.6, 757.05), WHITE)
    L.cover(p, (536.4, 752.7, 544.9, 757.05), WHITE)
    p.draw_line((68.39, TB), (526.89, TB), color=CYAN, width=0.3985, overlay=True)
    frame_bottom(p, 752.75, NB)

    # ===== p40
    p = doc[39]
    DY = 26.0
    # middle band (table + everything below) and side bands (frame lines)
    L.move(doc, 39, (58.6, 67.0, 536.4, 360.0), 0, DY, bg=WHITE)
    L.move(doc, 39, (46.0, 73.0, 58.6, 360.0), 0, DY, bg=WHITE)
    L.move(doc, 39, (536.4, 73.0, 549.0, 360.0), 0, DY, bg=WHITE)
    # frame side lines in the gap
    for xo in (51.12, 543.88):
        dashed(p, (xo, 73.0), (xo, 73.0 + DY + 0.4), 0.75, [2.25, 1.8])
    for xo in (51.02, 544.26):
        dashed(p, (xo, 73.0), (xo, 73.0 + DY + 0.4), 0.6, [3, 2])
    # repeated header row (copied from p39)
    T = 72.0
    src = L.orig(doc, 0)
    hdr = pymupdf.Rect(67.9, 687.95, 527.4, 705.9)
    ty = T - (688.35 - hdr.y0)
    p.show_pdf_page(pymupdf.Rect(hdr.x0, ty, hdr.x1, ty + hdr.height), src, 38, clip=hdr, overlay=True)
    # table verticals in the part of row 1 that was clipped by the old frame top
    y0, y1 = T + 17.21, 67.0 + DY + 0.3
    dashed(p, (68.59, y0 - 0.2), (68.59, y1), 0.3985, [])
    dashed(p, (526.69, y0 - 0.2), (526.69, y1), 0.3985, [])
    dashed(p, (155.82, y0), (155.82, y1), 0.3985, [1.99, 2.03])
    dashed(p, (270.17, y0), (270.17, y1), 0.3985, [1.99, 2.03])


def frame_bottom(page, y_from, yb, color=CYAN):
    """redraw lower part of the p39 frame: sides from y_from down, rounded corners, bottom line at yb"""
    r = 6.76
    for xl, xr, w, d in ((51.12, 543.88, 0.75, [2.25, 1.8]), (51.02, 544.26, 0.6, [3, 2])):
        sh = page.new_shape()
        sh.draw_line((xl, y_from), (xl, yb - r))
        sh.finish(color=color, width=w, dashes='[%s %s] 0' % (d[0], d[1]), closePath=False)
        sh.draw_line((xr, y_from), (xr, yb - r))
        sh.finish(color=color, width=w, dashes='[%s %s] 0' % (d[0], d[1]), closePath=False)
        sh.commit(overlay=True)
    # corners + bottom as one path (0.75 dashed, like the original frame)
    sh = page.new_shape()
    xl, xr = 51.12, 543.88
    sh.draw_line((xl, yb - r), (xl, yb - r))
    sh.draw_bezier((xl, yb - r), (xl, yb - r * 0.45), (xl + r * 0.45, yb), (xl + r, yb))
    sh.draw_line((xl + r, yb), (xr - r, yb))
    sh.draw_bezier((xr - r, yb), (xr - r * 0.45, yb), (xr, yb - r * 0.45), (xr, yb - r))
    sh.finish(color=color, width=0.75, dashes='[2.25 1.8] 0', closePath=False)
    sh.commit(overlay=True)
