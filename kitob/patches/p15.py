"""p15: pages 141-150 (0-based 140..149)."""
import os
import pymupdf

LM = '/usr/share/texmf/fonts/opentype/public/lm/'
MATH = '/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf'
TG = '/usr/share/texmf/fonts/opentype/public/tex-gyre/'
WHITE = (1, 1, 1)
L_ = None


# ----------------------------------------------------------------- helpers
def _fn(ff):
    return 'F' + os.path.basename(ff).replace('.otf', '').replace('-', '')


def put(page, xy, s, ff, size, color=(0, 0, 0)):
    page.insert_text(xy, s, fontname=_fn(ff), fontfile=ff, fontsize=size, color=color, overlay=True)


def flen(ff, s, size):
    return pymupdf.Font(fontfile=ff).text_length(s, fontsize=size)


def font_for(L, name):
    n = name.split('+')[-1].lower()
    if n.startswith(('cmsy', 'cmmi', 'cmr', 'cmex')):
        return MATH
    return L.fontfile(name)


def intcol(c):
    return ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)


def kill_text(page, rect):
    """remove the text under rect (no background fill)"""
    page.add_redact_annot(pymupdf.Rect(rect), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)


def cover(page, rect, color=WHITE):
    page.draw_rect(pymupdf.Rect(rect), color=None, fill=color, width=0, overlay=True)


def get_chars(page, rect):
    """all characters whose origin lies in rect -> dicts"""
    rect = pymupdf.Rect(rect)
    out = []
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    ox, oy = c['origin']
                    if rect.x0 <= ox < rect.x1 and rect.y0 <= oy <= rect.y1:
                        out.append(dict(c=c['c'], x=ox, y=oy, font=s['font'], size=s['size'],
                                        color=intcol(s['color']), bbox=c['bbox']))
    return out


def draw_chars(L, page, chars, dx=lambda ch: 0, dy=0):
    prev = None
    for ch in chars:
        zero = (ch['bbox'][2] - ch['bbox'][0]) < 0.05
        if zero:
            # ligature fi / fl is extracted as 'f' + zero-width 'i'/'l'
            if prev is not None and prev['c'] == 'f' and ch['c'] in 'il' and abs(prev['y'] - ch['y']) < 0.1:
                prev['c'] = '\ufb01' if ch['c'] == 'i' else '\ufb02'
            continue
        prev = dict(ch)
        prev['_o'] = ch
        if ch['c'].strip():
            ch['_p'] = prev
    for ch in chars:
        p = ch.get('_p')
        if p is None:
            continue
        put(page, (p['x'] + dx(p), p['y'] + dy), p['c'], font_for(L, p['font']), p['size'], p['color'])


def rrect(page, rect, r=1.65, fill=None, color=None, width=0.0, dashes=None):
    x0, y0, x1, y1 = rect
    k = 0.5523 * r
    sh = page.new_shape()
    sh.draw_line((x1 - r, y0), (x0 + r, y0))
    sh.draw_bezier((x0 + r, y0), (x0 + r - k, y0), (x0, y0 + r - k), (x0, y0 + r))
    sh.draw_line((x0, y0 + r), (x0, y1 - r))
    sh.draw_bezier((x0, y1 - r), (x0, y1 - r + k), (x0 + r - k, y1), (x0 + r, y1))
    sh.draw_line((x0 + r, y1), (x1 - r, y1))
    sh.draw_bezier((x1 - r, y1), (x1 - r + k, y1), (x1, y1 - r + k), (x1, y1 - r))
    sh.draw_line((x1, y1 - r), (x1, y0 + r))
    sh.draw_bezier((x1, y0 + r), (x1, y0 + r - k), (x1 - r + k, y0), (x1 - r, y0))
    sh.finish(fill=fill, color=color, width=width, dashes=dashes, closePath=False)
    sh.commit(overlay=True)


