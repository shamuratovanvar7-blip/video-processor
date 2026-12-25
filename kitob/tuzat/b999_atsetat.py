"""181–195-betlarda qolgan "asetat/asetil" yozuvlari -> "atsetat/atsetil" (kitobda bir xil bo'lsin)."""
import pymupdf

from lib import BLACK, GREY, L, L10, LM, put

L9 = pymupdf.Font(fontfile=LM % '9-regular')


def apply(bk):
    def swap(n, x0, base, x1, s, font, size, color=BLACK, center=False, fit=None):
        pg = bk.page(n)
        w = font.text_length(s, size)
        a = (x0 + x1) / 2 - w / 2 if center else x0
        b = max(x1, a + w) if fit is None else fit
        pg.draw_rect((min(a, x0) - .4, base - 8.7, b + .4, base + 2.9), color=None, fill=(1, 1, 1), width=0)
        put(pg, a, base, s, font, size, color, x1=fit)

    G = dict(font=L10, size=11.03, color=GREY, center=True)
    swap(181, 380.3, 272.8, 441.3, 'benzil atsetat', **G)
    swap(181, 57.6, 286.4, 192.9, 'benzil atsetat — yasmin hidi', L10, 11.03, GREY)
    swap(185, 124.3, 693.7, 184.3, 'kalsiy atsetat', **G)
    swap(186, 290.6, 598.0, 367.4, 'ammoniy atsetat', **G)
    swap(189, 164.4, 498.3, 224.5, 'kalsiy atsetat', **G)
    swap(194, 460.0, 335.3, 538.5, 'formiat, atsetat,', L, 11.53, fit=538.5)
    swap(194, 464.6, 418.8, 488.9, 'atsetat', L9, 9.03)
    swap(194, 292.6, 571.0, 319.0, 'atsetil', L, 11.53, fit=320.3)
    swap(195, 245.2, 135.7, 299.5, 'metilatsetat', L, 11.53)
    swap(195, 245.2, 281.0, 290.0, 'etilatsetat', L, 11.53)
