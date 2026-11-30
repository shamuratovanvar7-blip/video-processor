#!/usr/bin/env python3
"""Replace the teal family (#12A0A3, its light tints, the dark teal text colour) by another teal.
   base #12A0A3 -> NEW;  tints white*(1-k)+#12A0A3*k -> white*(1-k)+NEW*k;  dark text #0B7480 -> DARK.
Usage: retarget_teal.py SRC.pdf DST.pdf #NEW [#DARK]"""
import sys, colorsys, collections, warnings
warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Array, Name

src, dst, new = sys.argv[1:4]
h = lambda x: tuple(int(x[i:i + 2], 16) for i in (1, 3, 5))
NEW = h(new)
BASE = (0x12, 0xA0, 0xA3)
if len(sys.argv) > 4:
    DARK = h(sys.argv[4])
else:                                           # darker variant of NEW with the same hue
    hh, l, s = colorsys.rgb_to_hls(*(v / 255 for v in NEW))
    DARK = tuple(int(round(v * 255)) for v in colorsys.hls_to_rgb(hh, l * 0.72, s))
_cache = {}


SKIP = {(0x00, 0xCC, 0xFF), (0xFF, 0x33, 0x00)}          # frame colours chosen separately


def conv(c):
    if c in SKIP:
        return None
    if c in _cache:
        return _cache[c]
    r, g, b = (v / 255 for v in c)
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    out = None
    if 160 <= hh * 360 <= 205 and s >= 0.18:
        if c == BASE:
            out = NEW
        elif c == (0x0B, 0x74, 0x80):
            out = DARK
        elif l <= 0.45:
            out = NEW if l > 0.3 else DARK
        else:                                   # tint of the base teal
            k = max(0.0, min(1.0, (255 - c[0]) / (255 - BASE[0])))
            out = tuple(int(round(255 * (1 - k) + NEW[i] * k)) for i in range(3))
    _cache[c] = out
    return out


pdf = pikepdf.open(src); seen = set(); st = collections.Counter()


def fix(stream):
    out, ch = [], False
    for ops, op in pikepdf.parse_content_stream(stream):
        if str(op) in ("rg", "RG") and len(ops) == 3:
            c = tuple(int(round(float(x) * 255)) for x in ops)
            n = conv(c)
            if n is not None and n != c:
                ops = [n[0] / 255, n[1] / 255, n[2] / 255]; ch = True; st["#%02X%02X%02X->#%02X%02X%02X" % (*c, *n)] += 1
        out.append((ops, op))
    return out, ch


def walk(res):
    if res is None or "/XObject" not in res:
        return
    for k, v in res.XObject.items():
        if v.objgen in seen:
            continue
        seen.add(v.objgen)
        if v.get("/Subtype") == Name.Form:
            out, ch = fix(v)
            if ch:
                v.write(pikepdf.unparse_content_stream(out))
                for kk in ("/Filter", "/DecodeParms"):
                    if kk in v:
                        del v[kk]
            walk(v.get("/Resources"))


for pg in pdf.pages:
    cs = pg.Contents if isinstance(pg.Contents, Array) else [pg.Contents]
    tmp = pdf.make_stream(b"\n".join(c.read_bytes() for c in cs))
    out, ch = fix(tmp)
    if ch:
        pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
    walk(pg.get("/Resources"))
pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
print("operators changed:", sum(st.values()))
for k, v in st.most_common(8):
    print("  ", k, v)
