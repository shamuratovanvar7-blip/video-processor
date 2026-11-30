#!/usr/bin/env python3
"""Red frames (stroked rectangles / rounded rectangles >= 10 pt painted in a red colour) -> #FF3300 and a dashed line.
Arrows, plain lines and every other colour stay untouched.   Usage: redframes.py SRC.pdf DST.pdf
"""
import sys, collections, colorsys, warnings
warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Array, Name, Operator

src, dst = sys.argv[1:3]
NC = (1.0, 0x33 / 255, 0.0)
DASH = ([3.0, 2.4], 0)
pdf = pikepdf.open(src)
stats = collections.Counter()
done = {}
PAINT_S = {"S", "s", "B", "B*", "b", "b*"}


def is_red(c):
    r, g, b = c
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return (h * 360 >= 345 or h * 360 <= 25) and s >= 0.45 and 0.2 <= l <= 0.7 and r > 0.6 and g < 0.5 and b < 0.5

def process(stream, res, scale):
    ins = list(pikepdf.parse_content_stream(stream))
    out = []
    ctm = (scale, 0, 0, scale, 0, 0)
    stack = []
    fill = stroke = None
    pts = []; nl = nc_ = nre = 0; axis_ok = True; cur = None
    def reset():
        nonlocal pts, nl, nc_, nre, axis_ok, cur
        pts = []; nl = nc_ = nre = 0; axis_ok = True; cur = None
    for operands, op in ins:
        o = str(op)
        if o == "q":
            stack.append((ctm, fill, stroke))
        elif o == "Q":
            if stack:
                ctm, fill, stroke = stack.pop()
        elif o == "cm":
            m = tuple(float(x) for x in operands)
            ctm = (m[0]*ctm[0] + m[1]*ctm[2], m[0]*ctm[1] + m[1]*ctm[3], m[2]*ctm[0] + m[3]*ctm[2], m[2]*ctm[1] + m[3]*ctm[3],
                   m[4]*ctm[0] + m[5]*ctm[2] + ctm[4], m[4]*ctm[1] + m[5]*ctm[3] + ctm[5])
        elif o == "rg":
            fill = tuple(float(x) for x in operands)
        elif o == "RG":
            stroke = tuple(float(x) for x in operands)
        elif o in ("g", "k", "sc", "scn", "cs"):
            fill = None
        elif o in ("G", "K", "SC", "SCN", "CS"):
            stroke = None
        elif o == "m":
            x, y = float(operands[0]), float(operands[1]); pts.append((x, y)); cur = (x, y)
        elif o == "l":
            x, y = float(operands[0]), float(operands[1])
            if cur and not (abs(x - cur[0]) < 1e-3 or abs(y - cur[1]) < 1e-3): axis_ok = False
            pts.append((x, y)); cur = (x, y); nl += 1
        elif o in ("c", "v", "y"):
            v = [float(z) for z in operands]
            pts += [(v[i], v[i + 1]) for i in range(0, len(v), 2)]; cur = (v[-2], v[-1]); nc_ += 1
        elif o == "re":
            x, y, w, h = (float(z) for z in operands)
            pts += [(x, y), (x + w, y + h)]; nre += 1; nl += 4; cur = (x, y)
        elif o == "Do" and operands and res is not None and "/XObject" in res:
            xo = res.XObject.get(operands[0]) if hasattr(res.XObject, "get") else None
            if xo is not None and xo.get("/Subtype") == Name.Form:
                m = xo.get("/Matrix")
                fm = (1, 0, 0, 1, 0, 0) if m is None else tuple(float(x) for x in m)
                sc = ((ctm[0]**2 + ctm[1]**2) ** 0.5 + (ctm[2]**2 + ctm[3]**2) ** 0.5) / 2 * ((fm[0]**2 + fm[1]**2) ** 0.5)
                if xo.objgen not in done:
                    done[xo.objgen] = sc
                    sub = process(xo, xo.get("/Resources"), sc)
                    xo.write(pikepdf.unparse_content_stream(sub))
                    for k in ("/Filter", "/DecodeParms"):
                        if k in xo: del xo[k]
        elif o in PAINT_S or o in ("f", "F", "f*", "n"):
            sc = ((ctm[0]**2 + ctm[1]**2) ** 0.5 + (ctm[2]**2 + ctm[3]**2) ** 0.5) / 2
            if pts and o in PAINT_S and stroke is not None and is_red(stroke):
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                w = (max(xs) - min(xs)) * sc; h = (max(ys) - min(ys)) * sc
                rect = (nre == 1 and nl == 4 and nc_ == 0) or (nl >= 2 and nc_ >= 4 and nc_ % 4 == 0 and nc_ <= 64 and axis_ok)
                if rect and w >= 10 and h >= 10:
                    out.append(([NC[0], NC[1], NC[2]], Operator("RG")))
                    out.append(([Array(DASH[0]), DASH[1]], Operator("d")))
                    out.append((operands, op))
                    out.append(([Array([]), 0], Operator("d")))
                    out.append(([stroke[0], stroke[1], stroke[2]], Operator("RG")))
                    stats["red frames"] += 1
                    reset(); continue
            reset()
        out.append((operands, op))
    return out


for pg in pdf.pages:
    cs = pg.Contents if isinstance(pg.Contents, Array) else [pg.Contents]
    tmp = pdf.make_stream(b"\n".join(c.read_bytes() for c in cs))
    new = process(tmp, pg.get("/Resources"), 1.0)
    pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(new))
pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
print(dict(stats), "| forms:", len(done))
