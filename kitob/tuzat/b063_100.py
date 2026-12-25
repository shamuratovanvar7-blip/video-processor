"""Xatolar ro'yxati, birlashtirilgan kitobning 63–100-betlari (31–57-bandlar).

Ustidan bo'yab qayta yoziladi (redaction yo'q); bloklar asl nusxadan vektor holida ko'chiriladi.
"""
import pymupdf

from lib import L, LB, T, TB, BLACK, TEAL, GREY, NAVY, WHITE, rgb, put, bullet

CYAN, YELLOW, RED = rgb(0, 204, 255), rgb(255, 255, 102), rgb(123, 13, 42)
CALL, HEAD = rgb(221, 241, 242), rgb(180, 231, 232)
M = pymupdf.Font(fontfile='/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf')
SUB = 0.72                                              # indeks o'lchami


def fill(bk, n, rect, color=WHITE, radius=None):
    bk.cover(n, rect, color, radius)


def centre(pg, cx, base, s, font, size, color=BLACK):
    put(pg, cx - font.text_length(s, size) / 2, base, s, font, size, color)


def words(parts, size):
    """parts: (matn, shrift, rang). '_2' — quyi, '^2' — yuqori indeks. So'z = bo'laklar ro'yxati."""
    out, cur = [], []
    for s, font, color in parts:
        for i, w in enumerate(s.split(' ')):
            if i and cur:
                out.append(cur)
                cur = []
            j = 0
            while j < len(w):
                if w[j] == '_':
                    cur.append((w[j + 1], font, color, size * SUB, size * .16))
                    j += 2
                    continue
                if w[j] == '^':
                    cur.append((w[j + 1], font, color, size * SUB, -size * .38))
                    j += 2
                    continue
                k = min(i for i in (w.find('_', j), w.find('^', j), len(w)) if i >= 0)
                cur.append((w[j:k], font, color, size, 0))
                j = k
    if cur:
        out.append(cur)
    return out


def width(word):
    return sum(f.text_length(s, z) for s, f, c, z, d in word)


def para(pg, parts, size, xs, x1, bases, justify=True):
    """Matnni bases qatorlariga joylaydi (xs: har qator chap chegarasi); sig'masa xato."""
    ws = words(parts, size)
    space = size * .25
    rows, row = [], []
    for w in ws:
        x0 = xs[min(len(rows), len(xs) - 1)]
        if row and x0 + sum(map(width, row + [w])) + space * len(row) > x1 + .5:
            rows.append(row)
            row = []
        row.append(w)
    rows.append(row)
    assert len(rows) <= len(bases), (len(rows), ''.join(s for s, *_ in parts))
    for i, row in enumerate(rows):
        x = xs[min(i, len(xs) - 1)]
        gap = space
        if justify and i < len(rows) - 1 and len(row) > 1:
            gap = (x1 - x - sum(map(width, row))) / (len(row) - 1)
        for w in row:
            for s, f, c, z, d in w:
                put(pg, x, bases[i] + d, s, f, z, c)
                x += f.text_length(s, z)
            x += gap


def dashed(pg, p, q, w=.6):
    pg.draw_line(p, q, color=CYAN, width=w, dashes='[3 2] 0')


def single_box(bk, n):
    """67, 70: "H–OH" / "H–Br" atrofidagi qo'shaloq ramka -> bitta."""
    for r in ((193, 205.3, 401, 210.3), (193, 205.3, 202, 263), (392, 205.3, 401, 263), (193, 257.2, 401, 263)):
        fill(bk, n, r)
    bk.page(n).draw_rect((197.2, 206.6, 397, 259.9), color=CYAN, width=.75, dashes='[2.25 1.8] 0', radius=6.5 / 53.3)


def red_badge(pg, cx, cy, num, r=9.6):
    pg.draw_circle((cx, cy), r, color=None, fill=RED, width=0)
    centre(pg, cx, cy + 3.9, num, TB, 12, WHITE)


