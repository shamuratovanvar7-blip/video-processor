import numpy as np, pymupdf
def load(doc, x):
    pm = pymupdf.Pixmap(doc, x)
    if pm.colorspace.n != 3 or pm.alpha: pm = pymupdf.Pixmap(pymupdf.csRGB, pm)
    return np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, 3).astype(np.float32).copy()
def strips(a, maxfrac=0.2):
    """number of outer lines per edge that are a pale full-width artefact strip."""
    h, w, _ = a.shape; out = {}
    nw = a.min(2) < 245
    def run(getline, n, lim):
        k = 0
        while k < lim and getline(k).mean() > 0.9 and True:
            k += 1
        return k
    out['top'] = run(lambda k: nw[k], h, int(h * maxfrac))
    out['bottom'] = run(lambda k: nw[h-1-k], h, int(h * maxfrac))
    out['left'] = run(lambda k: nw[:, k], w, int(w * maxfrac))
    out['right'] = run(lambda k: nw[:, w-1-k], w, int(w * maxfrac))
    return out
def edge_content(a, skip):
    h, w, _ = a.shape; nw = a.min(2) < 235
    t, b, l, r = skip['top'], skip['bottom'], skip['left'], skip['right']
    return {'top': round(float(nw[t:t+2, l:w-r].mean()), 3), 'bottom': round(float(nw[h-b-2:h-b, l:w-r].mean()), 3),
            'left': round(float(nw[t:h-b, l:l+2].mean()), 3), 'right': round(float(nw[t:h-b, w-r-2:w-r].mean()), 3)}
