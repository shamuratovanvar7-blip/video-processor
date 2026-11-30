import re, io, numpy as np, pymupdf
from PIL import Image

def get_rgb(doc, xref):
    info = doc.extract_image(xref)
    im = Image.open(io.BytesIO(info['image'])).convert('RGB')
    return np.array(im)

def patch_image(doc, page, xref, new_rgb, ext=(0,0,0,0), quality=95):
    """Replace image `xref` by new_rgb (H',W',3) whose canvas is the old one extended by ext=(l,t,r,b) px.
    Placement matrix in the page content is rewritten so old pixels keep their exact position/scale."""
    name = [x[7] for x in page.get_images(full=True) if x[0] == xref][0]
    cx = page.get_contents()
    assert len(cx) == 1
    c = page.read_contents().decode('latin1')
    pat = re.compile(r'q ([-\d.]+) 0 0 ([-\d.]+) ([-\d.]+) ([-\d.]+) cm (0 0 0 rg 0 0 0 RG/G3 gs /%s Do Q)' % name)
    ms = list(pat.finditer(c))
    assert len(ms) == 1, (name, len(ms))
    m = ms[0]
    a, d, e, f = map(float, m.groups()[:4])
    old = get_rgb(doc, xref); H, W = old.shape[:2]
    l, t, r, b = ext
    assert new_rgb.shape[0] == H + t + b and new_rgb.shape[1] == W + l + r, (new_rgb.shape, old.shape, ext)
    sx = a / W; sy = abs(d) / H
    a2 = a * (W + l + r) / W
    e2 = e - l * sx
    d2 = d * (H + t + b) / H
    f2 = f + b * sy
    new = 'q %.5f 0 0 %.5f %.5f %.5f cm %s' % (a2, d2, e2, f2, m.group(5))
    c2 = c[:m.start()] + new + c[m.end():]
    buf = io.BytesIO(); Image.fromarray(new_rgb.astype(np.uint8)).save(buf, 'JPEG', quality=quality, subsampling=0)
    page.replace_image(xref, stream=buf.getvalue())
    doc.update_stream(cx[0], c2.encode('latin1'))

def fade(rgb, side, rows, width, bg=255):
    """Blend towards white over `width` px at the given side for rows/cols slice `rows`."""
    out = rgb.astype(float).copy()
    H, W = rgb.shape[:2]
    for i in range(width):
        t = (i + 0.5) / width; t = t * t * (3 - 2 * t)   # smoothstep 0..1 (0 at the very edge)
        if side == 'L': sl = (slice(*rows), i)
        elif side == 'R': sl = (slice(*rows), W - 1 - i)
        elif side == 'B': sl = (H - 1 - i, slice(*rows))
        else: sl = (i, slice(*rows))
        out[sl] = out[sl] * t + bg * (1 - t)
    return out.clip(0, 255).astype(np.uint8)

def complete_circle_bottom(rgb, circles, pad, rext=3.0):
    """Extend canvas by `pad` rows at the bottom and paint the missing cap of circular dials by
    rotating visible pixels (same radius) around the dial centre. circles=[(cx,cy,r)]"""
    import cv2
    H, W = rgb.shape[:2]
    new = np.full((H + pad, W, 3), 255, np.uint8)
    new[:H] = rgb
    f = new.astype(np.float32)
    ys, xs = np.mgrid[H:H + pad, 0:W].astype(np.float32)
    for cx, cy, r in circles:
        rho = np.hypot(xs - cx, ys - cy)
        th = np.arctan2(ys - cy, xs - cx)
        m = rho <= r + rext
        # visible limit row
        s = np.clip((H - 3 - cy) / np.maximum(rho, 1e-3), -1, 1)
        t1 = np.arcsin(s); t2 = np.pi - t1
        d1 = np.abs(np.angle(np.exp(1j * (th - t1)))); d2 = np.abs(np.angle(np.exp(1j * (th - t2))))
        tp = np.where(d1 < d2, t1, t2)
        mx = (cx + rho * np.cos(tp)).astype(np.float32); my = (cy + rho * np.sin(tp)).astype(np.float32)
        samp = cv2.remap(f, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        sub = f[H:H + pad]
        # soft edge on the outside of the ring
        a = np.clip((r + rext - rho) / 1.5, 0, 1)[..., None]
        sub[:] = np.where(m[..., None], samp * a + sub * (1 - a), sub)
    return np.clip(new if False else f, 0, 255).astype(np.uint8)

def complete_troughs(rgb, centers, yc, R, pad):
    """Add `pad` rows at the bottom and paint the missing bottom of stroked trough curves
    as an anti-aliased disc (centre (xc,yc), radius R) in the stroke colour."""
    H, W = rgb.shape[:2]
    new = np.full((H + pad, W, 3), 255, np.uint8); new[:H] = rgb
    ss = 6
    ys, xs = np.mgrid[0:pad * ss, 0:W * ss].astype(float)
    ys = H + (ys + .5) / ss; xs = (xs + .5) / ss
    f = new.astype(float)
    for xc in centers:
        row = rgb[H - 2, int(xc) - 6:int(xc) + 7].astype(float).mean(axis=0)
        inside = ((xs - xc) ** 2 + (ys - yc) ** 2) <= R * R
        cov = inside.reshape(pad, ss, W, ss).mean(axis=(1, 3))
        for k in range(3):
            f[H:, :, k] = f[H:, :, k] * (1 - cov) + row[k] * cov
    return np.clip(f, 0, 255).astype(np.uint8)
