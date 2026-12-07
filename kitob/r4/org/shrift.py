# Matn shriftini Libertinus Serif'ga almashtirish (taxlangan PDF ustida).
# Har bir ko'rinadigan span: redaksiya bilan o'chiriladi va o'sha joyga, o'sha o'lcham/rangda
# Libertinus bilan qayta yoziladi; kenglik asl span kengligiga moslanadi (gorizontal masshtab).
import sys, fitz, numpy as np
import os
STY = ('Regular', 'Bold', 'Italic', 'BoldItalic')
if os.environ.get('SHRIFT') == 'termes':
    _TD = '/home/user/video-processor/kitob/fonts/termes/texgyretermes-%s.otf'
    FD = {k: _TD % k.lower() for k in STY}
else:
    FD = {k: '/home/user/video-processor/kitob/fonts/libertinus/LibertinusSerif-%s.otf' % k for k in STY}
FONTS = {k: fitz.Font(fontfile=FD[k]) for k in STY}
# asosiy shriftda yo'q belgilar (′ ⇒ ∼ ...) uchun zaxira: Libertinus
FDL = {k: '/home/user/video-processor/kitob/fonts/libertinus/LibertinusSerif-%s.otf' % k for k in STY}
FONTL = {k: fitz.Font(fontfile=FDL[k]) for k in STY}
Z = 2


def style(s):
    f = s['font']
    if not any(c.isalpha() for c in s['text']) and f.startswith(('CMMI', 'CMSY')):
        return 'Regular'
    bold = bool(s['flags'] & 16) or 'Bold' in f
    ital = bool(s['flags'] & 2) or 'Italic' in f or f.startswith('CMMI')
    return ('Bold' if bold else '') + ('Italic' if ital else '') or 'Regular'


_FC = {}


CMU = {k: fitz.Font(fontfile='/home/user/video-processor/kitob/fonts/CMUSerif-%s.ttf' % v)
       for k, v in (('Regular', 'Roman'), ('Bold', 'Bold'), ('Italic', 'Italic'), ('BoldItalic', 'BoldItalic'))}


def orig_font(page, s):
    """asl LM/CM shriftiga juda yaqin CMU Serif (glif shaklini solishtirish uchun)"""
    F = CMU[style(s)]
    if all(F.has_glyph(ord(c['c'])) for c in s['chars'] if c['c'].strip()): return F
    return None


def gscore(page, s, D):
    F = orig_font(page, s)
    if F is None: return None
    r = fitz.Rect(s['bbox'])
    tmp = fitz.open(); tp = tmp.new_page(width=page.rect.width, height=page.rect.height)
    tw = fitz.TextWriter(tp.rect)
    for c in s['chars']:
        if c['c'].strip(): tw.append(c['origin'], c['c'], font=F, fontsize=s['size'])
    tw.write_text(tp)
    pm = tp.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=r)
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3]
    M = a.min(2) < 128
    i0, j0 = int(r.y0 * Z), int(r.x0 * Z)
    Dd = D[i0:i0 + M.shape[0], j0:j0 + M.shape[1]]
    M = M[:Dd.shape[0], :Dd.shape[1]]
    if M.sum() == 0: return None
    return float((M & Dd).sum() / M.sum())


def render(p):
    pm = p.get_pixmap(matrix=fitz.Matrix(Z, Z))
    return np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3].astype(int)


# matndagi aniq xatolar: Bertolle -> Bertlo (Marcellin Berthelot, 1856)
FIXW = {'Bertolle': 'M. Bertlo', 'doira': 'ramka', 'gultojbarg': 'gultojibarg', 'halogen': 'galogen', 'uglerodan': 'ugleroddan', "Boshlang'ich": 'Boshlang‘ich', "qo'shni": 'qo‘shni', "qo'sh": 'qo‘sh', "bog'": 'bog‘'}   # doira: Sikloalkanlar 45-bet (qizil ramka)


