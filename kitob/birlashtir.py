"""1-qism va 2-qismni bitta kitobga birlashtiradi (namuna: "Umumiy kimyo 1-kitob").

python3 birlashtir.py CHIQISH.pdf
Muqova, kitob ma'lumoti, So'zboshi, Mundarija; barcha betlarda bir xil sarlavha va pastki tasma,
ketma-ket raqamlash, mundarija havolalari va xatcho'plar.
"""
import os, subprocess, sys, tempfile
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = [os.path.join(HERE, n) for n in ('Organik_kimyo_1-qism_ramka.pdf', 'Organik_kimyo_2-qism.pdf')]
W, H = 595.28, 841.89
FRONT = 6                      # muqova, ma'lumot, So'zboshi, 3 bet Mundarija (juft son: chet hoshiyalari saqlanadi)
FD = '/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyretermes-%s.otf'
R, B, I = (pymupdf.Font(fontfile=FD % n) for n in ('regular', 'bold', 'italic'))
rgb = lambda r, g, b: (r / 255, g / 255, b / 255)
TEAL, LIGHT, YEL, CYAN = rgb(19, 187, 175), rgb(181, 234, 230), rgb(255, 255, 102), rgb(0, 204, 255)
NAVY, NAVY2, WHITE, BLACK, GREY = rgb(20, 32, 106), rgb(46, 42, 122), (1, 1, 1), (0, 0, 0), (.55, .55, .55)

# (bob raqami yoki None, mundarijadagi nom, yuqori yorliq, eski bet, [(§, nom, eski bet)])
ROM = 'I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII'.split()


def P(n, *items):
    return [('%d.%d-§' % (n, i + 1), t, p) for i, (t, p) in enumerate(items)]


