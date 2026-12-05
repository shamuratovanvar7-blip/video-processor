# Organik kimyo kitobi uslubidagi chizish yordamchilari (Latin Modern ~ CMU Serif)
import fitz, re
K = '/home/user/video-processor/kitob/'
FD = K + 'fonts/'
FR, FB, FI = FD + 'CMUSerif-Roman.ttf', FD + 'CMUSerif-Bold.ttf', FD + 'CMUSerif-Italic.ttf'
FONT = {'r': fitz.Font(fontfile=FR), 'b': fitz.Font(fontfile=FB), 'i': fitz.Font(fontfile=FI)}
FNAME = {'r': 'cmur', 'b': 'cmub', 'i': 'cmui'}
FFILE = {'r': FR, 'b': FB, 'i': FI}
TEAL = (0.0824, 0.6275, 0.6392)      # ramka
TEALT = (0x13 / 255, 0x8f / 255, 0x94 / 255)  # sarlavha matni
BAND = (0.7059, 0.9098, 0.9098)      # bo'lim sarlavhasi foni
TAGF = (0.8667, 0.9451, 0.9490)      # yorliq foni
YEL = (1, 1, 0.4)
MAROON = (0.4823, 0.051, 0.1647)
NAVY = (0.106, 0.165, 0.42)
GRAY = (0x8e / 255,) * 3
ORANGE = (0.93, 0.55, 0.05)
FX0, FX1 = 51.024, 544.259           # karta ramkasi chegaralari
TX0, TX1 = 65.5, 529.8               # matn chegaralari
BODY = 11.18                         # LMRoman12 11.46pt ga teng kenglik
TITLE = 12.19
BANDSZ = 20.87
SMALL = 10.96

CSS = """
@font-face {font-family: cm; src: url(CMUSerif-Roman.ttf);}
@font-face {font-family: cm; src: url(CMUSerif-Bold.ttf); font-weight: bold;}
@font-face {font-family: cm; src: url(CMUSerif-Italic.ttf); font-style: italic;}
* {font-family: cm; font-size: %.2fpt; line-height: %.2f; margin:0; padding:0;}
b {font-weight: bold;}
.t {color: #138f94; font-weight: bold;}
.g {color: #8e8e8e;}
.hl {background-color: #ffff66;}
p {text-align: %s; margin:0; padding:0;}
"""
ARCH = fitz.Archive(FD)


def html(page, rect, h, size=BODY, lh=1.199, align='justify', color=None, indent=0):
    css = CSS % (size, lh, align)
    if indent: css += ' p {text-indent: %.2fpt;}' % indent
    if color: css += ' * {color:%s;}' % color
    r = page.insert_htmlbox(rect, '<p>' + h + '</p>', css=css, archive=ARCH, scale_low=0.8)
    return r


_OFF = {}
def para(page, y, h, x0=TX0, x1=TX1, bullet=True, size=BODY, align='justify', lh=1.199, color=None):
    """Xatboshi: birinchi qator tayanch chizig'i y da. bullet=True bo'lsa uchburchak belgisi bilan.
    Qaytaradi: oxirgi qator tayanch chizig'i."""
    key = (size, lh)
    if key not in _OFF:
        t = fitz.open(); tp = t.new_page()
        html(tp, fitz.Rect(0, 100, 400, 300), 'Xy', size=size, lh=lh)
        sp = tp.get_text('dict')['blocks'][0]['lines'][0]['spans'][0]
        _OFF[key] = (sp['origin'][1] - 100, sp['origin'][0])
    dy, dx = _OFF[key]
    if bullet: tri(page, x0, y)
    r = fitz.Rect(x0 - dx, y - dy, x1 + 1, y - dy + 400)
    html(page, r, h, size=size, lh=lh, align=align, color=color, indent=(8.2 if bullet else 0))
    # oxirgi qatorni aniqlash
    last = y
    for b in page.get_text('dict', clip=fitz.Rect(x0 - 2, y - 9, x1 + 2, y + 300))['blocks']:
        for l in b.get('lines', []):
            last = max(last, l['spans'][0]['origin'][1])
    return last


