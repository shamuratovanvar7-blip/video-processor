"""Kitobning 9-62-betlaridagi xatolar."""
import pymupdf

from lib import BLACK, L, L10, LM, T, TB, TI, TG, TEAL, GREY, NAVY, WHITE, bullet, line, put, rgb

L8 = pymupdf.Font(fontfile=LM % '8-regular')
LS = pymupdf.Font(fontfile='/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf')  # ⇒


def seg(pg, a, b, w=0.398, color=BLACK):
    pg.draw_line(a, b, color=color, width=w)


def p009(bk):
    pg = bk.page(9)
    teal = (.082, .627, .639)
    # 1) elektron sonlari tashqi aylana ustidan olinadi
    bk.cover(9, (121.6, 136.0, 141.0, 146.2))
    pg.draw_circle((101.89, 165.2), 32.65, color=teal, width=.398)
    put(pg, 132.5, 145.0, '2', L10, 10.91)
    put(pg, 144.0, 145.0, '4', L10, 10.91)
    # 2) qo'zg'alish energiyasi
    bk.cover(9, (198.4, 104.6, 215.2, 115.2))
    put(pg, 198.8, 113.5, '400', L10, 10.91)
    # 3) pastdagi formula: vertikal bog'lar C dan C ga
    s, c = 11.96, L.text_length('C', 11.96)

    def group(cx, base, h2_left=False, sub=None):
        """C atomi markazi cx da bo'lgan yozuv"""
        x = cx - c / 2
        if h2_left:
            w = L.text_length('H', s) + L8.text_length('2', 7.97)
            put(pg, x - w, base, 'H', L, s)
            put(pg, x - w + L.text_length('H', s), base + 1.8, '2', L8, 7.97)
            put(pg, x, base, 'C', L, s)
        else:
            put(pg, x, base, 'CH', L, s)
            if sub:
                put(pg, x + L.text_length('CH', s), base + 1.8, sub, L8, 7.97)

    bk.cover(9, (213.4, 640.0, 236.4, 652.8))
    group(224.7, 650.0, h2_left=True)
    seg(pg, (229.8, 646.8), (237.8, 646.8))
    bk.cover(9, (215.6, 674.0, 234.2, 684.4))
    group(224.7, 683.6)
    seg(pg, (213.5, 685.9), (218.6, 683.0))
    bk.cover(9, (234.5, 683.6, 238.2, 687.2))
    bk.cover(9, (331.4, 652.5, 333.6, 668.6))
    seg(pg, (328.4, 653.3), (328.4, 668.2))
    bk.cover(9, (321.6, 669.2, 343.8, 680.8))
    group(328.4, 678.3, sub='3')
    bk.cover(9, (239.2, 672.2, 254.8, 686.0))
    bk.copy(9, (239.2, 672.2, 254.8, 686.0), 9, (242.4, 672.2))


def mol(pg, x, base, items, font=L, sub=L8, size=11.96, color=BLACK, dy=1.8):
    """formula: '_3' ko'rinishidagi bo'lak pastki indeks; qaytaradi: oxirgi x"""
    for t in items:
        if t.startswith('_'):
            put(pg, x, base + dy, t[1:], sub, size * 2 / 3, color)
            x += sub.text_length(t[1:], size * 2 / 3)
        else:
            put(pg, x, base, t, font, size, color)
            x += font.text_length(t, size)
    return x


