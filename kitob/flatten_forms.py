"""Inline nested Form XObjects into each page's own content stream.

The book pages are forms inside forms (7 levels).  iPhone viewers render such pages slowly and
show a blurry preview meanwhile.  Every plain form call `/X Do` becomes
`q <Matrix> cm <BBox> re W n <form content> Q`, with the form's resources merged into the page
under fresh names.  Forms with a transparency group are kept as forms (inlining would change
compositing).  Run after prune_hidden.py.

usage: flatten_forms.py IN.pdf OUT.pdf
"""
import sys
import pikepdf
from pikepdf import Name, Operator

CATS = ('/Font', '/ExtGState', '/XObject', '/ColorSpace', '/Pattern', '/Shading', '/Properties')
STD_CS = {'/DeviceRGB', '/DeviceGray', '/DeviceCMYK', '/Pattern'}


class Flat:
    def __init__(self, pdf):
        self.pdf = pdf

    def page(self, pg):
        self.res = {c: pikepdf.Dictionary() for c in CATS}
        self.names = {}          # (cat, objgen or id) -> new name
        self.cnt = 0
        out = self.stream(pg.obj, pg.obj.get('/Resources'), 0)
        nr = pikepdf.Dictionary()
        for c in CATS:
            if len(self.res[c]):
                nr[c] = self.res[c]
        pg.Contents = self.pdf.make_stream(pikepdf.unparse_content_stream(out))
        pg.obj.Resources = nr

    def name(self, cat, res, nm):
        d = res.get(cat) if res is not None else None
        if d is None or nm not in d:
            return None
        obj = d[nm]
        key = (cat, obj.objgen if obj.is_indirect else (id(res), nm))
        if key not in self.names:
            self.cnt += 1
            new = '/%s%d' % (cat[1:3], self.cnt)
            self.names[key] = new
            self.res[cat][Name(new)] = obj
        return Name(self.names[key])

    def stream(self, obj, res, depth):
        out = []
        for a, o in pikepdf.parse_content_stream(obj):
            op = str(o)
            a = list(a)
            if op == 'Do':
                x = res['/XObject'].get(str(a[0])) if res is not None and '/XObject' in res else None
                if x is not None and x.get('/Subtype') == '/Form' and '/Group' not in x and depth < 40:
                    fm = x.get('/Matrix', pikepdf.Array([1, 0, 0, 1, 0, 0]))
                    bb = [float(v) for v in x.BBox]
                    out.append(([], Operator('q')))
                    out.append((list(fm), Operator('cm')))
                    out.append(([bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]], Operator('re')))
                    out.append(([], Operator('W')))
                    out.append(([], Operator('n')))
                    out += self.stream(x, x.get('/Resources') or res, depth + 1)
                    out.append(([], Operator('Q')))
                    continue
                nm = self.name('/XObject', res, str(a[0]))
                if nm is not None:
                    a[0] = nm
            elif op == 'Tf':
                nm = self.name('/Font', res, str(a[0]))
                if nm is not None:
                    a[0] = nm
            elif op == 'gs':
                nm = self.name('/ExtGState', res, str(a[0]))
                if nm is not None:
                    a[0] = nm
            elif op in ('cs', 'CS'):
                if str(a[0]) not in STD_CS:
                    nm = self.name('/ColorSpace', res, str(a[0]))
                    if nm is not None:
                        a[0] = nm
            elif op in ('scn', 'SCN'):
                if a and isinstance(a[-1], Name):
                    nm = self.name('/Pattern', res, str(a[-1]))
                    if nm is not None:
                        a[-1] = nm
            elif op == 'sh':
                nm = self.name('/Shading', res, str(a[0]))
                if nm is not None:
                    a[0] = nm
            elif op in ('BDC', 'DP') and len(a) > 1 and isinstance(a[1], Name):
                nm = self.name('/Properties', res, str(a[1]))
                if nm is not None:
                    a[1] = nm
            elif op == 'INLINE IMAGE':
                # inline images may name a colour space resource; keep resources reachable
                cs = res.get('/ColorSpace') if res is not None else None
                if cs is not None:
                    for k, v in cs.items():
                        if k not in self.res['/ColorSpace']:
                            self.res['/ColorSpace'][Name(k)] = v
            out.append((a, o))
        return out


def main():
    src, dst = sys.argv[1:3]
    pdf = pikepdf.open(src)
    f = Flat(pdf)
    for pg in pdf.pages:
        f.page(pg)
    pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    print('flattened', src, '->', dst)


if __name__ == '__main__':
    main()