def rrect(page, r, rad, fill=None, color=None, width=0, dashes=None):
    sh = page.new_shape()
    if rad: sh.draw_rect(r, radius=min(0.5, rad / min(r.width, r.height)))
    else: sh.draw_rect(r)
    sh.finish(fill=fill, color=color, width=width, dashes=dashes)
    sh.commit()


def white(page, r, fill=(1, 1, 1)):
    sh = page.new_shape(); sh.draw_rect(r); sh.finish(fill=fill, color=None); sh.commit()


def card(page, y0, y1, open_top=False, open_bot=False, x0=FX0, x1=FX1):
    """Kitob kartasi: to'q-moviy to'ldirilgan yumaloq to'rtburchak + ichi oq (0.7 qalinlik)."""
    R = 9.66
    for inset, fill in ((0, TEAL), (0.7, (1, 1, 1))):
        a, b = x0 + inset, x1 - inset
        t = y0 + inset - (30 if open_top else 0)
        u = y1 - inset + (30 if open_bot else 0)
        sh = page.new_shape()
        r = R - inset
        sh.draw_rect(fitz.Rect(a, t, b, u), radius=min(0.5, r / min(b - a, u - t)))
        sh.finish(fill=fill, color=None)
        sh.commit()


def tlen(s, f='r', size=BODY):
    return FONT[f].text_length(s, fontsize=size)


def text(page, x, y, s, f='r', size=BODY, color=(0, 0, 0)):
    page.insert_text(fitz.Point(x, y), s, fontname=FNAME[f], fontfile=FFILE[f], fontsize=size, color=color)
    return x + tlen(s, f, size)


def badge(page, y, num):
    """Karta sarlavhasidagi raqamli to'q-qizil doira (yuqori chegarasi y)."""
    c = fitz.Point(74.95, y + 9.45)
    sh = page.new_shape(); sh.draw_circle(c, 9.45); sh.finish(fill=MAROON, color=None); sh.commit()
    s = str(num); w = tlen(s, 'b', 10.96)
    text(page, c.x - w / 2, y + 13.3, s, 'b', 10.96, (1, 1, 1))


def pill(page, y, num, title, size=TITLE, h=20.2):
    """Sariq kapsula sarlavha + raqam doirasi; y = kapsulaning yuqori chegarasi."""
    w = rich_len(title, 'b', size)
    rrect(page, fitz.Rect(73.2, y, 97.1 + w + 12, y + h), h / 2, fill=YEL)
    c = fitz.Point(74.95, y + h / 2); R = min(9.45, h / 2 + 0.3)
    sh = page.new_shape(); sh.draw_circle(c, R); sh.finish(fill=MAROON, color=None); sh.commit()
    s = str(num); w2 = tlen(s, 'b', 10.96)
    text(page, c.x - w2 / 2, c.y + 3.85, s, 'b', 10.96, (1, 1, 1))
    rich(page, 97.1, y + h / 2 + 4.3, title, 'b', size)


def band(page, y, title, sub=None, x0=FX0, x1=FX1):
    """Bo'lim sarlavhasi (2.x-§ ...): och moviy yumaloq tasma, y = yuqori chegara. Qaytaradi: pastki y."""
    h = 38.8
    rrect(page, fitz.Rect(x0, y, x1, y + h), 9.66, fill=BAND)
    w = tlen(title, 'b', BANDSZ)
    text(page, (x0 + x1) / 2 - w / 2, y + 26.5, title, 'b', BANDSZ)
    yb = y + h
    if sub:
        w = tlen(sub, 'i', 10.96)
        text(page, (x0 + x1) / 2 - w / 2, yb + 11.5, sub, 'i', 10.96, GRAY)
        yb += 15
    return yb


