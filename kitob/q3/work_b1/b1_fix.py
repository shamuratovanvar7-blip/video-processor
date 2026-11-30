#!/usr/bin/env python3
"""b1: fixes for pages 1-28 of q3/s3.pdf -> work_b1/b1_full.pdf (all 111 pages; only 1-28 touched)."""
import sys, io, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import numpy as np, cv2, pymupdf
from PIL import Image
import vectorize as vz
from spherefix import load_image, complete_spheres, to_png, place

STIX = "/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin.ttf"
SRC = "/home/user/video-processor/kitob/q3/s3.pdf"
OUT = "/home/user/video-processor/kitob/q3/work_b1/b1_full.pdf"
d = pymupdf.open(SRC)
LOG = []


def img_rects(page_no, xref):
    return d[page_no - 1].get_image_rects(xref)


def overlay_patch(page_no, xref, arr, x0, y0):
    """Overlay an RGBA patch (px coords x0,y0 of image `xref`, y0 may be negative) on every placement."""
    pg = d[page_no - 1]
    w0, h0 = None, None
    pix = pymupdf.Pixmap(d, xref)
    w0, h0 = pix.width, pix.height
    h, w = arr.shape[:2]
    for r in img_rects(page_no, xref):
        sx, sy = r.width / w0, r.height / h0
        rect = pymupdf.Rect(r.x0 + x0 * sx, r.y0 + y0 * sy, r.x0 + (x0 + w) * sx, r.y0 + (y0 + h) * sy)
        pg.insert_image(rect, stream=to_png(arr), overlay=True)


def rgba(rgb, a=255):
    out = np.zeros(rgb.shape[:2] + (4,))
    out[..., :3] = rgb
    out[..., 3] = a
    return out


def draw_arc_pad(new, top_pad, bot_pad, cx, cy, R, w, color, disc_circles):
    """paint a circle outline (AA) only into the padded rows; skip inside `disc_circles` (drawn on top)."""
    H, W = new.shape[:2]
    ss = 4
    rows = list(range(0, top_pad)) + list(range(H - bot_pad, H))
    for y in rows:
        sub = np.zeros((ss, W * ss))
        Y2, X2 = np.mgrid[0:ss, 0:W * ss]
        yy = y + (Y2 + .5) / ss
        xx = (X2 + .5) / ss
        dd = np.hypot(xx - (cx + .5), yy - (cy + .5))
        sub[np.abs(dd - R) <= w / 2] = 1
        cov = sub.reshape(ss, W, ss).mean(axis=(0, 2))
        for (ex, ey, er) in disc_circles:
            inside = np.hypot(np.arange(W) + .5 - (ex + .5), y + .5 - (ey + .5)) < er + .3
            cov = np.where(inside, 0, cov)
        for c3 in range(3):
            new[y, :, c3] = new[y, :, c3] * (1 - cov) + color[c3] * cov
        new[y, :, 3] = np.maximum(new[y, :, 3], cov * 255)


# ---------------------------------------------------------------- C. vectorisation (page 1, 5)
r = vz.replace(d, 1, (57.7, 486, 108.75, 535.5), circles=[(354, 347, 333)], hide_xrefs=[1437], spec_scale=0.6)
LOG.append(("C p1 Dalton shar", r))
C = [(355, 364, 326), (346, 138, 38), (175, 240, 38), (553, 240, 38), (123, 407, 40), (568, 417, 40),
     (252, 521, 38), (443, 552, 40), (358, 345, 40)]
ig = [(cx - 26, cy - 8, cx + 26, cy + 10) for cx, cy, rr in C[1:]]
rect_t = (57.7, 544.5, 108.75, 595.5)
r = vz.replace(d, 1, rect_t, circles=C, hide_xrefs=[1438], ignore=ig, spec_scale=0.5)
LOG.append(("C p1 Tomson modeli", r))
if r["applied"]:
    pg = d[0]
    rc = pymupdf.Rect(rect_t)
    s = rc.width / 710.0
    for cx, cy, rr in C[1:]:
        x, y = rc.x0 + cx * s, rc.y0 + cy * (rc.height / 709.0)
        pg.draw_line((x - 21 * s, y - 1 * s), (x + 21 * s, y - 1 * s), color=(1, 1, 1), width=7 * s, lineCap=1)

