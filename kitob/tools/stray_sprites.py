#!/usr/bin/env python3
"""Cover ball sprites that are visible only partly (cut by a frame / banner drawn over them).
    stray_sprites.py SRC.pdf [DST.pdf] [--thr 0.62]
For every small square-ish picture placement the share of 'ball-like' pixels in its box is measured on the rendered page;
a clearly lower share than a whole ball (pi/4) means that it is cut -> those ball-like pixels are painted white (hi-res overlay)."""
import sys, io, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
from scipy import ndimage
from PIL import Image
import json
WL=json.loads(open(sys.argv[3]).read()) if len(sys.argv)>3 and not sys.argv[3].startswith("--") else None
args=[a for a in sys.argv[1:3] if not a.startswith("--")]
src=args[0]; dst=args[1] if len(args)>1 else None
THR=0.62
d=pymupdf.open(src); flagged=[]
def ballmask(a):
    mx=a.max(2); mn=a.min(2); sat=mx-mn
    r,g,b=a[...,0],a[...,1],a[...,2]
    # hue-ish test for cyan/teal UI colours (frames, banners): g and b high, r low
    teal=(r<200)&(g>170)&(b>170)&(abs(g-b)<45)&(r<g-12)
    gray=(sat<28)&(mx<238)
    colour=(sat>=40)&~teal
    return (gray|colour)
for i,p in enumerate(d):
    pm=p.get_pixmap(dpi=72,alpha=False); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    bm=ballmask(a)
    seen=set()
    for im in p.get_image_info(xrefs=True):
        x0,y0,x1,y1=im["bbox"]; w=x1-x0; h=y1-y0
        if not (14<w<36 and 14<h<36 and 0.8<w/h<1.25 and 64<y0<780): continue
        key=(round(x0),round(y0))
        if key in seen: continue
        seen.add(key)
        X0,Y0,X1,Y1=int(x0),int(y0),int(x1)+1,int(y1)+1
        sub=bm[max(0,Y0):Y1,max(0,X0):X1]
        if sub.size==0: continue
        frac=sub.sum()/ (w*h)
        if not (0.04<frac<THR): continue
        # the box must lie in empty space: ring of 3 px around it is (almost) white, and the ball pixels form solid blobs (not glyph strokes)
        ring=np.ones((Y1-Y0+6,X1-X0+6),bool); ring[3:-3,3:-3]=False
        ra=a[max(0,Y0-3):Y1+3,max(0,X0-3):X1+3]
        rr=ring[:ra.shape[0],:ra.shape[1]]
        if rr.sum()==0 or (ra.min(2)[rr]>240).mean()<0.82: continue
        lab_,n_=ndimage.label(sub)
        sizes=ndimage.sum(sub,lab_,range(1,n_+1)) if n_ else []
        if len(sizes)==0 or max(sizes)<0.10*w*h: continue
        if WL is not None and not any(w[0]==i+1 and w[1]<=Y0<=w[2] for w in WL): continue
        flagged.append((i+1,X0,Y0,X1,Y1,round(float(frac),2)))
by={}
for f in flagged: by.setdefault(f[0],[]).append(f)
for pg,L in by.items(): print("page",pg,[ (f[1],f[2],f[5]) for f in L])
print("pages",len(by),"sprites",len(flagged))
if dst:
    for pg,L in by.items():
        p=d[pg-1]
        pm=p.get_pixmap(dpi=288,alpha=False); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
        mx_=a.max(2); r_,g_,b_=a[...,0],a[...,1],a[...,2]
        teal_=(r_<g_-8)&(g_>150)&(b_>150)
        bm=(a.min(2)<252)&~teal_
        full=np.zeros(bm.shape,bool)
        for f in L:
            full[max(0,(f[2]-1)*4):(f[4]+1)*4,max(0,(f[1]-1)*4):(f[3]+1)*4]=True
        mk=bm&full
        from scipy import ndimage
        mk=ndimage.binary_dilation(mk,iterations=3)&full
        ys,xs=np.where(mk)
        if len(ys)==0: continue
        y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        sub=mk[y0:y1,x0:x1]
        rgba=np.zeros(sub.shape+(4,),np.uint8); rgba[...,:3]=255; rgba[...,3]=sub*255
        b=io.BytesIO(); Image.fromarray(rgba,"RGBA").save(b,"PNG")
        p.insert_image(pymupdf.Rect(x0/4,y0/4,x1/4,y1/4),stream=b.getvalue(),overlay=True)
    d.save(dst,garbage=4,deflate=True,clean=True)