def p012(bk):
    pg = bk.page(12)
    green = rgb(0, 127, 0)
    c = L.text_length('C', 11.96)
    # CH ustidagi CH3: bog' C dan C ga
    bk.cover(12, (248.6, 391.4, 250.8, 409.0))
    seg(pg, (245.3, 393.0), (245.3, 408.6))
    bk.cover(12, (238.8, 377.0, 261.0, 390.0))
    mol(pg, 245.3 - c / 2, 386.3, ['CH', '_3'], color=green)
    # to'rtlamchi C ustidagi va ostidagi CH3 yozuvlari C atomi bilan bog'ga keltiriladi
    for y0, y1, base in ((377.0, 390.0, 386.3), (439.3, 452.6, 448.7)):
        bk.cover(12, (286.6, y0, 309.6, y1))
        mol(pg, 297.7 - c / 2, base, ['CH', '_3'], color=green)
    # "CH3 –COOH" dagi ortiqcha bo'shliq
    bk.cover(12, (54.6, 279.2, 233.0, 291.4))
    mol(pg, 55.0, 287.8, ['CH', '_3', '–COOH: CH', '_3', ': −3, COOH: +3.'], L10, L8, 10.91, dy=1.6)


def p014(bk):
    pg = bk.page(14)
    for x0, x1, base, text in ((346.5, 505.0, 388.5, 'propanol-1 va propanol-2'),
                               (346.5, 505.0, 474.2, 'cis-buten-2 va trans-buten-2'),
                               (181.0, 341.0, 507.4, 'asimmetrik C atomi (4 ta har xil')):
        bk.cover(14, (x0, base - 9.3, x1, base + 3.2))
        put(pg, 348.55 if x0 > 300 else 183.2, base, text, L10, 10.91, x1=None if x0 > 300 else 338.0)


def p015(bk):
    pg = bk.page(15)
    s = 11.96
    c = T.text_length('C', s)
    for old, new, mol_x in ((208.2, 205.5, 0), (400.8, 398.0, 1)):
        # vertikal bog'lar C* dan COOH va CH3 dagi C atomiga
        for y0, y1 in ((545.1, 556.0), (572.9, 585.1)):
            bk.cover(15, (old - 1, y0 - .5, old + 1, y1 + .5))
            seg(pg, (new, y0), (new, y1), .5)
    for x0, x1, new in ((189.8, 226.5, 205.5), (382.5, 419.0, 398.0)):
        bk.cover(15, (x0, 528.5, x1, 540.4))
        put(pg, new - c / 2, 538.0, 'COOH', T, s)
    for x0, x1, new in ((196.6, 223.0, 205.5), (389.0, 415.5, 398.0)):
        bk.cover(15, (x0, 588.0, x1, 601.0))
        mol(pg, new - c / 2, 597.3, ['CH', '_3'], T, T, s)
    # D-alanin: bog' N atomiga
    bk.cover(15, (429.6, 558.5, 453.6, 572.8))
    mol(pg, 430.6, 568.3, ['NH', '_2'], T, T, s)


FRAME = (0, .8, 1)


def frame(pg, rect, radius=8):
    """kitobdagi punktirli ko'k ramka"""
    r = pymupdf.Rect(rect)
    pg.draw_rect(r, color=FRAME, width=.6, dashes='[3 2] 0', radius=(radius / r.width, radius / r.height))


def p017(bk):
    # "5 Polimerlanish" sarlavhasi 18-betga, tenglamalari ustiga o'tadi
    pg = bk.page(17)
    bk.cover(17, (50.0, 716.0, 560.0, 752.0))
    bk.copy(17, (50.0, 741.0, 560.0, 750.0), 17, (50.0, 716.0))
    bk.cover(17, (66.0, 714.0, 104.0, 719.0))
    pg = bk.page(18)
    bk.cover(18, (36.0, 52.0, 548.0, 780.0))
    bk.copy(18, (36.0, 106.0, 548.0, 694.0), 18, (36.0, 132.0))
    frame(pg, (42.5, 58.2, 538.6, 127.8))
    bk.copy(17, (68.0, 721.0, 182.0, 744.0), 18, (54.0, 64.0))
    bk.copy(18, (48.0, 64.0, 533.0, 99.0), 18, (48.0, 90.0))


