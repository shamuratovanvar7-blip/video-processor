import sys, io, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import cv2, numpy as np, pymupdf
from PIL import Image
import vecsphere as vs

SPH = {
 "h2o_p4":  ("1. H2O molekulasi (4-bet)",        [(251,169,110),(130,244,67),(374,244,61)], None),
 "co2_p4":  ("2. CO2 molekulasi (4-bet)",        [(164,181,110),(347,179,110),(527,179,111)], None),
 "nh3_p4":  ("3. NH3 molekulasi (4-bet)",        [(241,151,111),(127,251,63),(355,251,62),(242,263,62)], None),
 "water_p5":("4. Suv molekulasi (5-bet)",        [(589,308,271),(283,527,179),(890,527,179)], (570,722,520,34,np.array([224,232,234.0]))),
 "o2_p36":  ("5. O2 molekulasi (36-bet)",        [(161,146,116),(287,148,115)], None),
}
FONT = pymupdf.Font(fontfile="/home/user/video-processor/kitob/fonts/CMUSerif-Roman.ttf")
out = pymupdf.open()
page = out.new_page(width=595, height=842)
page.insert_font(fontname="cmu", fontfile="/home/user/video-processor/kitob/fonts/CMUSerif-Roman.ttf")
def text(x, y, s, size=10, color=(0, 0, 0)):
    page.insert_text((x, y), s, fontname="cmu", fontsize=size, color=color)
text(40, 44, "Rasmlarni vektorga o'tkazish: 5 ta namuna", 16)
text(40, 62, "Chapda hozirgi raster (kitobdagi rasm), o'ngda vektor. Ikkalasining 4 marta kattalashtirilgan qismi ham ko'rsatilgan.", 8.6, (0.3, 0.3, 0.3))
y0 = 84; RH = 152
cols = [(40, "Hozirgi (raster)"), (160, "Vektor"), (300, "Raster, 4x kattalashtirish"), (430, "Vektor, 4x kattalashtirish")]
for i, (name, (title, cs, shadow)) in enumerate(SPH.items()):
    y = y0 + i * RH
    img = cv2.cvtColor(cv2.imread(f"vec/{name}_ref.png"), cv2.COLOR_BGR2RGB)
    H, W = img.shape[:2]
    sp = vs.refine(img, [dict(c=(x, yy), r=r) for x, yy, r in cs], span=6 if name != "water_p5" else 10)
    order, an = vs.analyse(img, sp)
    pdf = vs.build_pdf(img, order, an, shadow=shadow)
    open(f"vec/{name}.pdf", "wb").write(pdf)
    src = pymupdf.open("pdf", pdf)
    text(40, y + 12, title, 10.5, (0.1, 0.1, 0.45))
    box = pymupdf.Rect(0, 0, 112, 112 * H / W) if W >= H else pymupdf.Rect(0, 0, 112 * W / H, 112)
    sc = min(112 / W, 112 / H) if False else 112 / max(W, H)
    w_, h_ = W * sc, H * sc
    ty = y + 20
    # whole molecule: raster | vector
    r1 = pymupdf.Rect(cols[0][0], ty, cols[0][0] + w_, ty + h_)
    r2 = pymupdf.Rect(cols[1][0], ty, cols[1][0] + w_, ty + h_)
    ok, png = cv2.imencode(".png", cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    page.insert_image(r1, stream=png.tobytes())
    page.show_pdf_page(r2, src, 0)
    # zoom region: upper-left quarter of the biggest ball (highlight + rim)
    k = max(range(len(sp)), key=lambda q: sp[q]["r"])
    (cx, cy), r = sp[k]["c"], sp[k]["r"]
    zx0, zy0 = cx - r * 1.02, cy - r * 1.02
    zw = r * 0.75; zh = r * 0.75
    zx0 = max(0, zx0); zy0 = max(0, zy0)
    zoom = pymupdf.Rect(zx0, zy0, min(W, zx0 + zw), min(H, zy0 + zh))
    zs = 112 / max(zoom.width, zoom.height)
    zr = lambda x: pymupdf.Rect(x, ty, x + zoom.width * zs, ty + zoom.height * zs)
    crop = img[int(zoom.y0):int(zoom.y1), int(zoom.x0):int(zoom.x1)]
    # what the reader sees when zooming into the raster: the picture's own pixels (source ~330 dpi)
    small = cv2.resize(crop, None, fx=0.30, fy=0.30, interpolation=cv2.INTER_AREA)
    big = cv2.resize(small, (crop.shape[1], crop.shape[0]), interpolation=cv2.INTER_CUBIC)
    ok, png2 = cv2.imencode(".png", cv2.cvtColor(big, cv2.COLOR_RGB2BGR))
    page.insert_image(zr(cols[2][0]), stream=png2.tobytes())
    page.show_pdf_page(zr(cols[3][0]), src, 0, clip=zoom)
    for x, label in cols:
        if i == 0:
            text(x, y0 - 6, label, 8.5, (0.35, 0.35, 0.35))
    page.draw_line((40, y + RH - 6), (555, y + RH - 6), color=(0.85, 0.85, 0.85), width=0.5)
out.save("vec/vektor_namunalar.pdf", garbage=3, deflate=True)
pix = out[0].get_pixmap(dpi=110); pix.save("vec/vektor_namunalar.png")
print("ok", pix.width, pix.height)
