#!/usr/bin/env python3
"""Improve every soft photo of the book.

per picture:  p98 edge strength -> tier (very soft / soft / ok)
  * small pictures (<= 620x470 px): waifu2x photo model 2x (denoise level 1) -> clarity
  * larger pictures: clarity only (no upscaling: file size)
clarity = edge-gated fine unsharp + local-contrast boost on CIELAB lightness only.
Usage: enhance_blurry.py SRC.pdf DST.pdf [--max-p98 520] [--only xref,xref]
"""
import sys, io, json, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import numpy as np, cv2, pymupdf
from PIL import Image
import enhance as en, sr

def clarity(rgb, sc, a_fine, a_loc, s_fine=1.4, s_loc=8.0):
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = lab[:, :, 0]
    f = L - cv2.GaussianBlur(L, (0, 0), s_fine * sc)
    l = L - cv2.GaussianBlur(L, (0, 0), s_loc * sc)
    gate = np.clip((np.abs(f) - 1.0) / 6.0, 0, 1)
    lab[:, :, 0] = np.clip(L + a_fine * f * gate + a_loc * l, 0, 255)
    return cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)

def tier(p98):
    if p98 < 300: return "juda xira", 1.15, 0.70
    if p98 < 450: return "xira", 0.95, 0.55
    return "yengil", 0.75, 0.40

def process(arr, p98):
    H, W = arr.shape[:2]
    name, a_fine, a_loc = tier(p98)
    rgb = arr[:, :, :3].astype(np.uint8)
    al = arr[:, :, 3]
    small = W * H <= 620 * 470
    if small:
        up = sr.upscale2x(rgb, "upconv_7_photo", 1)
        al2 = cv2.resize(al, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC)
        sc = 2.0
    else:
        up = cv2.fastNlMeansDenoisingColored(rgb, None, 2, 2, 5, 15)
        al2, sc = al, 1.0
    out = clarity(up, sc, a_fine, a_loc)
    # keep the pure-white background (and white highlights) exactly white: no faint boxes around the picture
    wm = (up.min(axis=2) >= 248).astype(np.float32)
    wm = cv2.GaussianBlur(wm, (0, 0), 0.8)[..., None]
    out = np.clip(out.astype(np.float32) * (1 - wm) + 255.0 * wm, 0, 255).astype(np.uint8)
    return np.dstack([out.astype(np.float32), np.clip(al2, 0, 255)]), name, small

def main():
    src, dst = sys.argv[1:3]
    maxp = 520
    only = None
    for i, a in enumerate(sys.argv):
        if a == "--max-p98": maxp = float(sys.argv[i + 1])
        if a == "--only": only = {int(v) for v in sys.argv[i + 1].split(",")}
    inv = json.load(open("/home/user/video-processor/kitob/q4/blur_inventory.json"))
    d = pymupdf.open(src)
    done, log = 0, []
    for e in sorted(inv, key=lambda e: e["p98"]):
        if e["colors"] <= 600 or e["p98"] > maxp: continue
        if only and e["xref"] not in only: continue
        x = e["xref"]
        arr = en.load(d, x)
        out, name, small = process(arr, e["p98"])
        pg = d[e["pages"][0] - 1]
        opaque = out[:, :, 3].min() >= 250
        if opaque:
            b = io.BytesIO(); Image.fromarray(np.clip(out[:, :, :3], 0, 255).astype(np.uint8)).save(b, "JPEG", quality=92, subsampling=0, optimize=True)
            pg.replace_image(x, stream=b.getvalue())
        else:
            b = io.BytesIO(); Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA").save(b, "PNG", optimize=True)
            pg.replace_image(x, pixmap=pymupdf.Pixmap(b.getvalue()))
        done += 1
        log.append(dict(xref=x, page=e["pages"][0], tier=name, scaled2x=small, p98=e["p98"], size=[arr.shape[1], arr.shape[0]], alpha=not opaque))
    d.save(dst, garbage=4, deflate=True, clean=True)
    json.dump(log, open("/home/user/video-processor/kitob/q4/blur_applied.json", "w"), indent=1)
    print("enhanced", done)

if __name__ == "__main__":
    main()
