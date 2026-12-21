"""Replace known raster figures by their vector redraws (alkenlar/vec/*.pdf).

Each image XObject of a listed pixel size is swapped, under the same name, for a Form XObject
that draws the vector page into the unit square (exactly where the image was drawn), so every
clip and transform around it stays as it was.  Run after flatten_forms.py.

usage: vectorize_rasters.py IN.pdf OUT.pdf
"""
import os, sys
import pikepdf
from pikepdf import Name

VEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'alkenlar', 'vec')
MAP = {(1550, 950): 'img950.pdf',     # Uglerodning sp2-gibridlanishi
       (1550, 587): 'img587.pdf',     # Etilen va propilen molekulalarida bog'lar (pi-bulut)
       (1150, 250): 'img250.pdf'}     # Bromli suvni rangsizlantirish


def main():
    src, dst = sys.argv[1:3]
    pdf = pikepdf.open(src)
    forms = {}

    def form_for(key):
        if key not in forms:
            v = pikepdf.open(os.path.join(VEC, MAP[key]))
            pg = v.pages[0]
            w, h = float(pg.mediabox[2]) - float(pg.mediabox[0]), float(pg.mediabox[3]) - float(pg.mediabox[1])
            f = pdf.copy_foreign(pg.as_form_xobject())
            f.Matrix = pikepdf.Array([1 / w, 0, 0, 1 / h, 0, 0])
            forms[key] = f
        return forms[key]

    n = 0
    seen = set()

    def walk(res):
        nonlocal n
        if res is None or '/XObject' not in res:
            return
        xo = res.XObject
        for k in list(xo.keys()):
            x = xo[k]
            if x.get('/Subtype') == '/Image':
                key = (int(x.get('/Width', 0)), int(x.get('/Height', 0)))
                if key in MAP:
                    xo[Name(k)] = form_for(key); n += 1
            elif x.get('/Subtype') == '/Form' and x.objgen not in seen:
                seen.add(x.objgen)
                walk(x.get('/Resources'))

    for pg in pdf.pages:
        walk(pg.obj.get('/Resources'))
    pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    print('vectorized', n, 'image references ->', dst)


if __name__ == '__main__':
    main()
