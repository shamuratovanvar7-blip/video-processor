#!/usr/bin/env python3
"""Recolour the whole teal/green family of the book to #0000FF and its tints.

Every rg / RG colour whose hue is in [HMIN, HMAX] (yellow-green .. cyan) and which is not grey is mapped:
   dark / saturated  -> #0000FF
   lighter tints     -> white mixed with #0000FF in the same lightness proportion (tint k = (1 - L) / 0.5, L = HLS lightness)
Exact colours listed in KEEP (+- tol) are left alone.  Raster pictures and shading (gradient) samples are not touched.
Usage: recolor_family.py SRC.pdf DST.pdf [--list]
"""
import sys, colorsys, warnings, collections, json
warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Name, Operator, Array

HMIN, HMAX, SMIN = 75.0, 200.0, 0.10
KEEP = [(0x87, 0xFD, 0x05)]
src, dst = sys.argv[1:3]
LIST = "--list" in sys.argv
pdf = pikepdf.open(src)
seen = set(); hist = collections.Counter(); mapped = {}

def conv(c):
    r, g, b = (float(x) for x in c)
    key = tuple(int(round(v * 255)) for v in (r, g, b))
    if any(all(abs(key[i] - k[i]) <= 3 for i in range(3)) for k in KEEP):
        return None
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    hd = h * 360
    if not (HMIN <= hd <= HMAX) or s < SMIN or l < 0.14 or l > 0.97:      # near-black shadows / near-white stay
        return None
    k = 1.0 if l <= 0.5 else max(0.0, min(1.0, (1 - l) / 0.5))
    new = (1 - k, 1 - k, 1.0)                       # white -> #0000FF
    mapped[key] = tuple(int(round(v * 255)) for v in new)
    return new

def fix(stream):
    out, ch = [], False
    for operands, op in pikepdf.parse_content_stream(stream):
        o = str(op)
        if o in ("rg", "RG") and len(operands) == 3:
            hist[tuple(int(round(float(x) * 255)) for x in operands)] += 1
            if not LIST:
                n = conv(operands)
                if n is not None:
                    operands = [n[0], n[1], n[2]]; ch = True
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
if LIST:
    fam = []
    for c, n in hist.most_common():
        r, g, b = (v / 255 for v in c); h, l, s = colorsys.rgb_to_hls(r, g, b)
        if HMIN <= h * 360 <= HMAX and s >= SMIN: fam.append((c, n))
    print("teal/green family colours:", len(fam))
    for c, n in fam[:60]: print("  #%02X%02X%02X  x%d" % (*c, n))
else:
    pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
    print("colours mapped:", len(mapped), "| operators changed:", sum(hist[k] for k in mapped))
    for k, v in sorted(mapped.items(), key=lambda t: -hist[t[0]])[:40]:
        print("  #%02X%02X%02X -> #%02X%02X%02X  x%d" % (*k, *v, hist[k]))