def convert(page, log=None, dst=None):
    spans = []
    blocks = page.get_text('rawdict', flags=fitz.TEXT_CLIP | fitz.TEXT_PRESERVE_WHITESPACE)['blocks']
    # har bir belgining chizilish tartibi (seqno): joy + belgi bo'yicha eng kechki nusxa
    SQ = {}
    for t in page.get_texttrace():
        for ch in t['chars']:
            k = (chr(ch[0]), round(ch[2][0]), round(ch[2][1]))
            SQ[k] = max(SQ.get(k, -1), t['seqno'])
    def seq(s):
        v = sorted(SQ.get((c['c'], round(c['origin'][0]), round(c['origin'][1])), -1) for c in s['chars'] if c['c'].strip())
        return v[len(v) // 2] if v else -1
    # matnni keyinroq yopgan bo'yalgan shakllar (kesish/clip hisobga olingan)
    occ = []
    stack = {}
    PR = page.rect
    for x in page.get_drawings(extended=True):
        if x['type'] == 'clip':
            L = x['level']; stack = {k: v for k, v in stack.items() if k < L}; stack[L] = x['scissor']; continue
        L = x.get('level', 0)
        stack = {k: v for k, v in stack.items() if k < L}
        if x['type'] not in ('f', 'fs') or x.get('fill') is None or (x.get('fill_opacity') or 1) < 0.99: continue
        sc = stack[max(stack)] if stack else PR
        rects = [it[1] for it in x['items'] if it[0] == 're']
        if not rects or len(rects) != len(x['items']): rects = [x['rect']]
        for r in rects:
            e = fitz.Rect(r) & sc
            if e.is_empty or e.get_area() > 0.5 * PR.get_area(): continue
            occ.append((x['seqno'], e))
    def _hid(c):   # yopilgan (ko'rinmaydigan) belgi qo'sh bog' hisoblanmaydi
        q0 = SQ.get((c['c'], round(c['origin'][0]), round(c['origin'][1])), -1)
        r = fitz.Rect(c['bbox']); A = r.get_area() or 1
        return any(q > q0 and (r & e).get_area() > 0.7 * A for q, e in occ)
    # qo'sh/uch bog' (=, ≡): manbada bir x da 2 pt oraliqda ustma-ust qo'yilgan "–" lar.
    # Shrift almashtirilganda bitta chiziqqa aylanib qolmasligi uchun chiziq sifatida chiziladi.
    dsh = [(c, s) for b in blocks for l in b.get('lines', []) if l['dir'] == (1.0, 0.0)
           for s in l['spans'] for c in s['chars'] if c['c'] in '–—' and not s['font'].startswith('CMSY') and not _hid(c)]
    for c, s in dsh:
        grp = [d for d, _ in dsh if abs(d['origin'][0] - c['origin'][0]) < 0.3 and abs(d['origin'][1] - c['origin'][1]) < 4.5]
        if len(grp) < 2 or not (55 < c['origin'][1] < 783): continue
        k = s['color']; col = ((k >> 16) / 255, ((k >> 8) & 255) / 255, (k & 255) / 255)
        ya = c['origin'][1] - 0.27 * s['size']; xa, xb = c['bbox'][0] + 0.05, c['bbox'][2] - 0.1
        sh = (dst or page).new_shape(); sh.draw_line(fitz.Point(xa, ya), fitz.Point(xb, ya))
        sh.finish(color=col, width=0.04 * s['size']); sh.commit()
        c['bond'] = True
    for c, s in dsh:
        if c.get('bond'): c['c'] = ' '
    for b in blocks:
        for l in b.get('lines', []):
            if l['dir'] != (1.0, 0.0): continue
            for s in l['spans']:
                s['text'] = ''.join(ch['c'] for ch in s['chars'])
                if s['text'].strip() and 55 < s['origin'][1] < 783: spans.append(s)   # kolontitullar o'zgarmaydi
    for s in spans:
        s['seq'] = seq(s)
        if s['text'].strip() == '′' and s['font'].startswith('CMSY'):   # TeX prime yuqoriga ko'tarilgan: zaxira shriftda asosiy chiziqqa tushirish
            d = 0.44 * s['size']; o_ = s['origin']; s['origin'] = (o_[0] - 0.6, o_[1] + d)
            b_ = s['bbox']; s['bbox'] = (b_[0] - 0.6, b_[1] + d, b_[2] - 0.6, b_[3] + d)
            for c in s['chars']:
                c['origin'] = (c['origin'][0] - 0.6, c['origin'][1] + d); cb = c['bbox']; c['bbox'] = (cb[0] - 0.6, cb[1] + d, cb[2] - 0.6, cb[3] + d)
    def hidden(s):
        r = fitz.Rect(s['bbox']); A = r.get_area() or 1
        for q, e in occ:
            if q > s['seq'] and (r & e).get_area() > 0.7 * A: return True
        return False
    # ko'tarilib qolgan bog' chizig'i ("CH3⁻ CH", "CH2=CH⁻,"): chap qo'shni asosiy chiziqqa tushiriladi
    def _sh(s, dy):
        o_ = s['origin']; s['origin'] = (o_[0], o_[1] + dy); b_ = s['bbox']; s['bbox'] = (b_[0], b_[1] + dy, b_[2], b_[3] + dy)
        for c in s['chars']:
            c['origin'] = (c['origin'][0], c['origin'][1] + dy); cb = c['bbox']; c['bbox'] = (cb[0], cb[1] + dy, cb[2], cb[3] + dy)
    for s in spans:
        if s['text'].strip() not in ('–', '−'): continue
        x0, y = s['bbox'][0], s['origin'][1]
        L = [t for t in spans if t is not s and -4 < x0 - t['bbox'][2] < 1.5 and 2.5 < t['origin'][1] - y < 7 and t['size'] > s['size'] - 0.5
             and any(ch.isalpha() for ch in t['text'])]
        L += [t for t in spans if t is not s and -4 < x0 - t['bbox'][2] < 1.5 and 0 < t['origin'][1] - y - 1.7 < 7 and t['text'].strip().isdigit()
              and t['size'] < 11]   # oldidagi pastki indeks (CH3)
        R = [t for t in spans if t is not s and -1 < t['bbox'][0] - s['bbox'][2] < 4 and abs(t['origin'][1] - y) < 1 and t['text'].strip()[:1].isdigit()]
        if not L or R: continue
        base = max(t['origin'][1] for t in L if any(ch.isalpha() for ch in t['text'])) if any(any(ch.isalpha() for ch in t['text']) for t in L) else L[0]['origin'][1] - 1.7
        _sh(s, base - y)
    # qisman yopilgan yoki boshqa span bilan ustma-ust ko'p so'zli spanlar so'zlarga bo'linadi
    def partly(s):
        r = fitz.Rect(s['bbox']); A = r.get_area() or 1
        if any(q > s['seq'] and (r & e).get_area() > 0.05 * A for q, e in occ): return True
        return any(t is not s and abs(t['origin'][1] - s['origin'][1]) <= 3 and (r & fitz.Rect(t['bbox'])).get_area() > 0.02 * A
                   for t in spans)
    out = []
    for s in spans:
        if ' ' not in s['text'].strip() or not partly(s): out.append(s); continue
        ch = s['chars']; k = 0
        while k < len(ch):
            if not ch[k]['c'].strip(): k += 1; continue
            m = k
            while m + 1 < len(ch) and ch[m + 1]['c'].strip(): m += 1
            w = dict(s); w['chars'] = ch[k:m + 2] if m + 1 < len(ch) else ch[k:m + 1]
            w['text'] = ''.join(c['c'] for c in w['chars'])
            w['origin'] = ch[k]['origin']
            bb = fitz.Rect(ch[k]['bbox'])
            for c in ch[k:m + 1]: bb |= fitz.Rect(c['bbox'])
            w['bbox'] = (bb.x0, s['bbox'][1], bb.x1, s['bbox'][3])
            w['seq'] = seq(w)
            out.append(w); k = m + 1
    spans = out
    drop = set()
    for i, s in enumerate(spans):
        if s['seq'] >= 0 and hidden(s): drop.add(i)
    if log is not None: log.extend(('ustma-ust', spans[i]['text']) for i in drop)
    O = render(page)
    if dst is None:
        for s in spans:
            page.add_redact_annot(fitz.Rect(s['bbox']), fill=False)
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                              text=fitz.PDF_REDACT_TEXT_REMOVE)
    else:
        page = dst      # strip.py matni allaqachon olib tashlagan nusxa (fayl hajmi o'smaydi)
    B = render(page)
    D = (np.abs(O - B).max(2) > 40)
    # ustma-ust tushgan, matni har xil spanlar: qaysi biri haqiqatan ko'rinishini asl shrift glifi bilan tekshirish
    for i, a in enumerate(spans):
        ra = fitz.Rect(a['bbox'])
        for j in range(i + 1, len(spans)):
            b = spans[j]; rb = fitz.Rect(b['bbox'])
            if i in drop or j in drop or not ra.intersects(rb): continue
            inter = (ra & rb).get_area()
            if not (any(c.isalnum() for c in a['text']) or any(c.isalnum() for c in b['text'])): continue
            if abs(a['origin'][1] - b['origin'][1]) > 3: continue
            if inter > 0.6 * min(ra.get_area(), rb.get_area()) and a['text'].strip() != b['text'].strip() \
               and len(a['text'].strip()) != len(b['text'].strip()) and ('Bold' in a['font']) == ('Bold' in b['font']):
                # uzun so'zning bir harfi ustidan boshqa harf yozilgan (masalan "cis" -> "sis"): almashtirish
                L_, S_ = (a, b) if len(a['text'].strip()) > len(b['text'].strip()) else (b, a)
                rs = fitz.Rect(S_['bbox'])
                inner = [c for c in L_['chars'] if rs.x0 - 1 < (c['bbox'][0] + c['bbox'][2]) / 2 < rs.x1 + 1]
                if inner and len(inner) == len([c for c in S_['chars'] if c['c'].strip()]):
                    ch = [c for c in L_['chars'] if (c['bbox'][0] + c['bbox'][2]) / 2 <= rs.x0 - 1]
                    ch += [c for c in S_['chars'] if c['c'].strip()]
                    ch += [c for c in L_['chars'] if (c['bbox'][0] + c['bbox'][2]) / 2 >= rs.x1 + 1]
                    L_['chars'] = ch; L_['text'] = ''.join(c['c'] for c in ch)
                    drop.add(i if S_ is a else j); continue
            if inter > 0.6 * min(ra.get_area(), rb.get_area()):
                # deyarli bir joyda ikki nusxa: bittasi qoladi (glifi siyohga yaxshiroq mosi, teng bo'lsa — keyin chizilgani)
                sa, sb = gscore(page, a, D), gscore(page, b, D)
                if sa is None or sb is None or abs(sa - sb) < 0.05:
                    drop.add(i if a['seq'] < b['seq'] else j)
                else:
                    drop.add(i if sa < sb else j)
                continue
            if inter > 0.15 * min(ra.get_area(), rb.get_area()) and a['text'].strip() != b['text'].strip():
                sa, sb = gscore(page, a, D), gscore(page, b, D)
                if sa is None or sb is None:
                    if min(len(a['text'].strip()), len(b['text'].strip())) >= 4:
                        drop.add(i if a['seq'] < b['seq'] else j)
                    continue
                if min(sa, sb) < 0.8 and abs(sa - sb) > 0.2: drop.add(i if sa < sb else j)
    # yakka tekshiruv: glif shakli siyohga umuman mos kelmasa — yashirin (yopilgan) matn
    for i, a in enumerate(spans):
        if i in drop or not a['font'].startswith(('LMRoman', 'CMUSerif')) or not any(c.isalnum() for c in a['text']): continue
        sc = gscore(page, a, D)
        if sc is not None and sc < 0.3: drop.add(i)
    if log is not None: log.extend(('ustma-ust', spans[i]['text']) for i in drop)
    keep = []
    for s in spans:
        r = fitz.Rect(s['bbox']) * Z
        sub = D[max(0, int(r.y0)):int(r.y1) + 1, max(0, int(r.x0)):int(r.x1) + 1]
        if sub.size and sub.mean() > 0.01 and not any(s is spans[i] for i in drop): keep.append(s)
        elif log is not None: log.append(('yashirin', s['text']))
    used = {}
    for s in keep:
        st = style(s)
        f = FONTS[st]; ffile = FD[st]; name = 'lib' + st
        if any(c['c'].strip() and not f.has_glyph(ord(c['c'])) for c in s['chars']):
            f = FONTL[st]; ffile = FDL[st]; name = 'zx' + st
        ch = [c for c in s['chars']]
        i0 = next(i for i, c in enumerate(ch) if c['c'].strip())
        i1 = max(i for i, c in enumerate(ch) if c['c'].strip())
        txt = ''.join(c['c'] for c in ch[i0:i1 + 1])
        size = s['size']
        x0, y = ch[i0]['origin']
        w1 = f.text_length(txt, fontsize=size)
        # asl kenglik: oxirgi belgining keyingi qadamigacha (advance)
        w0 = (ch[i1 + 1]['origin'][0] if i1 + 1 < len(ch) else ch[i1]['bbox'][2]) - x0
        if i1 + 1 >= len(ch):
            w1 = w1 - (f.text_length(txt[-1], fontsize=size) - f.text_length(txt[-1], fontsize=size))
        if '′' in txt and s['font'].startswith('CMSY'):
            size *= 1.35; w1 = f.text_length(txt, fontsize=size)
        sx = 1.0
        if len(txt) <= 2:
            if w1 > 0 and w0 > 0: sx = min(1.12, max(0.92, w0 / w1))
            x0 += (w0 - w1 * sx) / 2     # qisqa span: asl joyining o'rtasiga
        elif w1 > 0 and w0 > 0:
            sx = min(1.18, max(0.85, w0 / w1))
        c = s['color']; col = ((c >> 16) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255)
        # −−−−→ ko'rinishidagi uzun strelka: chiziq + uchi
        if len(txt) >= 2 and set(txt) <= set('−→') and txt.endswith('→'):
            fa = FONTS['Regular']; wa = fa.text_length('→', fontsize=size)
            xe = x0 + w0
            page.insert_text(fitz.Point(xe - wa, y), '→', fontsize=size, fontname='libRegular', fontfile=FD['Regular'], color=col)
            ya = y - 0.25 * size
            sh = page.new_shape(); sh.draw_line(fitz.Point(x0, ya), fitz.Point(xe - wa * 0.5, ya))
            sh.finish(color=col, width=0.045 * size); sh.commit()
            continue
        if ' ' in txt and len(txt) > 2 and '′' not in txt:
            # so'zma-so'z: har bir so'z asl joyida (tekislangan satrlardagi bo'shliqlar saqlanadi)
            seg = ch[i0:i1 + 1]; k = 0
            while k < len(seg):
                if not seg[k]['c'].strip(): k += 1; continue
                m = k
                while m + 1 < len(seg) and seg[m + 1]['c'].strip(): m += 1
                wt = ''.join(c['c'] for c in seg[k:m + 1])
                wx = seg[k]['origin'][0]
                ww0 = (seg[m + 1]['origin'][0] if m + 1 < len(seg) else seg[m]['bbox'][2]) - wx
                ww1 = f.text_length(wt, fontsize=size)
                wsx = min(1.18, max(0.85, ww0 / ww1)) if ww1 > 0 and ww0 > 0 else 1.0
                if any(k in wt for k in FIXW):
                    for k, v in FIXW.items(): wt = wt.replace(k, v)
                    ww1 = f.text_length(wt, fontsize=size); wsx = min(1.0, max(0.9, ww0 / ww1)) if ww1 > 0 else 1.0
                if len(wt) <= 2: wsx = min(1.12, max(0.92, wsx)); wx += (ww0 - ww1 * wsx) / 2
                page.insert_text(fitz.Point(wx, y), wt, fontsize=size, fontname=name, fontfile=ffile,
                                 color=col, morph=(fitz.Point(wx, y), fitz.Matrix(wsx, 1)))
                k = m + 1
            continue
        if 2 < len(txt) <= 8 and ' ' not in txt and w1 > 0 and w0 > 0 and not (0.9 <= w0 / w1 <= 1.12) \
           and not any(k in txt for k in FIXW):
            # qisqa formula bo'lagi kengligi juda farq qiladi: har bir belgi o'z asl joyida (bo'shliq paydo bo'lmasin)
            seg = ch[i0:i1 + 1]
            for k, c in enumerate(seg):
                cw0 = (seg[k + 1]['origin'][0] if k + 1 < len(seg) else (ch[i1 + 1]['origin'][0] if i1 + 1 < len(ch) else c['bbox'][2])) - c['origin'][0]
                cw1 = f.text_length(c['c'], fontsize=size)
                csx = min(1.1, max(0.9, cw0 / cw1)) if cw1 > 0 and cw0 > 0 else 1.0
                cx = c['origin'][0] + (cw0 - cw1 * csx) / 2
                page.insert_text(fitz.Point(cx, y), c['c'], fontsize=size, fontname=name, fontfile=ffile,
                                 color=col, morph=(fitz.Point(cx, y), fitz.Matrix(csx, 1)))
            continue
        if any(k in txt for k in FIXW):
            for k, v in FIXW.items(): txt = txt.replace(k, v)
            w1 = f.text_length(txt, fontsize=size); sx = min(1.0, max(0.9, w0 / w1)) if w1 > 0 else 1.0
        page.insert_text(fitz.Point(x0, y), txt, fontsize=size, fontname=name, fontfile=ffile,
                         color=col, morph=(fitz.Point(x0, y), fitz.Matrix(sx, 1)))
    return len(spans), len(keep)


def run(src, dst, pages, stripped=None):
    d = fitz.open(src); d.select(pages)
    t = None
    if stripped: t = fitz.open(stripped); t.select(pages)
    for k, p in enumerate(d):
        log = []
        n, m = convert(p, log, t[k] if t else None)
        print(pages[k], n, m, [x for _, x in log][:6], flush=True)
    (t or d).save(dst, garbage=4, deflate=True)


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')], sys.argv[4] if len(sys.argv) > 4 else None)