# neutron ball on page 5 (inline raster -> cover with the row's mint fill, draw vector)
pg5 = d[4]
mint = (0.8164229989051819, 0.9956640005111694, 0.9588040113449097)
_rect = pymupdf.Rect(61, 195, 88, 222)
_ref, _dpi = vz.render_ref(d, 5, _rect)          # reference BEFORE the cover goes on
_pdf, _sp, _o, _an = vz.build(_ref, [(186, 189, 159)])
_score, _ = vz._score(_ref, _pdf)
if _score <= 22:
    pg5.draw_rect(pymupdf.Rect(62.2, 196.3, 87.0, 220.6), color=None, fill=mint, overlay=True)
    pg5.show_pdf_page(_rect, pymupdf.open("pdf", _pdf), 0)
LOG.append(("C p5 neytron shar", dict(score=round(_score, 2), applied=_score <= 22)))

# ---------------------------------------------------------------- B. cut-off images
# p1 Bohr (1440): top electron + outer orbit cut at the top, bottom electron cut at the bottom
a = load_image(d, 1440)
R_, G_, B_ = a[..., 0], a[..., 1], a[..., 2]
orange = (R_ > 230) & (G_ > 110) & (G_ < 200) & (B_ < 110)
ys, xs = np.nonzero(orange)
dist = np.hypot(xs - 83.5, ys - 72.0)
m = (dist > 68) & (dist < 84)
X, Y = xs[m].astype(float), ys[m].astype(float)
sol = np.linalg.lstsq(np.c_[2 * X, 2 * Y, np.ones_like(X)], X ** 2 + Y ** 2, rcond=None)[0]
ocx, ocy = sol[0], sol[1]
oR = float(np.sqrt(sol[2] + ocx ** 2 + ocy ** 2))
ocol = np.median(a[ys[m], xs[m], :3], axis=0)
PT, PB = 14, 8
er = 7.3
top_e = (ocx, ocy - oR, er)
bot_e = (ocx, ocy + oR, er)
# complete electron (inner ring, top) used as sprite for the two cut electrons
SC = (84, 18)
SR = 9
sprite = a[SC[1] - SR:SC[1] + SR + 1, SC[0] - SR:SC[0] + SR + 1, :3].copy()
n2 = np.zeros((a.shape[0] + PT + PB, a.shape[1], 4))
n2[..., :3] = 255
n2[..., 3] = 255
n2[PT:PT + a.shape[0], :, :3] = a[..., :3]
n2[PT:PT + a.shape[0], :, 3] = 255
discs = [(84.0, top_e[1] + PT, er), (83.0, bot_e[1] + PT, er)]
draw_arc_pad(n2, PT, PB, ocx, ocy + PT, oR, 1.7, ocol, discs)
# repaint the arc where the original image already has it? (only pad rows painted)
for (ex, ey, _r) in discs:
    cx_i, cy_i = int(round(ex)), int(round(ey))
    yy, xx = np.mgrid[-SR:SR + 1, -SR:SR + 1]
    msk = (np.hypot(yy, xx) <= 7.9)
    for j in range(2 * SR + 1):
        for i in range(2 * SR + 1):
            if msk[j, i]:
                Y_, X_ = cy_i - SR + j, cx_i - SR + i
                if 0 <= Y_ < n2.shape[0]:
                    n2[Y_, X_, :3] = sprite[j, i]
                    n2[Y_, X_, 3] = 255
# the arc drawn before the discs would be hidden by them; discs were excluded above
pg = d[0]
for rr in img_rects(1, 1440):
    sx, sy = rr.width / a.shape[1], rr.height / a.shape[0]
    pg.insert_image(pymupdf.Rect(rr.x0, rr.y0 - PT * sy, rr.x1, rr.y1 + PB * sy), stream=to_png(n2), overlay=True)
