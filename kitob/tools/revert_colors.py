#!/usr/bin/env python3
"""Bring a book back to the ORIGINAL teal palette (as in the 3rd part):
   #01F9C6 and its tints  -> #12A0A3 and the original light teal tints (#B5E7E9, #DDF0F2, #E6F4F5 ...)
   #0000E6 (term / link text) -> #0B7480
The forward recolouring (family -> #0000FF -> #01F9C6 tints) is re-computed for every original palette colour, so the inverse is exact
for all colours that came from the original design; unknown mint tints are interpolated by their tint strength.
Usage: revert_colors.py SRC.pdf DST.pdf
"""
import sys, colorsys, collections, warnings
warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Array, Name, Operator

ORIG = [(0x12, 0xA0, 0xA3), (0x0B, 0x74, 0x80), (0xB5, 0xE7, 0xE9), (0xDD, 0xF0, 0xF2), (0xE6, 0xF4, 0xF5), (0xD6, 0xEB, 0xF5),
        (0x9F, 0xD6, 0xD8), (0xE4, 0xF4, 0xF5), (0x32, 0x72, 0x74), (0x36, 0x93, 0x96), (0xA8, 0xDE, 0xE0), (0x98, 0xE4, 0xE6),
        (0x15, 0x7F, 0x8A), (0x11, 0x89, 0x8C), (0xA9, 0xE0, 0xE3), (0x1A, 0xA0, 0xB8), (0x8F, 0xD3, 0xD6), (0xBF, 0xE8, 0xEC),
        (0x9E, 0xD8, 0xDB), (0x7F, 0xC7, 0xCB), (0x9F, 0xD6, 0xCF), (0xA9, 0xDD, 0xE3), (0xB9, 0xF0, 0xB9), (0xE3, 0xF5, 0xE3),
        (0xC8, 0xF0, 0xC8), (0xE8, 0xF6, 0xE8), (0x3A, 0xA0, 0x8A)]
MINT = (1, 249, 198)
HMIN, HMAX, SMIN = 75.0, 200.0, 0.10


def forward(c):
    r, g, b = (v / 255 for v in c)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if not (HMIN <= h * 360 <= HMAX) or s < SMIN or l < 0.14 or l > 0.97:
        return None
    k = 1.0 if l <= 0.5 else max(0.0, min(1.0, (1 - l) / 0.5))
    k2 = k                                               # blue tint: (1-k, 1-k, 1) -> mint tint of the same strength
    return tuple(int(round(255 * ((1 - k2) + (MINT[i] / 255) * k2))) for i in range(3)), k2


TABLE = {}                                               # new colour -> original colour
for oc in ORIG:
    f = forward(oc)
    if f is None:
        continue
    new, k = f
    if new == MINT:
        continue                                         # dark colours all collapse to mint -> handled below
    TABLE.setdefault(new, oc)
def _teal(oc):
    h, l, sa = colorsys.rgb_to_hls(*(v / 255 for v in oc))
    return 170 <= h * 360 <= 195 and l > 0.55
KNOWN = sorted(((1 - new[0] / 255) / (1 - MINT[0] / 255), oc) for new, oc in TABLE.items() if _teal(oc))
BASE = (0x12, 0xA0, 0xA3)
TEXT_NEW = (0x0B, 0x74, 0x80)


def strength(c):
    """tint strength k of a mint tint, or None if c is not white*(1-k)+MINT*k (+-3)"""
    k = (255 - c[0]) / (255 - MINT[0])
    if not (0 <= k <= 1.0001):
        return None
    for i in (1, 2):
        pred = 255 - (255 - MINT[i]) * k
        if abs(pred - c[i]) > 3.2:
            return None
    return k


def interp(k):
    lo = None; hi = None
    pts = [(0.0, (255, 255, 255))] + KNOWN + [(1.0, BASE)]
    for i in range(len(pts) - 1):
        if pts[i][0] <= k <= pts[i + 1][0]:
            a, b = pts[i], pts[i + 1]
            t = 0 if b[0] == a[0] else (k - a[0]) / (b[0] - a[0])
            return tuple(int(round(a[1][j] + (b[1][j] - a[1][j]) * t)) for j in range(3))
    return BASE


_cache = {}


def revert(c):
    if c in _cache:
        return _cache[c]
    out = None
    if c == (0, 0, 0xE6) or c == (0, 0, 0xE5) or c == (0, 0, 0xE7):
        out = TEXT_NEW
    elif c == MINT or (abs(c[0] - 1) <= 1 and abs(c[1] - 249) <= 1 and abs(c[2] - 198) <= 1):
        out = BASE
    elif c in TABLE:
        out = TABLE[c]
    else:
        k = strength(c)
        if k is not None and 0.02 < k < 0.999 and c != (255, 255, 255):
            out = interp(k)
    _cache[c] = out
    return out


def main():
    src, dst = sys.argv[1:3]
    pdf = pikepdf.open(src)
    seen = set(); st = collections.Counter()

    def fix(stream):
        out, ch = [], False
        for ops, op in pikepdf.parse_content_stream(stream):
            if str(op) in ("rg", "RG") and len(ops) == 3:
                c = tuple(int(round(float(x) * 255)) for x in ops)
                n = revert(c)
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
    for k, v in st.most_common(30):
        print("  ", k, v)


if __name__ == "__main__":
    main()