def p63(bk):
    """31: ikki ramkaga bo'lingan jadval -> bitta jadval, bitta ramka."""
    fill(bk, 63, (45, 586.2, 550, 724))
    bk.copy(63, (60, 630.4, 535, 706.9), 63, (60, 586.4))
    pg = bk.page(63)
    fill(bk, 63, (57.5, 166.6, 537.5, 168.3))                    # 2-ramkaning kulrang yuqori chizig'i
    dashed(pg, (57.5, 167.4), (537.5, 167.4), .7)
    end = 586.4 + 76.5
    fill(bk, 63, (45, 580, 58, 586.4))
    fill(bk, 63, (537, 580, 550, 586.4))
    for x in (51.35, 543.85):
        dashed(pg, (x, 580), (x, end + 2))
    # pastki burchaklar
    k, b = 7, end + 9
    for x, s in ((51.35, 1), (543.85, -1)):
        pg.draw_bezier((x, b - k), (x, b - k * .45), (x + s * k * .45, b), (x + s * k, b),
                       color=CYAN, width=.6, dashes='[3 2] 0')
    dashed(pg, (58.35, b), (536.85, b))


def p64(bk):
    """32: Z/E da ustunlik atomning tartib raqami bo'yicha."""
    pg = bk.page(64)
    fill(bk, 64, (73, 134, 531, 147))
    fill(bk, 64, (60, 147, 531, 160.8))
    para(pg, [('Ustun', TB, BLACK), (' (', T, BLACK), ('tartib raqami katta', TB, BLACK), (' atomli', T, BLACK),
              (') radikallar ', T, BLACK), ('bir tomonda', TB, BLACK), (' bo‘lsa — ', T, BLACK), ('Z', TB, TEAL),
              (', ', T, BLACK), ('har xil tomonda', TB, BLACK), (' bo‘lsa — ', T, BLACK), ('E', TB, TEAL),
              (' izomer. Atomlar bir xil bo‘lsa, keyingilari solishtiriladi.', T, BLACK)],
         11.9, (74, 65.6), 529.6, (143.2, 156.9))
    cols = (65.5, 162.1, 225, 303.8, 389.1, 462, 529.5)
    for a, b in zip(cols, cols[1:]):
        fill(bk, 64, (a + .7, 186.3, b - .7, 202.4))
    put(pg, 80, 197.9, 'Tartib raqami', T, 11.9)
    for i, s in enumerate(('1', '6 (H, H, H)', '6 (C, H, H)', '17', '35'), 1):
        centre(pg, (cols[i] + cols[i + 1]) / 2, 197.9, s, T, 11.9)


def p65(bk):
    """33: pishish gormoni; 34: 8-bo'lim birinchi abzasi odatdagi shriftda."""
    pg = bk.page(65)
    fill(bk, 65, (73, 174, 532, 187.6))
    s = [('Etilen', TB, TEAL), (' — o‘simliklarning ', T, BLACK), ('pishish gormoni', TB, BLACK),
         (': meva va sabzavotlar (banan, pomidor, olma)', T, BLACK)]
    full_line(pg, s, 12, 74, 529.6, 183.7)
    fill(bk, 65, (73, 426, 532, 440.2))
    fill(bk, 65, (60, 440.2, 532, 468))
    para(pg, [('Spirtlarni degidratlash', TB, TEAL), (' — spirt molekulasidan ', T, BLACK), ('suv', TB, BLACK),
              (' ajratib olish. ', T, BLACK), ('–OH', TB, TEAL), (' guruhi va ', T, BLACK),
              ('qo‘shni uglerod', TB, TEAL), (' atomidagi ', T, BLACK), ('vodorod', TB, BLACK),
              (' suv holida ketadi, shu uglerodlar orasida ', T, BLACK), ('qo‘sh bog‘', TB, BLACK),
              (' hosil bo‘ladi.', T, BLACK)], 12, (74, 65.6), 529.6, (440.5, 454.2, 463.3))


def full_line(pg, parts, size, x0, x1, base):
    """Bitta qatorni x0..x1 ga tekislab yozadi."""
    ws = words(parts, size)
    gap = (x1 - x0 - sum(map(width, ws))) / (len(ws) - 1)
    x = x0
    for w in ws:
        for s, f, c, z, d in w:
            put(pg, x, base + d, s, f, z, c)
            x += f.text_length(s, z)
        x += gap