def p019(bk):
    pg = bk.page(19)
    # polistirol: halqa bog'i CH dagi C atomi ostiga suriladi
    r = (348.0, 274.2, 377.3, 315.8)
    bk.cover(19, r)
    bk.copy(19, r, 19, (344.0, 274.2))
    # Beylshteyn sinamasi tenglamasi - tenglashtirilmagan sxema
    put(pg, 386.0, 701.6, '(sxema)', L10, 10.91)


def p020(bk):
    pg = bk.page(20)
    # "1 Umumiy formula" sarlavhasi o'z ramkasi ichiga olinadi
    bk.cover(20, (47.0, 329.0, 549.0, 463.5))
    frame(pg, (51.3, 330.8, 544.3, 461.0))
    bk.copy(20, (48.5, 334.0, 230.0, 357.5), 20, (60.0, 339.0))
    bk.copy(20, (56.0, 376.0, 539.0, 456.0), 20, (56.0, 376.0))
    # gomologlar jadvali butunlay 21-betga: sarlavha va 7-qator bu yerdan olinadi
    for r in ((46.0, 732.8, 60.0, 781.0), (536.0, 732.8, 549.0, 781.0), (46.0, 739.6, 549.0, 781.0)):
        bk.cover(20, r)
    bk.copy(20, (49.0, 452.8, 547.0, 462.5), 20, (49.0, 732.8))


def p021(bk):
    pg = bk.page(21)
    bk.cover(21, (36.0, 52.0, 556.0, 781.0))
    frame(pg, (50.9, 58.0, 544.0, 240.0))
    bk.copy(20, (64.0, 740.4, 531.0, 777.4), 21, (64.0, 69.3))
    bk.copy(21, (53.0, 66.0, 541.8, 201.0), 21, (53.0, 103.6))
    # "5 Metan, etan, propan" sarlavhasi 22-betga, formulalari ustiga o'tdi
    bk.copy(21, (40.0, 202.9, 556.0, 697.0), 21, (40.0, 240.5))


def p022(bk):
    pg = bk.page(22)
    bk.cover(22, (36.0, 52.0, 556.0, 781.0))
    frame(pg, (51.2, 58.0, 543.8, 182.6))
    bk.copy(21, (56.0, 709.5, 540.0, 759.6), 22, (56.0, 61.0))
    bk.copy(22, (53.0, 67.2, 542.0, 130.8), 22, (53.0, 117.2))
    bk.copy(22, (40.0, 133.4, 556.0, 676.5), 22, (40.0, 183.4))
    bk.copy(22, (49.0, 313.0, 546.0, 324.6), 22, (49.0, 726.4))
    # s-orbital haqidagi jumla aniqlashtirildi
    bk.cover(22, (309.0, 649.5, 526.5, 676.0))
    put(pg, 312.2, 658.3, 'gibridlanmagan valent s-orbital faqat H', T, 11.9)
    x = 312.2
    for t in ('atomlarida (har birida 1 ta) ', '⇒', ' H soni'):
        f = LS if t == '⇒' else T
        put(pg, x, 672.5, t, f, 11.9)
        x += f.text_length(t, 11.9)


def disc(pg, c, text, fill, r=12.5):
    pg.draw_circle(c, r, color=None, fill=fill, width=0)
    put(pg, c[0] - T.text_length(text, 13) / 2, c[1] + 4.4, text, T, 13, WHITE)