CH = [
    (1, 'Kirish', None, 1, P(1, ('Predmet, tarix va moddalar', 1), ('Tuzilish nazariyasi va bog‘lar', 2),
        ('Oksidlanish darajasi, formulalar', 5), ('Tasnif, gomologiya, izomeriya', 7), ('Organik reaksiyalar', 10),
        ('Tahlil va hisoblash', 13))),
    (2, 'Alkanlar', None, 14, P(2, ('Alkanlarda oksidlanish darajasi', 17), ('Alkanlar izomeriyasi', 18),
        ('Alkanlar nomenklaturasi', 19), ('Tabiatda uchrashi', 24), ('Alkanlarning olinishi', 25),
        ('Alkanlarning fizik xossalari', 31), ('Alkanlarning kimyoviy xossalari', 32), ('Alkanlarning ishlatilishi', 37))),
    (3, 'Sikloalkanlar', None, 39, []),
    (4, 'Alkenlar', None, 49, P(4, ('Alkenlarning tuzilishi', 49), ('Nomenklaturasi va izomeriyasi', 52),
        ('Tabiatda tarqalishi', 59), ('Alkenlarning olinishi', 59), ('Fizik xossalari', 65))),
    (5, 'Alkadiyenlar', None, 75, P(5, ('Alkadiyenlarning tuzilishi', 75), ('Nomenklaturasi va izomeriyasi', 78),
        ('Olinish usullari', 80), ('Fizik xossalari', 81), ('Kimyoviy xossalari', 81))),
    (6, 'Kauchuk', None, 86, P(6, ('Tabiiy kauchuk', 86), ('Sintetik kauchuk', 87), ('Xossalari va vulkanizatsiya', 88))),
    (7, 'Alkinlar', None, 90, P(7, ('Alkinlarning tuzilishi', 90), ('Nomenklaturasi va izomeriyasi', 92),
        ('Olinish usullari', 94), ('Fizik xossalari', 95), ('Kimyoviy xossalari', 95), ('Ishlatilishi', 102))),
    (8, 'Arenlar', None, 103, P(8, ('Arenlarning tuzilishi', 103), ('Nomenklaturasi va izomeriyasi', 106),
        ('Olinishi', 107), ('Fizik va kimyoviy xossalari', 110), ('Stirol', 117))),
    (None, 'Uglevodorodlarning tabiiy manbalari', 'Tabiiy manbalar', 120, []),
    (9, 'Spirtlar', None, 127, P(9, ('Kislorodli organik birikmalar', 127), ('Spirtlar va ularning turlari', 127),
        ('Nomenklaturasi va izomeriyasi', 131), ('Olinishi', 133), ('Fizik xossalari', 135),
        ('Kimyoviy xossalari', 136), ('Ishlatilishi', 141))),
    (10, 'Ko‘p atomli spirtlar', None, 143, P(10, ('Ta’rifi, nomenklaturasi va izomeriyasi', 143),
        ('Tuzilishi va fizik xossalari', 144), ('Olinishi', 146), ('Kimyoviy xossalari', 148), ('Ishlatilishi', 153))),
    (11, 'Oddiy efirlar', None, 154, P(11, ('Ta’rifi, klassifikatsiyasi va tuzilishi', 154),
        ('Nomenklaturasi va izomeriyasi', 156), ('Fizik xossalari va olinishi', 157),
        ('Kimyoviy xossalari va ishlatilishi', 158))),
    (12, 'Fenollar va aromatik spirtlar', None, 160, P(12, ('Fenollarning ta’rifi, nomenklaturasi va izomeriyasi', 160),
        ('Fenollarning tuzilishi va fizik xossalari', 163), ('Fenollarning olinishi', 165),
        ('Fenollarning kimyoviy xossalari', 166), ('Fenollarning ishlatilishi', 171), ('Aromatik spirtlar', 171))),
    (13, 'Aldegidlar va ketonlar', None, 176, P(13, ('Ta’rifi, nomenklaturasi va izomeriyasi', 176),
        ('Tuzilishi va fizik xossalari', 177), ('Olinishi', 179), ('Kimyoviy xossalari', 180), ('Ishlatilishi', 181),
        ('Ketonlar', 182))),
    (14, 'Karbon kislotalar', None, 185, P(14, ('Karbon kislotalar: ta’rifi va klassifikatsiyasi', 185),
        ('Bir asosli to‘yingan karbon kislotalar', 185), ('Bir asosli to‘yinmagan karbon kislotalar', 195),
        ('Ikki asosli (dikarbon) kislotalar', 200), ('Aromatik karbon kislotalar', 202), ('Gidroksi kislotalar', 207))),
    (15, 'Murakkab efirlar', None, 209, P(15, ('Ta’rifi, nomenklaturasi va tuzilishi', 209),
        ('Olinishi va kimyoviy xossalari', 211))),
    (16, 'Yog‘lar', None, 214, P(16, ('Yog‘larning ta’rifi, tuzilishi va tarkibi', 214),
        ('Nomenklatura, tarkibi va olinishi', 214), ('Kimyoviy xossalari', 216))),
    (17, 'Uglevodlar', None, 219, P(17, ('Uglevodlar haqida', 219), ('Monosaxaridlar', 219), ('Disaxaridlar', 224),
        ('Oligosaxaridlar', 226), ('Sifat reaksiyalari', 227), ('Polisaxaridlar', 227))),
    (18, 'Nitrobirikmalar va aminlar', None, 234, [('', 'Aminlar', 239)]),
    (19, 'Aminokislotalar', None, 246, []),
    (20, 'Peptidlar va oqsillar', None, 252, [('', 'Oqsillar', 258)]),
    (21, 'Yuqori molekulyar birikmalar', None, 265, P(21, ('Polimerlar haqida umumiy ma’lumot', 265),
        ('Polimerlanish va polikondensatsiya', 266), ('Kauchuklar, plastmassalar va tolalar', 269),
        ('Xossalari va ishlatilishi', 271))),
    (22, 'Ilovalar', None, 275, P(22, ('Galogenalkanlarning reaksiyalari', 275), ('Umumiy formulalar va Mr', 277),
        ('Yonish reaksiyalari', 279), ('Sifat reaksiyalar', 280))),
]


def bar_name(c):
    return c[1] if c[0] is None else '%s-bob. %s' % (ROM[c[0] - 1], c[1])


# ---------------------------------------------------------------- bezaklar
def rrect(pg, x0, y0, x1, y1, fill, r, color=None, width=1, dashes=None):
    pg.draw_rect((x0, y0, x1, y1), fill=fill, color=color, width=width if color else 0, dashes=dashes,
                 radius=min(.5, r / min(x1 - x0, y1 - y0)))


def text(pg, x, y, s, font=R, size=11, color=BLACK, track=0):
    tw = pymupdf.TextWriter(pg.rect, color=color)
    if not track:
        tw.append((x, y), s, font=font, fontsize=size)
    else:
        for ch in s:
            tw.append((x, y), ch, font=font, fontsize=size)
            x += font.text_length(ch, size) + track
    tw.write_text(pg)


def tlen(s, font, size, track=0):
    return font.text_length(s, size) + track * max(0, len(s) - 1)


def band(pg, y0, y1, odd):
    if odd:
        rrect(pg, -12, y0, 24, y1, TEAL, 10)
        rrect(pg, 33.8, y0, W + 12, y1, TEAL, 10)
    else:
        rrect(pg, -12, y0, 561, y1, TEAL, 10)
        rrect(pg, 570.7, y0, W + 12, y1, TEAL, 10)