def p67_70(bk):
    """35: qo'shaloq ramka; 36: buten-2."""
    green = rgb(58, 106, 16)
    for n, base in ((67, 319.8), (70, 319.3)):
        single_box(bk, n)
        fill(bk, n, (100, 310.5, 250, 323.3))
        centre(bk.page(n), 174.3, base, 'buten-2 · Zaytsev mahsuloti', T, 10.35, green)


def p68(bk):
    """37: "11" doirachasi; 38: Diyenlardan."""
    pg = bk.page(68)
    fill(bk, 68, (228, 353.5, 284, 355.9))
    fill(bk, 68, (60, 353.5, 77.3, 379))
    red_badge(pg, 75, 366, '11', 10)
    fill(bk, 68, (60, 644, 170, 663.5))
    pg.draw_rect((65.6, 646, 160, 661.8), color=None, fill=YELLOW, width=0, radius=.2)
    put(pg, 68.6, 656.4, 'b) Diyenlardan', TB, 12.5)


def blue_badges(bk):
    """39: 15–19-bo'lim doirachalari to'q qizil."""
    for n, cy, num in ((71, 496.2, '15'), (72, 212.7, '16'), (72, 715.8, '17'), (73, 580.2, '18'),
                       (74, 522.3, '19')):
        fill(bk, n, (60, cy - 11.4, 85, cy + 11.4))
        fill(bk, n, (76, cy - 9.8, 87, cy + 9.8), YELLOW)
        red_badge(bk.page(n), 75, cy, num, 10)


def p74(bk):
    """40: farqlash uchun."""
    fill(bk, 74, (59, 539, 440, 552.6))
    put(bk.page(74), 62.2, 548.8,
        'Alkenlarni alkanlardan farqlash uchun ikkita sifat reaksiyasi qo‘llaniladi.', T, 11.98)


def p75(bk):
    """41: sarlavha foni; 42: bo'lingan gap bitta ramkada; 43, 44."""
    pg = bk.page(75)
    fill(bk, 75, (55.5, 199.3, 265, 219.5))
    pg.draw_rect((65.6, 201.8, 253, 216), color=None, fill=YELLOW, width=0, radius=.2)
    put(pg, 68.4, 212.3, 'Vagner reaksiyasi — tenglamalar', TB, 12.5)
    # 42: ikkinchi ramka matni 24 pt yuqoriga, ikki ramka birlashadi
    dy = 24
    fill(bk, 75, (45, 495.4, 550, 781))
    bk.copy(75, (45, 519.4, 550, 770), 75, (45, 519.4 - dy))
    fill(bk, 75, (45, 470, 58, 545))                             # ulanish joyidagi yon chiziqlar
    fill(bk, 75, (537, 470, 550, 545))
    for x in (51.25, 543.7):
        dashed(pg, (x, 469.5), (x, 545.5), .7)
    # 43
    fill(bk, 75, (81, 580.5, 520, 609.5), CALL)
    bullet(pg, 83.3, 591.4)
    para(pg, [('Alkanlar bu ikkala reagent bilan ', T, BLACK), ('reaksiyaga kirishmaydi', TB, TEAL),
              (' — rang o‘zgarmaydi. Alkin va diyenlar esa alkenlar kabi ', T, BLACK),
              ('rangsizlantiradi', TB, BLACK), ('.', T, BLACK)],
         12, (90.7, 82.8), 513, (591.4, 604.9))
    # 44
    fill(bk, 75, (309, 647, 525, 723.5))
    bk.copy(75, (310, 678, 524, 728.5), 75, (310, 678 - 31))
    centre(pg, 417, 704.6, '(siklopropandan tashqari)', T, 11.2)
    centre(pg, 417, 718.8, 'to‘yingan uglevodorod', T, 11.4)


def p76(bk):
    """45: mahsulot qo'sh bog'dagi uglerod tuzilishiga bog'liq."""
    fill(bk, 76, (60, 644.6, 450, 658.3))
    put(bk.page(76), 65.6, 653.9,
        'qo‘sh bog‘dagi har bir uglerodga nechta H va radikal birikkaniga bog‘liq:', T, 11.96)