def diagram_trimethyl(pg, yb):
    """2,2,4-trimetilpentan: vertikal bog'lar C atomidan C atomiga"""
    s = 16
    c, sub = T.text_length('C', s), s * 2 / 3
    red, teal, orange, dteal = rgb(229, 71, 76), rgb(19, 160, 163), rgb(240, 140, 0), rgb(13, 123, 134)

    def lab(cx, base, items):
        return mol(pg, cx - c / 2, base, items, T, T, s, dy=2.6)

    xs = (118.0, 208.0, 298.0, 388.0, 478.0)
    ends = [(x - c / 2, lab(x, yb, t)) for x, t in zip(
        xs, (['CH', '_3'], ['C'], ['CH', '_2'], ['CH'], ['CH', '_3']))]
    for (_, right), (left, _) in zip(ends, ends[1:]):
        seg(pg, (right + 4, yb - 5.2), (left - 4, yb - 5.2), .7)
    for x in (xs[1], xs[3]):
        lab(x, yb - 62, ['CH', '_3'])
        seg(pg, (x, yb - 55), (x, yb - 14), .7)
        disc(pg, (x + 46, yb - 67), '−3', red)
    lab(xs[1], yb + 66, ['CH', '_3'])
    seg(pg, (xs[1], yb + 4), (xs[1], yb + 51), .7)
    disc(pg, (xs[1] + 46, yb + 61), '−3', red)
    for x, dx, text, col in ((xs[0], 6, '−3', red), (xs[1], 24, '0', teal), (xs[2], 6, '−2', orange),
                             (xs[3], 24, '−1', dteal), (xs[4], 6, '−3', red)):
        disc(pg, (x + dx, yb - 30), text, col)


def p023(bk):
    pg = bk.page(23)
    bk.cover(23, (36.0, 52.0, 556.0, 781.0))
    # jadvalning uchinchi bo'lagi (sarlavhasi bilan) 22-betdan shu yerga
    bk.copy(22, (50.0, 686.0, 546.0, 736.2), 23, (50.0, 66.0))
    bk.copy(23, (40.0, 67.2, 556.0, 371.0), 23, (40.0, 117.2))
    bk.copy(22, (49.0, 133.6, 546.0, 142.4), 23, (49.0, 58.0))
    frame(pg, (51.2, 425.5, 543.8, 697.0))
    bk.copy(23, (55.0, 377.0, 538.0, 424.5), 23, (55.0, 427.0))
    diagram_trimethyl(pg, 594.0)


def p024(bk):
    pg = bk.page(24)
    # "2,2-dimetilbutan" yozuvi CH3 kapsulasi ostiga tushiriladi; 2,3-dimetilbutan ham 5 pt pastga
    bk.cover(24, (298.0, 421.0, 450.0, 488.0))
    bk.copy(24, (300.0, 422.5, 445.0, 485.5), 24, (300.0, 427.5))
    bk.cover(24, (300.0, 409.4, 450.0, 421.5))
    teal = rgb(76, 153, 163)
    k, r, cx, cy = .5523, 10.6, 349.0, 400.55
    pg.draw_bezier((cx - r, cy), (cx - r, cy + r * k), (cx - r * k, cy + r), (cx, cy + r), color=teal, width=1.6)
    pg.draw_bezier((cx, cy + r), (cx + r * k, cy + r), (cx + r, cy + r * k), (cx + r, cy), color=teal, width=1.6)
    put(pg, 304.4, 421.8, '2,2-dimetilbutan', TB, 10.3)
    x = 383.8
    put(pg, x, 421.8, 't', T, 10.3, GREY)
    x += T.text_length('t', 10.3)
    put(pg, x, 423.6, 'qay', T, 7.4, GREY)
    x += T.text_length('qay', 7.4)
    put(pg, x, 421.8, ' = 49,7 °C', T, 10.3, GREY)


def banner(bk, n, y0, y1):
    """§ sarlavhasi foni: ustma-ust ikki shakl o'rniga bitta tekis yumaloq fon"""
    pg = bk.page(n)
    color = rgb(180, 231, 231)
    for x0, x1 in ((51.0, 80.0), (515.25, 544.25)):
        side = (x0 - 2, x0 + 15) if x0 < 300 else (x1 - 15, x1 + 2)
        pg.draw_rect((side[0], y0 - .8, side[1], y1 + .8), color=None, fill=WHITE, width=0)
        r = pymupdf.Rect(x0, y0, x1, y1)
        pg.draw_rect(r, color=None, fill=color, width=0, radius=(13.5 / r.width, 13.5 / r.height))


