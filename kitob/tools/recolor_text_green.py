#!/usr/bin/env python3
"""(1) every fill #87FD05 -> #01F9C6;  (2) TEXT drawn in #01F9C6 -> darker #007F63 (frames / fills stay #01F9C6).
Text = glyphs shown by Tj/TJ/'/" : the fill colour is switched just before the show operator and restored right after.
Usage: recolor_text_green.py SRC.pdf DST.pdf
"""
import sys, warnings, collections
warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Name, Operator, Array
src, dst = sys.argv[1:3]
h = lambda x: [int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)]
LIGHT, DARK, GREEN = h("#01F9C6"), h("#007F63"), h("#87FD05")
near = lambda c, r, t=0.012: c is not None and all(abs(a - b) <= t for a, b in zip(c, r))
pdf = pikepdf.open(src); seen = set(); st = collections.Counter()
SHOW = {"Tj", "TJ", "'", '"'}
def fix(stream):
    out, ch, fill, stack = [], False, None, []
    for operands, op in pikepdf.parse_content_stream(stream):
        o = str(op)
        if o == "q": stack.append(fill)
        elif o == "Q": fill = stack.pop() if stack else fill
        elif o in ("rg", "RG") and len(operands) == 3:
            c = [float(x) for x in operands]
            if near(c, GREEN):
                operands = [LIGHT[0], LIGHT[1], LIGHT[2]]; c = LIGHT; st["green->mint"] += 1; ch = True
            if o == "rg": fill = c
        elif o in ("g", "k", "sc", "scn", "cs"): fill = None
        elif o in SHOW and near(fill, LIGHT):
            out.append(([DARK[0], DARK[1], DARK[2]], Operator("rg")))
            out.append((operands, op))
            out.append(([LIGHT[0], LIGHT[1], LIGHT[2]], Operator("rg")))
            st["text darker"] += 1; ch = True
            continue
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