def find_dr(page, rect, tol=0.6, fill=True):
    """drawings whose rect equals `rect` (within tol)"""
    rect = pymupdf.Rect(rect)
    res = []
    for dr in page.get_drawings():
        r = dr['rect']
        if abs(r.x0 - rect.x0) < tol and abs(r.y0 - rect.y0) < tol and abs(r.x1 - rect.x1) < tol and abs(r.y1 - rect.y1) < tol:
            res.append(dr)
    return res


def redraw(page, dr, dx=0, dy=0, fill=None, fill_opacity=None):
    """re-emit a drawing (path) shifted by dx,dy with its own style"""
    sh = page.new_shape()
    P = lambda p: pymupdf.Point(p.x + dx, p.y + dy)
    for it in dr['items']:
        k = it[0]
        if k == 'l':
            sh.draw_line(P(it[1]), P(it[2]))
        elif k == 'c':
            sh.draw_bezier(P(it[1]), P(it[2]), P(it[3]), P(it[4]))
        elif k == 're':
            r = it[1]
            sh.draw_rect(pymupdf.Rect(r.x0 + dx, r.y0 + dy, r.x1 + dx, r.y1 + dy))
    d = dr.get('dashes')
    kw = {}
    if fill_opacity is not None:
        kw['fill_opacity'] = fill_opacity
    sh.finish(fill=fill if fill is not None else dr.get('fill'), color=dr.get('color'), width=dr.get('width') or 0,
              dashes=d if d and d.strip() != '[] 0' else None, closePath=bool(dr.get('closePath')),
              even_odd=bool(dr.get('even_odd')), **kw)
    sh.commit(overlay=True)


def move_clip(doc, L, pno, rect, dx, dy, bg=WHITE, scale=1.0, anchor=None):
    """cut the clip `rect` of the ORIGINAL page and show it shifted (and optionally scaled)"""
    page = doc[pno]
    r = pymupdf.Rect(rect)
    src = L.orig(doc, pno)
    cover(page, r, bg)
    dest = pymupdf.Rect(r.x0 + dx, r.y0 + dy, r.x0 + dx + r.width * scale, r.y0 + dy + r.height * scale)
    page.show_pdf_page(dest, src, pno, clip=r, overlay=True)


def lower_dash(page, x0, x1, y_origin, dy=4.4, size=10.8, ff=LM + 'lmroman10-regular.otf'):
    """a bond dash typeset as a raised superscript -> same glyph on the baseline"""
    kill_text(page, (x0 + 0.15, y_origin - 8.5, x1 - 0.15, y_origin + 2.5))
    put(page, (x0, y_origin + dy), '\u2013', ff, size)


def vline(page, x, y0, y1, color=(0, 0.8, 1), width=0.6, dashes='[3 2] 0'):
    page.draw_line((x, y0), (x, y1), color=color, width=width, dashes=dashes, overlay=True)


def merge_frames(page, ya, yb):
    """remove the bottom edge of the frame ending at ya..ya+9 and the top edge of the next one yb..yb+9"""
    # bottom U shape of frame 1: curve from (x,ya) .. line at ya+9
    cover(page, (49.5, ya + 5.1, 546.5, ya + 9.9))
    cover(page, (49.5, yb - 0.6, 546.5, yb + 4.4))
    cover(page, (49.5, ya + 0.3, 53.2, yb + 9.2))
    cover(page, (541.9, ya + 0.3, 546.5, yb + 9.2))
    vline(page, 51.15, ya - 0.2, yb + 9.4)
    vline(page, 543.9, ya - 0.2, yb + 9.4)


def _bg(page, xc, y):
    pm = page.get_pixmap(dpi=144, clip=pymupdf.Rect(xc - 0.3, y - 0.3, xc + 0.3, y + 0.3))
    px = pm.pixel(0, 0)
    return tuple(c / 255 for c in px[:3])


