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


def visible_rects(doc, pages, xref, alpha, W, H):
    """{page_no: Rect or None}: the picture is painted magenta for a moment; the placement where magenta shows up on the rendered page is the
    visible one (hidden / covered duplicates show nothing)"""
    mag = np.zeros((H, W, 3), np.uint8); mag[:] = (255, 0, 255)
    first = doc[pages[0] - 1]
    if alpha.min() >= 250:
        b = io.BytesIO(); Image.fromarray(mag).save(b, "PNG"); first.replace_image(xref, stream=b.getvalue())
    else:
        b = io.BytesIO(); Image.fromarray(np.dstack([mag, alpha]), "RGBA").save(b, "PNG"); first.replace_image(xref, pixmap=pymupdf.Pixmap(b.getvalue()))
    out = {}
    frac_vis = float((alpha > 200).mean())
    for pg_no in pages:
        page = doc[pg_no - 1]
        rects = [r for r in page.get_image_rects(xref) if r.width > 4 and r.height > 4]
        if not rects:
            out[pg_no] = None; continue
        pm = page.get_pixmap(dpi=72, alpha=False)
        P = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, 3).astype(int)
        isM = (P[:, :, 0] > 200) & (P[:, :, 2] > 200) & (P[:, :, 1] < 90)
        best = None
        for r in rects:
            x0, y0, x1, y1 = [int(round(v)) for v in (r.x0, r.y0, r.x1, r.y1)]
            x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(P.shape[1], x1), min(P.shape[0], y1)
            if x1 - x0 < 4 or y1 - y0 < 4:
                continue
            cnt = int(isM[y0:y1, x0:x1].sum()); exp = frac_vis * (x1 - x0) * (y1 - y0)
            if best is None or cnt > best[0]:
                best = (cnt, exp, r)
        out[pg_no] = best[2] if best and best[0] >= max(25, 0.12 * best[1]) else None
    return out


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


def relabel(doc, page_no, xref, items, thr=55, inpaint_radius=5, clear_text=False):
    pages_ = page_no if isinstance(page_no, (list, tuple)) else [page_no]
    page = doc[pages_[0] - 1]
    rgb, alpha = load_rgba(doc, xref)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    H, W = gray.shape
    rects_ = visible_rects(doc, pages_, xref, alpha, W, H)
    if all(v is None for v in rects_.values()):
        # not visible anywhere: restore the picture and leave it alone
        if alpha.min() >= 250:
            b = io.BytesIO(); Image.fromarray(rgb).save(b, 'PNG'); doc[pages_[0] - 1].replace_image(xref, stream=b.getvalue())
        else:
            b = io.BytesIO(); Image.fromarray(np.dstack([rgb, alpha]), 'RGBA').save(b, 'PNG'); doc[pages_[0] - 1].replace_image(xref, pixmap=pymupdf.Pixmap(b.getvalue()))
        relabel.last_skipped = True
        return []
    relabel.last_skipped = False
    info = []
    mask_all = np.zeros(gray.shape, np.uint8)
    for it in items:
        m, rawf, area = text_mask(gray, it["box"], thr=it.get("thr", thr))
        yy, xx = np.where(rawf > 0)
        if len(xx) == 0:                              # nothing baked into the picture here: draw on the given box
            bx0, by0, bx1, by1 = it["box"]
            info.append(dict(tight=(bx0, by0, bx1, by1), color=tuple(it.get("color", (0.1, 0.1, 0.25)))))
            continue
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
    out = []
    for pg_no in pages_:
        pg = doc[pg_no - 1]
        rect = rects_.get(pg_no)
        if rect is None:
            continue
        sx_, sy_ = rect.width / W, rect.height / H
        if clear_text:                              # live text that lay over this picture (an older overlay) is removed first
            pg.add_redact_annot(rect)
            pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
        cv = rs.Canvas(pg)
        for it, inf in zip(items, info):
            if inf is None or not it.get("text"):
                continue
            tx0, ty0, tx1, ty1 = inf["tight"]
            txt = it["text"]
            size = it.get("size")
            plain = txt.replace("^{", "").replace("}", "")
            has_desc = any(c in plain for c in "gjpqy,;")
            capH = (ty1 - ty0) * sy_ * (0.80 if has_desc else 1.0)
            if size is None:
                size = max(5.0, capH / 0.68)
            col = it.get("color", inf["color"])
            runs = _runs(txt)
            wd = _width(cv, runs, size, it.get("bold", False))
            tight_w = (tx1 - tx0) * sx_
            if wd > tight_w * 1.12 and "size" not in it:
                size *= max(0.6, tight_w * 1.12 / wd); wd = _width(cv, runs, size, it.get("bold", False))
            al = it.get("align", "center")
            if al == "center":
                x = rect.x0 + (tx0 + tx1) / 2 * sx_ - wd / 2
            elif al == "right":
                x = rect.x0 + tx1 * sx_ - wd
            else:
                x = rect.x0 + tx0 * sx_
            base = rect.y0 + ty1 * sy_ - (0.21 * size if has_desc else 0.0) + it.get("baseline_pad", 0.0)
            _draw(cv, x, base, runs, size, col, it.get("bold", False))
            out.append(dict(page=pg_no, text=txt, size=round(float(size), 2), x=round(float(x), 1), y=round(float(base), 1)))
        cv.flush()
    return out


def _runs(txt):
    """'H2O' -> subscript digits (digit after a letter / ')'); '^{2+}' -> superscript"""
    import re
    parts, pos = [], 0
    for m in re.finditer(r"\^\{([^}]*)\}", txt):
        if m.start() > pos:
            parts += [(t, k) for t, k in rs.runs_of(txt[pos:m.start()])]
        parts.append((m.group(1), "sup"))
        pos = m.end()
    if pos < len(txt):
        parts += rs.runs_of(txt[pos:])
    return parts


def _width(cv, runs, size, bold):
    w = 0.0
    for t, k in runs:
        w += cv.width([(t, "n" if k == "sup" else k)], size * (0.7 if k == "sup" else 1.0), bold)
    return w


def _draw(cv, x, base, runs, size, col, bold):
    for t, k in runs:
        if k == "sup":
            x = cv.text(x, base - 0.36 * size, [(t, "n")], size * 0.7, col, bold)
        else:
            x = cv.text(x, base, [(t, k)], size, col, bold)


def is_visible(doc, pages, xref):
    """True if the picture is really visible on at least one of `pages` (the picture is restored afterwards)"""
    pages = pages if isinstance(pages, (list, tuple)) else [pages]
    rgb, alpha = load_rgba(doc, xref)
    H, W = rgb.shape[:2]
    rects = visible_rects(doc, pages, xref, alpha, W, H)
    first = doc[pages[0] - 1]
    if alpha.min() >= 250:
        b = io.BytesIO(); Image.fromarray(rgb).save(b, "PNG"); first.replace_image(xref, stream=b.getvalue())
    else:
        b = io.BytesIO(); Image.fromarray(np.dstack([rgb, alpha]), "RGBA").save(b, "PNG"); first.replace_image(xref, pixmap=pymupdf.Pixmap(b.getvalue()))
    return any(v is not None for v in rects.values())
