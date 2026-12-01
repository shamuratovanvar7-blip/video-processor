#!/usr/bin/env python3
"""Measure how soft every raster picture is -> blur/inventory.json"""
import sys, json, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import numpy as np, cv2, pymupdf
import enhance as en

d = pymupdf.open(sys.argv[1])
seen = {}
for pn, pg in enumerate(d, 1):
    for im in pg.get_images(full=True):
        x = im[0]
        rects = [r for r in pg.get_image_rects(x) if r.width > 3 and r.height > 3]
        if not rects:
            continue
        r = max(rects, key=lambda q: q.width * q.height)
        e = seen.setdefault(x, dict(xref=x, w=im[2], h=im[3], pages=[], rect=None, area=0))
        if pn not in e["pages"]:
            e["pages"].append(pn)
        if r.width * r.height > e["area"]:
            e["area"] = r.width * r.height
            e["rect"] = [round(v, 1) for v in r]
out = []
for x, e in seen.items():
    if e["w"] < 40 or e["h"] < 30:
        continue
    try:
        arr = en.load(d, x)
    except Exception:
        continue
    a = arr[:, :, 3] / 255.0
    rgb = arr[:, :, :3]
    flat = (rgb * a[..., None] + 255 * (1 - a[..., None])).astype(np.uint8)
    g = cv2.cvtColor(flat, cv2.COLOR_RGB2GRAY).astype(np.float32)
    H, W = g.shape
    content = ((a > 0.5) & (flat.min(axis=2) < 245)).astype(np.uint8)
    cfrac = float(content.mean())
    if cfrac < 0.04:
        continue
    gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    mag = np.hypot(gx, gy)
    ker = cv2.dilate(content, np.ones((5, 5), np.uint8)).astype(bool)
    mv = mag[ker]
    p98 = float(np.percentile(mv, 98)) if mv.size else 0.0
    lap = float(cv2.Laplacian(g, cv2.CV_32F)[ker].var()) if ker.any() else 0.0
    ncol = len(np.unique((flat[::2, ::2] // 8).reshape(-1, 3), axis=0))
    dpi = min(e["w"] / (e["rect"][2] - e["rect"][0]), e["h"] / (e["rect"][3] - e["rect"][1])) * 72
    out.append(dict(e, p98=round(p98, 1), lap=round(lap, 1), colors=int(ncol), cfrac=round(cfrac, 2), dpi=round(dpi), alpha=bool(a.min() < 0.98)))
json.dump(out, open("q5/blur_inventory.json", "w"))
print("measured", len(out))
