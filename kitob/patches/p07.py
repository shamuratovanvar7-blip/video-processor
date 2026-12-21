"""p07 - kitob betlari 61-70 (0-based 60..69) uchun lokal tuzatishlar."""
import os
import tempfile
import pymupdf

WHITE = (1, 1, 1)
FRAME = (0.0, 0.8, 1.0)

_LIB = {}


def _rgb(c):
    return ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)


def _libfont(doc, page, bold):
    """Libertinus Serif (indeks belgilar uchun) shriftini PDF ichidan ajratib olish."""
    key = bool(bold)
    if key in _LIB:
        return _LIB[key]
    want = 'Libertinus Serif ' + ('Bold' if bold else 'Regular')
    for f in page.get_fonts():
        if want in f[3]:
            n, ext, t, buf = doc.extract_font(f[0])
            path = os.path.join(tempfile.gettempdir(), 'p07_%s.%s' % (want.replace(' ', ''), ext))
            with open(path, 'wb') as fh:
                fh.write(buf)
            _LIB[key] = path
            return path
    raise ValueError('font topilmadi: ' + want)


def _ff(L, doc, page, fname):
    if 'Libertinus' in fname:
        return _libfont(doc, page, 'Bold' in fname)
    return L.fontfile(fname)


def _fn(path):
    return 'F' + os.path.basename(path).replace('.', '').replace('-', '').replace('_', '')


def tlen(path, text, size):
    return pymupdf.Font(fontfile=path).text_length(text, fontsize=size)


def put(page, path, x, y, text, size, color):
    page.insert_text((x, y), text, fontname=_fn(path), fontfile=path, fontsize=size,
                     color=color, overlay=True)


def spans(page, x0, y0, x1, y1):
    """boshlang'ich nuqtasi (origin) to'rtburchak ichida bo'lgan spanlar (chapdan o'ngga)."""
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                ox, oy = s['origin']
                if x0 <= ox <= x1 and y0 <= oy <= y1:
                    out.append(s)
    out.sort(key=lambda s: (round(s['origin'][1]), s['origin'][0]))
    return out


def redraw(L, doc, page, items, bg=WHITE, tight=True, rects=None):
    """items: [(span, newtext, newx, dy)] - eski spanni o'chirib, yangisini yozadi.
    Redaksiya qo'shni qator belgilarini ham o'chirib yuboradi - ular qayta tiklanadi."""
    if rects is None:
        rects = []
        for s, nt, nx, dy in items:
            x0, y0, x1, y1 = s['bbox']
            oy = s['origin'][1]
            sz = s['size']
            low = 0.28 if any(ch in s['text'] for ch in 'gjpqy') else (0.16 if any(ch in s['text'] for ch in ',;(){}[]|') else 0.06)
            r = pymupdf.Rect(x0 - 0.15, oy - 0.80 * sz, x1 + 0.15, oy + low * sz) if tight else pymupdf.Rect(s['bbox'])
            rects.append(r)
    rects = [pymupdf.Rect(r) for r in rects]
    mine = set((round(s['origin'][0], 2), round(s['origin'][1], 2)) for s, _, _, _ in items)
    victims = []
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for sp in l['spans']:
                if (round(sp['origin'][0], 2), round(sp['origin'][1], 2)) in mine:
                    continue
                for ch in sp['chars']:
                    if ch['c'].strip() and any(pymupdf.Rect(ch['bbox']).intersects(r) for r in rects):
                        victims.append((sp, ch))
    for r in rects:
        page.add_redact_annot(r, fill=bg)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    for sp, ch in victims:
        put(page, _ff(L, doc, page, sp['font']), ch['origin'][0], ch['origin'][1], ch['c'], sp['size'],
            _rgb(sp['color']))
    for s, nt, nx, dy in items:
        if nt:
            path = _ff(L, doc, page, s['font'])
            put(page, path, nx, s['origin'][1] + dy, nt, s['size'], _rgb(s['color']))


