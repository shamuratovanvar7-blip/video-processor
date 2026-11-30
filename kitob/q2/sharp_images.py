#!/usr/bin/env python3
"""Make raster pictures that carry text/line art crisper when zoomed: waifu2x (anime-style model) 2x.
Usage: sharp_images.py SRC.pdf OCR_INVENTORY.json DST.pdf [--max-px 1300]
Only pictures listed in the OCR inventory (they contain text) and smaller than --max-px on the long side are touched.
"""
import io, json, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import numpy as np, cv2, pymupdf
from PIL import Image
import enhance as en, sr

src, inv_path, dst = sys.argv[1:4]
maxpx = 1300
if "--max-px" in sys.argv:
    maxpx = int(sys.argv[sys.argv.index("--max-px") + 1])
d = pymupdf.open(src)
inv = json.load(open(inv_path))
seen = {}
for e in inv:
    seen.setdefault(e["xref"], e)
done = 0
for x, e in sorted(seen.items()):
    w, h = e["img_px"]
    if max(w, h) > maxpx:
        continue
    arr = en.load(d, x)                                   # H x W x 4 float RGBA 0..255
    rgb = np.clip(arr[:, :, :3], 0, 255).astype(np.uint8)
    al = arr[:, :, 3]
    up = sr.upscale2x(rgb, model="upconv_7_anime_style_art_rgb", noise=1)
    al2 = cv2.resize(al, (up.shape[1], up.shape[0]), interpolation=cv2.INTER_LANCZOS4)
    opaque = al.min() >= 250
    pg = d[e["page"] - 1]
    if opaque:
        b = io.BytesIO(); Image.fromarray(up).save(b, "PNG", optimize=True)
        pg.replace_image(x, stream=b.getvalue())
    else:
        rgba = np.dstack([up, np.clip(al2, 0, 255).astype(np.uint8)])
        b = io.BytesIO(); Image.fromarray(rgba, "RGBA").save(b, "PNG", optimize=True)
        pg.replace_image(x, pixmap=pymupdf.Pixmap(b.getvalue()))
    done += 1
    print("xref", x, "page", e["page"], (w, h), "->", up.shape[1::-1], flush=True)
d.save(dst, garbage=4, deflate=True, clean=True)
print("sharpened", done)
