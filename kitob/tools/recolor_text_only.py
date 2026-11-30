#!/usr/bin/env python3
"""Recolour TEXT only: glyphs drawn in colour OLD (+-tol) get colour NEW (fill colour is switched around Tj/TJ/'/\" only).
Usage: recolor_text_only.py SRC.pdf DST.pdf #OLD #NEW
"""
import sys, warnings, collections
warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Name, Operator, Array
src, dst, old, new = sys.argv[1:5]
h = lambda x: [int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)]
O, N = h(old), h(new)
near = lambda c, r, t=0.012: c is not None and all(abs(a - b) <= t for a, b in zip(c, r))
pdf = pikepdf.open(src); seen = set(); st = collections.Counter(); SHOW = {"Tj", "TJ", "'", '"'}
def fix(stream):
    out, ch, fill, stack = [], False, None, []
    for operands, op in pikepdf.parse_content_stream(stream):
        o = str(op)
        if o == "q": stack.append(fill)
        elif o == "Q": fill = stack.pop() if stack else fill
        elif o == "rg" and len(operands) == 3: fill = [float(x) for x in operands]
        elif o in ("g", "k", "sc", "scn", "cs"): fill = None
        elif o in SHOW and near(fill, O):
            out.append((N[:], Operator("rg"))); out.append((operands, op)); out.append((fill[:], Operator("rg")))
            st["text shows"] += 1; ch = True; continue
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
print(dict(st))
