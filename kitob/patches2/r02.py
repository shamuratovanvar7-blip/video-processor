"""Part 2, proofreading group 2: printed pages 167-182 (page index = printed page - 143)."""
import pymupdf

R12, B12, I12 = 'lmroman12-regular.otf', 'lmroman12-bold.otf', 'lmroman12-italic.otf'
R10, B10 = 'lmroman10-regular.otf', 'lmroman10-bold.otf'
MATH = '/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf'
MN = '\U0001D45B'          # math italic n

BLACK = (0, 0, 0)
WHITE = (1, 1, 1)
GRAY = (0x8e / 255,) * 3
TEAL12 = (0x13 / 255, 0x8f / 255, 0x94 / 255)
TEAL10 = (0x15 / 255, 0xa0 / 255, 0xa3 / 255)
CYAN = (0, 0.8, 1)
NAVY = (0.106, 0.165, 0.42)
TEALBOX = (0.812, 0.937, 0.937)
PURPLE = (0.91, 0.851, 0.945)
YELLOW = (1, 1, 0.4)
FRAMEDASH = '[3.01 2.007] 0'


def apply(doc, L):
    fonts = {}

    def path(f):
        return MATH if f == 'math' else L.FILES[f]

    def width(s, f, size):
        if f not in fonts:
            fonts[f] = pymupdf.Font(fontfile=path(f))
        return fonts[f].text_length(s, size)

    def put(page, x, y, s, f=R12, size=11.5, color=BLACK):
        name = 'R02' + f.replace('.otf', '').replace('-', '')
        page.insert_text((x, y), s, fontname=name, fontfile=path(f), fontsize=size,
                         color=color, overlay=True)
        return x + width(s, f, size)

    def pixel(page, x, y):
        pm = page.get_pixmap(dpi=288, clip=pymupdf.Rect(x, y, x + 0.5, y + 0.5))
        return tuple(c / 255 for c in pm.pixel(0, 0)[:3])

    def fill(page, rect, color=WHITE):
        L.cover(page, rect, color)

    # ---- rich text: a "word" is a list of pieces (text, font, color, dy, size) ----
    def wwidth(word):
        return sum(width(p[0], p[1], p[4]) for p in word)

    def line(page, x, y, words, right=None, space=3.8):
        if right is not None and len(words) > 1:
            space = (right - x - sum(wwidth(w) for w in words)) / (len(words) - 1)
        for i, w in enumerate(words):
            for s, f, col, dy, size in w:
                x = put(page, x, y + dy, s, f, size, col)
            if i < len(words) - 1:
                x += space
        return x

    def words(text, f=R12, color=BLACK, size=11.5):
        return [[(t, f, color, 0, size)] for t in text.split()]

    def glue(*ws):
        out = []
        for w in ws:
            out += w
        return out

    def P(s, f=R12, color=BLACK, dy=0, size=11.5):
        return [(s, f, color, dy, size)]

    # ---- 1) "R(superscript minus)Hal" -> normal single bond  (findings 2,3,15,17,25) ----
    def bond(pno, x0, x1, supbase, off=1.2):
        page = doc[pno]
        bg = pixel(page, x0 + 0.8, supbase - 0.6)
        fill(page, (x0 - 0.2, supbase - 5.4, x1 + 0.3, supbase - 1.2), bg)
        put(page, x0 + off, supbase + 4.34, '–', R12, 12)

    for pno, x0, x1, base in [
            (24, 255.1, 260.5, 733.19),
            (25, 302.0, 307.4, 115.04), (25, 253.3, 258.7, 179.65), (25, 267.2, 272.6, 254.18),
            (31, 192.4, 197.8, 174.88), (31, 412.3, 417.5, 174.88),
            (32, 178.0, 183.5, 79.19), (32, 384.6, 389.9, 79.19),
            (32, 186.7, 192.1, 123.45), (32, 397.2, 402.4, 123.45),
            (36, 189.1, 194.5, 446.57)]:
        # before a highlighted product group there is less room, so sit a little further left
        bond(pno, x0, x1, base, 0.2 if x0 in (412.3, 384.6, 397.2) else 1.2)

    # ---- p167, finding 1: coefficient 2 before o-cresol and sodium o-cresolate ----
    L.move(doc, 24, (140, 70, 287.5, 160), -5, 0, bg=WHITE)
    page = doc[24]
    put(page, 137.0, 119.76, '2', R12, 12)
    put(page, 286.6, 119.76, '2', R12, 12)

    # ---- p168, finding 4: general bromination equation ----
    page = doc[25]
    fill(page, (140, 395.5, 484, 429))
    Y = 410.06

    def box(page, x0, x1, color, y0=399.3, y1=414.6):
        r = pymupdf.Rect(x0, y0, x1, y1)
        page.draw_rect(r, color=None, fill=color, width=0, radius=3.5 / min(r.width, r.height), overlay=True)

    def ybox(page, x0, x1, y0=399.8, y1=413.0):
        r = pymupdf.Rect(x0, y0, x1, y1)
        page.draw_rect(r, color=(0.7, 0, 0), fill=YELLOW, width=0.9, dashes='[0.9 2] 0',
                       radius=3.5 / min(r.width, r.height), overlay=True)

    nsub = width(MN, 'math', 8.5)

    def tail(page, x):                                  # ")_n-OH"
        x = put(page, x, Y, ')', R12, 12)
        x = put(page, x, Y + 2.0, MN, 'math', 8.5)
        x = put(page, x + 0.5, Y, '–OH', R12, 12)
        return x

    taillen = width(')', R12, 12) + nsub + 0.5 + width('–OH', R12, 12)
    # reactant phenol
    x = 138.0
    a = width('Ar(', R12, 12)
    hw = width('H', R12, 12)
    box(page, x - 2.5, x + a + 1.0, TEALBOX)
    put(page, x, Y, 'Ar(', R12, 12)
    hx = x + a + 3.0
    ybox(page, hx - 1.6, hx + hw + 1.6)
    put(page, hx, Y, 'H', R12, 12)
    tx = hx + hw + 3.2
    box(page, tx - 1.0, tx + taillen + 2.5, TEALBOX)
    end = tail(page, tx)
    put(page, (x + end) / 2 - width('fenol', R10, 11) / 2, 425.33, 'fenol', R10, 11, GRAY)
    x = put(page, end + 6.5, Y, '+', R12, 11.5) + 10
    # n Br2
    s = x
    w = width(MN, 'math', 12) + 1.5 + width('Br', R12, 12) + width('2', R10, 10.8)
    box(page, s - 3, s + w + 3, PURPLE)
    x = put(page, s, Y, MN, 'math', 12) + 1.5
    x = put(page, x, Y, 'Br', R12, 12)
    x = put(page, x, Y + 1.8, '2', R10, 10.8)
    put(page, s + w / 2 - width('brom suvi', R10, 11) / 2, 424.88, 'brom suvi', R10, 11, GRAY)
    ax = max(x + 8, s + w / 2 + width('brom suvi', R10, 11) / 2 - 2)
    put(page, ax, 407.1, '→', 'math', 12)
    x = ax + width('→', 'math', 12) + 6
    # product
    s = x
    x = put(page, x, Y, 'Ar(', R12, 11.5) + 2.2
    bw = width('Br', R12, 12)
    ybox(page, x - 1.4, x + bw + 1.4)
    x = put(page, x, Y, 'Br', R12, 12) + 2.2
    x = tail(page, x)
    put(page, (s + x) / 2 - width('bromfenol', R10, 11) / 2, 424.88, 'bromfenol', R10, 11, GRAY)
    x = put(page, x + 6, Y, '+', R12, 11.5) + 17
    # n HBr
    s = x
    x = put(page, x, Y, MN, 'math', 12) + 1.8
    x = put(page, x, Y, 'H', R12, 11.5) + 1.8
    ybox(page, x - 1.4, x + bw + 1.4)
    x = put(page, x, Y, 'Br', R12, 12)
    put(page, (s + x) / 2 - width('vodorod bromid', R10, 11) / 2, 424.88, 'vodorod bromid', R10, 11, GRAY)

    # ---- p170, findings 5 and 6 ----
    page = doc[27]
    put(page, 278.0, 452.17, '(fenolda)')
    fill(page, (389, 441.5, 534, 456))
    put(page, 391.0, 452.17, 'fenollar (tusi har xil)')
    fill(page, (389, 515.5, 534, 530))
    put(page, 391.0, 526.24, 'fenolning spirtdan farqi')

    # ---- p171, findings 7, 8, 9 ----
    page = doc[28]
    fill(page, (58.5, 161.6, 192.6, 234.7))
    fill(page, (193.8, 161.6, 524.0, 234.7))
    put(page, 78.8, 172.47, 'fenol')
    put(page, 214.1, 172.47, 'fenolformaldegid smolalar (bakelit), kapron, dori vositalari')
    put(page, 214.1, 185.92, '(aspirin), bo‘yoqlar, gerbitsidlar, antiseptik; 3–5 % li eritmasi')
    put(page, 214.1, 199.37, '(karbol suvi) — dezinfeksiya (zaharli, mikroblarni o‘ldiradi)')
    fill(page, (57.55, 190.6, 58.8, 191.8))                      # ends of the old row rule
    fill(page, (523.9, 190.6, 524.8, 191.8))
    page.draw_line((57.6, 204.6), (524.6, 204.6), color=CYAN, width=0.4, dashes='[2 2.03] 0')
    put(page, 78.8, 216.58, 'fenoldan olingan')
    put(page, 78.8, 230.03, 'moddalar')
    put(page, 214.1, 216.58, 'fenolftalein — laboratoriyada indikator, tibbiyotda ichni')
    put(page, 214.1, 230.03, 'yumshatuvchi')
    fill(page, (331.0, 268.2, 365.5, 281.0))
    put(page, 331.8, 277.9, 'katexu')
    fill(page, (321.0, 519.8, 430, 535.0))
    x = put(page, 322.7, 529.55, 'Ar–R–OH', B12, 11.5, TEAL12)
    put(page, x, 529.55, '.')

    # ---- p172, finding 10: phenyl groups are on the carbinol carbon ----
    page = doc[29]
    fill(page, (79.0, 184.5, 541, 199.6))
    fill(page, (69.5, 199.6, 541, 213.5))
    bt = lambda s: words(s, B12, TEAL12)

    def chem(*parts):
        out = []
        for s, sub in parts:
            out.append((s, R10, BLACK, 1.8, 10.4) if sub else (s, R12, BLACK, 0, 11.5))
        return out

    l1 = (words('–OH li uglerodga bog‘langan') + bt('fenil guruhlar soniga') + words('ko‘ra:')
          + bt('benzgidrol') + words('(difenilmetanol)'))
    line(page, 80.0, 195.56, l1)
    l2 = ([chem(('(C', 0), ('6', 1), ('H', 0), ('5', 1), (')', 0), ('2', 1), ('CH–OH', 0))]
          + words('— ikkilamchi;') + bt('trifenilkarbinol')
          + [chem(('(C', 0), ('6', 1), ('H', 0), ('5', 1), (')', 0), ('3', 1), ('C–OH', 0))]
          + words('— uchlamchi.'))
    line(page, 71.8, 209.01, l2)

    # ---- p172, finding 11: p-methylbenzyl alcohol card fits its frame ----
    fill(page, (381.5, 321.35, 496, 436.0))
    r = pymupdf.Rect(383.4, 326.7, 494.4, 431.6)
    page.draw_rect(r, color=CYAN, fill=None, width=0.6, dashes=FRAMEDASH, radius=8.5 / r.height)
    cx = 438.9

    def centred(s, y, f, size=11):
        put(page, cx - width(s, f, size) / 2, y, s, f, size)

    centred('p-metilbenzil', 337.8, B10)
    centred('spirti', 351.2, B10)

    def group(sub, y, post=''):
        w = width('CH', R10, 11) + width(sub, R10, 9.9) + width(post, R10, 11)
        x = cx - w / 2
        x = put(page, x, y, 'CH', R10, 11)
        x = put(page, x, y + 1.65, sub, R10, 9.9)
        if post:
            put(page, x, y, post, R10, 11)

    group('2', 362.6, 'OH')
    R, cy = 20.5, 391.2
    s = 0.8660254 * R
    pts = [(cx, cy - R), (cx + s, cy - R / 2), (cx + s, cy + R / 2), (cx, cy + R),
           (cx - s, cy + R / 2), (cx - s, cy - R / 2)]
    page.draw_polyline(pts + [pts[0], pts[1]], color=NAVY, width=0.9, closePath=False, lineJoin=0)
    page.draw_circle((cx, cy), R * 0.625, color=NAVY, width=0.9)
    page.draw_line((cx, cy - R - 5.2), (cx, cy - R), color=BLACK, width=0.7)
    page.draw_line((cx, cy + R), (cx, cy + R + 6), color=BLACK, width=0.7)
    group('3', 426.6)

    # ---- p173, findings 12, 13, 14 ----
    page = doc[30]
    fill(page, (222.6, 610.2, 320, 622.6))
    put(page, 223.4, 619.12, '(aromatik emas)')
    fill(page, (348.5, 561.0, 515, 588.0))
    put(page, 350.4, 571.25, 'halqada reaksiya deyarli')
    put(page, 350.4, 584.70, 'kechmaydi')

    def badge(page, x, y, x1, new, centre):
        bg = pixel(page, x - 0.9, y - 4)
        fill(page, (x - 0.3, y - 8.5, x1 + 0.3, y + 0.5), bg)
        put(page, centre - width(new, B10, 11) / 2, y, new, B10, 11, WHITE)

    badge(page, 60.82, 668.39, 73.5, '14', 67.16)

    # ---- p174, finding 16 (empty frame remnant) + 14 (band number) ----
    page = doc[31]
    fill(page, (45, 483.0, 566, 502.0))
    L.move(doc, 31, (45, 503.5, 566, 747), 0, -15, bg=WHITE)
    page = doc[31]
    badge(page, 74.99, 514.85, 87.68, '15', 81.34)

    # ---- p175, findings 18, 19, 20 ----
    page = doc[32]
    fill(page, (249.6, 80.2, 255.6, 86.8))                       # stray purple dot
    fill(page, (535.8, 600.8, 541.5, 636.4))                     # stray solid rule
    page.draw_line((539.1, 601.0), (539.1, 636.4), color=CYAN, width=0.6, dashes=FRAMEDASH)
    bg = pixel(page, 59.0, 658)
    fill(page, (59.6, 654.3, 72.6, 665.2), bg)
    put(page, 60.14, 662.57, '6)', B10, 10.995)

    # ---- p176, finding 21 ----
    page = doc[33]
    fill(page, (70.0, 243.6, 541, 256.8))
    l = (words('guruh) tutgan organik moddalar; ular') + bt('aldegidlar') + words('va')
         + [glue(P('ketonlar', B12, TEAL12), P('ga'))] + words('bo‘linadi. Karbonil guruh'))
    line(page, 71.8, 253.03, l, right=539.2)

    # ---- p177, finding 22 ----
    page = doc[34]
    fill(page, (64.8, 484.0, 536, 497.4))
    w10 = lambda s: words(s, R10, BLACK, 10.95)
    b10 = lambda s: words(s, B10, TEAL10, 10.95)
    l = (b10('Aldegidlarda uglerod zanjiri') + w10('va') + b10('sinflararo')
         + w10('(ketonlar bilan va b.) izomeriyasi bo‘ladi.'))
    line(page, 65.8, 493.62, l, space=3.65)

    # ---- p179, findings 23, 24 ----
    page = doc[36]
    fill(page, (56.0, 558.4, 320, 570.8))
    l = ([glue(P('qoidasi', B10, TEAL10, 0, 10.95), P(':', R10, BLACK, 0, 10.95))]
         + [glue(P('etin', B10, TEAL10, 0, 10.95), P('dan', R10, BLACK, 0, 10.95))]
         + w10('faqat') + b10('aldegid') + w10('olinadi.'))
    line(page, 57.6, 567.35, l, space=3.7)
    fill(page, (155.0, 538.6, 178.0, 544.0))                     # clipped glyph above Hg2+

    # ---- p180, finding 26: finish the sentence, shift the rest of the box down ----
    L.move(doc, 37, (50, 370.0, 562, 749), 0, 13.6, bg=WHITE)
    page = doc[37]
    for x in (57.2, 553.8):
        page.draw_line((x, 369.6), (x, 384.0), color=CYAN, width=0.6, dashes=FRAMEDASH)
    line(page, 71.7, 378.56, w10('so‘ng misollar beriladi.'), space=3.65)

    # ---- p181, findings 27, 28, 29 ----
    L.move(doc, 38, (95, 68, 448.6, 108), -14, 0, bg=WHITE)
    page = doc[38]
    fill(page, (434.8, 72.5, 473.4, 108))
    fill(page, (468.0, 95.5, 475.5, 108))
    fill(page, (472.0, 77.0, 526.5, 95.5))                      # redraw the "umumiy" tag cleanly
    tag = pymupdf.Rect(473.7, 78.4, 524.8, 94.1)
    page.draw_rect(tag, color=CYAN, fill=(0.867, 0.945, 0.949), width=0.6,
                   dashes='[2.007 1.505] 0', radius=3.5 / tag.height, overlay=True)
    put(page, 476.7, 88.95, 'umumiy', B10, 11)
    x = put(page, 436.4, 88.94, 'H', R12, 11.5)
    x = put(page, x, 90.74, '2', R10, 10.4)
    x = put(page, x + 0.5, 88.94, 'O', R12, 11.5)
    put(page, (436.4 + x) / 2 - width('suv', R10, 11) / 2, 103.76, 'suv', R10, 11, GRAY)
    fill(page, (213.0, 650.0, 420, 662.5))
    put(page, 214.1, 659.17, 'bo‘yoqlar; zaharli!')

    # ---- p182, findings 30, 31: one heading only ----
    page = doc[39]
    bg = pixel(page, 90, 345)
    fill(page, (100, 326.8, 512, 361.5), bg)
    a, b, gap = '13.6-§', 'Ketonlar', 8.2
    x = 305.5 - (width(a, B12, 21.99) + gap + width(b, B12, 21.99)) / 2
    x = put(page, x, 350.2, a, B12, 21.99) + gap
    put(page, x, 350.2, b, B12, 21.99)

    # ---- p182, finding 32: restore the top border of box 12 ----
    fill(page, (55.5, 530.2, 67.0, 541.0))
    fill(page, (544.0, 530.2, 555.5, 541.0))
    k = 0.5523
    x0, x1, yt, rad = 57.2, 553.8, 532.6, 8.5
    sh = page.new_shape()
    sh.draw_bezier((x0, yt + rad), (x0, yt + rad - k * rad), (x0 + rad - k * rad, yt), (x0 + rad, yt))
    sh.draw_line((x0 + rad, yt), (x1 - rad, yt))
    sh.draw_bezier((x1 - rad, yt), (x1 - rad + k * rad, yt), (x1, yt + rad - k * rad), (x1, yt + rad))
    sh.finish(color=CYAN, width=0.6, dashes=FRAMEDASH, closePath=False)
    sh.commit()