def logo(pg, cx, cy):
    pg.draw_circle((cx, cy), 10.1, fill=WHITE, color=None, width=0)
    c = pymupdf.Point(cx, cy)
    for ang in (0, 60, -60):
        sh = pg.new_shape()
        sh.draw_oval((cx - 7.1, cy - 2.85, cx + 7.1, cy + 2.85))
        sh.finish(color=TEAL, width=.92, fill=None, morph=(c, pymupdf.Matrix(ang)))
        sh.commit()
    pg.draw_circle(c, 1.55, fill=CYAN, color=None, width=0)


def header(pg, n, ch):
    odd = n % 2 == 1
    band(pg, 24.8, 45, odd)
    track = (50 - R.text_length('NANO', 11.5)) / 3
    if odd:
        logo(pg, 80, 34.9)
        text(pg, 96, 38.9, 'NANO', size=11.5, color=WHITE, track=track)
    else:
        logo(pg, 515, 34.9)
        text(pg, 450, 38.9, 'NANO', size=11.5, color=WHITE, track=track)
    if ch is None:
        return
    num, title = ch[0], ch[2] or ch[1]
    tl = R.text_length(title, 12.5)
    wid = (31.1 if num else 14) + tl + 13.6
    x0 = 552.4 - wid if odd else 43.1
    rrect(pg, x0, 22.1, x0 + wid, 47.6, YEL, 12.7, color=CYAN, width=.75, dashes='[2.25 1.8] 0')
    if num:
        cx = x0 + 14.9
        pg.draw_circle((cx, 34.85), 8.6, fill=TEAL, color=None, width=0)
        text(pg, cx - R.text_length(str(num), 11) / 2, 38.7, str(num), size=11, color=WHITE)
    text(pg, x0 + (31.1 if num else 14), 39.2, title, size=12.5)


def footer(pg, n):
    odd = n % 2 == 1
    band(pg, 795.7, 816, odd)
    a, b = 'SHAMURATOV ANVAR', 'ORGANIK KIMYO'
    tr = (165.4 - R.text_length(a, 11)) / (len(a) - 1)
    la, lb = tlen(a, R, 11, tr), tlen(b, R, 11, tr)
    x = 512 - (la + 22.4 + lb) if odd else 82
    text(pg, x, 809.8, a, size=11, color=WHITE, track=tr)
    pg.draw_circle((x + la + 11.5, 806.2), 2.5, fill=YEL, color=None, width=0)
    text(pg, x + la + 22.4, 809.8, b, size=11, color=WHITE, track=tr)
    cx = 546 if odd else 49.2
    pg.draw_circle((cx, 805.8), 18.1, fill=YEL, color=TEAL, width=1.1)
    text(pg, cx - R.text_length(str(n), 14) / 2, 810.6, str(n), size=14)


def strip_old(doc, pg):
    """Eski sarlavha va pastki tasmani qirqib tashlaydi (matn qatlami o'z joyida qoladi)."""
    pg.wrap_contents()
    xrefs = pg.get_contents()
    head, tail = doc.get_new_xref(), doc.get_new_xref()
    for x, s in ((head, b'q 0 %.2f %.2f %.2f re W n\n' % (H - 781.8, W, 781.8 - 52)), (tail, b'\nQ\n')):
        doc.update_object(x, '<<>>')
        doc.update_stream(x, s)
    doc.xref_set_key(pg.xref, 'Contents', '[%s]' % ' '.join('%d 0 R' % x for x in [head, *xrefs, tail]))


# ---------------------------------------------------------------- old betlar
def cover(pg):
    pg.draw_rect((0, 0, W, 14), fill=TEAL, color=None, width=0)
    pg.draw_rect((0, H - 14, W, H), fill=TEAL, color=None, width=0)

    def mid(y, s, font, size, color):
        text(pg, (W - font.text_length(s, size)) / 2, y, s, font, size, color)

    mid(100, 'ANVAR SHAMURATOV', B, 16, NAVY)
    size = min(56, 450 / B.text_length('ORGANIK KIMYO', 1))
    mid(250, 'ORGANIK KIMYO', B, size, NAVY2)
    rrect(pg, 227.5, 272, 367.5, 302, YEL, 15, color=CYAN, width=.8)
    mid(292.5, '2-kitob', B, 17, NAVY)
    mid(334, 'Uslubiy qo‘llanma', I, 15, BLACK)
    art = pymupdf.open(os.path.join(HERE, 'qosh', 'muqova_rasm.pdf'))      # namunadagi muqova rasmi (vektor)
    pg.show_pdf_page(pymupdf.Rect(162, 384.5, 433, 655.5), art, 0)
    mid(770, 'Urganch – 2027', R, 15, BLACK)