def p030_31(bk):
    # "2.5-§ Alkanlarning olinishi" 30-bet tagidan 31-bet boshiga
    bk.cover(30, (36.0, 687.0, 556.0, 781.0))
    pg = bk.page(31)
    bk.cover(31, (36.0, 52.0, 556.0, 781.0))
    r = pymupdf.Rect(51.0, 66.5, 544.25, 105.0)
    pg.draw_rect(r, color=None, fill=rgb(180, 231, 231), width=0, radius=(13.5 / r.width, 13.5 / r.height))
    bk.copy(30, (90.0, 693.8, 505.0, 728.9), 31, (90.0, 68.3))
    bk.copy(30, (150.0, 732.0, 450.0, 750.0), 31, (150.0, 106.5))
    bk.copy(31, (40.0, 64.0, 556.0, 353.0), 31, (40.0, 124.0))
    # "~500 C) boradi" ostidagi ortiqcha sariq chiziq
    bk.cover(31, (316.0, 350.4, 360.5, 353.0))
    # 3-ramka: qatorlar oralig'i biroz zichlandi
    frame(pg, (51.2, 418.0, 543.8, 774.7))
    for y0, y1, dy in ((361.0, 458.0, 60), (472.0, 508.5, 47), (517.5, 553.0, 43), (563.0, 599.0, 39),
                       (608.0, 644.0, 35), (653.0, 689.5, 31), (698.0, 736.0, 27)):
        bk.copy(31, (54.0, y0, 541.0, y1), 31, (54.0, y0 + dy))


def tcen(pg, cx, base, text, s=12.0):
    """atom/guruh yozuvi: birinchi atom belgisi markazi cx da; raqamlar pastki indeks"""
    head = 'C' if text.startswith('C') else text
    x = cx - T.text_length(head, s) / 2
    for i, ch in enumerate(text):
        sub = ch.isdigit()
        sz = s * .7 if sub else s
        put(pg, x, base + (1.8 if sub else 0), ch, T, sz)
        x += T.text_length(ch, sz)


def vbond(bk, n, old_x, new_x, y0, y1, w=.55):
    bk.cover(n, (old_x - 1, y0 - .4, old_x + 1, y1 + .4))
    seg(bk.page(n), (new_x, y0), (new_x, y1), w)


def p026(bk):
    pg = bk.page(26)
    # 2-xlorpropan
    vbond(bk, 26, 152.9, 148.6, 281.8, 293.8)
    bk.cover(26, (145.8, 294.1, 161.0, 305.4))
    tcen(pg, 148.6, 302.1, 'Cl')
    # izobutil xlorid
    bk.cover(26, (126.0, 361.0, 151.0, 373.8))
    tcen(pg, 134.4, 370.7, 'CH3')
    vbond(bk, 26, 138.6, 134.4, 372.8, 384.8)
    # 2-brombutan
    bk.cover(26, (159.5, 423.2, 176.0, 434.8))
    vbond(bk, 26, 167.1, 162.8, 412.1, 424.1)
    tcen(pg, 163.0, 431.9, 'Br')
    # 2-xlor-2-metilpropan
    for y0, y1, base in ((439.3, 453.8, 448.6), (484.1, 495.6, 492.0)):
        bk.cover(26, (139.0, y0, 171.0, y1))
        tcen(pg, 152.9, base, 'CH3')
    seg(pg, (152.9, 450.9), (152.9, 462.8), .55)


