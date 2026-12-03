import io, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
from PIL import Image
d=pymupdf.open("Kimyo_3-qism_yakuniy_v30.pdf"); CY=(0,0.8,1)
def erase_cyan(page,R):
    pm=page.get_pixmap(dpi=288,clip=R,alpha=False); B=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    m=(B[...,2]>215)&(B[...,1]>170)&(B[...,0]<130)&(B[...,2]-B[...,0]>100)
    import scipy.ndimage as ndi
    m=ndi.binary_dilation(m,iterations=1)&((B.min(2)<250))
    if not m.any(): return
    rgba=np.zeros(m.shape+(4,),np.uint8); rgba[...,:3]=255; rgba[...,3]=m*255
    bio=io.BytesIO(); Image.fromarray(rgba,"RGBA").save(bio,"PNG"); page.insert_image(R,stream=bio.getvalue(),overlay=True)
def hline(page,x0,x1,y):
    sh=page.new_shape(); sh.draw_line((x0,y),(x1,y)); sh.finish(color=CY,width=0.75,dashes="[2.25 1.8] 0"); sh.commit()
# bottoms
hline(d[103],64.5,545.5,718.7)
# p102: top edge of the first card
hline(d[101],64.5,545.5,73.3)
d.save("r2/t3_ff.pdf",garbage=4,deflate=True,clean=True)
d=pymupdf.open("r2/t3_ff.pdf")
for k,(pg,a,b) in enumerate([(104,660,781),(102,60,130)]):
    d[pg-1].get_pixmap(dpi=80,clip=pymupdf.Rect(30,a,570,b)).save(f"/tmp/claude-0/ff{k}.png")