def toc_pages(new_page):
    rows = []
    for c in CH:
        rows.append(('bob', '', bar_name(c), c[3]))
        rows += [('par', a, t, p) for a, t, p in c[4]]
    for step in [s / 10 for s in range(160, 130, -1)]:      # 3 betga sig'adigan eng keng qadam
        pages, y, cur = [], 0, None
        for i, row in enumerate(rows):
            barh = step * 1.36
            need = barh + step * 1.45 if row[0] == 'bob' else step
            if row[0] == 'bob' and i + 1 < len(rows) and rows[i + 1][0] == 'bob':
                need = barh
            if cur is None or y + need > 779:
                cur = []
                pages.append(cur)
                y = 150 if len(pages) == 1 else 60
            if row[0] == 'bob':
                y += step * .24 if cur else 0
                cur.append((row, y, barh))
                y += barh + step * .2
            else:
                cur.append((row, y, step))
                y += step
        if len(pages) == 3:
            break
    assert len(pages) == 3, len(pages)
    links = []
    for k, items in enumerate(pages):
        pg = new_page(4 + k)
        if k == 0:
            rrect(pg, 57, 74, 538, 132, LIGHT, 17)
            text(pg, (W - R.text_length('Mundarija', 27)) / 2, 112, 'Mundarija', size=27)
        for (kind, lab, title, old), y, h in items:
            num = str(old + FRONT)
            if kind == 'bob':
                rrect(pg, 57, y, 538, y + h, LIGHT, 8)
                base = y + h / 2 + 4.2
                text(pg, 68, base, title, B, 12, NAVY)
                text(pg, 527 - B.text_length(num, 12), base, num, B, 12, NAVY)
            else:
                base = y + h / 2 + 3.6
                text(pg, 79, base, lab, size=11, color=TEAL)
                text(pg, 122, base, title, size=11)
                text(pg, 527 - R.text_length(num, 11), base, num, size=11)
                x0, x1 = 122 + R.text_length(title, 11) + 4, 527 - R.text_length('000', 11) - 4
                dot = R.text_length(' .', 9)
                nd = int((x1 - x0) / dot)
                if nd > 0:
                    text(pg, x1 - nd * dot, base, ' .' * nd, size=9, color=GREY)
            links.append((3 + k, pymupdf.Rect(57, y, 538, y + h), old + FRONT - 1))
    print('mundarija qadami', step)
    return links


def main(out):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', '-output-directory', tmp,
                        os.path.join(HERE, 'qosh', 'old.tex')], check=True, stdout=subprocess.DEVNULL)
        front = pymupdf.open(os.path.join(tmp, 'old.pdf'))
        doc = pymupdf.open()
        cover(doc.new_page(width=W, height=H))
        doc.insert_pdf(front)

        def new_page(n):
            return doc.new_page(width=W, height=H)

        links = toc_pages(new_page)
        assert len(doc) == FRONT, len(doc)
        for n in range(2, FRONT + 1):
            if n > 2:
                header(doc[n - 1], n, None)
            footer(doc[n - 1], n)
        for path in PARTS:
            src = pymupdf.open(path)
            doc.insert_pdf(src, links=False, annots=False)
        for i in range(FRONT, len(doc)):
            n, old = i + 1, i + 1 - FRONT
            ch = [c for c in CH if c[3] <= old][-1]
            pg = doc[i]
            strip_old(doc, pg)
            header(pg, n, ch)
            footer(pg, n)
        for src_page, rect, target in links:
            doc[src_page].insert_link({'kind': pymupdf.LINK_GOTO, 'from': rect, 'page': target, 'to': pymupdf.Point(0, 0)})
        outline = [[1, 'Muqova', 1], [1, 'So‘zboshi', 3], [1, 'Mundarija', 4]]
        for c in CH:
            outline.append([1, bar_name(c), c[3] + FRONT])
            outline += [[2, (a + ' ' + t).strip(), p + FRONT] for a, t, p in c[4]]
        doc.set_toc(outline)
        doc.set_metadata({'title': 'Organik kimyo', 'author': 'Anvar Shamuratov'})
        doc.save(out, garbage=4, deflate=True, use_objstms=1)
    print(len(doc), 'bet', os.path.getsize(out) / 1e6, 'MB')


if __name__ == '__main__':
    main(sys.argv[1])
