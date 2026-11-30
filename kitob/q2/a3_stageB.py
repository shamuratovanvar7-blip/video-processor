import sys
sys.path.insert(0, '/home/user/video-processor/kitob/q2')
import numpy as np, pymupdf
import a3_lib as L

doc = pymupdf.open('/home/user/video-processor/kitob/q2/a3_A.pdf')


def smooth(t): return t * t * (3 - 2 * t)


def fade(a, edge, n):
    """Blend the outer n px of `edge` toward white (0 -> pure white at the edge)."""
    h, w, _ = a.shape
    for k in range(n):
        wgt = 1 - smooth(k / n)          # 1 at the edge, 0 at depth n
        sl = {'top': (k, slice(None)), 'bottom': (h-1-k, slice(None)),
              'left': (slice(None), k), 'right': (slice(None), w-1-k)}[edge]
        if edge in ('top', 'bottom'):
            a[sl[0], :, :] = a[sl[0], :, :] * (1 - wgt) + 255 * wgt
        else:
            a[:, sl[1], :] = a[:, sl[1], :] * (1 - wgt) + 255 * wgt


def whiten_pale(a, r0, r1, c0=0, c1=None, thr=185):
    c1 = a.shape[1] if c1 is None else c1
    blk = a[r0:r1, c0:c1]
    m = blk.min(2) > thr
    blk[m] = 255


def put(pno, xref, a):
    pg = doc[pno - 1]
    pix = pymupdf.Pixmap(pymupdf.csRGB, a.shape[1], a.shape[0], np.clip(a, 0, 255).astype(np.uint8).tobytes(), False)
    import io
    from PIL import Image as _I
    bio = io.BytesIO(); _I.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(bio, 'JPEG', quality=94, subsampling=0)
    pg.replace_image(xref, stream=bio.getvalue())

ops = {}
# --- page 81
a = L.load(doc, 865); whiten_pale(a, a.shape[0]-5, a.shape[0]); put(81, 865, a)
for x in (867, 871):
    a = L.load(doc, x); whiten_pale(a, a.shape[0]-17, a.shape[0]); put(81, x, a)
a = L.load(doc, 873); whiten_pale(a, a.shape[0]-8, a.shape[0]); fade(a, 'top', 40); put(81, 873, a)
# --- page 82
a = L.load(doc, 921); fade(a, 'right', 60); put(82, 921, a)
a = L.load(doc, 915); fade(a, 'bottom', 30); put(82, 915, a)
# --- page 83
for x, edges in ((923, [('left', 100)]), (924, [('left', 50)]), (925, [('left', 60)]), (926, [('left', 110), ('right', 90)])):
    a = L.load(doc, x)
    if x == 925: whiten_pale(a, 0, 6)
    if x == 926: whiten_pale(a, 43, 55, thr=150)
    for e, n in edges: fade(a, e, n)
    put(83, x, a)
a = L.load(doc, 928); whiten_pale(a, 0, 72, thr=185); whiten_pale(a, 70, 78, thr=170); put(83, 928, a)
doc.save('/home/user/video-processor/kitob/q2/a3_B.pdf', garbage=3, deflate=True)

# --- page 84: image 937 (right wall + O2 cut by image edge, pale padding bands)
sys.path.insert(0, '/home/user/video-processor/kitob/tools')
import spherefix as sf
doc2 = pymupdf.open('/home/user/video-processor/kitob/q2/a3_B.pdf')
doc = doc2
a = L.load(doc, 937)
pad_col = np.array([230, 246, 246.])
def pale(blk): return (np.abs(blk - pad_col).max(2) < 14)
H0 = a.shape[0]
for r0, r1 in ((0, 45), (505, H0)):
    m = pale(a[r0:r1]); a[r0:r1][m] = 255
a = a[:, :762].copy()
rgba = np.dstack([a, np.full(a.shape[:2], 255.0)])
PAD = 40
new, off = sf.complete_spheres(rgba, [(730.5, 276.5, 44.9)], side='right', pad=PAD)
W0 = 762
mir = a[:, :PAD][:, ::-1]                    # mirrored left wall
out = np.concatenate([a, mir], axis=1)
al = new[:, W0:, 3:4] / 255.0
out[:, W0:] = new[:, W0:, :3] * al + out[:, W0:] * (1 - al)
# sphere may also have repainted a few original columns (clean_edge); take them over too
chg = np.abs(new[:, :W0, :3] - a).max(2) > 0.5
out[:, :W0][chg] = new[:, :W0, :3][chg]
put(84, 937, out)
doc.save('/home/user/video-processor/kitob/q2/a3_B2.pdf', garbage=3, deflate=True)
