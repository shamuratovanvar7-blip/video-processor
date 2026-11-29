"""Replace raster 'ball' pictures (atoms / molecule models) on a PDF page by true vector art.

Typical use (see BRIEF5.md):

    import sys; sys.path.insert(0, "/home/user/video-processor/kitob/tools")
    import pymupdf, vectorize as vz
    doc = pymupdf.open("work.pdf")
    # 1. look first: candidate circles for a region (page pt rect) -> overlay PNG to check by eye
    ref, cands = vz.propose(doc, 4, (309, 715.5, 346, 742), png="/tmp/p4_h2o_hough.png")
    # 2. replace: choose the circles you trust ((cx, cy, r) in *reference-pixel* coords of `ref`)
    vz.replace(doc, 4, (309, 715.5, 346, 742), circles=[(251,169,110),(130,244,67),(374,244,61)],
               hide_xrefs=[109, 111], shadow=None, labels=None, check_png="/tmp/p4_h2o_check.png")

`replace` renders the region (reference), measures the balls (vecsphere), deletes the listed
raster images from the page (`page.delete_image`) and draws the vector picture over the same
rectangle (transparent background: card colours stay).  It returns a dict with a similarity score
(mean abs. colour difference raster-vs-vector, 0..255) so a bad redraw can be rejected.

ignore: list of (x0,y0,x1,y1) reference-pixel boxes (e.g. the atom letter) skipped when the ball's colours are measured.
labels: list of dict(text="H", c=(x_px, y_px), size_px=..., color=(r,g,b)) -> CMU Serif Roman text
        drawn on top of a ball (atom letters).  Subscripts are not in the font: draw them as small digits.
shadow: (cx, cy, rx, ry, (r,g,b)) in reference pixels -> soft floor shadow ellipse under the molecule.
"""
import io
import numpy as np
import cv2
import pymupdf

import vecsphere as vs

ROMAN = "/home/user/video-processor/kitob/fonts/CMUSerif-Roman.ttf"
MAX_PX = 1800                       # longest side of the reference render


def render_ref(doc, page_no, rect, dpi=None):
    rect = pymupdf.Rect(rect)
    if dpi is None:
        dpi = int(round(min(1000, 72 * MAX_PX / max(rect.width, rect.height))))
    pix = doc[page_no - 1].get_pixmap(dpi=dpi, clip=rect, colorspace=pymupdf.csRGB, alpha=False)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3).copy(), dpi


def propose(doc, page_no, rect, png=None, minr=0.16, maxr=0.62, param2=40):
    """Hough candidates (cx, cy, r) in reference pixels; optionally an overlay PNG to look at."""
    ref, dpi = render_ref(doc, page_no, rect)
    g = cv2.GaussianBlur(cv2.cvtColor(ref, cv2.COLOR_RGB2GRAY), (0, 0), 2.0)
    H, W = g.shape
    cs = cv2.HoughCircles(g, cv2.HOUGH_GRADIENT, dp=1.5, minDist=max(8, min(H, W) // 12), param1=60, param2=param2,
                          minRadius=int(min(H, W) * minr), maxRadius=int(max(H, W) * maxr))
    cs = [] if cs is None else [tuple(map(float, c)) for c in cs[0]]
    if png:
        vis = ref.copy()
        for i, (x, y, r) in enumerate(cs):
            cv2.circle(vis, (int(x), int(y)), int(r), (0, 200, 0), 2)
            cv2.putText(vis, str(i), (int(x) - 8, int(y) + 8), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
        cv2.imwrite(png, cv2.cvtColor(vis, cv2.COLOR_RGB2BGR))
    return ref, cs


def build(ref, circles, shadow=None, refine_span=6, stroke_frac=0.018, spec_scale=1.0, ignore=None, extra=None, rods=None):
    sp = [dict(c=(float(x), float(y)), r=float(r), ignore=list(ignore or [])) for x, y, r in circles]
    for i, e in enumerate(extra or []):
        if e: sp[i].update(e)
    if refine_span:
        sp = [dict(b, c=a['c'], r=a['r']) for a, b in zip(vs.refine(ref, sp, span=refine_span), sp)]
    order, an = vs.analyse(ref, sp)
    pdf = vs.build_pdf(ref, order, an, shadow=shadow, stroke_frac=stroke_frac, spec_scale=spec_scale, rods=rods)
    return pdf, sp, order, an


def _score(ref, vec_pdf):
    pg = pymupdf.open("pdf", vec_pdf)[0]
    H, W = ref.shape[:2]
    pix = pg.get_pixmap(matrix=pymupdf.Matrix(W / pg.rect.width, H / pg.rect.height), alpha=False)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)
    a = cv2.resize(a, (W, H))
    diff = np.abs(a.astype(float) - ref.astype(float)).mean()
    return float(diff), a


def replace(doc, page_no, rect, circles, hide_xrefs=(), shadow=None, labels=None, check_png=None,
            refine_span=6, stroke_frac=0.018, spec_scale=1.0, apply=True, max_score=22.0, ignore=None, extra=None, rods=None, hide_rects=None, ref_doc=None, cover=None):
    """-> dict(score=..., applied=bool). The vector is only applied when score <= max_score."""
    rect = pymupdf.Rect(rect)
    ref, dpi = render_ref(ref_doc or doc, page_no, rect)
    pdf, sp, order, an = build(ref, circles, shadow, refine_span, stroke_frac, spec_scale, ignore, extra, rods)
    score, vimg = _score(ref, pdf)
    if check_png:
        H, W = ref.shape[:2]
        side = np.hstack([ref, np.full((H, 12, 3), 190, np.uint8), vimg])
        cv2.imwrite(check_png, cv2.cvtColor(side, cv2.COLOR_RGB2BGR))
    res = dict(score=round(score, 2), applied=False, circles=[(round(a["c"][0]), round(a["c"][1]), round(a["r"])) for a in sp])
    if not apply or score > max_score:
        return res
    pg = doc[page_no - 1]
    if cover is not None:
        pg.draw_rect(rect, color=None, fill=tuple(c / 255 for c in cover))
    for x in hide_xrefs:
        pg.delete_image(x)
    src = pymupdf.open("pdf", pdf)
    pg.show_pdf_page(rect, src, 0)
    if labels:
        H, W = ref.shape[:2]
        sx, sy = rect.width / W, rect.height / H
        font = pymupdf.Font(fontfile=ROMAN)
        tw = {}
        for lb in labels:
            col = tuple(c / 255 for c in lb.get("color", (255, 255, 255)))
            size = lb["size_px"] * sy
            t = pymupdf.TextWriter(pg.rect, color=col)
            wd = font.text_length(lb["text"], fontsize=size)
            t.append((rect.x0 + lb["c"][0] * sx - wd / 2, rect.y0 + lb["c"][1] * sy + size * 0.32), lb["text"], font=font, fontsize=size)
            t.write_text(pg)
    res["applied"] = True
    return res