def p027(bk):
    pg = bk.page(27)
    # (eski x, yangi x, bog' y0, y1, yozuv, asos chizig'i, yopiladigan y)
    for old, new, y0, y1, text, base, c0, c1 in (
            (137.8, 130.7, 158.7, 170.7, 'Br', 178.7, 170.3, 180.6),
            (166.2, 159.1, 158.7, 170.7, 'Br', 178.7, 170.3, 180.6),
            (166.2, 161.8, 195.6, 207.6, 'Cl', 195.3, 186.0, 196.0),
            (166.2, 161.8, 216.5, 228.6, 'Cl', 237.2, 228.6, 240.0),
            (137.8, 133.6, 254.9, 266.9, 'Cl', 275.3, 266.8, 278.4),
            (194.7, 187.4, 255.6, 267.7, 'Cl', 275.8, 267.4, 279.0),
            (123.6, 116.5, 384.0, 396.2, 'Br', 404.2, 395.8, 406.0),
            (152.0, 147.8, 383.3, 395.4, 'Cl', 403.8, 395.0, 406.0),
            (137.8, 137.8, 443.7, 455.8, None, 0, 0, 0),
            (166.2, 162.3, 443.7, 455.8, 'Cl', 464.2, 455.6, 466.6)):
        if text:
            bk.cover(27, (min(old, new) - 6.8, c0, max(old, new) + 6.8, c1))
            tcen(pg, new, base, text)
            vbond(bk, 27, old, new, y0, y1)
    # 2,3-dixlor-2-metilbutan: ustki CH3 ning C atomi bog' ustiga
    bk.cover(27, (123.0, 411.0, 150.0, 422.7))
    tcen(pg, 137.8, 420.8, 'CH3')
    # 17) "2" raqami bog' va doira ustidan olinadi
    num = rgb(83, 147, 156)
    bk.cover(27, (245.4, 594.0, 256.0, 603.8))
    pg.draw_circle((244.0, 608.0), 9.15, color=num, fill=rgb(197, 227, 229), width=.8)
    bk.copy(27, (236.4, 603.9, 251.6, 613.0), 27, (236.4, 603.9))
    put(pg, 255.6, 600.8, '2', TB, 8.8, num)


def p029(bk):
    pg = bk.page(29)
    # chap misol: CH3 / CH2 yozuvlari va bog'lar C atomlari o'qiga keltiriladi
    for y0, y1, base, cx in ((256.8, 267.9, 265.4, 125.9), (302.2, 312.2, 309.8, 157.0),
                             (324.9, 335.3, 332.6, 157.0)):
        bk.cover(29, (cx - 8.0, y0, cx + 16.0, y1))
        tcen(pg, cx, base, 'CH3' if base != 309.8 else 'CH2', 9.8)
    vbond(bk, 29, 129.4, 125.9, 268.4, 280.2, .45)
    vbond(bk, 29, 160.6, 157.0, 289.9, 301.7, .45)
    vbond(bk, 29, 160.6, 157.0, 312.6, 324.4, .45)
    # o'ng misol
    for x0, x1, y0, y1, base, cx in ((364.0, 388.0, 270.0, 282.5, 279.4, 373.0),
                                     (439.0, 463.0, 270.0, 282.5, 279.4, 448.0),
                                     (401.5, 426.5, 323.6, 336.0, 332.9, 410.4)):
        bk.cover(29, (x0, y0, x1, y1))
        tcen(pg, cx, base, 'CH3', 12.0)
    vbond(bk, 29, 377.3, 373.0, 283.1, 297.4)
    vbond(bk, 29, 452.4, 448.0, 283.1, 297.4)
    vbond(bk, 29, 414.9, 410.4, 309.0, 323.2)


def p025(bk):
    pg = bk.page(25)
    # izo- va neo- guruhlari: vertikal bog'lar C atomidan C atomiga
    bk.cover(25, (441.0, 621.0, 467.0, 632.2))
    tcen(pg, 449.4, 630.4, 'CH3')
    vbond(bk, 25, 453.6, 449.4, 632.4, 644.4)
    for y0, y1, base in ((687.0, 698.3, 696.4), (731.6, 742.8, 739.8)):
        bk.cover(25, (441.0, y0, 471.0, y1))
        tcen(pg, 453.6, base, 'CH3')


def center(pg, cx, base, text, font, size, color=BLACK, k=1.0):
    tput(pg, cx - font.text_length(text, size) / 2, base, text, font, size, color, k)