def p77(bk):
    """Oxirgi ramkaning deyarli ko'rinmaydigan yuqori chizig'i."""
    fill(bk, 77, (57.5, 468.7, 537.5, 470.2))
    dashed(bk.page(77), (57.5, 469.45), (537.5, 469.45), .7)


def p80(bk):
    """47, 48: polimerlanish darajasi haqidagi gap."""
    pg = bk.page(80)
    mr_it = chr(0x1d440) + chr(0x1d45f)                      # M_r (matematik kursiv)
    n = chr(0x1d45b)
    fill(bk, 80, (60, 413.5, 534, 441.5))

    def mr(x, base, after):
        put(pg, x, base, mr_it[0], M, 11.9)
        x += M.text_length(mr_it[0], 11.9)
        put(pg, x, base + 1.8, mr_it[1], M, 8.6)
        x += M.text_length(mr_it[1], 8.6) + .4
        put(pg, x, base, after, T, 11.9)
        return x + T.text_length(after, 11.9)

    x = 66.5
    for s, f in (('Polimerning molekulyar massasi ', T), ('monomernikidan', TB), (' ', T)):
        put(pg, x, 423.1, s, f, 11.9)
        x += f.text_length(s, 11.9)
    put(pg, x, 423.1, n, M, 11.9)
    x += M.text_length(n, 11.9)
    put(pg, x, 423.1, ' marta katta', TB, 11.9)
    x += TB.text_length(' marta katta', 11.9)
    put(pg, x, 423.1, ': ', T, 11.9)
    x = mr(x + T.text_length(': ', 11.9), 423.1, '(polimer) =')
    put(pg, 66.5, 436.8, n + ' · ', M, 11.9)
    x = mr(66.5 + M.text_length(n + ' · ', 11.9), 436.8, '(monomer). Shuning uchun ')
    put(pg, x, 436.8, n, M, 11.9)
    x += M.text_length(n, 11.9)
    put(pg, x, 436.8, ' polimer massasini monomer massasiga bo‘lib topiladi.', T, 11.9)


def p81(bk):
    """50, 51: izopren va geksadiyen-1,5 da birinchi bog' qo'sh."""
    pg = bk.page(81)
    axis = 607.27 - 3.0                                   # izopren: faqat birinchi chiziqcha
    fill(bk, 81, (395.15, axis - .2, 401.4, 605.9))
    for y in (axis - 1.0, axis + .95):
        pg.draw_line((395.4, y), (401.15, y), color=BLACK, width=.32)
    # geksadiyen qatori butunlay qayta yoziladi (bog'lar va harf bo'laklari toza chiqsin)
    fill(bk, 81, (370.5, 655.6, 528, 668.2))
    # (matn, o'lcham, pastga, eniga qisish): jadvaldagi qo'shni qatorlar uslubida
    ch2 = [('CH', 11.45, 0, 1), ('2', 11, 1.7, 1)]
    one, two = [('−', 11.45, 0, .7)], [('=', 11.45, 0, .7)]
    ch = [('CH', 11.45, 0, 1)]
    ws = (ch2, two, ch, one, ch2, one, ch2, one, ch, two, ch2)
    natural = sum(L.text_length(t, z) * q for w in ws for t, z, d, q in w)
    gap = 1.1
    k = (523 - 372.3 - gap * (len(ws) - 1)) / natural
    x = 372.3
    for w in ws:
        for t, z, d, q in w:
            tw = L.text_length(t, z) * q * min(k, 1)
            put(pg, x, 664.8 + d, t, L, z, x1=x + tw)
            x += tw
        x += gap + (523 - 372.3 - gap * 10 - natural * min(k, 1)) / 10


def p82(bk):
    """52: ortiqcha bo'shliq."""
    fill(bk, 82, (73, 277, 533, 293.9))
    pg = bk.page(82)
    full_line(pg, [('Konyugatsiyalangan diyenda (butadiyen-1,3 misolida) barcha uglerodlar ', L, BLACK),
                   ('sp', LB, TEAL), ('^2', LB, TEAL), ('; allenda esa', L, BLACK)], 11.45, 74.2, 529.6, 290.8)


