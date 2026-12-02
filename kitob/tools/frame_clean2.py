#!/usr/bin/env python3
"""Pixel based: remove frame remnants at the bottom of pages (a dashed bottom line without side walls, plus the stray top corners above it).
    frame_clean2.py SRC.pdf DST.pdf"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
src,dst=sys.argv[1:3]; S=2
d=pymupdf.open(src); log=[]
def masks(A):
    r,g,b=A[...,0],A[...,1],A[...,2]
    cy=(r<150)&(g>160)&(b>200)&(b-r>80)
    ink=(A.min(2)<238)&~cy
    return cy,ink
for pg,p in enumerate(d,1):
    pm=p.get_pixmap(dpi=72*S,alpha=False); A=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    cy,ink=masks(A); H,W=cy.shape; done=[]
    for y in range(int(690*S),int(781*S)):
        row=cy[y]
        if row.sum()<250*S*0.6: continue
        xs=np.where(row)[0]; xl,xr=xs.min(),xs.max()
        if xr-xl<300*S: continue
        up=cy[max(0,y-int(30*S)):y-int(8*S)]
        wall=(up[:,max(0,xl-2):xl+3].any(1).sum()+up[:,xr-2:xr+3].any(1).sum())
        if wall>6: continue                      # real frame: has side walls above the line
        # find start: rows above the line where interior has no non-cyan ink
        y0=y
        for yy in range(y-1,max(int(640*S),y-int(80*S)),-1):
            if ink[yy,xl+int(6*S):xr-int(6*S)].any(): break
            y0=yy
        if (y-y0)<int(4*S) and wall==0 and (y-y0)==0: pass
        done.append((y0/S-1,y/S+3,xl/S,xr/S))
        break
    for (a,b,xl,xr) in done:
        p.draw_rect(pymupdf.Rect(xl-4,a,xr+4,min(b,781.5)),color=None,fill=(1,1,1),overlay=True); log.append((pg,round(a),round(b)))
d.save(dst,garbage=4,deflate=True,clean=True)
for l in log: print(l)
print("pages",len(log))
