"""1-qismda oldingi tuzatish bosqichida o'chib qolgan so'zlarni joyiga qaytaradi (bet: 1-qism raqami).

python3 tiklash.py IN.pdf OUT.pdf
"""
import sys
import pymupdf

TG = '/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyretermes-%s.otf'
LM = '/usr/share/texmf/fonts/opentype/public/lm/lmroman%s.otf'
T, TB = (pymupdf.Font(fontfile=TG % n) for n in ('regular', 'bold'))
L, LB = (pymupdf.Font(fontfile=LM % n) for n in ('12-regular', '12-bold'))
rgb = lambda r, g, b: (r / 255, g / 255, b / 255)
BLACK, TEAL, GREY, NAVY, WHITE = (0, 0, 0), rgb(19, 143, 148), rgb(142, 142, 142), rgb(20, 32, 106), (1, 1, 1)


def put(pg, x0, base, s, font, size, color=BLACK, x1=None):
    tw = pymupdf.TextWriter(pg.rect, color=color)
    tw.append((x0, base), s, font=font, fontsize=size)
    sx = (x1 - x0) / font.text_length(s, size) if x1 else 1
    tw.write_text(pg, morph=(pymupdf.Point(x0, base), pymupdf.Matrix(sx, 1)))


def bullet(pg, x, base):
    pg.draw_polyline([(x, base - 7.4), (x + 6, base - 3.7), (x, base), (x, base - 7.4)],
                     color=None, fill=NAVY, width=0)


def line(pg, x0, x1, base, parts, size):
    """parts: (matn, shrift, rang[, o'lcham, pastga]); so'z oralig'i x1 gacha tekislanadi."""
    words = []
    for p in parts:
        s, f, c = p[:3]
        sz, dy = (p[3], p[4]) if len(p) > 3 else (size, 0)
        for i, w in enumerate(s.split(' ')):
            if i:
                words.append(None)
            if w:
                words.append((w, f, c, sz, dy))
    natural = sum(f.text_length(w, sz) for w, f, c, sz, dy in filter(None, words))
    n = words.count(None)
    gap = (x1 - x0 - natural) / n if x1 and n else size * .27
    x = x0
    for w in words:
        if w is None:
            x += gap
        else:
            s, f, c, sz, dy = w
            put(pg, x, base + dy, s, f, sz, c)
            x += f.text_length(s, sz)


def main(src, out):
    d = pymupdf.open(src)
    for n in (53, 62, 63, 69, 77, 78):
        d[n - 1].wrap_contents()
    p = d[52]                                                    # "tuzilishni tez"
    put(p, 192.7, 703.5, 'ishni', TB, 12.6, x1=219.8)
    put(p, 225.6, 703.5, 'te', TB, 12.6, x1=236.1)
    p = d[61]                                                    # "Pd, Pt, Ni"; 1,4-birikish
    put(p, 137.6, 402.0, 'd, Pt, N', TB, 12.6, x1=184.0)
    put(p, 164.8, 761.1, 'bog‘ o‘rta qis', T, 11.51, GREY, x1=229.0)
    p = d[62]                                                    # 1,2-birikish
    put(p, 163.2, 118.2, 'qo‘sh bog‘ sa', T, 11.6, GREY, x1=226.1)
    p.draw_rect((65, 130, 530.3, 174.4), color=None, fill=WHITE, width=0)
    p.draw_rect((65.5, 130.5, 529.8, 173.9), color=None, fill=rgb(221, 241, 242), width=0, radius=.22)
    bullet(p, 82.6, 148.4)
    sub = 9, 1.8
    line(p, 90.4, 513, 148.4, [('Alkin va diyenlarning umumiy formulasi bir xil — ', T, BLACK), ('C', TB, TEAL),
                               ('n', TB, TEAL, *sub), ('H', TB, TEAL), ('2n−2', TB, TEAL, *sub),
                               (': shuning uchun ular', T, BLACK)], 12)
    line(p, 82.3, None, 161.9, [('sinflararo izomer', TB, BLACK), (', ikkalasidan ham bitta H', T, BLACK),
                                ('2', T, BLACK, *sub), (' bilan ', T, BLACK), ('alken', TB, BLACK),
                                (' olinadi.', T, BLACK)], 12)
    p = d[68]                                                    # "Alkanlar bu ikkala reagent"
    put(p, 137.6, 615.2, 'bu ikka', T, 12, x1=178.7)
    p = d[76]                                                    # gibridlanish rasmi izohlari
    G = pymupdf.Font(fontfile=LM % '10-regular')
    p.draw_rect((60, 535.5, 540, 546.8), color=None, fill=WHITE, width=0)
    line(p, 65.5, 529.8, 543.7, [('Markaziy uglerod sp (chiziqli, 180°); ikkita π bog‘ o‘zaro perpendikulyar '
                                  'tekisliklarda joylashadi.', G, GREY)], 10.96)
    p.draw_rect((60, 750.8, 540, 767), color=None, fill=WHITE, width=0)
    line(p, 70.4, 524.9, 763.4, [('Barcha 4 uglerod sp', G, GREY), ('2', G, GREY, 8, -4),
                                 ('; 9 ta σ bog‘; π-elektronlar to‘rt uglerod bo‘ylab delokallashadi.', G, GREY)], 10.96)
    p = d[77]                                                    # 5.2-§ IUPAK nomenklaturasi
    p.draw_rect((55, 659, 542.8, 731.5), color=None, fill=WHITE, width=0)
    S = 11.46
    p.draw_rect((545.6, 660, 566, 732), color=None, fill=WHITE, width=0)
    bullet(p, 66.6, 669.7)
    line(p, 74.4, 530, 669.7, [('Asosiy zanjir sifatida ', L, BLACK), ('ikkala qo‘sh bog‘ni ham o‘z ichiga olgan', LB, TEAL),
                               (' eng uzun zanjir tanlanadi.', L, BLACK)], S)
    line(p, 66.3, 530, 683.1, [('Nomi alkan nomidagi ', L, BLACK), ('-an', LB, TEAL), (' o‘rniga ', L, BLACK),
                               ('-diyen', LB, TEAL), (' qo‘shimchasi bilan hosil qilinadi: butan → ', L, BLACK),
                               ('butadiyen', LB, TEAL), ('.', L, BLACK)], S)
    bullet(p, 66.6, 699.5)
    line(p, 74.4, 530, 699.5, [('Zanjir ', L, BLACK), ('qo‘sh bog‘lar raqami eng kichik bo‘ladigan', LB, TEAL),
                               (' uchidan raqamlanadi. Qo‘sh bog‘ o‘rni', L, BLACK)], S)
    line(p, 66.3, 530, 713.0, [('raqamlari ', L, BLACK), ('nom oxirida', LB, BLACK), (' ko‘rsatiladi: ', L, BLACK),
                               ('butadiyen-1,3', LB, BLACK), ('. O‘rinbosarlar raqami ', L, BLACK),
                               ('nom boshida', LB, BLACK)], S)
    line(p, 66.3, None, 726.4, [('yoziladi.', L, BLACK)], S)
    p.draw_rect((403, 535.5, 500, 548.8), color=None, fill=rgb(180, 232, 232), width=0)   # jadval sarlavhasi
    put(p, 406.2, 544.5, 'IUPAK nomi', LB, S)
    d.save(out, garbage=3, deflate=True, use_objstms=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
