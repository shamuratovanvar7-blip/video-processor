#!/usr/bin/env python3
"""Restore filled shapes whose colour was changed on request earlier (light callout boxes that became solid mint).

For every page that still has the original layout, each filled path of SRC whose page-space bounding box equals the bounding box
of a filled drawing of ORIG (+-1.5 pt) and whose current colour is the mint / teal accent is painted again in the colour that the
ORIGINAL file used there.  Paths are located by tracking the full CTM through page streams and nested forms.
Usage: restore_fills.py ORIG.pdf SRC.pdf DST.pdf
"""
import sys, collections, warnings
warnings.filterwarnings("ignore")
import pikepdf, pymupdf
from pikepdf import Array, Name, Operator

orig_path, src, dst = sys.argv[1:4]
odoc = pymupdf.open(orig_path)
MINT = (1, 249, 198)
TEAL = (0x12, 0xA0, 0xA3)


def key(r):
    return (round(r[0] / 1.5), round(r[1] / 1.5), round(r[2] / 1.5), round(r[3] / 1.5))


def orig_fills(pn):
    out = []
    if pn >= len(odoc):
        return out
    for dr in odoc[pn].get_drawings():
        f = dr.get("fill")
        if f is None or dr["rect"].width < 3 or dr["rect"].height < 3:
            continue
        r = dr["rect"]
        out.append(((r.x0, r.y0, r.x1, r.y1), tuple(int(round(v * 255)) for v in f[:3])))
    return out


def lookup(ofills, r, tol=2.2):
    best = None
    # 1) same position
    for rr, c in ofills:
        d = max(abs(rr[0] - r[0]), abs(rr[1] - r[1]), abs(rr[2] - r[2]), abs(rr[3] - r[3]))
        if d <= tol and (best is None or d < best[0]):
            best = (d, c)
    if best:
        return best[1]
    # 2) same size (shifted duplicates of the same shape): accept only when the original colour for that size is unambiguous
    cols = {c for rr, c in ofills if abs((rr[2] - rr[0]) - (r[2] - r[0])) <= 1.5 and abs((rr[3] - rr[1]) - (r[3] - r[1])) <= 1.5}
    if len(cols) == 1:
        return next(iter(cols))
    light = [c for rr, c in ofills if abs((rr[2] - rr[0]) - (r[2] - r[0])) <= 1.5 and abs((rr[3] - rr[1]) - (r[3] - r[1])) <= 1.5 and c not in (TEAL, MINT)]
    if light and 70 < r[1] < 770 and r[2] - r[0] >= 60 and r[3] - r[1] >= 14 and (r[2] - r[0]) < 560:
        return collections.Counter(light).most_common(1)[0][0]
    return None
    best = None
    for rr, c in ofills:
        d = max(abs(rr[0] - r[0]), abs(rr[1] - r[1]), abs(rr[2] - r[2]), abs(rr[3] - r[3]))
        if d <= tol and (best is None or d < best[0]):
            best = (d, c)
    return best[1] if best else None


def mul(m, n):                       # row vectors: point * m * n
    return (m[0] * n[0] + m[1] * n[2], m[0] * n[1] + m[1] * n[3], m[2] * n[0] + m[3] * n[2], m[2] * n[1] + m[3] * n[3],
            m[4] * n[0] + m[5] * n[2] + n[4], m[4] * n[1] + m[5] * n[3] + n[5])


PAINT_F = {"f", "F", "f*", "B", "B*", "b", "b*"}
stats = collections.Counter()
pdf = pikepdf.open(src)
seen = {}


def process(stream, res, ctm, H, ofills):
    ins = list(pikepdf.parse_content_stream(stream))
    out, stack = [], []
    fill = None
    pts = []
    changed = False
    for operands, op in ins:
        o = str(op)
        if o == "q":
            stack.append((ctm, fill))
        elif o == "Q":
            if stack:
                ctm, fill = stack.pop()
        elif o == "cm":
            ctm = mul(tuple(float(x) for x in operands), ctm)
        elif o == "rg":
            fill = tuple(int(round(float(x) * 255)) for x in operands)
        elif o in ("g", "k", "sc", "scn", "cs"):
            fill = None
        elif o == "m" or o == "l":
            pts.append((float(operands[0]), float(operands[1])))
        elif o in ("c", "v", "y"):
            v = [float(z) for z in operands]
            pts += [(v[i], v[i + 1]) for i in range(0, len(v), 2)]
        elif o == "re":
            x, y, w, h = (float(z) for z in operands)
            pts += [(x, y), (x + w, y + h), (x + w, y), (x, y + h)]
        elif o == "Do" and operands and res is not None and "/XObject" in res:
            xo = res.XObject.get(operands[0])
            if xo is not None and xo.get("/Subtype") == Name.Form:
                m = xo.get("/Matrix")
                fm = (1, 0, 0, 1, 0, 0) if m is None else tuple(float(x) for x in m)
                fctm = mul(fm, ctm)
                tag = (xo.objgen, tuple(round(v, 2) for v in fctm))
                if tag not in seen:
                    seen[tag] = True
                    sub, ch = process(xo, xo.get("/Resources"), fctm, H, ofills)
                    if ch:
                        xo.write(pikepdf.unparse_content_stream(sub))
                        for k in ("/Filter", "/DecodeParms"):
                            if k in xo:
                                del xo[k]
        elif o in PAINT_F and pts:
            if fill is not None and (fill == MINT or fill == TEAL):
                xs, ys = [], []
                for x, y in pts:
                    X = ctm[0] * x + ctm[2] * y + ctm[4]
                    Y = ctm[1] * x + ctm[3] * y + ctm[5]
                    xs.append(X); ys.append(H - Y)
                r = (min(xs), min(ys), max(xs), max(ys))
                if r[2] - r[0] >= 20 and r[3] - r[1] >= 8:
                    c = lookup(ofills, r)
                    if c is not None:
                        if c != TEAL and c != MINT and c != (255, 255, 255) and not (c[2] >= 250 and abs(c[0] - c[1]) < 4) and c != (135, 253, 5):
                            out.append(([c[0] / 255, c[1] / 255, c[2] / 255], Operator("rg")))
                            out.append((operands, op))
                            out.append(([fill[0] / 255, fill[1] / 255, fill[2] / 255], Operator("rg")))
                            stats["#%02X%02X%02X->#%02X%02X%02X" % (*fill, *c)] += 1
                            changed = True
                            pts = []
                            continue
            pts = []
        elif o in ("S", "s", "n") or o in PAINT_F:
            pts = []
        out.append((operands, op))
    return out, changed


for pi, pg in enumerate(pdf.pages):
    H = float(pg.MediaBox[3]) - float(pg.MediaBox[1])
    ofills = orig_fills(pi)
    cs = pg.Contents if isinstance(pg.Contents, Array) else [pg.Contents]
    tmp = pdf.make_stream(b"\n".join(c.read_bytes() for c in cs))
    new, ch = process(tmp, pg.get("/Resources"), (1, 0, 0, 1, 0, 0), H, ofills)
    if ch:
        pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(new))
pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
print("restored fills:", sum(stats.values()))
for k, v in stats.most_common(12):
    print("  ", k, v)