def moves(L, doc, pno, mv, covers=()):
    """mv: [(rect, dx, dy)] - asl sahifadan vektor/matn bo'lakni siljitish (avval hammasi tozalanadi,
    keyin hammasi chiziladi - o'zaro to'qnashmasligi uchun)."""
    page = doc[pno]
    src = L.orig(doc, pno)
    for r in list(covers) + [m[0] for m in mv]:
        cover_w(page, r)
    for r, dx, dy in mv:
        r = pymupdf.Rect(r)
        page.show_pdf_page(r + (dx, dy, dx, dy), src, pno, clip=r, overlay=True)


def shift(L, doc, page, rect, dx, base=None, bg=WHITE):
    ss = spans(page, rect[0], rect[1], rect[2], rect[3])
    if base is not None:
        ss = [s for s in ss if abs(s['origin'][1] - base) < 0.8]
    redraw(L, doc, page, [(s, s['text'], s['origin'][0] + dx, 0) for s in ss], bg)
    return ss


def cover_w(page, rect):
    page.draw_rect(pymupdf.Rect(rect), color=None, fill=WHITE, width=0, overlay=True)


def gap_mv(y0, y1, left, right, delta):
    """qatordagi ortiqcha bo'shliq: chap bo'lak +delta/2, o'ng bo'lak -delta/2 (moves uchun ro'yxat)."""
    return [((left[0], y0, left[1], y1), delta / 2.0, 0), ((right[0], y0, right[1], y1), -delta / 2.0, 0)]


def sub_ch2(L, doc, pno, x0, x1, y0, y1, base, color):
    """C3 qutisidagi 'CH' (x0..x1) ni 'CH2' ga almashtirish: CH ni chapga suradi, ostiga indeks 2 qo'shadi."""
    page = doc[pno]
    lib = _libfont(doc, page, True)
    wsub = tlen(lib, '\u2082', 11.39)
    d = (wsub + 0.2) / 2.0
    moves(L, doc, pno, [((x0, y0, x1, y1), -d, 0)])
    put(page, lib, x1 - 0.4 + 0.2 - d, base, '\u2082', 11.39, color)


def line_words(page, y0, y1, x0, x1):
    """qatordagi (origin y oralig'ida) belgilar bo'yicha so'zlar: [(xa, xb)] - bo'sh joydan ajratilgan."""
    ch = []
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for sp in l['spans']:
                if y0 <= sp['origin'][1] <= y1:
                    for c in sp['chars']:
                        if c['c'].strip() and x0 <= c['bbox'][0] <= x1:
                            ch.append(c['bbox'])
    ch.sort()
    words = []
    for bb in ch:
        if words and bb[0] - words[-1][1] < 1.4:
            words[-1][1] = max(words[-1][1], bb[2])
        else:
            words.append([bb[0], bb[2]])
    return words


