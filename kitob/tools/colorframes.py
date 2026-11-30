#!/usr/bin/env python3
"""Recolour frames by editing the colour operators in the page / form content streams (no overlays).

For every painted path the stream is parsed with a CTM-scale tracker:
  * stroked rectangle / rounded rectangle >= 10 pt (any colour except near-black / white)  -> stroke colour
  * path filled with the frame teal that is thin (< 4 pt: dashes, table lines) or a dashed outline
    (>= 100 segments, >= 30x30 pt)                                                         -> fill colour
The colour is switched just before the painting operator and restored right after it, so everything else keeps its colour,
and clip regions / hidden layers behave exactly as before.

Usage: recolor_frames2.py SRC.pdf DST.pdf [#RRGGBB]
"""
import sys, warnings, collections
warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Name, Operator, Array

src, dst = sys.argv[1:3]
NEW = sys.argv[3] if len(sys.argv) > 3 else "#FF3300"
nc = [int(NEW[i:i + 2], 16) / 255 for i in (1, 3, 5)]
TEAL = (0x12 / 255, 0xA0 / 255, 0xA3 / 255)
pdf = pikepdf.open(src)
stats = collections.Counter()
done = {}                                      # form objgen -> scale it was processed with
PAINT_S = {"S", "s", "B", "B*", "b", "b*"}
PAINT_F = {"f", "F", "f*", "B", "B*", "b", "b*"}

def mul(m, n):                                  # m, n = (a,b,c,d,e,f); result = m x n (n applied first)
    return (m[0]*n[0] + m[1]*n[2], m[0]*n[1] + m[1]*n[3], m[2]*n[0] + m[3]*n[2], m[2]*n[1] + m[3]*n[3],
            m[4]*n[0] + m[5]*n[2] + n[4], m[4]*n[1] + m[5]*n[3] + n[5]) if False else \
           (n[0]*m[0] + n[1]*m[2], n[0]*m[1] + n[1]*m[3], n[2]*m[0] + n[3]*m[2], n[2]*m[1] + n[3]*m[3],
            n[4]*m[0] + n[5]*m[2] + m[4], n[4]*m[1] + n[5]*m[3] + m[5])

def near(c, ref, tol=0.04):
    return c is not None and all(abs(float(a) - b) <= tol for a, b in zip(c, ref))

import colorsys
def is_teal(c):
    h, l, sa = colorsys.rgb_to_hls(*c)
    return 165 <= h * 360 <= 205 and sa >= 0.25 and 0.2 <= l <= 0.9

def dark_or_white(c):
    s = sum(c)
    return s < 0.45 or s > 2.85

def classify(path, scale):
    """path = dict(n_l, n_c, w, h, axis_ok, n_seg) in local units"""
    return None

