#!/usr/bin/env python3
"""Swap the glyph outlines of every embedded CMU Serif / Liberation Serif font subset for STIX Two Text Regular.

Content streams, advance widths, clipping, hidden text and positions are NOT touched (no re-typesetting);
only the shapes change.  Each STIX glyph is scaled uniformly (0.90..1.07) towards the old cell width and centred in it.
Glyphs STIX does not have (arrows, ≈) keep their old outline.

Usage: reskin_stix.py SRC.pdf DST.pdf
"""
import io, re, sys, warnings, collections
warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from reskin import parse_tounicode, descriptor_fontfile, LIG, _sig, sig_index   # reuse helpers

HERE = "/home/user/video-processor/kitob"
STIX = [TTFont(f"{HERE}/fonts/stix/stix-two-text-{n}-400-normal.woff2") for n in ("latin", "latin-ext", "greek")]
COV = {}
for f in STIX:
    for u, gn in f.getBestCmap().items():
        COV.setdefault(u, (f, gn))
KMIN, KMAX = 0.90, 1.07

# ---- ligatures: STIX has no ligature glyphs, it swaps the "f" variant in context (f._ij, f._asc, f._f)
LIGPARTS = {0xFB00: ["f._f", "f"], 0xFB01: ["f._ij", "i"], 0xFB02: ["f._asc", "l"],
            0xFB03: ["f._f", "f._ij", "i"], 0xFB04: ["f._f", "f._asc", "l"]}
PUA = {0xF100: 0xAB, 0xF101: 0xBB}          # CMU private-use guillemot variants
LIGMAP = {}

# ---- shape resolver for glyphs that have no unicode (contextual alternates): compare with CMU Roman glyphs
_ROMAN = TTFont(f"{HERE}/fonts/CMUSerif-Roman.ttf")
_RGS = _ROMAN.getGlyphSet()
_R_UNI = {}
for _u, _gn in _ROMAN.getBestCmap().items():
    _R_UNI.setdefault(_gn, _u)
_BYCOUNT = None
import numpy as _np


def _pts(gs, gn, k):
    rec = DecomposingRecordingPen(gs)
    gs[gn].draw(rec)
    P = [a for _, args in rec.value for a in args if a is not None]
    if not P:
        return None
    A = _np.array(P, float) * k
    return A - [A[:, 0].min(), 0]


def resolve_unknown(t, gn, upem):
    """unicode of a glyph whose outline is (a translated + scaled) CMU Roman glyph, or None"""
    global _BYCOUNT
    if _BYCOUNT is None:
        _BYCOUNT = collections.defaultdict(list)
        for g in _ROMAN.getGlyphOrder():
            A = _pts(_RGS, g, 1.0)
            if A is not None:
                _BYCOUNT[len(A)].append((g, A))
    A = _pts(t.getGlyphSet(), gn, 1000.0 / upem)
    if A is None:
        return None
    best, bd = None, 3.0
    for g, B in _BYCOUNT.get(len(A), []):
        dd = _np.abs(A - B).mean()
        if dd < bd:
            best, bd = g, dd
    if best is None:
        return None
    if best in _R_UNI:
        return chr(_R_UNI[best])
    m = re.fullmatch(r"uni([0-9A-Fa-f]{4})", best)
    return chr(int(m.group(1), 16)) if m else None

TARGET = re.compile(r"CMU ?Serif|CMUSerif|Liberation ?Serif|LiberationSerif")