def apply(doc, L):
    regpath = L.fontfile('TeXGyreTermes-Regular')
    # ------------------------------------------------------------------ 61-bet
    p = doc[60]
    # (0) harorat: 150 -> 140 (butun kitobda 140 chegarasi)
    L.rt(p, '150', '140', bg=WHITE)
    # (1) "Misol 1" va "Misol 2" ramkalarining ikkilangan pastki chizig'i
    cover_w(p, (63.5, 320.1, 292.5, 325.2))
    cover_w(p, (302.5, 320.1, 532.5, 325.2))

    # ------------------------------------------------------------------ 62-bet
    p = doc[61]
    # (5) efir hosil bo'lishi: 140 °C dan past -> strelka usti yozuvlarida "<140 °C"
    for base, xs in ((408.37, (215, 300)), (463.93, (238, 320))):
        ss = spans(p, xs[0], base - 1, xs[1], base + 2.0)
        ox140 = [t for t in ss if t['text'] == '140'][0]['origin'][0]
        items = []
        for s in ss:
            ox = s['origin'][0]
            if s['text'] == '140':
                items.append((s, '<140', ox - 3.1, 0))
            elif ox > ox140:
                items.append((s, s['text'], ox + 3.1, 0))
            else:
                items.append((s, s['text'], ox - 3.1, 0))
        redraw(L, doc, p, items)
    # (6) "Buten-1": faqat "en" qizil edi -> hammasi kulrang
    L.rt(p, 'Buten-1', 'Buten-1', bg=WHITE)

    # ------------------------------------------------------------------ 63-bet
    p = doc[62]
    mv = []
    # (7) 2-butanol sxemasi, C3 qutisi: CH -> CH2 (pastda)
    # (8) "H - OH" qutisining ikkilangan chegarasi
    cover_w(p, (194.5, 398.7, 400.0, 408.5))
    # (10) ortiqcha bo'shliqlar
    mv += gap_mv(79.5, 96.0, (126.0, 196.5), (206.0, 466.0), 9.0)      # Boshlang'ich  modda
    mv += gap_mv(154.5, 172.5, (180.0, 267.0), (272.5, 401.0), 4.5)    # qo'shni  uglerodlar
    mv += gap_mv(473.5, 491.5, (170.0, 310.0), (315.5, 419.0), 4.5)    # qo'shni  ugleroddan
    # (9) grammatika: 1-qator so'zlarini qayta tekislash
    ws = line_words(p, 668.9, 671.6, 60, 535)
    # ws: Katalizator, (Ni,, Pt,, Cr2O3), ishtirokida, 400-600, C, da, qo'sh, bog'ni, ikki, uglerod, atomidan
    names = ['Katalizator', '(Ni,', 'Pt,', 'Cr2O3)', 'ishtirokida', '400\u2013600', '\u00b0C', 'da', 'qo\u2018sh',
             'bog\u2018ni', 'ikki', 'uglerod', 'atomidan']
    assert len(ws) == len(names), ws
    sz = 11.55
    wq = tlen(regpath, 'qo\u2018shni', sz)
    order = [0, 1, 2, 3, 4, 5, 6, 7, 10, 'NEW', 11, 12]
    widths = [(wq if o == 'NEW' else ws[o][1] - ws[o][0]) for o in order]
    G = (529.8 - ws[0][0] - sum(widths)) / (len(order) - 1)
    xpos = []
    x = ws[0][0]
    for w in widths:
        xpos.append(x)
        x += w + G
    covers = [(ws[8][0] - 1.0, 657.5, ws[9][1] + 1.0, 674.2)]
    new_qosh = None
    for o, xp in zip(order, xpos):
        if o == 'NEW':
            new_qosh = xp
            continue
        a, b = ws[o]
        mv.append(((a - 1.0, 657.5, b + 1.0, 674.2), xp - a, 0))
    # 2-qator: "H2 ajraladi va qo'sh bog' hosil bo'ladi, uglerod soni o'zgarmaydi."
    aj = [s for s in spans(p, 80, 682.0, 100, 683.5) if s['text'] == 'ajraladi,'][0]
    newt = 'ajraladi va qo\u2018sh bog\u2018 hosil bo\u2018ladi,'
    dxw = tlen(regpath, newt, aj['size']) - (aj['bbox'][2] - aj['bbox'][0])
    mv.append(((126.4, 674.3, 276.0, 687.6), dxw, 0))
    covers.append((aj['bbox'][0] - 0.3, 674.3, aj['bbox'][2] + 0.3, 687.6))
    # (7) CH -> CH2 uchun ham ko'chirish (CH ni chapga) shu moves ichida
    wsub = tlen(_libfont(doc, p, True), '\u2082', 11.39)
    d = (wsub + 0.2) / 2.0
    mv.append(((340.5, 228.5, 362.2, 246.5), -d, 0))
    moves(L, doc, 62, mv, covers)
    put(p, regpath, new_qosh, 669.2, 'qo\u2018shni', sz, (0, 0, 0))
    put(p, regpath, aj['origin'][0], aj['origin'][1], newt, aj['size'], (0, 0, 0))
    put(p, _libfont(doc, p, True), 361.6 + 0.2 - d, 241.2, '\u2082', 11.39, _rgb(0x5a3a0a))

    # ------------------------------------------------------------------ 64-bet
    p = doc[63]
    # (11) "|" o'rniga "yoki": chap qismni -8.3, o'ng qismni +8.3 siljitish
    moves(L, doc, 63, [((108, 408, 377.5, 451.5), -8.3, 0), ((383.5, 416, 495, 451.5), 8.3, 0)],
          covers=[(377.8, 416.5, 383.0, 438.0)])
    put(p, regpath, 369.2, 431.4, 'yoki', 11.67, (0, 0, 0))

    # ------------------------------------------------------------------ 66-bet
    p = doc[65]
    mv = [((340.5, 90.5, 362.2, 108.5), -d, 0)]
    mv += gap_mv(335.5, 353.5, (170.0, 310.0), (315.5, 419.0), 4.5)
    cover_w(p, (194.5, 260.7, 400.0, 270.5))
    moves(L, doc, 65, mv)
    put(p, _libfont(doc, p, True), 361.6 + 0.2 - d, 103.2, '\u2082', 11.39, _rgb(0x5a3a0a))

    # ------------------------------------------------------------------ 68-bet
    p = doc[67]
    # (16) ikki ramkani bitta uzluksiz ramkaga birlashtirish (reaksiya qatori ramka chizig'iga tegib turardi)
    for rr in ((50.4, 432.9, 58.6, 440.6), (536.2, 432.9, 544.6, 440.6),
               (50.4, 449.8, 58.6, 457.0), (536.2, 449.8, 544.6, 457.0),
               (58.0, 439.0, 537.0, 440.25), (58.0, 449.8, 537.0, 450.95)):
        cover_w(p, rr)
    # qatordagi indeks belgilar (pastki chiziq bilan kesishgan) qayta yoziladi
    for s in spans(p, 100, 437.0, 500, 438.5):
        if s['font'].startswith('Libertinus'):
            cover_w(p, (s['bbox'][0] - 0.05, s['origin'][1] - 1.5, s['bbox'][2] + 0.05, s['origin'][1] + 3.8))
            put(p, _libfont(doc, p, 'Bold' in s['font']), s['origin'][0], s['origin'][1], s['text'],
                s['size'], _rgb(s['color']))
    for x in (51.2, 543.2):
        p.draw_line((x, 432.5), (x, 457.6), color=FRAME, width=0.75, dashes='[2.25 1.8] 0', overlay=True)
    # (17) buten-2 + Cl2: oxirgi bog' qisqa "-" edi -> boshqalar kabi chiziq; CH3 ni surish
    moves(L, doc, 67, [((499.7, 611.0, 527.0, 632.0), 7.1, 0)], covers=[(491.8, 619.2, 499.7, 623.4)])
    p.draw_line((492.4, 620.43), (506.77, 620.43), color=(0.0784, 0.0784, 0.4314), width=1.1977, overlay=True)

    # ------------------------------------------------------------------ 69-bet
    p = doc[68]
    # (18) birinchi strelka usti yozuvi strelka uchiga tegib turardi: chapga siljitish
    ss = spans(p, 280, 620.0, 345, 623.5)
    redraw(L, doc, p, [(t, t['text'], t['origin'][0] - 2.5, 0) for t in ss],
           rects=[(284.5, 612.0, 336.3, 623.6), (336.3, 612.0, 340.3, 621.4)])

    # ------------------------------------------------------------------ 70-bet
    # (19) gidratatsiya: konts. H2SO4 suv ajratadi -> "H+, t°"  (shu betdagi boshqa strelkadan nusxa)
    p = doc[69]
    cover_w(p, (293.0, 262.5, 368.5, 277.2))
    L.move(doc, 69, (313.0, 382.0, 341.0, 397.0), 3.9, -121.58, clear=False)
