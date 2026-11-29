"""Re-draw raster 'ball' atoms/molecules as true vector art (SVG radial gradients -> PDF).

Everything is *measured* from a clean high-dpi render of the original picture:
  * sphere centre / radius      (given, found with Hough + checked by eye)
  * z-order of overlapping balls (rim-darkness test)
  * focal point of the shading  (brightest visible point)
  * colour profile              (averaged along rays from the focal point to the rim -> SVG stops)
  * rim colour, specular spot (ellipse), floor shadow (optional)

    spheres = [dict(c=(x, y), r=R), ...]            # pixel coords of the reference render
    svg, info = build_svg(ref_rgb, spheres, shadow=None)
    pdf_bytes = svg_to_pdf(svg)
"""
import numpy as np
import cv2
import pymupdf


def _lum(a):
    return a @ np.array([0.299, 0.587, 0.114])


def _disk(shape, cx, cy, r):
    H, W = shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r


def refine(img, spheres, span=9):
    """snap every circle to the strongest visible edge (grid search on centre and radius)"""
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.2)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1)
    mag = np.hypot(gx, gy)
    H, W = g.shape
    ang = np.linspace(0, 2 * np.pi, 240, endpoint=False)
    ca, sa = np.cos(ang), np.sin(ang)
    out = []
    for k, sp in enumerate(spheres):
        (x0, y0), r0 = sp["c"], sp["r"]
        # arcs not hidden inside another ball
        others = [(spheres[j]["c"], spheres[j]["r"]) for j in range(len(spheres)) if j != k]
        best, bp = -1, (x0, y0, r0)
        for dr in range(-span, span + 1):
            for dx in range(-span, span + 1, 1):
                for dy in range(-span, span + 1, 1):
                    cx, cy, r = x0 + dx, y0 + dy, r0 + dr
                    px = cx + r * ca
                    py = cy + r * sa
                    ok = (px >= 1) & (px < W - 1) & (py >= 1) & (py < H - 1)
                    for (ox, oy), orr in others:
                        ok &= (px - ox) ** 2 + (py - oy) ** 2 > (orr * 1.04) ** 2
                    if ok.sum() < 40:
                        continue
                    xi, yi = px[ok].astype(int), py[ok].astype(int)
                    v = mag[yi, xi].mean()
                    if v > best:
                        best, bp = v, (cx, cy, r)
        out.append(dict(sp, c=(float(bp[0]), float(bp[1])), r=float(bp[2])))
    return out


def z_order(img, spheres):
    """-> indices back..front.

    Different-coloured pair: the colour of the lens (overlap) pixels tells who is in front.
    Same-coloured pair: whose rim stays visible inside the other ball."""
    n = len(spheres)
    f = img.astype(float)
    H, W = img.shape[:2]
    own = []
    for k in range(n):
        (cx, cy), r = spheres[k]["c"], spheres[k]["r"]
        m = _disk(img.shape, cx, cy, r * 0.8)
        for j in range(n):
            if j != k:
                (x, y), rj = spheres[j]["c"], spheres[j]["r"]
                m &= ~_disk(img.shape, x, y, rj * 1.1)
        own.append(np.median(f[m], axis=0) if m.sum() > 30 else np.median(f[_disk(img.shape, cx, cy, r * 0.5)], axis=0))
    ang = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    front = np.zeros((n, n))                      # front[i, j] > 0: i is in front of j

    gimg = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.2)
    gmag = np.hypot(cv2.Sobel(gimg, cv2.CV_32F, 1, 0), cv2.Sobel(gimg, cv2.CV_32F, 0, 1))

    def ring_dark(i, j):
        """mean edge strength along i's outline where that arc lies inside j (the front ball keeps its outline)"""
        (xi, yi), ri = spheres[i]["c"], spheres[i]["r"]
        (xj, yj), rj = spheres[j]["c"], spheres[j]["r"]
        px, py = xi + ri * np.cos(ang), yi + ri * np.sin(ang)
        inside = (px - xj) ** 2 + (py - yj) ** 2 < (rj * 0.90) ** 2
        if inside.sum() < 6:
            return None
        v = []
        for k in (-2, -1, 0, 1, 2):
            qx = np.clip((xi + (ri + k) * np.cos(ang[inside])).round().astype(int), 0, W - 1)
            qy = np.clip((yi + (ri + k) * np.sin(ang[inside])).round().astype(int), 0, H - 1)
            v.append(gmag[qy, qx].mean())
        return max(v)

    for i in range(n):
        for j in range(i + 1, n):
            (xi, yi), ri = spheres[i]["c"], spheres[i]["r"]
            (xj, yj), rj = spheres[j]["c"], spheres[j]["r"]
            dist = np.hypot(xi - xj, yi - yj)
            if dist >= ri + rj - 2:
                continue                           # not overlapping
            lens = _disk(img.shape, xi, yi, ri * 0.97) & _disk(img.shape, xj, yj, rj * 0.97)
            if lens.sum() < 20:
                continue
            lc = np.median(f[lens], axis=0)
            di, dj = np.linalg.norm(lc - own[i]), np.linalg.norm(lc - own[j])
            if np.linalg.norm(own[i] - own[j]) > 45:
                v = (dj - di)                      # lens looks like i -> i in front
            else:
                ri_, rj_ = ring_dark(i, j), ring_dark(j, i)
                v = (ri_ or 0) - (rj_ or 0)
            front[i, j], front[j, i] = v, -v
    score = front.sum(axis=1)
    return sorted(range(n), key=lambda k: score[k])


