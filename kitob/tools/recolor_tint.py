#!/usr/bin/env python3
"""Re-target the '#0000FF + white tints' family (r == g, b == 255) to another colour, keeping each tint's strength.
new = white*(1-k) + TARGET*k,  k = (255 - r) / 255.   Usage: recolor_tint.py SRC.pdf DST.pdf #TARGET
"""
import sys, warnings, collections
warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Name, Array
src, dst, tgt = sys.argv[1:4]
T = [int(tgt[i:i + 2], 16) / 255 for i in (1, 3, 5)]
pdf = pikepdf.open(src); seen = set(); mapped = collections.Counter()
def conv(c):
    r, g, b = (float(x) for x in c)
    if b < 0.98 or abs(r - g) > 0.006 or r > 0.985:
        return None
    k = 1 - r
    return [(1 - k) + T[i] * k for i in range(3)], k
def fix(stream):
    out, ch = [], False
    for operands, op in pikepdf.parse_content_stream(stream):
        if str(op) in ("rg", "RG") and len(operands) == 3:
            n = conv(operands)
            if n:
                mapped[round(n[1], 2)] += 1; operands = n[0]; ch = True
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
    out, ch = fix(pdf.make_stream(b"\n".join(c.read_bytes() for c in cs)))
    if ch: pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
    walk(pg.get("/Resources"))
pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
print("operators changed:", sum(mapped.values()), "| strengths:", len(mapped))
