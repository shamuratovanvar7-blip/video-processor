"""Xatolar ro'yxatini tuzatish uchun umumiy yordamchilar (kitob = birlashtirilgan kitob bet raqami).

Har bir modul tuzat/bNNN_MMM.py faqat `def apply(bk): ...` beradi va faqat o'z betlarini o'zgartiradi.
  bk.page(n)              n-betning (tegishli qism PDF dagi) jonli pymupdf sahifasi
  bk.copy(n, rect, m, xy) ASL nusxadagi n-bet bo'lagini (vektor) m-betga, chap yuqori burchagi xy ga qo'yadi
  bk.cover(n, rect, color)
  put / line / bullet     matn yozish (TextWriter; shrift nomi to'qnashuvi bo'lmaydi)
Redaction ISHLATILMAYDI (yonidagi so'zlarni o'chirib yuboradi): ustidan bo'yab, qayta yozing.
"""
import pymupdf

TG = '/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyretermes-%s.otf'
LM = '/usr/share/texmf/fonts/opentype/public/lm/lmroman%s.otf'
T, TB, TI = (pymupdf.Font(fontfile=TG % n) for n in ('regular', 'bold', 'italic'))
L, LB, L10, L10B = (pymupdf.Font(fontfile=LM % n) for n in ('12-regular', '12-bold', '10-regular', '10-bold'))


def rgb(r, g, b):
    return (r / 255, g / 255, b / 255)


BLACK, TEAL, GREY, NAVY, WHITE = (0, 0, 0), rgb(19, 143, 148), rgb(142, 142, 142), rgb(20, 32, 106), (1, 1, 1)


def put(pg, x0, base, s, font, size, color=BLACK, x1=None):
    """s ni (x0, base) nuqtadan yozadi; x1 berilsa eni x1 gacha cho'ziladi/qisiladi"""
    tw = pymupdf.TextWriter(pg.rect, color=color)
    tw.append((x0, base), s, font=font, fontsize=size)
    sx = (x1 - x0) / font.text_length(s, size) if x1 else 1
    tw.write_text(pg, morph=(pymupdf.Point(x0, base), pymupdf.Matrix(sx, 1)))


def bullet(pg, x, base):
    pg.draw_polyline([(x, base - 7.4), (x + 6, base - 3.7), (x, base), (x, base - 7.4)],
                     color=None, fill=NAVY, width=0)


def line(pg, x0, x1, base, parts, size):
    """parts: (matn, shrift, rang[, o'lcham, pastga]); so'z oralig'i x1 gacha tekislanadi (x1=None: oddiy)."""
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
    return x


class Book:
    def __init__(self, p1, p2):
        self.docs = [pymupdf.open(p1), pymupdf.open(p2)]
        self.frozen = [pymupdf.open(p1), pymupdf.open(p2)]
        self.wrapped = set()

    @staticmethod
    def locate(n):
        old = n - 6                       # qismlardagi eski bet raqami
        return (0, old - 1) if old <= 142 else (1, old - 143)

    def page(self, n):
        q, i = self.locate(n)
        pg = self.docs[q][i]
        if (q, i) not in self.wrapped:
            pg.wrap_contents()
            self.wrapped.add((q, i))
        return self.docs[q][i]

    def cover(self, n, rect, color=WHITE, radius=None):
        self.page(n).draw_rect(pymupdf.Rect(rect), color=None, fill=color, width=0, radius=radius)

    def copy(self, n, rect, m, xy):
        q, i = self.locate(n)
        r = pymupdf.Rect(rect)
        dst = pymupdf.Rect(xy[0], xy[1], xy[0] + r.width, xy[1] + r.height)
        self.page(m).show_pdf_page(dst, self.frozen[q], i, clip=r)