def visible_mask(shape, spheres, order, k):
    """pixels of sphere k that are not covered by a sphere in front of it"""
    (cx, cy), r = spheres[k]["c"], spheres[k]["r"]
    m = _disk(shape, cx, cy, r * 0.97)
    for j in order[order.index(k) + 1:]:
        (x, y), rj = spheres[j]["c"], spheres[j]["r"]
        m &= ~_disk(shape, x, y, rj * 1.03)
    return m


def find_specular(img, spheres, k, vis):
    """near-white blob inside a coloured ball -> (cx, cy, rx, ry, angle_deg) or None"""
    (cx, cy), r = spheres[k]["c"], spheres[k]["r"]
    f = img.astype(float)
    lum = _lum(f)
    sat = f.max(axis=2) - f.min(axis=2)
    # base colour = median of the visible ball
    if spheres[k].get("spec_off"):
        return None
    man = spheres[k].get("spec_manual")
    if man:
        mm = np.zeros(vis.shape, bool)
        return dict(c=tuple(man["c"]), rx=man["rx"], ry=man["ry"], angle=man.get("angle", 0.0), mask=mm)
    base = np.median(f[vis], axis=0)
    base_sat = base.max() - base.min()
    if base_sat < 70 and not spheres[k].get("spec_auto"):   # grey/white atoms: no separate gloss spot (unless spec_auto)
        return None
    inner = _disk(img.shape, cx, cy, r * 0.8) & vis
    m = inner & (lum > 215) & (sat < 90)
    for (ix0, iy0, ix1, iy1) in spheres[k].get("ignore", []):
        m[max(0, int(iy0)):int(iy1), max(0, int(ix0)):int(ix1)] = False
    m = m.astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return None
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    if stats[i, cv2.CC_STAT_AREA] < 0.004 * np.pi * r * r:
        return None
    ys, xs = np.where(lab == i)
    pts = np.column_stack([xs, ys]).astype(np.float32)
    (ex, ey), (MA, ma), ang = cv2.fitEllipse(pts) if len(pts) >= 5 else ((xs.mean(), ys.mean()), (6, 4), 0)
    return dict(c=(float(ex), float(ey)), rx=float(MA) / 2, ry=float(ma) / 2, angle=float(ang), mask=lab == i)


def shading_profile(img, spheres, k, vis, exclude, focal, nstops=22, nrays=900):
    cap = spheres[k].get('prof_cap', 0.985)
    (cx, cy), r = spheres[k]["c"], spheres[k]["r"]
    f = img.astype(float)
    fx, fy = focal
    sums = np.zeros((nstops, 3))
    cnt = np.zeros(nstops)
    ok = vis & ~exclude
    H, W = ok.shape
    for th in np.linspace(0, 2 * np.pi, nrays, endpoint=False):
        ux, uy = np.cos(th), np.sin(th)
        # distance from focal to the circle along u
        bx, by = fx - cx, fy - cy
        b = bx * ux + by * uy
        c = bx * bx + by * by - r * r
        disc = b * b - c
        if disc <= 0:
            continue
        s_edge = -b + np.sqrt(disc)
        if s_edge <= 1:
            continue
        for q in range(nstops):
            t = q / (nstops - 1)
            s = s_edge * min(t, cap)
            x, y = int(round(fx + ux * s)), int(round(fy + uy * s))
            if 0 <= x < W and 0 <= y < H and ok[y, x]:
                sums[q] += f[y, x]
                cnt[q] += 1
    prof = np.zeros((nstops, 3))
    good = cnt > 4
    for q in range(nstops):
        if good[q]:
            prof[q] = sums[q] / cnt[q]
    # fill gaps by interpolation
    idx = np.where(good)[0]
    for ch in range(3):
        prof[:, ch] = np.interp(np.arange(nstops), idx, prof[idx, ch])
    # light smoothing
    ker = np.array([1, 2, 1]) / 4
    for ch in range(3):
        p = np.pad(prof[:, ch], 1, mode="edge")
        prof[:, ch] = np.convolve(p, ker, mode="valid")
    return prof


