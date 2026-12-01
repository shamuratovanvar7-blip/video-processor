import sys,re,warnings; warnings.filterwarnings("ignore")
import pymupdf
from PIL import Image, ImageDraw
src,txt,out=sys.argv[1:4]
d=pymupdf.open(src); ims=[]
for l in open(txt):
    m=re.match(r"page (\d+) (\[.*\])",l)
    if not m: continue
    pg=int(m.group(1)); L=eval(m.group(2)); ys=sorted({y for _,y,_ in L}); cl=[]
    for y in ys:
        if cl and y-cl[-1][-1]<=12: cl[-1].append(y)
        else: cl.append([y])
    for c in cl:
        pm=d[pg-1].get_pixmap(dpi=55,clip=pymupdf.Rect(30,max(60,min(c)-14),570,min(780,min(c)+44))); im=Image.frombytes("RGB",(pm.width,pm.height),pm.samples)
        ImageDraw.Draw(im).text((3,2),f"p{pg} y{min(c)}",fill=(255,0,0)); ims.append(im)
w=ims[0].width; hh=[max(ims[j].height, ims[j+1].height if j+1<len(ims) else 0) for j in range(0,len(ims),2)]
s=Image.new("RGB",(2*w+3,sum(h+3 for h in hh)),(170,170,170)); y=0
for jj,j in enumerate(range(0,len(ims),2)):
    s.paste(ims[j],(0,y))
    if j+1<len(ims): s.paste(ims[j+1],(w+3,y))
    y+=hh[jj]+3
s.save(out); print(len(ims))
