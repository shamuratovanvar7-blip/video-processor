#!/usr/bin/env python3
"""Detect rows of cut-off ball sprites (>=2 solid coloured blobs, ball-sized, flat cut edge, side by side) on every page.
    stray_balls.py SRC.pdf [DST.pdf]   (DST: the rows are covered with white)"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
from scipy import ndimage
src=sys.argv[1]; dst=sys.argv[2] if len(sys.argv)>2 else None
d=pymupdf.open(src); found=[]
for i,p in enumerate(d):
    pm=p.get_pixmap(dpi=72,alpha=False); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    mx=a.max(2); mn=a.min(2); sat=mx-mn
    ballpix=((sat>55)|((mx>70)&(mx<215)&(sat<30)))   # coloured or mid-grey
    # drop frame / UI colours: cyan lines, pale card fills are not "ballpix" anyway; remove yellow pill (255,255,102) and teal header
    yel=(abs(a[:,:,0]-255)<6)&(abs(a[:,:,1]-255)<6)&(abs(a[:,:,2]-102)<10)
    ballpix&=~yel
    cyan=(a[:,:,0]<40)&(a[:,:,1]>170)&(a[:,:,2]>220); ballpix&=~ndimage.binary_dilation(cyan,iterations=1)
    ballpix[:64]=False; ballpix[778:]=False
    lab,n=ndimage.label(ndimage.binary_closing(ballpix,iterations=1))
    comps=[]
    for k,sl in enumerate(ndimage.find_objects(lab),1):
        ys,xs=sl; h=ys.stop-ys.start; w=xs.stop-xs.start
        if not (12<=w<=40 and 2<=h<=26): continue
        m=(lab[sl]==k); fill=m.sum()/(w*h)
        if fill<0.45: continue
        flat=max(m[0].sum(),m[-1].sum())/w
        if flat<0.5: continue
        comps.append((ys.start,ys.stop,xs.start,xs.stop))
    # rows
    comps.sort()
    used=set()
    for c in comps:
        row=[e for e in comps if abs(e[0]-c[0])<=7 or abs(e[1]-c[1])<=7]
        xs=sorted({e[2]//20 for e in row})
        if len(row)>=3 and len(xs)>=3 and c not in used:
            y0=min(e[0] for e in row); y1=max(e[1] for e in row)
            for e in row: used.add(e)
            found.append((i+1,y0,y1,len(row)))
for f in found: print("page",f[0],"y",f[1],f[2],"balls",f[3])
print("found",len(found))
if dst:
    for pg in sorted({f[0] for f in found}):
        p=d[pg-1]
        for f in [f for f in found if f[0]==pg]: p.draw_rect(pymupdf.Rect(30,f[1]-2,570,f[2]+2),color=None,fill=(1,1,1),overlay=True)
    d.save(dst,garbage=4,deflate=True,clean=True)