def p85(bk):
    """53: o'rin raqamlari yig'indisi."""
    pg = bk.page(85)
    fill(bk, 85, (80, 665, 520, 706), CALL)
    bullet(pg, 82.8, 675.1)
    para(pg, [('Raqamlash ', L, BLACK), ('qo‘sh bog‘lar o‘rin raqamlari yig‘indisi eng kichik', LB, TEAL),
              (' bo‘ladigan tomondan boshlanadi: pentadiyen-1,3 (1+3) — teskari tomondan 2,4 bo‘lardi. '
               'Simmetrik zanjirda (', L, BLACK), ('geksadiyen-2,4', LB, BLACK),
              (') o‘rinbosarga qarab tanlanadi.', L, BLACK)],
         11.4, (90.5, 82.6), 513, (675.1, 688.5, 701.9))


def p86(bk):
    """54: vinilsiklopropan sikloalken emas."""
    fill(bk, 86, (225, 281.5, 345, 294.3))
    put(bk.page(86), 227.2, 290.3, '1,2-dimetilsiklopropen', L, 11.43)


def p95(bk):
    """55: vulkanlanish — ikki zanjir –S–S– ko'priklar bilan."""
    pg = bk.page(95)
    dy, D = 42, 88
    fill(bk, 95, (45, 162.5, 550, 781))
    bk.copy(95, (62, 163, 351, 203), 95, (70, 163 + dy))
    bk.copy(95, (45, 204, 550, 510), 95, (45, 204 + D))
    put(pg, 65.3, 183.3 + dy, '2', L, 11.45)
    put(pg, 263.5, 183.3 + dy, '4', L, 11.45)
    put(pg, 263.5 + L.text_length('4', 11.45), 183.3 + dy, chr(0x1d45b), M, 11.45)

    S = 11.45

    def bond(a, b):
        pg.draw_line(a, b, color=BLACK, width=.55)

    def formula(x, base, text):
        for part in words([(text, L, BLACK)], S)[0]:
            s, f, c, z, d = part
            put(pg, x, base + d, s, f, z, c)
            x += f.text_length(s, z)
        return x

    cw = L.text_length('C', S)

    def chain(base):
        x = 375
        bond((x, base - 3.8), (x + 8, base - 3.8))
        x = formula(x + 9, base, 'CH_2')
        bond((x + 1, base - 3.8), (x + 9, base - 3.8))
        c1 = x + 10
        x = formula(c1, base, 'C')
        bond((x + 1, base - 3.8), (x + 17, base - 3.8))
        c2 = x + 18
        x = formula(c2, base, 'CH')
        bond((x + 1, base - 3.8), (x + 9, base - 3.8))
        x = formula(x + 10, base, 'CH_2')
        bond((x + 1, base - 3.8), (x + 9, base - 3.8))
        return c1 + cw / 2, c2 + cw / 2, x + 9

    top, low = 197, 251
    a, b, right = chain(top)
    chain(low)
    for x in (a, b):
        bond((x, top + 2.3), (x, 205.5))
        bond((x, 217.3), (x, 223.5))
        bond((x, 235.4), (x, low - 9.6))
        for base in (215, 233):
            pg.draw_rect((x - 5, base - 9, x + 5, base + 1.5), color=RED, fill=YELLOW, width=.8,
                         dashes='[1 1] 0', radius=.3)
            centre(pg, x, base - .1, 'S', L, S)
    for base, y0, y1 in ((178, 180.3, 187.3), (270, 253.3, 261)):
        bond((a, y0), (a, y1))
        formula(a - cw / 2, base, 'CH_3')
    centre(pg, (375 + right) / 2, 285.5, 'rezina (sxematik: –S–S– ko‘priklar)', L, S, GREY)


def p99(bk):
    """56: enin raqamlash qoidasi."""
    pg = bk.page(99)
    fill(bk, 99, (80, 379.6, 515, 395), CALL)
    pg.draw_rect((65.6, 390, 529.6, 417.5), color=None, fill=CALL, width=0, radius=.22)
    fill(bk, 99, (65.6, 390, 529.6, 402), CALL)
    para(pg, [('-enin', LB, TEAL), (', zanjir ', L, BLACK), ('karrali bog‘lar eng kichik raqam oladigan', LB, TEAL),
              (' uchdan raqamlanadi; teng bo‘lsa, ', L, BLACK), ('qo‘sh bog‘', LB, TEAL),
              (' kichik raqam oladi (masalan, ', L, BLACK), ('penten-1-in-4', LB, BLACK), (').', L, BLACK)],
         11.45, (82.6,), 513, (389.8, 403.3))


