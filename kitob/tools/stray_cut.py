#!/usr/bin/env python3
"""Find small pictures that are visible only as a cut-off sliver (flat top / bottom edge) lying in empty space; cover them with white.
    stray_cut.py SRC.pdf DST.pdf [--report]"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
from scipy import ndimage
src,dst=sys.argv[1:3]
d=pymupdf.open(src); found=[]
def render(p):
    pm=p.get_pixmap(dpi=72,alpha=False); return np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
for i in range(len(d)):
    p=d[i]
    cands=[pymupdf.Rect(im["bbox"]) for im in p.get_image_info(xrefs=True) if 12<im["bbox"][2]-im["bbox"][0]<40 and 12<im["bbox"][3]-im["bbox"][1]<40 and 0.75<(im["bbox"][2]-im["bbox"][0])/max(1,(im["bbox"][3]-im["bbox"][1]))<1.35 and 60<im["bbox"][1]<785]
    if not cands: continue
    t=pymupdf.open(); t.insert_pdf(d,from_page=i,to_page=i); tp=t[0]
    base=render(tp)
    for r in cands: tp.add_redact_annot(r)
    tp.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_NONE)
    after=render(tp); t.close()
    diff=(np.abs(base-after).max(2)>25)
    diff[:62]=False; diff[780:]=False
    lab,n=ndimage.label(ndimage.binary_dilation(diff,iterations=2))
    for k in range(1,n+1):
        ys,xs=np.where((lab==k)&diff)
        if len(ys)<25: continue
        y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        w=x1-x0; h=y1-y0
        if w<6 or w>60 or h>40: continue
        # a sprite is ~23 pt: a visible part clearly lower than that (or narrower) means it is cut
        full=min(max(w,h),40)
        near=[r for r in cands if r.x0-3<=x0<=r.x1+3 and r.y0-3<=y0<=r.y1+3]
        if not near: continue
        r=near[0]
        if h>=0.85*r.height and w>=0.85*r.width: continue
        # surroundings in the picture-less render must be empty (white) -> a stray, not part of a card
        pad=after[max(0,y0-2):y1+2,max(0,x0-2):x1+2]
        white=(pad.min(2)>243).mean()
        if white<0.97: continue
        found.append((i+1,int(x0),int(y0),int(x1),int(y1),round(float(top),2),round(float(bot),2)))
for f in found: print("page",f[0],"box",f[1:5],"flat top/bot",f[5],f[6])
print("found",len(found))
for pg in sorted({f[0] for f in found}):
    p=d[pg-1]
    for f in [f for f in found if f[0]==pg]: p.draw_rect(pymupdf.Rect(f[1]-2,f[2]-2,f[3]+2,f[4]+2),color=None,fill=(1,1,1),overlay=True)
d.save(dst,garbage=4,deflate=True,clean=True)