def raised_dashes(page, cover_mode=False, src=None, dy_fn=lambda y: 0.0):
    """bond dashes typeset as superscripts: LMRoman10 '-' (size 10.8) standing 4.4pt too high.
    src: page to read the spans from (original page when the content was moved), dy_fn: its shift."""
    found = []
    for b in (src or page).get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for sp in l['spans']:
                if sp['text'] == '\u2013' and sp['font'].endswith('LMRoman10-Regular') and abs(sp['size'] - 10.8) < 0.2:
                    found.append(sp)
    for sp in found:
        x0, y = sp['bbox'][0], sp['origin'][1] + dy_fn(sp['origin'][1])
        if cover_mode:
            yc = y - 2.7
            bg = _bg(page, (x0 + sp['bbox'][2]) / 2, y - 4.4)
            cover(page, (x0 + 0.1, yc - 1.4, sp['bbox'][2] - 0.1, yc + 1.4), bg)
        else:
            kill_text(page, (x0 + 0.15, y - 8.5, sp['bbox'][2] - 0.15, y + 2.5))
        put(page, (x0 - 0.25, y + 4.4), '\u2013', LM + 'lmroman12-regular.otf', 12.0)
    return len(found)


def line_words(page, y0, y1, x0=0, x1=700):
    res = []
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for sp in l['spans']:
                t = ''.join(c['c'] for c in sp['chars'])
                oy = sp['origin'][1]
                if t.strip() and y0 <= oy <= y1 and x0 <= sp['origin'][0] < x1:
                    res.append(dict(text=t, x0=sp['bbox'][0], x1=sp['bbox'][2], font=sp['font'], size=sp['size'],
                                    color=intcol(sp['color']), y=oy,
                                    chars=[(c['c'], c['origin'][0]) for c in sp['chars']]))
    res.sort(key=lambda w: w['x0'])
    return res


def reflow(L, page, y0, y1, ops, x0=0, x1=700, avg_gap=4.6):
    """re-set one justified line of single-word spans.  ops: list of ('keep', i) / ('new', text, i_font)."""
    W = line_words(page, y0, y1, x0, x1)
    left, right = W[0]['x0'], W[-1]['x1']
    items = []
    for op in ops:
        if op[0] == 'keep':
            w = W[op[1]]
            items.append(dict(kind='keep', w=w, width=w['x1'] - w['x0'], orig_i=op[1]))
        else:
            ref = W[op[2]]
            ff = font_for(L, ref['font'])
            items.append(dict(kind='new', text=op[1], ref=ref, ff=ff, width=flen(ff, op[1], ref['size'])))
    gaps = []
    for a, b in zip(items, items[1:]):
        if a['kind'] == 'keep' and b['kind'] == 'keep' and b['orig_i'] == a['orig_i'] + 1:
            gaps.append(W[b['orig_i']]['x0'] - W[a['orig_i']]['x1'])
        else:
            gaps.append(avg_gap)
    resid = (right - left) - sum(i['width'] for i in items) - sum(gaps)
    gaps = [g + resid / len(gaps) for g in gaps]
    kill_text(page, (left - 0.3, y0, right + 0.3, y1))
    x = left
    for k, it in enumerate(items):
        if it['kind'] == 'keep':
            w = it['w']
            for c, cx in w['chars']:
                if c.strip():
                    put(page, (cx - w['x0'] + x, w['y']), c, font_for(L, w['font']), w['size'], w['color'])
        else:
            r = it['ref']
            put(page, (x, r['y']), it['text'], it['ff'], r['size'], r['color'])
        x += it['width'] + (gaps[k] if k < len(gaps) else 0)


BADGE_FILL = (0.86667, 0.9451, 0.94902)