def p99_100(bk):
    """57: "C6H10" qatori izomerlari bilan birga 100-betda."""
    fill(bk, 99, (45, 745.8, 550, 781))
    bk.page(99).draw_line((66, 746.1), (529.3, 746.1), color=CYAN, width=.5)
    fill(bk, 100, (40, 95, 556, 781))
    bk.copy(100, (45, 95, 550, 762), 100, (45, 112.4))
    bk.copy(99, (67, 746.6, 528.5, 762.2), 100, (67, 96))
    pg = bk.page(100)
    fill(bk, 100, (64, 94.9, 531, 96.1))
    fill(bk, 100, (64, 111.4, 531, 112.9))
    for y in (95.4, 112.7):                                  # qator ajratgichlari va yon chegaralar
        pg.draw_line((66.2, y), (529.2, y), color=CYAN, width=.4, dashes='[3 3] 0')
    for x in (66.2, 529.2):
        pg.draw_line((x, 94.8), (x, 112.9), color=CYAN, width=.5)


FRAMES = {
    79: [(62.4, 315.1), (326.6, 428.4), (439.7, 525.8), (535.9, 746.6)],
    80: [(62.5, 323.8), (336.2, 522.7)],
    81: [(175.7, 402.6), (413.5, 749.8)],
    82: [(68.2, 584.4), (595.4, 765.8)],
    83: [(68.4, 308.4), (319.3, 771.8)],
    84: [(68.4, 418.8), (479.4, 735.8)],
    85: [(70.3, 725.0)],
    86: [(68.3, 465.7), (526.3, 733.9)],
    87: [(68.4, 297.7), (356.5, 545.0), (605.8, 762.4)],
    88: [(68.4, 558.8), (569.8, 724.8)],
    89: [(68.4, 461.4), (472.3, 760.8)],
    90: [(68.4, 341.8), (352.7, 636.7), (647.8, 753.4)],
    91: [(68.4, 168.4), (180.8, 620.2)],
    92: [(171.5, 348.8), (359.2, 546.1), (556.8, 707.6)],
    93: [(69.6, 275.5), (336.1, 590.4), (603.1, 724.1)],
    94: [(69.6, 377.2), (437.9, 730.3)],
    95: [(69.4, 595.0)],
    96: [(171.4, 320.4), (331.4, 529.2), (540.1, 765.0)],
    97: [(69.2, 257.9), (268.8, 623.8), (634.7, 757.9)],
    98: [(69.4, 221.5), (232.4, 485.5), (546.1, 766.8)],
    99: [(69.4, 519.4), (530.3, 755.2)],
    100: [(69.2, 314.9), (373.9, 650.6), (661.6, 776.3)],
}


def frames(bk):
    """46: bo'lingan ramkalar burchagidagi ortiqcha chiziqchalar — ramka toza qilib qayta chiziladi."""
    x0, x1 = 51.15, 543.85
    for n, boxes in FRAMES.items():
        pg = bk.page(n)
        for y0, y1 in boxes:
            for r in ((x0 - 3, y0 - 4.5, x1 + 3, y0 + 3), (x0 - 3, y1 - 3, x1 + 3, y1 + 4.5),
                      (x0 - 3, y0 - 4.5, x0 + 8.6, y1 + 4.5), (x1 - 8.6, y0 - 4.5, x1 + 3, y1 + 4.5)):
                fill(bk, n, r)
        for y0, y1 in boxes:
            r = 6 if n <= 80 else 8.5
            pg.draw_rect((x0, y0, x1, y1), color=CYAN, width=.65, dashes='[3 2] 0',
                         radius=r / min(x1 - x0, y1 - y0))


def apply(bk):
    for f in (p63, p64, p65, p67_70, p68, blue_badges, p74, p75, p76, p77, p80, p81, p82, p85, p86, p95, p99,
              p99_100, frames):
        f(bk)