LOG.append(("B p1 Bohr (xref 1440)", dict(outer_circle=(round(ocx, 1), round(ocy, 1), round(oR, 1)))))

# p1 Rutherford (1439): orbit apex clipped by 1 px at the top edge
a = load_image(d, 1439)
pad = 3
n = np.zeros((a.shape[0] + pad, a.shape[1], 4))
n[..., :3] = 255
n[pad:] = a
dark = a[0, :, 2] < 235
cols = np.nonzero(dark)[0]
for k in range(1, 3):
    row = a[0].copy()
    # row -1: copy of row 0 (stroke completes to its normal 2 px thickness); row -2: half strength
    wgt = 1.0 if k == 1 else 0.0
    n[pad - k, :, :3] = np.where(dark[:, None], row[:, :3] * wgt + 255 * (1 - wgt), 255)
    n[pad - k, :, 3] = 255
n[:pad, :, 3] = 255
LOG.append(("B p1 Rutherford (1439)", {"apex_cols": (int(cols.min()), int(cols.max())) if len(cols) else None}))
pg = d[0]
for rr in img_rects(1, 1439):
    sy = rr.height / a.shape[0]
    pg.insert_image(pymupdf.Rect(rr.x0, rr.y0 - pad * sy, rr.x1, rr.y1), stream=to_png(n), overlay=True)

# p3 (1377): thin light-blue panel-border remnants on the image edge rows -> white
a = load_image(d, 1377)
H, W = a.shape[:2]
new = a.copy()
for rows in (slice(0, 9), slice(H - 5, H)):
    new[rows, :, :3] = 255
# the atom sphere is clipped flat ~1.5 px at its bottom (row 219): finish it with spherefix
CUT = 218
sub = a[:CUT].copy()
sub_new, _ = complete_spheres(sub, [(211.35, 135.26, 85.17)], side="bottom", pad=5, clean_edge=0)
cap = sub_new[CUT:]
mk = cap[..., 3:4] > 0
new[CUT:CUT + 5, :, :3] = np.where(mk, cap[..., :3], new[CUT:CUT + 5, :, :3])
pg = d[2]
for rr in img_rects(3, 1377):
    pg.insert_image(rr, stream=to_png(new), overlay=True)
LOG.append(("B p3 (1377)", "panel-border remnants whitened"))

# p8 Na+ picture (1446): a few pink remnant pixels on the left edge (rows 137-157) -> inpaint.
# (the other three discs of p8 are complete: disc rows 4..297 of 298, columns 3..296 -> not cut)
a = load_image(d, 1446)
rgb = a[..., :3].astype(np.uint8)
red = ((a[..., 0] - a[..., 2]) > 6).astype(np.uint8)
red = cv2.dilate(red, np.ones((3, 3), np.uint8))
fixed = cv2.inpaint(rgb, red, 3, cv2.INPAINT_TELEA)
pg = d[7]
for rr in img_rects(8, 1446):
    pg.insert_image(rr, stream=to_png(rgba(fixed.astype(float))), overlay=True)
LOG.append(("B p8 (1446)", "pink remnant pixels inpainted; 1445/1447/1448 not cut"))

# p24 (611): top electron on the outer orbit cut by the top edge
a = load_image(d, 611)
cir = (1593.0, 21.0, 52.0)
PAD = 40
new, _ = complete_spheres(a, [cir], side="top", pad=PAD, ring_color=(129, 193, 195), ring_w=0.01)
x0, x1 = 1500, 1690
patch = new[:PAD + 110, x0:x1].copy()
patch[:, :, 3] = 255
overlay_patch(24, 611, patch, x0, -PAD)
# the live "-" text of that electron lies under the patch: write it again on top
_f = pymupdf.Font(fontfile=STIX)
for b in d[23].get_text("dict", clip=pymupdf.Rect(268, 244, 280, 258))["blocks"]:
    for l in b.get("lines", []):
        for sp_ in l["spans"]:
            if sp_["text"].strip() == "\u2212":
                col = tuple(((sp_["color"] >> sh) & 255) / 255 for sh in (16, 8, 0))
                tw = pymupdf.TextWriter(d[23].rect, color=col)
                tw.append(sp_["origin"], "\u2212", font=_f, fontsize=sp_["size"])
                tw.write_text(d[23])
