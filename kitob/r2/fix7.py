import sys, io, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
from PIL import Image
from scipy import ndimage
d=pymupdf.open("Kimyo_2-qism_yakuniy_v18.pdf")
ROWS={78:[(345,358)],91:[(454.5,467)],95:[(161,170.5)]}
def cover(p,y0,y1):
    p.draw_rect(pymupdf.Rect(50,y0,530,y1),color=None,fill=(1,1,1),overlay=True)
for pg,L in ROWS.items():
    for y0,y1 in L: cover(d[pg-1],y0,y1)
d.save("r2/s8.pdf",garbage=4,deflate=True,clean=True)
from PIL import Image as I
ims=[]
for pg,a,b in ((78,290,380),(91,420,500),(95,140,200)):
    pm=d[pg-1].get_pixmap(dpi=80,clip=pymupdf.Rect(30,a,570,b)); ims.append(I.frombytes("RGB",(pm.width,pm.height),pm.samples))
W=max(i.width for i in ims); H=sum(i.height+3 for i in ims)
s=I.new("RGB",(W,H),(170,170,170)); y=0
for im in ims: s.paste(im,(0,y)); y+=im.height+3
s.save("/tmp/claude-0/s8.png")
