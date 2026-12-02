import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
d=pymupdf.open("r2/t3_hdr.pdf")
SPOTS={7:[(85,455),(80,573)],13:[(83,530),(83,553)],15:[(83,490),(83,160)],21:[(83,515),(83,550)]}
def render(p):
    pm=p.get_pixmap(dpi=72,alpha=False); return np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
for pg,pts in SPOTS.items():
    p=d[pg-1]; A=render(p); done=set()
    for cx,cy in pts:
        # rows white at x 130..500 (card/banner free)
        white=(A[:,130:500].min(2)>245).all(1)
        y=cy
        # walk to the nearest white-row gap that has ball pixels in x 56..112
        ball=(A[:,56:112].min(2)<240).any(1)
        cand=[yy for yy in range(max(64,cy-30),min(778,cy+30)) if white[yy] and ball[yy]]
        if not cand: print(pg,cx,cy,"no white-row ball"); continue
        y0=min(cand); y1=max(cand)+1
        while white[y0-1] and y0>64: y0-=1
        while white[y1] and y1<778: y1+=1
        if (y0,y1) in done: continue
        done.add((y0,y1)); print(pg,"cover",y0,y1)
        p.draw_rect(pymupdf.Rect(52,y0,116,y1),color=None,fill=(1,1,1),overlay=True)
d.save("r2/t3_balls.pdf",garbage=4,deflate=True,clean=True)
d=pymupdf.open("r2/t3_balls.pdf")
from PIL import Image
ims=[]
for pg in (13,15,21,7):
    pm=d[pg-1].get_pixmap(dpi=45); ims.append(Image.frombytes("RGB",(pm.width,pm.height),pm.samples))
s=Image.new("RGB",(sum(i.width for i in ims),ims[0].height),"white"); x=0
for i in ims: s.paste(i,(x,0)); x+=i.width
s.save("/tmp/claude-0/cb2.png")
