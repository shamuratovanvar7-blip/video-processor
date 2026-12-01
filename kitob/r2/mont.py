import sys, json, warnings; warnings.filterwarnings("ignore")
import pymupdf
from PIL import Image, ImageDraw
src,js,pref=sys.argv[1:4]
d=pymupdf.open(src); rows=json.load(open(js)); ims=[]
for pg,s,e in rows:
    pm=d[pg-1].get_pixmap(dpi=55,clip=pymupdf.Rect(30,max(60,s-12),570,min(780,e+12))); im=Image.frombytes("RGB",(pm.width,pm.height),pm.samples)
    ImageDraw.Draw(im).text((3,2),f"p{pg} y{s}-{e}",fill=(255,0,0)); ims.append(im)
per=16
for k in range(0,len(ims),per):
    part=ims[k:k+per]; w=part[0].width
    hh=[max(part[j].height, part[j+1].height if j+1<len(part) else 0) for j in range(0,len(part),2)]
    H=sum(h+3 for h in hh); s=Image.new("RGB",(2*w+3,H),(170,170,170)); y=0
    for jj,j in enumerate(range(0,len(part),2)):
        s.paste(part[j],(0,y))
        if j+1<len(part): s.paste(part[j+1],(w+3,y))
        y+=hh[jj]+3
    s.save(f"/tmp/claude-0/{pref}{k//per}.png")
print(len(ims))