def shift_badge(page, y0, y1, dx, redo_box=None):
    """move an 'umumiy' badge (dashed rounded box + text) right by dx; redo_box: drawing rect of an
    overlapped yellow box to restore"""
    drs = [d for d in page.get_drawings()
           if d.get('fill') and all(abs(a - b) < 0.01 for a, b in zip(d['fill'], BADGE_FILL))
           and y0 <= d['rect'].y0 and d['rect'].y1 <= y1 and d['rect'].x0 > 470]
    box = None
    chars_box = []
    if redo_box:
        box = find_dr(page, redo_box)
        chars_box = get_chars(page, (redo_box[0] + 0.5, redo_box[1], redo_box[2] - 1.0, redo_box[3]))
    bad = drs[0]
    chars_um = get_chars(page, (bad['rect'].x0 + 1, y0, bad['rect'].x1, y1))
    kill_text(page, (bad['rect'].x0 + 1, y0, bad['rect'].x1, y1))
    if redo_box:
        kill_text(page, (redo_box[0] + 0.5, redo_box[1], redo_box[2] - 1.0, redo_box[3]))
    cover(page, (bad['rect'].x0 - 0.3, bad['rect'].y0 - 0.4, bad['rect'].x1 + 0.4, bad['rect'].y1 + 0.4))
    if redo_box:
        for d in box[:1]:
            redraw(page, d)
        draw_chars(L_, page, chars_box)
    redraw(page, bad, dx)
    draw_chars(L_, page, chars_um, dx=lambda ch: dx)


# ------------------------------------------------------------------- pages
def apply(doc, L):
    p141(doc, L)
    p142(doc, L)
    p143(doc, L)
    p144(doc, L)
    p145(doc, L)
    p146(doc, L)
    p147(doc, L)
    p148(doc, L)
    p149(doc, L)
    p150(doc, L)


def p141(doc, L):
    pg = doc[140]
    # Misol 2: C2H5Br + NaOH -> C2H5OH  (+ NaBr), equation scaled to make room inside the box
    sc = 0.95
    r = pymupdf.Rect(333.7, 585.6, 500.7, 602.8)
    ff = LM + 'lmroman12-regular.otf'
    sz = 11.5 * sc
    gap1, gap2 = 4.6, 3.6
    plus_w = flen(ff, '+', sz)
    nab = flen(ff, 'NaBr', sz)
    total = r.width * sc + gap1 + plus_w + gap2 + nab
    x0 = 416.6 - total / 2
    kill_text(pg, r)
    cover(pg, r)
    dest = pymupdf.Rect(x0, 594.2 - r.height * sc / 2, x0 + r.width * sc, 594.2 + r.height * sc / 2)
    pg.show_pdf_page(dest, L.orig(doc, 140), 140, clip=r, overlay=True)
    base = 594.2 + (597.4 - 594.2) * sc
    xe = dest.x1 + gap1
    put(pg, (xe, base), '+', ff, sz)
    put(pg, (xe + plus_w + gap2, base), 'NaBr', ff, sz)


def p142(doc, L):
    pg = doc[141]
    # missing delta glyphs of the hydrogen-bond scheme:  R-O(d-)-H(d+) ... O(d-)(H)-R
    for x0, dxx, sz in ((243.9, -0.2, 8.0), (272.2, -0.9, 7.6), (331.7, -0.2, 8.0)):
        put(pg, (x0 + dxx, 208.5), '\U0001D6FF', MATH, sz)


def p143(doc, L):
    global L_
    L_ = L
    pg = doc[142]
    # 3,4) bond dashes typeset as superscripts
    raised_dashes(pg)
    # 5) 'umumiy' badges of frame 13 touched the yellow H2O box: shift right
    shift_badge(pg, 519.0, 536.0, 5.0, redo_box=(452.95, 519.65, 480.7, 533.85))
    shift_badge(pg, 564.0, 585.0, 5.0)
    # 6) propanol-2 row (and the caption line under it) too far from the ethanol row
    move_clip(doc, L, 142, (64, 351.0, 531, 399.5), 0, -15.6)


def p144(doc, L):
    pg = doc[143]
    # 7) rows of the 'etanol ...' group: remove the extra gap after the methanol row
    move_clip(doc, L, 143, (60, 318, 535, 545.5), 0, -14.2)
    # 8) bond dashes typeset as superscripts
    raised_dashes(pg, cover_mode=True, src=L.orig(doc, 143)[143], dy_fn=lambda y: -14.2 if y > 325 else 0.0)
    # 7b) grammar: "qo'shni uglerodga H atomi" -> "qo'shni uglerodning H atomi"
    W = line_words(pg, 722.0, 726.0)
    ops = []
    for i, w in enumerate(W):
        if w['text'].strip() == 'uglerodga':
            ops.append(('new', 'uglerodning', i))
        else:
            ops.append(('keep', i))
    reflow(L, pg, 715.0, 726.0, ops)