def tri(page, x, y):
    """Ro'yxat belgisi (to'q ko'k uchburchak); y = matn tayanch chizig'i."""
    sh = page.new_shape()
    sh.draw_polyline([fitz.Point(x, y - 7.7), fitz.Point(x + 6.3, y - 3.85), fitz.Point(x, y)])
    sh.finish(fill=NAVY, color=None, closePath=True); sh.commit()


# --- kimyoviy formulalar: "CH_3Cl", "C_nH_{2n+2}", "^{3}" ---
TOK = re.compile(r'_\{([^}]*)\}|_(\S?[0-9a-z])|\^\{([^}]*)\}|\^(\S)|([^_^]+)')


def _parts(s):
    out = []
    for m in TOK.finditer(s):
        if m.group(1) is not None: out.append(('sub', m.group(1)))
        elif m.group(2) is not None: out.append(('sub', m.group(2)))
        elif m.group(3) is not None: out.append(('sup', m.group(3)))
        elif m.group(4) is not None: out.append(('sup', m.group(4)))
        else: out.append(('n', m.group(5)))
    return out


def _seg_font(seg, f):
    # n, m, k harflari kursiv
    return f


def rich_len(s, f='r', size=BODY):
    s = s.replace('[', '').replace(']', '')
    w = 0
    for k, t in _parts(s):
        sz = size if k == 'n' else size * 0.8
        for ch in _chunks(t):
            w += tlen(ch[0], 'i' if ch[1] else f, sz)
    return w


def _chunks(t):
    # o'zgaruvchilar (yakka n,m,k) kursiv
    res = []
    for m in re.finditer(r'(?<![A-Za-z])([nmk])(?![a-z])|([^nmk]+|[nmk])', t):
        if m.group(1): res.append((m.group(1), True))
        else: res.append((m.group(2), False))
    return res


def rich(page, x, y, s, f='r', size=BODY, color=(0, 0, 0)):
    if '[' in s:
        pre, rest = s.split('[', 1); mid, post = rest.split(']', 1)
        xa = x + rich_len(pre, f, size); xb = xa + rich_len(mid, f, size)
        rrect(page, fitz.Rect(xa - 1.2, y - 10.2, xb + 1.2, y + 4.3), 0, fill=YEL, color=(0.35, 0.3, 0.0), width=0.5, dashes='[1 1] 0')
        s = pre + mid + post
    for k, t in _parts(s):
        sz = size if k == 'n' else size * 0.8
        dy = 2.2 * size / 11.46 if k == 'sub' else (-4.6 * size / 11.46 if k == 'sup' else 0)
        for ch, it in _chunks(t):
            x = text(page, x, y + dy, ch, 'i' if it else f, sz, color)
    return x


def arrow(page, x0, x1, y, cond=None, color=(0, 0, 0)):
    sh = page.new_shape()
    sh.draw_line(fitz.Point(x0, y), fitz.Point(x1 - 1, y))
    sh.finish(color=color, width=0.45); sh.commit()
    sh = page.new_shape()
    sh.draw_polyline([fitz.Point(x1 - 4.2, y - 2.6), fitz.Point(x1, y), fitz.Point(x1 - 4.2, y + 2.6)])
    sh.finish(color=color, width=0.45); sh.commit()
    if cond:
        w = rich_len(cond, 'r', 9.96)
        rich(page, (x0 + x1) / 2 - w / 2, y - 6.0, cond, 'r', 9.96, TEALT)


def tag(page, x1, y, s, size=10.96):
    """O'ngdagi yorliq (masalan, 'umumiy'): x1 = o'ng chegara, y = tayanch chiziq."""
    w = rich_len(s, 'b', size)
    r = fitz.Rect(x1 - w - 7, y - 11.0, x1, y + 4.6)
    rrect(page, r, 3.5, fill=TAGF, color=TEAL, width=0.4, dashes='[2.99 2.99] 0')
    rich(page, r.x0 + 3.5, y, s, 'b', size)


