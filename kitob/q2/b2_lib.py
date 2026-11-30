import sys; sys.path.insert(0,'/home/user/video-processor/kitob/tools')
import numpy as np, pymupdf, vectorize as vz
def render_ref(doc, page_no, rect, dpi=None):
    rect = pymupdf.Rect(rect)
    if dpi is None:
        dpi = int(min(1000, 72 * vz.MAX_PX / max(rect.width, rect.height)))
    pix = doc[page_no-1].get_pixmap(dpi=dpi, clip=rect, colorspace=pymupdf.csRGB, alpha=False)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3).copy(), dpi
vz.render_ref = render_ref
