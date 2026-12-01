import sys, warnings; warnings.filterwarnings("ignore")
import pymupdf
d=pymupdf.open("Kimyo_2-qism_yakuniy_v17.pdf")
B={82:[(435,459)],86:[(164,188)],88:[(327,351)],90:[(435,454)],96:[(167,188),(438,464)],99:[(161,168.5)],102:[(330.5,357.5)],104:[(329.5,356.5)]}
for pg,bands in B.items():
    p=d[pg-1]
    for a,b in bands: p.draw_rect(pymupdf.Rect(30,a,570,b),color=None,fill=(1,1,1),overlay=True)
d.save("r2/s5.pdf",garbage=4,deflate=True,clean=True)
from PIL import Image
ims=[]
for pg in (102,96,99,86,82,90,88,104):
    pm=d[pg-1].get_pixmap(dpi=32); ims.append(Image.frombytes("RGB",(pm.width,pm.height),pm.samples))
s=Image.new("RGB",(sum(i.width for i in ims[:4]),ims[0].height*2),"white"); x=0
for k,i in enumerate(ims): s.paste(i,((k%4)*i.width,(k//4)*i.height))
s.save("/tmp/claude-0/after.png")