def tput(pg, x0, base, text, font, size, color=BLACK, k=1.0):
    # 2-bob matni eniga biroz cho'zilgan: eni `size` dagidek, bo'yi size*k
    put(pg, x0, base, text, font, size * k, color, x1=x0 + font.text_length(text, size))


def jline(pg, x0, x1, base, parts, size, k):
    """lib.line kabi tekislaydi, lekin harf bo'yi size*k (parts: (matn, shrift, rang))"""
    words = [(w, f, c) for text, f, c in parts for w in text.split(' ') if w]
    gap = (x1 - x0 - sum(f.text_length(w, size) for w, f, c in words)) / (len(words) - 1)
    for w, f, c in words:
        tput(pg, x0, base, w, f, size, c, k)
        x0 += f.text_length(w, size) + gap


def p032_34(bk):
    grey = rgb(142, 142, 142)
    for n, cx, base in ((32, 164.4, 562.0), (34, 168.0, 102.2)):
        pg = bk.page(n)
        bk.cover(n, (cx - 33.0, base - 9.8, cx + 33.0, base + 3.6))
        center(pg, cx, base, 'natriy atsetat', T, 12.5, grey, .91)


def p038(bk):
    # xlorlanish chizmasi 10 pt chapga: "tetraxlormetan" ramka ichiga sig'adi
    pg = bk.page(38)
    bk.cover(38, (62.0, 453.0, 541.6, 559.0))
    bk.copy(38, (68.0, 454.0, 540.5, 519.0), 38, (58.0, 454.0))
    bk.copy(38, (68.0, 531.0, 540.5, 559.0), 38, (58.0, 531.0))
    for cx, name in ((100.2, 'metan'), (202.6, 'xlormetan'), (305.0, 'dixlormetan'),
                     (407.4, 'trixlormetan'), (510.2, 'tetraxlormetan')):
        center(pg, cx - 10.0, 527.6, name, TB, 11.18, k=.91)
    bk.cover(38, (540.8, 519.0, 550.0, 531.0))
    pg.draw_line((543.9, 519.0), (543.9, 531.0), color=FRAME, width=.7, dashes='[3 2] 0')


def p039(bk):
    pg = bk.page(39)
    bk.cover(39, (262.0, 218.4, 362.0, 232.0))
    center(pg, 312.0, 228.2, 'xloretan (etil xlorid)', T, 11.95, rgb(142, 142, 142), .905)


def p040_41(bk):
    # CH3 ustidagi ortiqcha doirachalar (doira chizig'i qayta tortiladi)
    edge = (.33, .58, .62)
    for n, cx, cy, r, top in ((40, 440.0, 545.92, 9.6, 529.0), (41, 108.0, 86.39, 8.8, 69.5),
                              (41, 278.0, 86.39, 8.8, 69.5)):
        pg = bk.page(n)
        bk.cover(n, (cx - 9.6, top, cx + 9.6, cy - r - .05))
        pg.draw_circle((cx, cy), r, color=edge, width=.6)


def join_frames(bk, n, y0, y1, xl=51.25, xr=544.0):
    """ikki ramka tutashgan joydagi chiziq/burchaklar olib, yon chiziqlar uzluksiz qilinadi"""
    pg = bk.page(n)
    for a, b in ((xl - 3, xl + 9), (xr - 9, xr + 3)):
        bk.cover(n, (a, y0, b, y1))
    bk.cover(n, (xl + 8, y0 + 5.5, xr - 8, y1 - 6))
    for x in (xl, xr):
        pg.draw_line((x, y0), (x, y1), color=FRAME, width=.6, dashes='[3 2] 0')


def p043(bk):
    # metanning sanoatda qayta ishlanishi: bitta ramka
    join_frames(bk, 43, 154.0, 175.0)


