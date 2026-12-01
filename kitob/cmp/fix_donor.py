import sys, io, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, numpy as np, cv2, imglabel as il
from PIL import Image
src, dst = sys.argv[1:3]
d = pymupdf.open(src); page = d[82]; xref = 1166
rgb, alpha = il.load_rgba(d, xref); H, W = rgb.shape[:2]
rect = page.get_image_rects(xref)[0]; sx = rect.width / W; sy = rect.height / H
bx0, bx1, by0, by1 = 441.3, 465.8, 504.6, 535.3                      # "Elektron juft" box (pt), measured on the page
px0, px1 = int((bx0 - rect.x0) / sx) - 6, int((bx1 - rect.x0) / sx) + 6
py0, py1 = int((by0 - rect.y0) / sy) - 6, int((by1 - rect.y0) / sy) + 6
reg = rgb[py0:py1, px0:px1].copy()
red = ((reg[:, :, 0] > 135) & (reg[:, :, 1] < 140) & (reg[:, :, 2] < 140))
red = cv2.dilate(red.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1).astype(bool)
yy, xx = np.mgrid[0:reg.shape[0], 0:reg.shape[1]]
edge = np.minimum.reduce([xx - 6, (reg.shape[1] - 7) - xx, yy - 6, (reg.shape[0] - 7) - yy])
bandw = int(round(1.6 / sx)) + 3
reg[red & (edge < bandw)] = (85, 85, 85); reg[red & (edge >= bandw)] = (255, 255, 255)
rgb[py0:py1, px0:px1] = reg
b = io.BytesIO(); Image.fromarray(rgb).save(b, "PNG", optimize=True); page.replace_image(xref, stream=b.getvalue())
col = (0.75, 0.31, 0.30); sh = page.new_shape()
def arrow(cx, top, bot, up, hw=3.9, hl=6.2):
    tip, base = (top, bot) if up else (bot, top); sg = 1 if up else -1
    sh.draw_line((cx, tip + sg * 0.4), (cx, base))
    sh.draw_line((cx, tip), (cx - hw, tip + sg * hl)); sh.draw_line((cx, tip), (cx + hw, tip + sg * hl))
arrow(bx0 + (bx1 - bx0) * 0.30, 508.9, 528.8, True); arrow(bx0 + (bx1 - bx0) * 0.70, 511.1, 531.0, False)
sh.finish(color=col, fill=None, width=2.5, closePath=False, lineCap=0, lineJoin=0); sh.commit()
d.save(dst, garbage=4, deflate=True, clean=True)
d2 = pymupdf.open(dst); d2[82].get_pixmap(dpi=300, clip=pymupdf.Rect(40, 495, 560, 545)).save("/tmp/d83y.png")
print("ok")