def rim_color(img, spheres, k, vis):
    (cx, cy), r = spheres[k]["c"], spheres[k]["r"]
    f = img.astype(float)
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    d = np.hypot(xx - cx, yy - cy)
    ring = (d > r * 0.93) & (d < r * 0.995) & vis
    px = f[ring]
    if len(px) < 20:
        return np.array([100, 100, 100.0])
    l = _lum(px)
    return np.median(px[l <= np.percentile(l, 25)], axis=0)


def analyse(img, spheres, shadow=None):
    """measure everything needed to redraw the picture -> (order, list of per-sphere dicts)"""
    order = z_order(img, spheres)
    out = {}
    f = img.astype(float)
    lum = _lum(f)
    for k in order:
        (cx, cy), r = spheres[k]["c"], spheres[k]["r"]
        vis = visible_mask(img.shape, spheres, order, k)
        spec = find_specular(img, spheres, k, vis)
        excl = np.zeros(vis.shape, bool)
        spec_edge = None
        if spec is not None:
            excl = cv2.dilate(spec["mask"].astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
            ringm = cv2.dilate(spec["mask"].astype(np.uint8), np.ones((19, 19), np.uint8)).astype(bool) & ~excl & vis
            spec_edge = np.median(f[ringm], axis=0) if ringm.any() else None
        for (ix0, iy0, ix1, iy1) in spheres[k].get("ignore", []):      # e.g. an atom letter drawn inside the ball
            excl[max(0, int(iy0)):int(iy1), max(0, int(ix0)):int(ix1)] = True
        m = vis & _disk(img.shape, cx, cy, r * 0.93) & ~excl
        sm = cv2.GaussianBlur(lum.astype(np.float32), (0, 0), max(1.5, r * 0.04))
        sm[~m] = -1
        fy_, fx_ = np.unravel_index(int(np.argmax(sm)), sm.shape)
        if spheres[k].get("focal"):
            fx_, fy_ = spheres[k]["focal"]
        prof = shading_profile(img, spheres, k, vis, excl, (fx_, fy_)) if spheres[k].get('prof_manual') is None else np.array(spheres[k]['prof_manual'], float)
        if spheres[k].get("rim") is not None:
            rim = np.array(spheres[k]["rim"], float)
        elif spheres[k].get("rim_outer"):
            yy_, xx_ = np.mgrid[0:img.shape[0], 0:img.shape[1]]
            d_ = np.hypot(xx_ - cx, yy_ - cy)
            rg = (d_ > r * spheres[k]["rim_outer"]) & (d_ < r * 0.995) & vis
            if rg.sum() > 20:
                px_ = f[rg]; l_ = _lum(px_)
                rim = np.median(px_[l_ <= np.percentile(l_, 20)], axis=0)
            else:
                rim = rim_color(img, spheres, k, vis)
        else:
            rim = rim_color(img, spheres, k, vis)
        if spec is not None and spheres[k].get("spec_manual") and spec_edge is None:
            spec_edge = prof[len(prof) // 3]
        out[k] = dict(c=(cx, cy), r=r, focal=(float(fx_), float(fy_)), prof=prof, rim=rim,
                      spec=spec, spec_edge=spec_edge, rim_w=spheres[k].get("rim_w"), spec_scale=spheres[k].get("spec_scale", 1.0),
                      spec_core=spheres[k].get("spec_core", 0.0), blob=spheres[k].get("blob"))
        if isinstance(out[k]["blob"], dict): out[k]["blob"] = [out[k]["blob"]]
    return order, out


def _circle_path(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    k = 0.5522847498
    return (f"{cx + rx:.3f} {cy:.3f} m "
            f"{cx + rx:.3f} {cy + k * ry:.3f} {cx + k * rx:.3f} {cy + ry:.3f} {cx:.3f} {cy + ry:.3f} c "
            f"{cx - k * rx:.3f} {cy + ry:.3f} {cx - rx:.3f} {cy + k * ry:.3f} {cx - rx:.3f} {cy:.3f} c "
            f"{cx - rx:.3f} {cy - k * ry:.3f} {cx - k * rx:.3f} {cy - ry:.3f} {cx:.3f} {cy - ry:.3f} c "
            f"{cx + k * rx:.3f} {cy - ry:.3f} {cx + rx:.3f} {cy - k * ry:.3f} {cx + rx:.3f} {cy:.3f} c h ")


def build_pdf(img, order, an, shadow=None, stroke_frac=0.018, spec_scale=1.0, nsamp=64, rods=None):
    """Single-page PDF (page = image size in pt, y flipped so pixel coords are used directly)."""
    H, W = img.shape[:2]
    doc = pymupdf.open()
    page = doc.new_page(width=W, height=H)
    shadings = {}
    extg = {}
    content = [f"1 0 0 -1 0 {H} cm\n"]

    def add_shading(name, coords, colors):
        """colors: (n,3) 0..255 along t in [0,1]"""
        col = np.asarray(colors, float)
        t = np.linspace(0, 1, nsamp)
        xs = np.linspace(0, 1, len(col))
        samp = np.stack([np.interp(t, xs, col[:, c]) for c in range(3)], axis=1)
        data = bytes(np.clip(np.round(samp), 0, 255).astype(np.uint8).ravel().tolist())
        fx = doc.get_new_xref()
        doc.update_object(fx, f"<< /FunctionType 0 /Domain [0 1] /Range [0 1 0 1 0 1] /Size [{nsamp}] /BitsPerSample 8 >>")
        doc.update_stream(fx, data)
        sx = doc.get_new_xref()
        c = " ".join(f"{v:.3f}" for v in coords)
        doc.update_object(sx, f"<< /ShadingType 3 /ColorSpace /DeviceRGB /Coords [{c}] /Function {fx} 0 R /Extend [true true] >>")
        shadings[name] = sx

    if shadow:
        sx_, sy_, srx, sry, scol = shadow
        add_shading("Shd", [0, 0, 0, 0, 0, 1], [scol, scol, np.array([255, 255, 255.0])])
        content.append(f"q 1 0 0 1 {sx_:.3f} {sy_:.3f} cm {srx:.3f} 0 0 {sry:.3f} 0 0 cm 0 0 1 rg {_circle_path(0, 0, 1)} W n /Shd sh Q\n")
    for ri, rd in enumerate(rods or []):
        # rod: rectangle x0,y0,x1,y1 with a gradient across its short axis (colors list), horizontal rod -> gradient along y
        x0, y0, x1, y1 = rd["rect"]
        if rd.get("vertical"):
            coords = [x0, 0, x1, 0]
        else:
            coords = [0, y0, 0, y1]
        col = np.asarray(rd["colors"], float)
        t = np.linspace(0, 1, nsamp); xs = np.linspace(0, 1, len(col))
        samp = np.stack([np.interp(t, xs, col[:, c]) for c in range(3)], axis=1)
        fx = doc.get_new_xref()
        doc.update_object(fx, f"<< /FunctionType 0 /Domain [0 1] /Range [0 1 0 1 0 1] /Size [{nsamp}] /BitsPerSample 8 >>")
        doc.update_stream(fx, bytes(np.clip(np.round(samp), 0, 255).astype(np.uint8).ravel().tolist()))
        sx = doc.get_new_xref()
        doc.update_object(sx, f"<< /ShadingType 2 /ColorSpace /DeviceRGB /Coords [{' '.join(f'{v:.3f}' for v in coords)}] /Function {fx} 0 R /Extend [true true] >>")
        shadings[f"R{ri}"] = sx
        content.append(f"q {x0:.3f} {y0:.3f} {x1 - x0:.3f} {y1 - y0:.3f} re W n /R{ri} sh Q\n")
    for k in order:
        a = an[k]
        (cx, cy), r = a["c"], a["r"]
        fx_, fy_ = a["focal"]
        add_shading(f"S{k}", [fx_, fy_, 0, cx, cy, r], a["prof"])
        rim = np.clip(a["rim"], 0, 255) / 255
        sw = max(0.6, (a['rim_w'] if a.get('rim_w') is not None else stroke_frac) * r)
        content.append(f"q {_circle_path(cx, cy, r - sw / 2)} W n /S{k} sh Q\n")
        for bi, bl in enumerate(a.get("blob") or []):
            bx, by = bl["c"]; br = bl["r"]; bc = np.array(bl["color"], float) / 255
            # luminosity soft mask: radial white->black
            fxm = doc.get_new_xref()
            tt = np.linspace(0, 1, 32)
            vals = bl.get("a0", 1.0) * np.exp(-(tt / bl.get("sig", 0.5)) ** 2 * 1.0)
            vals[-1] = 0
            doc.update_object(fxm, f"<< /FunctionType 0 /Domain [0 1] /Range [0 1] /Size [32] /BitsPerSample 8 >>")
            doc.update_stream(fxm, bytes(np.clip(np.round(vals * 255), 0, 255).astype(np.uint8).tolist()))
            sxm = doc.get_new_xref()
            doc.update_object(sxm, f"<< /ShadingType 3 /ColorSpace /DeviceGray /Coords [{bx:.3f} {by:.3f} 0 {bx:.3f} {by:.3f} {br:.3f}] /Function {fxm} 0 R /Extend [false false] >>")
            form = doc.get_new_xref()
            doc.update_object(form, f"<< /Type /XObject /Subtype /Form /BBox [-5000 -5000 5000 5000] /Group << /S /Transparency /CS /DeviceGray >> /Resources << /Shading << /M {sxm} 0 R >> >> >>")
            doc.update_stream(form, b"0 g -5000 -5000 10000 10000 re f /M sh")
            gs = doc.get_new_xref()
            doc.update_object(gs, f"<< /Type /ExtGState /SMask << /Type /Mask /S /Luminosity /G {form} 0 R >> >>")
            extg[f"G{k}_{bi}"] = gs
            add_shading(f"B{k}_{bi}", [bx, by, 0, bx, by, br], [bl["color"], bl["color"]])
            content.append(f"q {_circle_path(cx, cy, r - 0.5)} W n /G{k}_{bi} gs /B{k}_{bi} sh Q\n")
        content.append(f"q {rim[0]:.4f} {rim[1]:.4f} {rim[2]:.4f} RG {sw:.3f} w {_circle_path(cx, cy, r - sw / 2)} S Q\n")
        sp = a["spec"]
        if sp is not None:
            ex, ey = sp["c"]
            edge = a["spec_edge"] if a["spec_edge"] is not None else a["prof"][len(a["prof"]) // 2]
            if a.get('spec_core'):
                add_shading(f"H{k}", [0, 0, 0, 0, 0, 1], [[255, 255, 255], [255, 255, 255], [255, 255, 255], 0.7 * np.array([255, 255, 255]) + 0.3 * edge, edge])
            else:
                add_shading(f"H{k}", [0, 0, 0, 0, 0, 1], [[255, 255, 255], [255, 255, 255], 0.55 * np.array([255, 255, 255]) + 0.45 * edge, edge])
            th = np.deg2rad(sp["angle"])
            c_, s_ = np.cos(th), np.sin(th)
            rx, ry = sp["rx"] * 1.25 * spec_scale * a.get('spec_scale', 1.0), sp["ry"] * 1.25 * spec_scale * a.get('spec_scale', 1.0)
            content.append(f"q {c_:.5f} {s_:.5f} {-s_:.5f} {c_:.5f} {ex:.3f} {ey:.3f} cm {rx:.3f} 0 0 {ry:.3f} 0 0 cm {_circle_path(0, 0, 1)} W n /H{k} sh Q\n")
    cx_ = doc.get_new_xref()
    doc.update_object(cx_, "<< >>")
    doc.update_stream(cx_, "".join(content).encode())
    doc.xref_set_key(page.xref, "Contents", f"{cx_} 0 R")
    sh = " ".join(f"/{n} {x} 0 R" for n, x in shadings.items())
    eg = " ".join(f"/{n} {x} 0 R" for n, x in extg.items())
    doc.xref_set_key(page.xref, "Resources", f"<< /Shading << {sh} >> /ExtGState << {eg} >> >>")
    return doc.tobytes(garbage=3, deflate=True)