def p044(bk):
    # galogenli hosilalar: bitta jadval, bitta ramka
    pg = bk.page(44)
    bk.cover(44, (36.0, 56.0, 556.0, 781.0))
    bk.copy(44, (60.0, 72.0, 540.0, 176.5), 44, (60.0, 72.0))
    bk.copy(44, (60.0, 209.2, 540.0, 305.0), 44, (60.0, 176.5))
    frame(pg, (51.6, 67.0, 544.2, 282.0))
    pg.draw_line((68.6, 176.6), (526.6, 176.6), color=FRAME, width=.4, dashes='[2 2] 0')
    bk.cover(44, (56.0, 174.0, 67.8, 182.0))
    bk.cover(44, (527.6, 174.0, 541.5, 182.0))
    bk.copy(44, (40.0, 318.0, 556.0, 505.0), 44, (40.0, 285.5))


def p051(bk):
    # "3. Almashinish ..." gapi tenglamalari bilan bitta ramkada
    join_frames(bk, 51, 514.5, 542.0, 51.4, 544.0)
    pg = bk.page(51)
    bk.cover(51, (237.0, 468.0, 300.0, 480.0))
    center(pg, 268.3, 476.3, 'sikloalkan', T, 11.95, rgb(142, 142, 142), .905)


def p054(bk):
    pg = bk.page(54)
    bk.cover(54, (72.6, 276.8, 532.0, 290.6))
    bk.cover(54, (63.0, 290.4, 532.0, 330.8))
    size, x1 = 12.25, 529.6
    for x0, base, text in (
            (73.5, 287.25, 'Janubiy mamlakatlarda (Fransiya, Italiya, Bolqon yarimorolidagi mamlakatlar, Turkiya va'),
            (65.6, 300.4, 'boshqalar) efir moyi olish sanoatning asosiy tarmog‘i hisoblanadi. Tojikistonda maxsus'),
            (65.6, 313.8, 'xo‘jaliklar tashkil qilingan bo‘lib, ular efir moylari beradigan o‘simliklarni o‘stirish bilan')):
        jline(pg, x0, x1, base, [(text, T, BLACK)], size, .94)
    tput(pg, 65.6, 327.25, 'shug‘ullanadi.', T, size, k=.94)
    # po'stloq -> po'choq
    bk.cover(54, (73.2, 368.6, 532.0, 383.2))
    jline(pg, 74.2, x1, 379.1, [('1.\u00a0 Siqib olish.', TB, TEAL),
                                (' Sitsiliyada limon, apelsin va boshqalarning po‘chog‘idan efir moylari qo‘l', T, BLACK)],
          12.25, .94)


def p055(bk):
    # "IUPAK nomi" katagi: boshqa rangli yamoqsiz
    pg = bk.page(55)
    bk.cover(55, (186.0, 376.4, 278.5, 396.8))
    pg.draw_rect((185.72, 378.15, 278.8, 394.96), color=None, fill=(.706, .91, .91), width=0)
    pg.draw_line((185.72, 377.95), (278.8, 377.95), color=FRAME, width=.4)
    bk.copy(55, (282.0, 395.0, 352.0, 396.8), 55, (190.0, 395.0))
    bk.copy(55, (282.0, 395.0, 298.0, 396.8), 55, (260.0, 395.0))
    tput(pg, 195.8, 389.9, 'IUPAK nomi', TB, 12.5, k=.915)


def apply(bk):
    p055(bk)
    p054(bk)
    p051(bk)
    p043(bk)
    p044(bk)
    p040_41(bk)
    p039(bk)
    p038(bk)
    p032_34(bk)
    p025(bk)
    p029(bk)
    p027(bk)
    p026(bk)
    p030_31(bk)
    banner(bk, 25, 313.25, 351.75)
    banner(bk, 30, 66.5, 105.0)
    banner(bk, 37, 467.0, 505.5)
    banner(bk, 38, 306.75, 345.5)
    p024(bk)
    p021(bk)
    p022(bk)
    p023(bk)
    p020(bk)
    p019(bk)
    p017(bk)
    p015(bk)
    p014(bk)
    p012(bk)
    p009(bk)