def swap_font(doc, fx, stats):
    cid, fdx, ffx, is0 = descriptor_fontfile(doc, fx)
    t = TTFont(io.BytesIO(doc.xref_stream(ffx)))
    upem = t["head"].unitsPerEm
    glyf, hmtx = t["glyf"], t["hmtx"]
    g2u = {}
    if is0:
        cmt = t["cmap"].getcmap(3, 1) or t["cmap"].getcmap(0, 3)
        for u, gn in cmt.cmap.items():
            g2u[gn] = chr(u)
        tu = parse_tounicode(doc, fx)
        for gn in t.getGlyphOrder():
            if gn not in g2u and gn != ".notdef":
                v = tu.get(t.getGlyphID(gn))
                if v:
                    g2u[gn] = LIG.get(v, v[0])
    else:
        tu = parse_tounicode(doc, fx)
        c10 = t["cmap"].getcmap(1, 0)
        for code, gn in c10.cmap.items():
            if code in tu:
                g2u[gn] = tu[code][0]
    done = kept = 0
    for gn in t.getGlyphOrder():
        if gn == ".notdef" or glyf[gn].numberOfContours == 0:
            continue
        u = g2u.get(gn)
        if u is None:
            try:
                u = resolve_unknown(t, gn, upem)
            except Exception:
                u = None
        if u and ord(u) in PUA:
            u = chr(PUA[ord(u)])
        parts = LIGPARTS.get(ord(u)) if u else None
        hit = COV.get(ord(u)) if (u and not parts) else None
        if hit is None and not parts:
            kept += 1
            stats["kept"][u or f"?{gn}"] += 1
            continue
        seq = [(STIX[0], g_) for g_ in parts] if parts else [hit]
        sw = sum(f_["hmtx"][g_][0] for f_, g_ in seq)   # STIX advance (1000 upem)
        cell = hmtx[gn][0] * 1000.0 / upem               # old cell, in 1000-unit space
        k = min(KMAX, max(KMIN, cell / sw)) if sw > 0 else 1.0
        scale = k * upem / 1000.0
        off = (hmtx[gn][0] - sw * scale) / 2.0
        pen = TTGlyphPen(None)
        x_acc = 0.0
        for f_, g_ in seq:
            rec = DecomposingRecordingPen(f_.getGlyphSet())
            f_.getGlyphSet()[g_].draw(rec)
            rec.replay(TransformPen(pen, (scale, 0, 0, scale, off + x_acc * scale, 0)))
            x_acc += f_["hmtx"][g_][0]
        ng = pen.glyph()
        glyf[gn] = ng
        ng.recalcBounds(glyf)
        hmtx[gn] = (hmtx[gn][0], getattr(ng, "xMin", 0))
        done += 1
    for tag in ("fpgm", "prep", "cvt "):
        if tag in t:
            del t[tag]
    out = io.BytesIO()
    t.save(out)
    data = out.getvalue()
    doc.update_stream(ffx, data)
    doc.xref_set_key(ffx, "Length1", str(len(data)))
    for x in {fx, cid, fdx}:
        for key in ("BaseFont", "FontName"):
            v = doc.xref_get_key(x, key)
            if v[0] == "name":
                doc.xref_set_key(x, key, re.sub(r"(CMU ?Serif|Liberation ?Serif)[A-Za-z\- ]*", "STIXTwoText-Regular", v[1]))
    doc.xref_set_key(fdx, "ItalicAngle", "0")
    doc.xref_set_key(fdx, "FontWeight", "400")
    stats["glyphs"] += done
    stats["kept_n"] += kept


def main():
    src, dst = sys.argv[1:3]
    doc = pymupdf.open(src)
    stats = {"fonts": 0, "glyphs": 0, "kept_n": 0, "kept": collections.Counter(), "failed": []}
    for x in range(1, doc.xref_length()):
        try:
            if doc.xref_get_key(x, "Type")[1] != "/Font":
                continue
            bf = doc.xref_get_key(x, "BaseFont")[1]
            sub = doc.xref_get_key(x, "Subtype")[1]
        except Exception:
            continue
        if not TARGET.search(bf) or sub not in ("/Type0", "/TrueType"):
            continue
        try:
            swap_font(doc, x, stats)
            stats["fonts"] += 1
        except Exception as e:
            stats["failed"].append((x, bf, repr(e)[:80]))
    doc.save(dst, garbage=4, deflate=True, clean=True)
    print("fonts swapped:", stats["fonts"], "glyphs:", stats["glyphs"], "glyphs kept (not in STIX):", stats["kept_n"])
    print("kept chars:", dict(stats["kept"]))
    print("failed:", stats["failed"][:5], len(stats["failed"]))

if __name__ == "__main__":
    main()
