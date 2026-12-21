"""p05: tuzatishlar, betlar 41-50 (0-based indeks 40..49)"""
import os, pymupdf


def _span_color(s):
    c = s['color']
    return ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)


def _spans(page, clip=None):
    out = []
    for b in page.get_text('rawdict', clip=clip)['blocks']:
        for l in b.get('lines', []):
            if abs(l['dir'][1]) > 0.01:
                continue
            for s in l['spans']:
                if ''.join(c['c'] for c in s['chars']).strip() == '':
                    continue
                out.append(s)
    return out


def _put(L, page, s, dx=0, dy=0):
    """span'ni belgi-belgi asl joylashuvida (siljitib) qayta yozadi"""
    ff = L.fontfile(s['font'])
    fn = 'F' + os.path.basename(ff).replace('.otf', '').replace('-', '')
    col = _span_color(s)
    for c in s['chars']:
        if c['c'].strip() == '':
            continue
        page.insert_text((c['origin'][0] + dx, c['origin'][1] + dy), c['c'],
                         fontname=fn, fontfile=ff, fontsize=s['size'], color=col, overlay=True)


def retype(L, page, moves):
    """moves: [(sel_rect, dx, dy[, color])] - markazi sel_rect ichidagi (va rangi mos) span'lar siljitiladi;
    ularga tegib turgan boshqa span'lar (redaksiya ularni ham o'chiradi) joyida qayta yoziladi."""
    spans = _spans(page)
    moved = []
    for s in spans:
        r = pymupdf.Rect(s['bbox'])
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        for mv in moves:
            sel, dx, dy = mv[:3]
            col = mv[3] if len(mv) > 3 else None
            if pymupdf.Rect(sel).contains(pymupdf.Point(cx, cy)) and (col is None or s['color'] == col):
                moved.append((s, dx, dy))
                break
    ids = {id(s) for s, _, _ in moved}
    keep = []
    group = [s for s, _, _ in moved]
    changed = True
    while changed:
        changed = False
        for s in spans:
            if id(s) in ids:
                continue
            r = pymupdf.Rect(s['bbox'])
            for g in group:
                ir = r & pymupdf.Rect(g['bbox'])
                if not ir.is_empty and ir.width > 0.05 and ir.height > 0.05:
                    keep.append(s); ids.add(id(s)); group.append(s); changed = True
                    break
    for s in group:
        page.add_redact_annot(pymupdf.Rect(s['bbox']), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    for s, dx, dy in moved:
        _put(L, page, s, dx, dy)
    for s in keep:
        _put(L, page, s)


def reflow(L, page, clip, drop, x_first, x0, x1, baselines, last_space=3.7, min_space=3.3):
    """abzatni (clip ichidagi qatorlar) qayta joylaydi: `drop` - olib tashlanadigan so'zlar (matn bo'yicha),
    qatorlar kenglik bo'yicha tekislanadi (oxirgisi tabiiy)."""
    lines_sp = []
    for b in page.get_text('rawdict', clip=clip)['blocks']:
        for l in b.get('lines', []):
            lines_sp.append(sorted(l['spans'], key=lambda s: s['bbox'][0]))
    lines_sp.sort(key=lambda ls: ls[0]['origin'][1])
    words, cur = [], []
    for ls in lines_sp:
        if cur:
            words.append(cur); cur = []
        for s in ls:
            t = ''.join(c['c'] for c in s['chars'])
            if t.strip() == '':
                if cur:
                    words.append(cur); cur = []
                continue
            if cur and s['bbox'][0] - cur[-1]['bbox'][2] > 0.6:
                words.append(cur); cur = []
            cur.append(s)
    if cur:
        words.append(cur)
    def wtext(w):
        return ''.join(''.join(c['c'] for c in s['chars']) for s in w)
    kept = [w for w in words if wtext(w) not in drop]
    # redaksiya
    page.add_redact_annot(pymupdf.Rect(clip), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    width = lambda w: w[-1]['bbox'][2] - w[0]['bbox'][0]
    lines, line, lw = [], [], 0.0
    for w in kept:
        avail = (x1 - (x_first if not lines else x0))
        need = width(w) + (min_space if line else 0)
        if line and lw + need > avail:
            lines.append(line); line, lw = [], 0.0
            need = width(w)
        line.append(w); lw += need
    lines.append(line)
    assert len(lines) <= len(baselines), (len(lines), len(baselines))
    for i, ln in enumerate(lines):
        xs = x_first if i == 0 else x0
        tot = sum(width(w) for w in ln)
        if i < len(lines) - 1 and len(ln) > 1:
            sp = (x1 - xs - tot) / (len(ln) - 1)
        else:
            sp = last_space
        x = xs
        for w in ln:
            dx = x - w[0]['bbox'][0]
            dy = baselines[i] - w[0]['origin'][1]
            for s in w:
                _put(L, page, s, dx, dy)
            x += width(w) + sp
    return lines


def apply(doc, L):
    p41(doc, L)
    p42(doc, L)
    for pn in (45, 46, 47, 48):
        fix_arrows(L, doc[pn])
    p47_48(doc, L)
    p48_yonish(doc, L)
    p50(doc, L)


def p41(doc, L):
    pg = doc[40]
    # --- siklobutan: yon yozuvlarni H va bog'lardan uzoqlashtirish
    moves = [
        # chap-yuqori C
        (pymupdf.Rect(339, 485, 369, 503), 0, -3),        # yuqoridagi s-sp3
        (pymupdf.Rect(333, 503, 363, 521), 5, -4),        # yon s-sp3
        # o'ng-yuqori C
        (pymupdf.Rect(460, 485, 490, 503), 0, -3),
        (pymupdf.Rect(465, 503, 495, 521), -6, -4),
        # chap-pastki C
        (pymupdf.Rect(333, 601, 363, 619), 5, 4),
        (pymupdf.Rect(339, 618, 369, 636), 0, 3),
        # o'ng-pastki C
        (pymupdf.Rect(465, 601, 495, 619), -6, 4),
        (pymupdf.Rect(460, 618, 490, 636), 0, 3),
        # siklopropan
        (pymupdf.Rect(230, 600, 262, 619), 4, 1),
        (pymupdf.Rect(228, 572, 259, 591), 2, -3),
    ]
    RED = 0x7b0d2a
    retype(L, pg, [m + (RED,) for m in moves])

    # --- 'Boshqa nomlari' ro'yxatidagi takror (sikloparafinlar, naftenlar) olib tashlanadi
    reflow(L, pg, pymupdf.Rect(60, 346, 532, 391), {'sikloparafinlar,', 'naftenlar,'}, 73.7, 65.5, 529.8,
           [359.7, 373.1, 386.6])


def p42(doc, L):
    pg = doc[41]
    # --- kuchlanishsiz faqat «kreslo» uchun: «vanna» - kuchlanishli
    new = 'kuchlanishli, '
    f = pymupdf.Font(fontfile=L.fontfile('TeXGyreTermes-Regular'))
    w = f.text_length(new, 11.8)
    retype(L, pg, [(pymupdf.Rect(194.5, 576, 420, 595), w, 0)])
    ff = L.fontfile('TeXGyreTermes-Regular')
    pg.insert_text((195.2, 589.8), new, fontname='FTexGyreTermesRegular', fontfile=ff, fontsize=11.8,
                   color=(0, 0, 0), overlay=True)
    # --- oksidlanish darajasi: pastdagi hisob satrlari doiralardan uzoqlashtiriladi
    retype(L, pg, [(pymupdf.Rect(86, 311, 190, 354), 0, 4), (pymupdf.Rect(246, 311, 350, 354), 0, 4),
                   (pymupdf.Rect(400, 309, 516, 340), 0, 4)])
    # --- CH3 yonidagi '-3' doirasi va strelkasini o'ngga siljitish (strelka uchi '3' ga tegmasin)
    dx = 4.0
    ngreen = (0.85098, 0.31374, 0.34511)
    ctr = pymupdf.Point(489.67, 184.215)
    spans = [s for s in _spans(pg, pymupdf.Rect(478, 172, 502, 196)) if s['color'] == 0xffffff]
    pg.draw_rect(pymupdf.Rect(470.3, 182.4, 479.4, 186.0), color=None, fill=(1, 1, 1), width=0, overlay=True)
    pg.draw_circle(ctr, 10.6, color=None, fill=(1, 1, 1), width=0, overlay=True)
    pg.draw_circle(ctr + (dx, 0), 9.96, color=None, fill=ngreen, width=0, overlay=True)
    for s in spans:
        _put(L, pg, s, dx, 0)
    g = (0.33, 0.33, 0.33)
    y = 184.25
    pg.draw_line((474.77 + 3.2, y), (478.9 + dx - 0.9, y), color=g, width=0.8, overlay=True)
    pg.draw_polyline([(477.97, y - 1.5), (474.77, y), (477.97, y + 1.5), (477.97, y - 1.5)],
                     color=g, fill=g, width=0.3, closePath=True, overlay=True)


def fix_arrows(L, page, raise_by=2.0):
    """reaksiya strelkalari: chiziq + '→' belgisi ustma-ust (ikkilangan) - bitta strelka bilan almashtiriladi,
    ustidagi yozuv (shart) biroz yuqoriga ko'tariladi."""
    spans = _spans(page)
    arrows = []
    seen = set()
    for dr in page.get_drawings():
        r = dr['rect']
        if r.height < 0.01 and 8 < r.width < 60 and dr["width"] < 0.6 and dr.get('color') == (0.0, 0.0, 0.0):
            k = (round(r.x0), round(r.y0))
            if k in seen:
                continue
            seen.add(k)
            y = r.y0
            gl = [s for s in spans if ''.join(c['c'] for c in s['chars']).strip() == '\u2192'
                  and abs(s['origin'][1] - y - 3.0) < 1.2 and r.x0 - 3 <= s['bbox'][0] <= r.x1 + 2]
            if gl:
                arrows.append((r, gl[0]))
    moves = []
    for r, g in arrows:
        y = r.y0
        moves.append((pymupdf.Rect(r.x0 - 6, y - 17, g['bbox'][2] + 8, y + 0.5), 0, -raise_by, 0x138f94))
    retype(L, page, moves)
    for r, g in arrows:
        y = r.y0
        x1 = g['bbox'][2] - 0.7
        page.draw_rect(pymupdf.Rect(r.x0 - 0.4, y - 3.2, g['bbox'][2] + 0.3, y + 3.2), color=None, fill=(1, 1, 1),
                       width=0, overlay=True)
        col = (0, 0, 0)
        page.draw_line((r.x0, y), (x1 - 0.3, y), color=col, width=0.54, overlay=True)
        page.draw_polyline([(x1 - 3.3, y - 1.9), (x1, y), (x1 - 3.3, y + 1.9)], color=col, width=0.54,
                           closePath=False, overlay=True)
    return len(arrows)


def p47_48(doc, L):
    """nitrolash reaksiyasi: 47-betda ramka chizig'iga tegib qolgan yolg'iz NO2 olib tashlanadi,
    48-betdagi nitrosiklogeksan halqasiga NO2 o'rinbosari chiziladi."""
    p47, p48 = doc[46], doc[47]
    sp = _spans(p47, pymupdf.Rect(340, 712, 400, 736))
    assert ''.join(''.join(c['c'] for c in s['chars']) for s in sp) == 'NO2', sp
    for s in sp:
        p47.add_redact_annot(pymupdf.Rect(s['bbox']), fill=False)
    p47.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    # 48-bet: ramka chizig'iga tegib turgan vertikal bog' uchini olib tashlash
    p48.draw_rect(pymupdf.Rect(367.2, 63.2, 369.2, 71.0), color=None, fill=(1, 1, 1), width=0, overlay=True)
    # yuqori-o'ng uchidan qiyshiq bog' va NO2
    x0, y0 = 389.8, 83.8
    x1, y1 = x0 + 6.0, y0 - 3.5
    p48.draw_line((x0, y0), (x1, y1), color=(0.106, 0.165, 0.42), width=0.897, overlay=True)
    bx, by = x1 + 0.9, y1 + 3.6
    for s in sp:
        _put(L, p48, s, bx - 357.1, by - 729.9)


def p48_yonish(doc, L):
    """5. Yonish: C6H12 reaksiyasi imzolari bilan birga birinchi ramkada qoladi (ramka chegarasi pastga suriladi)."""
    pg = doc[47]
    W = (1, 1, 1)
    # 1-ramkaning eski pastki chegarasi (y=567.5) va burchaklari
    for r in ((49.5, 560.6, 56.5, 569.5), (56.5, 566.4, 538.0, 568.6), (538.0, 560.6, 545.7, 569.5)):
        pg.draw_rect(pymupdf.Rect(r), color=None, fill=W, width=0, overlay=True)
    # 2-ramkaning eski yuqori chegarasi (y=578.5) va burchaklari
    pg.draw_rect(pymupdf.Rect(49.5, 577.9, 545.7, 599.0), color=None, fill=W, width=0, overlay=True)
    col, dsh = (0.0, 0.8, 1.0), "[2.25 1.8] 0"
    yb = 583.0
    sh = pg.new_shape()
    sh.draw_line((51.25, 560.5), (51.25, yb - 7))
    sh.draw_bezier((51.25, yb - 7), (51.25, yb - 3.13), (54.38, yb), (58.25, yb))
    sh.draw_line((58.25, yb), (536.9, yb))
    sh.draw_bezier((536.9, yb), (540.77, yb), (543.9, yb - 3.13), (543.9, yb - 7))
    sh.draw_line((543.9, yb - 7), (543.9, 560.5))
    sh.finish(color=col, width=0.75, dashes=dsh, closePath=False)
    yt = 592.5
    sh.draw_bezier((51.12, yt + 6.5), (51.12, yt + 2.91), (54.04, yt), (57.62, yt))
    sh.draw_line((57.62, yt), (537.38, yt))
    sh.draw_bezier((537.38, yt), (540.96, yt), (543.88, yt + 2.91), (543.88, yt + 6.5))
    sh.finish(color=col, width=0.75, dashes=dsh, closePath=False)
    sh.commit(overlay=True)
    # imzolar qatorini reaksiyaga yaqinlashtirish (eski chegara chiziqlari yopilgandan keyin)
    retype(L, pg, [(pymupdf.Rect(150, 580, 440, 596), 0, 574.5 - 592.1, 0x8e8e8e)])


def relayout_line(L, page, clip, subst, x0, x1, justify=True):
    """bitta qator (clip ichida): so'zlar `subst` ({eski: yangi}) bo'yicha almashtiriladi, qator qayta tekislanadi."""
    chars = []   # (char, origin, span)
    for b in page.get_text('rawdict', clip=clip)['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    chars.append((c, s))
    _ys = sorted(c['origin'][1] for c, _ in chars)
    _med = _ys[len(_ys) // 2]
    chars = [t for t in chars if abs(t[0]['origin'][1] - _med) < 4]
    chars.sort(key=lambda t: t[0]['bbox'][0])
    words, cur = [], []
    for c, s in chars:
        if c['c'] == ' ':
            if cur:
                words.append(cur); cur = []
        else:
            cur.append((c, s))
    if cur:
        words.append(cur)
    # faqat shu qatorning belgilari o'chiriladi (qo'shni qatorlar bbox'lari bilan kesishmasligi uchun ingichka to'rtburchak)
    ys = [c['origin'][1] for c, _ in chars]
    ymid = sum(ys) / len(ys) - 3.5
    page.add_redact_annot(pymupdf.Rect(clip.x0, ymid - 1.0, clip.x1, ymid + 1.0), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    base = chars[0][0]['origin'][1]
    new_words = []
    for w in words:
        t = ''.join(c['c'] for c, _ in w)
        if t in subst:
            keep = len(subst[t])
            assert subst[t] == t[:keep]
            w = w[:keep]
        new_words.append(w)
    wid = lambda w: w[-1][0]['bbox'][2] - w[0][0]['bbox'][0]
    tot = sum(wid(w) for w in new_words)
    sp = (x1 - x0 - tot) / (len(new_words) - 1)
    x = x0
    for w in new_words:
        dx = x - w[0][0]['bbox'][0]
        for c, s in w:
            ff = L.fontfile(s['font'])
            fn = 'F' + os.path.basename(ff).replace('.otf', '').replace('-', '')
            page.insert_text((c['origin'][0] + dx, c['origin'][1]), c['c'], fontname=fn, fontfile=ff,
                             fontsize=s['size'], color=_span_color(s), overlay=True)
        x += wid(w) + sp


def p50(doc, L):
    pg = doc[49]
    # 1) 'ularni naftenlar deyiladi' -> 'ular naftenlar deyiladi'
    relayout_line(L, pg, pymupdf.Rect(60, 138.0, 534, 154.8), {'ularni': 'ular'}, 65.5, 529.8)
    # 2) 'Efir moylarini ajratib olish usullari:' sarlavhasi 1-3 bandlar bilan bitta ramkaga birlashtiriladi
    W = (1, 1, 1)
    for r in ((49.5, 333.6, 56.5, 359.5), (538.5, 333.6, 545.7, 359.5),
              (56.5, 339.3, 538.5, 341.7), (56.5, 350.3, 538.5, 352.7)):
        pg.draw_rect(pymupdf.Rect(r), color=None, fill=W, width=0, overlay=True)
    sh = pg.new_shape()
    sh.draw_line((51.12, 333.6), (51.12, 358.0))
    sh.draw_line((543.88, 333.6), (543.88, 358.0))
    sh.finish(color=(0.0, 0.8, 1.0), width=0.75, dashes="[2.25 1.8] 0", closePath=False)
    sh.commit(overlay=True)
