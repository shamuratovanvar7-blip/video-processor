"""Replace text that is baked into a raster picture by crisp vector text (STIX Two Text).

    import sys; sys.path.insert(0, "/home/user/video-processor/kitob/tools")
    import pymupdf, imglabel as il
    doc = pymupdf.open("book.pdf")
    il.relabel(doc, page_no, xref, [dict(box=(x0, y0, x1, y1), text="2,4 g Mg"), ...])        # box = pixel box of the old text in the picture
    doc.save("out.pdf", garbage=4, deflate=True)

For every item:
  1. the dark text pixels inside `box` (+ margin) are removed from the PICTURE itself (cv2.inpaint, the surrounding glass / gradient is
     continued), the picture is replaced (all placements of the xref change),
  2. the new text is drawn as vector text on the VISIBLE placement of the picture (the one that matches the rendered page),
     size / colour / baseline follow the old text pixels unless given:  size=pt, color=(r,g,b) 0..1, bold=True, align="center"|"left"|"right",
     baseline_pad=pt (moves the baseline), sx=1.0 (horizontal squeeze).
Plain text: a digit after a letter or ")" becomes a subscript, "^{2+}" is not supported (give such labels with `sup=[(text, dx_pt)]`).
"""
import io
import numpy as np
import cv2
import pymupdf
from PIL import Image
import reaction_style as rs

FONT = pymupdf.Font(fontfile="/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin.ttf")
FONTB = pymupdf.Font(fontfile="/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin-bold.ttf")


def load_rgba(doc, xref):
    pix = pymupdf.Pixmap(doc, xref)
    smask = doc.xref_get_key(xref, "SMask")
    if pix.alpha or pix.colorspace.n != 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    rgb = np.array(Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB"))
    a = np.full(rgb.shape[:2], 255, np.uint8)
    if smask[0] == "xref":
        sx = int(smask[1].split()[0])
        m = pymupdf.Pixmap(doc, sx)
        am = np.frombuffer(m.samples, np.uint8).reshape(m.height, m.width)
        if am.shape != a.shape:
            am = cv2.resize(am, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
        a = am
    return rgb, a


def visible_rect(page, xref, rgb):
    """placement of the picture that is really visible: best match of the rendered page with the picture"""
    rects = [r for r in page.get_image_rects(xref) if r.width > 4 and r.height > 4]
    if len(rects) <= 1:
        return rects[0] if rects else None
    best = None
    pm = page.get_pixmap(dpi=72, alpha=False)
    pg = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, 3).astype(float)
    for r in rects:
        x0, y0, x1, y1 = [int(round(v)) for v in (r.x0, r.y0, r.x1, r.y1)]
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(pg.shape[1], x1), min(pg.shape[0], y1)
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        crop = pg[y0:y1, x0:x1]
        small = cv2.resize(rgb, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(float)
        err = np.abs(crop - small).mean()
        if best is None or err < best[0]:
            best = (err, r)
    return best[1] if best else rects[0]


def _bg_pol(reg):
    """background level and polarity (+1: dark text on light bg, -1: light text on dark bg)"""
    ring = np.concatenate([reg[0, :], reg[-1, :], reg[:, 0], reg[:, -1]])
    bg = float(np.median(ring))
    return bg, (1 if bg >= 110 else -1)


def text_mask(gray, box, margin=6, thr=60):
    x0, y0, x1, y1 = [int(v) for v in box]
    H, W = gray.shape
    X0, Y0, X1, Y1 = max(0, x0 - margin), max(0, y0 - margin), min(W, x1 + margin), min(H, y1 + margin)
    reg = gray[Y0:Y1, X0:X1].astype(float)
    bg, pol = _bg_pol(reg)
    raw = (pol * (bg - reg) > thr)
    m = cv2.dilate(raw.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2)
    full = np.zeros(gray.shape, np.uint8); full[Y0:Y1, X0:X1] = m
    rawf = np.zeros(gray.shape, np.uint8); rawf[Y0:Y1, X0:X1] = raw.astype(np.uint8)
    return full, rawf, (X0, Y0, X1, Y1)


def relabel(doc, page_no, xref, items, thr=55, inpaint_radius=5):
    page = doc[page_no - 1]
    rgb, alpha = load_rgba(doc, xref)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    H, W = gray.shape
    info = []
    mask_all = np.zeros(gray.shape, np.uint8)
    for it in items:
        m, rawf, area = text_mask(gray, it["box"], thr=it.get("thr", thr))
        yy, xx = np.where(rawf > 0)
        if len(xx) == 0:
            info.append(None); continue
        # remove specks: keep the pixels that lie inside the central part of the box
        bx0, by0, bx1, by1 = it["box"]
        keep = (xx >= bx0 - 2) & (xx <= bx1 + 2) & (yy >= by0 - 2) & (yy <= by1 + 2)
        xx, yy = xx[keep], yy[keep]
        tb = (xx.min(), yy.min(), xx.max() + 1, yy.max() + 1)
        col = np.median(rgb[yy, xx], axis=0) / 255
        info.append(dict(tight=tb, color=tuple(float(c) for c in col)))
        mask_all = np.maximum(mask_all, m)
    clean = cv2.inpaint(rgb, mask_all, inpaint_radius, cv2.INPAINT_TELEA)
    # replace the picture (keep alpha as it was)
    if alpha.min() >= 250:
        b = io.BytesIO(); Image.fromarray(clean).save(b, "PNG", optimize=True)
        page.replace_image(xref, stream=b.getvalue())
    else:
        b = io.BytesIO(); Image.fromarray(np.dstack([clean, alpha]), "RGBA").save(b, "PNG", optimize=True)
        page.replace_image(xref, pixmap=pymupdf.Pixmap(b.getvalue()))
    rect = visible_rect(page, xref, rgb)
    if rect is None:
        return []
    sx_, sy_ = rect.width / W, rect.height / H
    cv = rs.Canvas(page)
    out = []
    for it, inf in zip(items, info):
        if inf is None or not it.get("text"):
            continue
        tx0, ty0, tx1, ty1 = inf["tight"]
        txt = it["text"]
        size = it.get("size")
        has_desc = any(c in txt for c in "gjpqy,;")
        capH = (ty1 - ty0) * sy_ * (0.80 if has_desc else 1.0)
        if size is None:
            size = max(5.0, capH / 0.68)
        col = it.get("color", inf["color"])
        runs = rs.runs_of(txt)
        wd = cv.width(runs, size, it.get("bold", False))
        tight_w = (tx1 - tx0) * sx_
        squeeze = it.get("sx", 1.0)
        if wd > tight_w * 1.12 and "size" not in it:
            size *= max(0.6, tight_w * 1.12 / wd); wd = cv.width(runs, size, it.get("bold", False))
        al = it.get("align", "center")
        cx0 = rect.x0 + tx0 * sx_
        if al == "center":
            x = rect.x0 + (tx0 + tx1) / 2 * sx_ - wd / 2
        elif al == "right":
            x = rect.x0 + tx1 * sx_ - wd
        else:
            x = cx0
        base = rect.y0 + ty1 * sy_ - (0.21 * size if has_desc else 0.0) + it.get("baseline_pad", 0.0)
        cv.text(x, base, runs, size, col, it.get("bold", False))
        out.append(dict(text=txt, size=round(size, 2), x=round(x, 1), y=round(base, 1)))
    cv.flush()
    return out