def equation(page, y, items, tagtxt=None, x0=TX0, x1=TX1, gap=9, size=BODY):
    """items: ('CH_4','metan') | '+' | ('->','hν') ; y = formulalar tayanch chizig'i.
    Ostidagi kulrang izohlar y+12.6 da."""
    ws = []
    for it in items:
        if it == '+': ws.append(tlen('+', 'r', size))
        elif isinstance(it, tuple) and it[0] == '->':
            ws.append(max(30, rich_len(it[1] or '', 'r', 9.96) + 8))
        else:
            ws.append(max(rich_len(it[0], 'r', size), tlen(it[1] or '', 'r', 10.96)))
    tot = sum(ws) + gap * (len(ws) - 1)
    right = x1 - (rich_len(tagtxt, 'b', 10.96) + 14 if tagtxt else 0)
    x = max(x0, (x0 + right) / 2 - tot / 2)
    for it, w in zip(items, ws):
        if it == '+': text(page, x, y, '+', 'r', size)
        elif isinstance(it, tuple) and it[0] == '->': arrow(page, x, x + w, y - 3.4, it[1])
        else:
            fw = rich_len(it[0], 'r', size)
            rich(page, x + (w - fw) / 2, y, it[0], 'r', size)
            if it[1]:
                lw = tlen(it[1], 'r', 10.96)
                text(page, x + (w - lw) / 2, y + 14.6, it[1], 'r', 10.96, GRAY)
        x += w + gap
    if tagtxt: tag(page, x1 - 0.2, y, tagtxt)


def sides(page, y0, y1):
    """Karta ichidagi blok uchun chap/o'ng ramka chiziqlari."""
    for x in (FX0, FX1 - 0.7):
        white(page, fitz.Rect(x, y0, x + 0.7, y1), fill=TEAL)


def table(page, y, cols, rows, widths, x0=TX0, x1=TX1, size=BODY, rowh=None, head=True, align=None):
    """Kitobdagi jadval uslubi: sarlavha qatori och moviy, ichki chiziqlar uzuq-uzuq.
    cols: sarlavhalar, rows: [[str]] (\n bilan qator bo'linishi), widths: nisbiy kengliklar.
    Qaytaradi: pastki y."""
    W = x1 - x0; ws = [W * w / sum(widths) for w in widths]
    xs = [x0]
    for w in ws: xs.append(xs[-1] + w)
    lh = 13.4
    allrows = ([cols] if head else []) + rows
    hs = [max(len(c.split('\n')) for c in r) * lh + 4.6 for r in allrows]
    ytot = y + sum(hs)
    if head: white(page, fitz.Rect(x0, y, x1, y + hs[0]), fill=BAND)
    yy = y
    for ri, r in enumerate(allrows):
        for ci, c in enumerate(r):
            lines = c.split('\n')
            for li, ln in enumerate(lines):
                f = 'b' if (head and ri == 0) else 'r'
                w = rich_len(ln, f, size)
                a = (align or ['c'] * len(r))[ci] if not (head and ri == 0) else 'c'
                xx = xs[ci] + 8 if a == 'l' else xs[ci] + (ws[ci] - w) / 2
                rich(page, xx, yy + 12.0 + li * lh, ln, f, size)
        yy += hs[ri]
        if ri < len(allrows) - 1:
            sh = page.new_shape(); sh.draw_line(fitz.Point(x0, yy), fitz.Point(x1, yy))
            sh.finish(color=TEAL, width=0.4, dashes='[2 2] 0'); sh.commit()
    for x in xs[1:-1]:
        sh = page.new_shape(); sh.draw_line(fitz.Point(x, y), fitz.Point(x, ytot))
        sh.finish(color=TEAL, width=0.4, dashes='[2 2] 0'); sh.commit()
    sh = page.new_shape(); sh.draw_rect(fitz.Rect(x0, y, x1, ytot)); sh.finish(color=TEAL, width=0.4); sh.commit()
    return ytot