def process(objs_stream, res, scale, is_page=False, page=None):
    """parse + edit one content stream; returns new instruction list"""
    ins = list(pikepdf.parse_content_stream(objs_stream))
    out = []
    ctm = (scale, 0, 0, scale, 0, 0)
    stack = []
    fill = stroke = None
    dashed = False
    # path state
    pts = []; nl = nc_ = nre = 0; axis_ok = True; cur = None; nseg = 0
    def reset():
        nonlocal pts, nl, nc_, nre, axis_ok, cur, nseg
        pts = []; nl = nc_ = nre = 0; axis_ok = True; cur = None; nseg = 0
    for operands, op in ins:
        o = str(op)
        if o == "q":
            stack.append((ctm, fill, stroke, dashed))
        elif o == "Q":
            if stack:
                ctm, fill, stroke, dashed = stack.pop()
        elif o == "d":
            dashed = len(operands[0]) > 0
        elif o == "cm":
            m = tuple(float(x) for x in operands)
            ctm = mul(m, ctm) if False else (m[0]*ctm[0] + m[1]*ctm[2], m[0]*ctm[1] + m[1]*ctm[3],
                                             m[2]*ctm[0] + m[3]*ctm[2], m[2]*ctm[1] + m[3]*ctm[3],
                                             m[4]*ctm[0] + m[5]*ctm[2] + ctm[4], m[4]*ctm[1] + m[5]*ctm[3] + ctm[5])
        elif o == "rg":
            fill = tuple(float(x) for x in operands)
        elif o == "RG":
            stroke = tuple(float(x) for x in operands)
        elif o in ("g", "G", "k", "K", "sc", "scn", "SC", "SCN", "cs", "CS"):
            if o in ("g", "k", "sc", "scn", "cs"): fill = None
            else: stroke = None
        elif o == "m":
            x, y = float(operands[0]), float(operands[1]); pts.append((x, y)); cur = (x, y)
        elif o == "l":
            x, y = float(operands[0]), float(operands[1])
            if cur and not (abs(x - cur[0]) < 1e-3 or abs(y - cur[1]) < 1e-3): axis_ok = False
            pts.append((x, y)); cur = (x, y); nl += 1; nseg += 1
        elif o in ("c", "v", "y"):
            v = [float(z) for z in operands]
            pts += [(v[i], v[i + 1]) for i in range(0, len(v), 2)]; cur = (v[-2], v[-1]); nc_ += 1; nseg += 1
        elif o == "re":
            x, y, w, h = (float(z) for z in operands)
            pts += [(x, y), (x + w, y + h)]; nre += 1; nseg += 4; nl += 4; cur = (x, y)
        elif o == "Do" and operands and res is not None and "/XObject" in res:
            nm = operands[0]
            xo = res.XObject.get(nm) if hasattr(res.XObject, "get") else None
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
        elif o in PAINT_S | PAINT_F | {"n"}:
            sc = ((ctm[0]**2 + ctm[1]**2) ** 0.5 + (ctm[2]**2 + ctm[3]**2) ** 0.5) / 2
            if pts and o != "n":
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                w = (max(xs) - min(xs)) * sc; h = (max(ys) - min(ys)) * sc
                set_s = set_f = False
                if o in PAINT_S and stroke is not None and is_teal(stroke):
                    rect = (nre == 1 and nl == 4 and nc_ == 0) or (nl >= 2 and nc_ >= 4 and nc_ % 4 == 0 and nc_ <= 64 and axis_ok)
                    if rect and w >= 10 and h >= 10:
                        set_s = True
                if (not set_s) and o in PAINT_S and stroke is not None and is_teal(stroke) and nc_ == 0 and nl >= 1 and axis_ok \
                        and max(w, h) >= 8 and min(w, h) < 1.0:
                    set_s = True; stats["straight lines"] += 1
                if o in PAINT_F and near(fill, TEAL):
                    if (min(w, h) < 4 and max(w, h) >= 0.3) or (nseg >= 100 and w >= 30 and h >= 30):
                        set_f = True
                if set_s:
                    out.append(([nc[0], nc[1], nc[2]], Operator("RG"))); stats["stroked frames"] += 1
                    if not dashed:
                        out.append(([Array([3.0, 2.4]), 0], Operator("d"))); stats["made dashed"] += 1
                if set_f:
                    out.append(([nc[0], nc[1], nc[2]], Operator("rg"))); stats["filled dash/line shapes"] += 1
                out.append((operands, op))
                if set_s:
                    out.append(([stroke[0], stroke[1], stroke[2]], Operator("RG")))
                    if not dashed:
                        out.append(([Array([]), 0], Operator("d")))
                if set_f:
                    out.append(([fill[0], fill[1], fill[2]], Operator("rg")))
                reset(); continue
            reset()
        elif o in ("W", "W*"):
            pass
        out.append((operands, op))
    return out

for pi, pg in enumerate(pdf.pages, 1):
    cs = pg.Contents if isinstance(pg.Contents, Array) else [pg.Contents]
    data = b"\n".join(c.read_bytes() for c in cs)
    tmp = pdf.make_stream(data)
    new = process(tmp, pg.get("/Resources"), 1.0, True, pg)
    pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(new))
pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
print(dict(stats), "| forms processed:", len(done))
