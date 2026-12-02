#!/usr/bin/env python3
"""Remove frame remnants: (a) empty/partial dashed frames at the page bottom (no text inside), (b) lone dashed horizontal lines that are not an edge of any frame.
    frame_clean.py SRC.pdf DST.pdf"""
import sys, warnings; warnings.filterwarnings("ignore")
import pymupdf
src,dst=sys.argv[1:3]
d=pymupdf.open(src); n=0; log=[]
def cyan(c): return c and c[0]<0.1 and c[1]>0.7 and c[2]>0.9
for pg,p in enumerate(d,1):
    dr=[x for x in p.get_drawings() if cyan(x.get("color")) and x.get("dashes")]
    frames=[x["rect"] for x in dr if x["rect"].width>300 and x["rect"].height>20]
    words=[w for w in p.get_text("words") if 62<w[1]<775]
    covers=[]
    for x in dr:
        r=x["rect"]
        if r.width>300 and r.height<=2.5:      # lone horizontal dashed line
            if r.y0<62: continue
            edge=any(abs(r.y0-f.y0)<3 or abs(r.y0-f.y1)<3 for f in frames if f.height>20)
            if not edge: covers.append(pymupdf.Rect(r.x0-2,r.y0-1.5,r.x1+2,r.y1+1.5)); log.append((pg,"line",round(r.y0)))
        elif r.width>300 and r.height>20 and r.y1>=772 and 690<=r.y0<=770 and r.y1<=800:   # frame fragment at the bottom
            inside=[w for w in words if r.x0<(w[0]+w[2])/2<r.x1 and r.y0<(w[1]+w[3])/2<r.y1]
            imgs=[i for i in p.get_image_info() if i["bbox"][1]>r.y0 and i["bbox"][3]<r.y1+2]
            import numpy as np
            pm=p.get_pixmap(dpi=72,alpha=False); A=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
            sub=A[int(r.y0)+6:min(int(r.y1),778)-2,int(r.x0)+8:int(r.x1)-8]
            ink=(np.abs(sub-255).max(2)>25).mean() if sub.size else 0
            if not inside and not imgs and ink<0.002: covers.append(pymupdf.Rect(r.x0-3,r.y0-3,r.x1+3,min(r.y1+2,781.5))); log.append((pg,"bottom frame",round(r.y0),round(r.y1)))
    for c in covers: p.draw_rect(c,color=None,fill=(1,1,1),overlay=True); n+=1
d.save(dst,garbage=4,deflate=True,clean=True)
for l in log: print(l)
print("removed",n)