def p145(doc, L):
    pg = doc[144]
    TEAL = (0.81177, 0.93726, 0.93726)
    # 9) pentanol-2 -> penten-2: the removable H (yellow) belongs to C3 : CH3-CH(OH)-CH(H)-CH2-CH3
    ch = get_chars(pg, (149.0, 489.0, 272.5, 504.5))
    hbox = find_dr(pg, (219.87, 489.33, 232.63, 501.48))[0]

    def grp(a, b):
        return [c for c in ch if a - 0.12 <= c['x'] < b - 0.12]
    cpar = max(c['x'] for c in ch if 185.0 <= c['x'] < 216.9)
    G = dict(A=(149.6, 180.3), B=(180.3, 185.7), C1=(185.7, cpar), C2=(cpar, 216.9), D=(216.9, 221.9),
             E=(221.9, 230.6), F=(230.6, 235.6), G=(235.6, 266.3), I=(266.3, 272.5))
    order = ['A', 'C2', 'D', 'E', 'F', 'G', 'B', 'C1', 'I']
    shift = {}
    cur = 149.6
    for k in order:
        a, b = G[k]
        shift[k] = cur - a
        cur += b - a
    kill_text(pg, (149.0, 489.0, 272.5, 504.5))
    cover(pg, (147.0, 487.6, 275.0, 505.4))
    dE = shift['E']
    bx0, bx1 = 219.87 + dE, 232.63 + dE
    rrect(pg, (147.1, 488.03, bx0 - 0.45, 504.98), 1.65, fill=TEAL)
    redraw(pg, hbox, dE)
    rrect(pg, (bx1 + 0.45, 488.03, 274.67, 504.98), 1.65, fill=TEAL)
    for k in order:
        a, b = G[k]
        draw_chars(L, pg, grp(a, b), dx=lambda c, k=k: shift[k])
    # 10) the yellow H2O box touched the right frame line: compress the arrow, shift the right part left
    arrow = get_chars(pg, (276.5, 495.0, 366.5, 498.0))
    lab = get_chars(pg, (276.5, 486.5, 363.0, 492.0))
    prod = get_chars(pg, (366.5, 489.0, 544.0, 518.0))
    b2 = find_dr(pg, (516.44, 489.08, 544.19, 503.27))[0]
    a_step = 6.63
    kill_text(pg, (276.5, 486.0, 366.5, 499.0))
    kill_text(pg, (366.5, 489.0, 544.0, 518.0))
    cover(pg, (366.0, 487.5, 544.0, 519.0))
    cover(pg, (516.0, 487.5, 544.9, 504.5))
    vline(pg, 544.258, 487.5, 504.5)
    arrow.sort(key=lambda c: c['x'])
    draw_chars(L, pg, [c for i, c in enumerate(arrow) if i != 2], dx=lambda c: -a_step if c['x'] > 289.0 else 0.0)
    draw_chars(L, pg, lab, dx=lambda c: -a_step / 2)
    redraw(pg, b2, -a_step)
    draw_chars(L, pg, prod, dx=lambda c: -a_step)
    # 11) the note under the pentanol reaction is printed twice (grey + dark, offset): keep the grey one
    note = [c for c in get_chars(pg, (64.0, 519.5, 330.0, 535.5)) if abs(c['color'][0] - 0.557) < 0.02]
    kill_text(pg, (64.0, 519.5, 330.0, 535.5))
    draw_chars(L, pg, note)


