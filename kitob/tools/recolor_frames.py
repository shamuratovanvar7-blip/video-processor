#!/usr/bin/env python3
"""Recolour all frames (card/box outlines + frame-teal table lines) of the book.

Frames = stroked rectangles / rounded rectangles >= 10 pt, plus straight horizontal/vertical lines drawn in the frame
teal (#12A0A3).  A new stroke with the same geometry, width and dash is drawn on top (a bit wider so no old
colour fringes); only strokes that are really visible on the rendered page are touched (hidden duplicates
left from the layout stage are ignored).

Usage: recolor_frames.py SRC.pdf DST.pdf [#RRGGBB]   (default #0000FF)
"""
import sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pymupdf

src, dst = sys.argv[1:3]
NEW = sys.argv[3] if len(sys.argv) > 3 else "#0000FF"
newc = tuple(int(NEW[i:i + 2], 16) / 255 for i in (1, 3, 5))
FRAME_TEAL = np.array([0x12, 0xA0, 0xA3], float)
d = pymupdf.open(src)
DPI = 150
S = DPI / 72.0

def axis(p, q, tol=0.02):
    return abs(p.x - q.x) < tol or abs(p.y - q.y) < tol

def is_teal(c, tol=10):
    return c is not None and np.abs(np.array(c[:3]) * 255 - FRAME_TEAL).max() <= tol

def frame_kind(dr):
    items = dr["items"]
    if not items:
        return None
    r = dr["rect"]
    kinds = [it[0] for it in items]
    # (1) stroked rectangles / rounded rectangles (any colour)
    if dr.get("color") is not None and (dr.get("width") or 0) > 0 and (dr.get("stroke_opacity") or 1) >= 0.5:
        if len(items) == 1 and items[0][0] == "re":
            rr = items[0][1]
            return "rect" if rr.width >= 10 and rr.height >= 10 else None
        nl, nc = kinds.count("l"), kinds.count("c")
        if r.width >= 10 and r.height >= 10 and set(kinds) <= {"l", "c"} and nl >= 4 and nc % 4 == 0 and nc <= 64 \
           and all(axis(it[1], it[2]) for it in items if it[0] == "l"):
            return "rect"
    # (2) frame teal drawn as FILLED shapes (dashes / thin lines / dashed outlines: stroke converted to fill)
    if dr.get("fill") is not None and is_teal(dr["fill"]) and (dr.get("fill_opacity") or 1) >= 0.5:
        mind, maxd = min(r.width, r.height), max(r.width, r.height)
        if mind < 4 and maxd >= 0.5 and len(items) < 100:
            return "dash"
        if len(items) >= 100 and r.width >= 30 and r.height >= 30:
            return "dashrect"
    return None

def sample_pts(items):
    pts = []
    if len(items) > 40:                         # compound dashed outline: spread samples over the items
        step = max(1, len(items) // 40)
        items = items[::step]
    for it in items:
        if it[0] == "l":
            a, b = it[1], it[2]
            pts += [pymupdf.Point(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t) for t in (0.2, 0.4, 0.5, 0.6, 0.8)]
        elif it[0] == "re":
            r = it[1]
            pts += [pymupdf.Point(r.x0 + r.width * t, r.y0) for t in (0.3, 0.5, 0.7)] + [pymupdf.Point(r.x0, r.y0 + r.height * 0.5)]
        elif it[0] == "c":
            p0, p1, p2, p3 = it[1:5]
            t = 0.5
            pts.append(pymupdf.Point(*[(1-t)**3*p0[k] + 3*(1-t)**2*t*p1[k] + 3*(1-t)*t**2*p2[k] + t**3*p3[k] for k in (0, 1)]))
    return pts

def visible(img, dr):
    col = np.array((dr["color"] if dr.get("fill") is None or dr.get("color") is not None and dr["type"] == "s" else dr["fill"])[:3]) * 255
    H, W, _ = img.shape
    hit = tot = 0
    for p in sample_pts(dr["items"]):
        x, y = int(p.x * S), int(p.y * S)
        if not (2 <= x < W - 2 and 2 <= y < H - 2):
            continue
        win = img[y - 2:y + 3, x - 2:x + 3].reshape(-1, 3).astype(float)
        dc = np.abs(win - col).sum(axis=1); dw = np.abs(win - 255).sum(axis=1)
        tot += 1
        if ((dc < 0.8 * dw) & (dw > 45)).any():
            hit += 1
    return tot > 0 and hit >= max(1, int(0.4 * tot))

n_rect = n_line = n_hidden = 0
for pn, pg in enumerate(d, 1):
    cand = []
    for dr in pg.get_drawings():
        k = frame_kind(dr)
        if k:
            cand.append((k, dr))
    if not cand:
        continue
    pix = pg.get_pixmap(dpi=DPI, alpha=False)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)
    sh = pg.new_shape()
    used = 0
    for k, dr in cand:
        if not visible(img, dr):
            n_hidden += 1
            continue
        for it in dr["items"]:
            if it[0] == "l":
                sh.draw_line(it[1], it[2])
            elif it[0] == "re":
                sh.draw_rect(it[1])
            elif it[0] == "c":
                sh.draw_bezier(it[1], it[2], it[3], it[4])
        if k in ("dash", "dashrect"):
            sh.finish(color=newc, fill=newc, width=0.35, even_odd=bool(dr.get("even_odd")), closePath=False)
            used += 1; n_line += 1
            continue
        cap = dr.get("lineCap", (0,))
        cap = cap[0] if isinstance(cap, (tuple, list)) and cap else (cap if isinstance(cap, int) else 0)
        sh.finish(color=newc, fill=None, width=(dr["width"] or 1) + 0.35, dashes=dr.get("dashes") or None,
                  lineCap=int(cap), lineJoin=int(dr.get("lineJoin") or 0), closePath=bool(dr.get("closePath")))
        used += 1
        n_rect += k == "rect"; n_line += k == "line"
    if used:
        sh.commit(overlay=True)
d.save(dst, garbage=4, deflate=True, clean=True)
print(f"frames recoloured: stroked rect {n_rect}, filled dash/outline shapes {n_line}; skipped hidden {n_hidden}")
