#!/usr/bin/env python3
"""Replace one RGB colour by another in every fill (rg) and stroke (RG) operator of all page / form content streams.
Usage: recolor_color.py SRC.pdf DST.pdf #OLD #NEW [tol]
"""
import sys, warnings, collections
warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Name, Operator, Array
src, dst, old, new = sys.argv[1:5]
tol = float(sys.argv[5]) if len(sys.argv) > 5 else 0.012
rgb = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
O, N = rgb(old), rgb(new)
pdf = pikepdf.open(src)
cnt = collections.Counter(); seen = set()
def fix(stream):
    ins = list(pikepdf.parse_content_stream(stream)); out = []; ch = False
    for operands, op in ins:
        if str(op) in ("rg", "RG") and len(operands) == 3 and all(abs(float(a) - b) <= tol for a, b in zip(operands, O)):
            operands = [N[0], N[1], N[2]]; cnt[str(op)] += 1; ch = True
        out.append((operands, op))
    return out, ch
def walk(res):
    if res is None or "/XObject" not in res: return
    for k, v in res.XObject.items():
        if v.objgen in seen: continue
        seen.add(v.objgen)
        if v.get("/Subtype") == Name.Form:
            out, ch = fix(v)
            if ch:
                v.write(pikepdf.unparse_content_stream(out))
                for kk in ("/Filter", "/DecodeParms"):
                    if kk in v: del v[kk]
            walk(v.get("/Resources"))
for pg in pdf.pages:
    cs = pg.Contents if isinstance(pg.Contents, Array) else [pg.Contents]
    tmp = pdf.make_stream(b"\n".join(c.read_bytes() for c in cs))
    out, ch = fix(tmp)
    if ch: pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
    walk(pg.get("/Resources"))
pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
print(dict(cnt), "| forms:", len(seen))