def p146(doc, L):
    pg = doc[145]
    # 12) a stray copy of the Zaysev note (with a white background) covers 'etanol' and 'Mn+7'
    lab = get_chars(pg, (205.0, 631.0, 330.0, 640.0))
    kill_text(pg, (64.0, 636.0, 324.0, 650.0))
    cover(pg, (64.0, 633.0, 324.0, 650.3))
    cover(pg, (204.0, 627.0, 245.0, 640.5))
    cover(pg, (296.0, 627.0, 331.0, 640.5))
    draw_chars(L, pg, lab)
    # 13) propanol-2 oxidation: reagents and products were split by a frame break -> one frame
    merge_frames(pg, 455.0, 472.0)


def p147(doc, L):
    pg = doc[146]
    # 15) bond dashes typeset as superscripts
    raised_dashes(pg)
    # 16) the combustion reactions were split into two frames by a frame break -> one frame
    merge_frames(pg, 587.7, 604.7)
    # (not in the list) first esterification row: the 'umumiy' badge hid the product H2O box -> row 25.5pt left, badge 3pt right
    RX = (60.0, 114.0, 531.0, 154.0)
    DXR, DXB = -25.5, 3.0
    drs = [d for d in pg.get_drawings()
           if d['rect'].y0 >= 118 and d['rect'].y1 <= 158 and 60 < d['rect'].x0 and d['rect'].x1 < 548 and d['rect'].width < 500]
    badge = [d for d in drs if d.get('fill') and all(abs(a - b) < 0.01 for a, b in zip(d['fill'], BADGE_FILL))]
    rest = [d for d in drs if d not in badge]
    chs = get_chars(pg, (60.0, 114.0, 531.0, 154.0))
    um = [c for c in chs if c['font'].endswith('Bold')]
    rowc = [c for c in chs if not c['font'].endswith('Bold')]
    kill_text(pg, RX)
    cover(pg, RX)
    for d in rest:
        redraw(pg, d, DXR, 0)
    draw_chars(L, pg, rowc, dx=lambda c: DXR)
    for d in badge:
        redraw(pg, d, DXB, 0)
    draw_chars(L, pg, um, dx=lambda c: DXB)


def p148(doc, L):
    pg = doc[147]
    src = L.orig(doc, 147)
    CY = (0.0, 0.8, 1.0)
    # 18) 'Ishlatilishi' table was cut in two (duplicate header, double rule): make it one table
    dy = 560.89 - 580.39
    kill_text(pg, (64.0, 561.5, 531.0, 626.5))
    cover(pg, (64.5, 560.3, 530.6, 627.0))
    pg.draw_line((65.5, 560.89), (529.8, 560.89), color=CY, width=0.3985, dashes='[2 2] 1', overlay=True)
    clip = pymupdf.Rect(64.5, 580.7, 530.6, 626.0)
    pg.show_pdf_page(clip + (0, dy, 0, dy), src, 147, clip=clip, overlay=True)
    for x, dd in ((65.71, None), (529.56, None)):
        pg.draw_line((x, 560.2), (x, 561.4), color=CY, width=0.3985, overlay=True)
    pg.draw_line((181.6, 560.2), (181.6, 561.4), color=CY, width=0.3985, overlay=True)
    # keep the grey note box close to the (now shorter) table
    move_clip(doc, L, 147, (64.5, 633.5, 531.0, 679.5), 0, -15.0)


def p149(doc, L):
    pg = doc[148]
    # 19) HO-CH2-OH: two OH on one carbon (not "one OH") is what makes it unstable
    W = line_words(pg, 399.0, 403.0)
    texts = [w['text'].strip() for w in W]
    assert texts[:3] == ['bitta', 'OH', "bo\u2018ladi"], texts[:3]
    ops = [('new', '2', 0), ('new', 'ta', 0), ('keep', 1), ('new', 'beqaror', 0)] + [('keep', i) for i in range(3, len(W))]
    reflow(L, pg, 392.0, 404.0, ops)



