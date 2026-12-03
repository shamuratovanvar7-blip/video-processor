#!/usr/bin/env python3
"""Pixel based frame check: for every vertical dashed wall find its top/bottom and verify horizontal edges; also lone horizontal dashed lines.
    frame_check.py PDF [first last]"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
f=sys.argv[1]; d=pymupdf.open(f); S=4
a=int(sys.argv[2]) if len(sys.argv)>2 else 1; b=int(sys.argv[3]) if len(sys.argv)>3 else len(d)
issues=[]
for pg in range(a,b+1):
    p=d[pg-1]; pm=p.get_pixmap(dpi=72*S,alpha=False); A=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    cy=(A[...,2]>200)&(A[...,1]>160)&(A[...,0]<150)&(A[...,2]-A[...,0]>90)
    H,W=cy.shape; y0,y1=int(62*S),int(780*S)
    # vertical walls: columns where cyan fraction within a window is high
    colsum=cy[y0:y1].sum(0)
    cand=[x for x in range(int(30*S),int(570*S)) if colsum[x]>25*S*0.5]
    walls=[]
    for x in cand:
        if walls and x-walls[-1][-1]<=2: walls[-1].append(x)
        else: walls.append([x])
    for w in walls:
        xc=int(np.mean(w)); band=cy[:,max(0,xc-2):xc+3].any(1)
        ys=np.where(band[y0:y1])[0]+y0
        if len(ys)==0: continue
        # intervals with gap <= 3pt
        iv=[[ys[0],ys[0]]]
        for y in ys[1:]:
            if y-iv[-1][1]<=3*S: iv[-1][1]=y
            else: iv.append([y,y])
        for ya,yb in iv:
            if (yb-ya)<40*S: continue
            side="L" if xc/S<300 else "R"
            def hline(y,dirn):
                yy=slice(max(0,y-3),y+4)
                xs=slice(xc+12*S,xc+90*S) if dirn>0 else slice(xc-90*S,xc-12*S)
                return cy[yy,xs].any(0).mean()
            dirn=1 if side=="L" else -1
            # horizontal edge: corner rounding means the wall ends ~7pt before the horizontal line, check +-8pt
            def hmax(y):
                return max(hline(y+k*S,dirn) for k in (-8,-6,-4,-2,0,2,4,6,8))
            t=hmax(ya); bt=hmax(yb)
            if t<0.30: issues.append((pg,side,round(xc/S,1),"top missing",round(ya/S)))
            if bt<0.30: issues.append((pg,side,round(xc/S,1),"bottom missing",round(yb/S)))
    # lone horizontal dashed lines (not part of any wall interval) are reported by frame_clean tools
for i in issues: print(i)
print(f,"issues",len(issues))