LOG.append(("B p24 (611)", "electron at the top completed"))

# p28 (652): purple frame remnant in the top-left corner of the room icon
a = load_image(d, 652)
bgc = a[60, 40, :3].copy()
patch = np.zeros((150, 40, 4))
patch[..., :3] = a[:150, :40, :3]
blk = patch[..., :3]
blk[(blk.min(axis=2) < 250)] = bgc
patch[..., 3] = 255
overlay_patch(28, 652, patch, 0, 0)
LOG.append(("B p28 (652)", "frame remnant removed"))

# ---------------------------------------------------------------- D. text fixes
font = pymupdf.Font(fontfile=STIX)


def spans_in(page, rect):
    out = []
    for b in page.get_text("dict", clip=pymupdf.Rect(rect))["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                out.append(s)
    return out


def col_of(s):
    return tuple(((s["color"] >> sh) & 255) / 255 for sh in (16, 8, 0))


def rewrite(page, items):
    """items: list of (span, new_text, new_x_center_or_None, new_size, dy)."""
    for s, *_ in items:
        b = pymupdf.Rect(s["bbox"])
        page.add_redact_annot(pymupdf.Rect(b.x0 + 0.25, b.y0 + 0.25, b.x1 - 0.25, b.y1 - 0.25))
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    for s, text, cx, size, dy in items:
        tw = pymupdf.TextWriter(page.rect, color=col_of(s))
        wd = font.text_length(text, fontsize=size)
        x = (cx if cx is not None else (s["bbox"][0] + s["bbox"][2]) / 2) - wd / 2
        tw.append((x, s["origin"][1] + dy), text, font=font, fontsize=size)
        tw.write_text(page)


# p17: four caption words ran into each other
pg = d[16]
sp = [s for s in spans_in(pg, (340, 560, 545, 670)) if s["size"] > 9.1 and s["size"] < 9.3]
sp.sort(key=lambda s: s["bbox"][0])
rewrite(pg, [(s, s["text"], (s["bbox"][0] + s["bbox"][2]) / 2, 8.0, 0) for s in sp])
LOG.append(("D p17", [(s["text"]) for s in sp]))

# p23: letters s/p/d/f touch the names below them
pg = d[22]
sp_all = spans_in(pg, (70, 570, 500, 606))
letters = [s for s in sp_all if s["size"] > 12]
names = [s for s in sp_all if s["size"] < 12 and s["size"] > 10]
items = [(s, s["text"], None, s["size"], -1.2) for s in letters] + \
        [(s, s["text"], None, s["size"], 2.2) for s in names]
rewrite(pg, items)
LOG.append(("D p23", len(items)))

# p20: "14 e-" wrapped to a second line inside the table cell
pg = d[19]
sp_all = spans_in(pg, (395, 360, 545, 396))
sp14 = [s for s in sp_all if s["text"].strip() == "14"][0]
spe = [s for s in sp_all if s["text"].strip() == "e"][0]
spm = [s for s in sp_all if s["text"].strip() == "−"][0]
base = sp14["origin"][1]
for s in (sp14, spe, spm):
    b = pymupdf.Rect(s["bbox"])
    pg.add_redact_annot(pymupdf.Rect(b.x0 + 0.25, b.y0 + 0.25, b.x1 - 0.25, b.y1 - 0.25))
pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
tw = pymupdf.TextWriter(pg.rect, color=(0, 0, 0))
size = 9.0
x = 519.4
tw.append((x, base), "14 e", font=font, fontsize=size)
x += font.text_length("14 e", fontsize=size)
tw.append((x + 0.3, base - 3.2), "\u2212", font=font, fontsize=size * 0.68)
tw.write_text(pg)
LOG.append(("D p20", "14 e- single line"))

d.save(OUT, garbage=3, deflate=True)
for l in LOG:
    print(l)