def p150(doc, L):
    pg = doc[149]
    src = L.orig(doc, 149)
    TB = TG + 'texgyretermes-bold.otf'
    TR = TG + 'texgyretermes-regular.otf'
    YEL = (1, 1, 0.4)
    NUMC = (0.48235, 0.05098, 0.16472)
    # 22) section numbers 3,4,5 (149 had 1,2): move the yellow tags right and add the numbered discs
    tags = [(75.45, 96.97, 395.87), (254.65, 276.17, 278.94), (381.05, 402.57, 376.83)]
    DX = 11.0
    for (ya, yb, xe) in tags:
        move_clip(doc, L, 149, (72.0, ya - 0.6, xe + 0.6, yb + 0.6), DX, 0)
    # 20) ethylene glycol reacts with the active metal (Na), not with NaOH (143: alcohols do not react with alkali)
    ya, yb = 254.65, 276.17
    newtxt = 'Etilenglikolning natriy bilan reaksiyasi'
    w = flen(TB, newtxt, 12.0)
    x0 = 76.0 + DX
    old_end = 275.4 + DX + 3.54
    new_end = x0 + w + 3.54
    cover(pg, (83.0, ya - 0.6, max(old_end, new_end) + 0.6, yb + 0.6))
    pg.draw_rect((83.41, ya, new_end, yb), color=None, fill=YEL, width=0, overlay=True)
    put(pg, (x0, 268.3), newtxt, TB, 12.0)
    kill_text(pg, (79.8, 281.0, 252.0, 292.5))
    put(pg, (80.3, 289.6), 'Natriy bilan \u2014 glikolyat hosil bo\u2018ladi', TB, 10.8)
    # equation: + 2NaOH -> + 2Na ;  + 2H2O -> + H2 (up arrow)
    kill_text(pg, (145.6, 307.5, 184.0, 320.5))
    put(pg, (146.1, 317.2), '2Na', TR, 12.0)
    pg.draw_line((171.0, 313.63), (188.2, 313.63), color=(0.3, 0.3, 0.3), width=0.6575, overlay=True)
    kill_text(pg, (322.8, 307.5, 353.0, 322.5))
    put(pg, (323.4, 317.2), 'H', TR, 12.0)
    put(pg, (323.4 + flen(TR, 'H', 12.0), 319.9), '2', TR, 8.8)
    put(pg, (323.4 + flen(TR, 'H', 12.0) + 5.0, 317.2), '\u2191', TR, 12.0)
    # 21) captions touched the formulas: move down a little
    for rect in ((95.0, 337.0, 142.0, 341.0), (300.0, 337.0, 362.0, 341.0)):
        ch = get_chars(pg, rect)
        x0c, x1c = min(c['x'] for c in ch), max(c['bbox'][2] for c in ch)
        cover(pg, (x0c - 0.3, 331.8, x1c + 0.3, 342.0))
        draw_chars(L, pg, ch, dy=4.5)
    # 23) test tubes: same style (the glycerol tube lost its pink disc; same tube with a darker solution)
    cover(pg, (409.0, 573.5, 469.5, 633.6))
    clip = pymupdf.Rect(430.5, 443.8, 448.0, 502.0)
    pg.show_pdf_page(clip + (0, 130.0, 0, 130.0), src, 149, clip=clip, overlay=True)
    liq = find_dr(pg, (433.22, 456.78, 445.18, 501.02))
    for d in liq[:1]:
        redraw(pg, d, 0, 130.0, fill=(0.0, 0.04, 0.3), fill_opacity=0.28)
    # glycerate: the small H touched the bond
    kill_text(pg, (258.3, 617.0, 266.2, 627.0))
    put(pg, (257.9, 629.7), 'H', TR, 12.0)
    # discs with the numbers
    for n, (ya, yb, xe) in zip((3, 4, 5), tags):
        yc = (ya + yb) / 2
        cx = 75.0
        pg.draw_circle((cx, yc), 9.465, color=None, fill=NUMC, width=0, overlay=True)
        ff = LM + 'lmroman10-bold.otf'
        wd = flen(ff, str(n), 11.0)
        put(pg, (cx - wd / 2, yc + 3.57), str(n), ff, 11.0, (1, 1, 1))
