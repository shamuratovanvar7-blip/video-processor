#!/usr/bin/env python3
"""Find (and optionally remove) small pictures that stick out of / are partly covered by another shape: only a sliver is visible.
    stray_images.py SRC.pdf [DST.pdf]     -> report; with DST the pictures are removed (this page only, whole placement)"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
src=sys.argv[1]; dst=sys.argv[2] if len(sys.argv)>2 else None
d=pymupdf.open(src); found=[]
def render(p):
    pm=p.get_pixmap(dpi=72,alpha=False); return np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
for i in range(len(d)):
    p=d[i]
    cands=[im for im in p.get_image_info(xrefs=True) if im["xref"] and 12<im["bbox"][2]-im["bbox"][0]<110 and 10<im["bbox"][3]-im["bbox"][1]<70 and 60<im["bbox"][1]<780]
    seen=set()
    for im in cands:
        r=pymupdf.Rect(im["bbox"]); key=tuple(round(v) for v in r)
        if key in seen: continue
        seen.add(key)
        t=pymupdf.open(); t.insert_pdf(d,from_page=i,to_page=i); tp=t[0]
        base=render(tp)
        tp.add_redact_annot(r); tp.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_NONE)
        after=render(tp); t.close()
        diff=(np.abs(base-after).max(2)>25)
        x0,y0,x1,y1=[int(v) for v in (r.x0-1,r.y0-1,r.x1+2,r.y1+2)]
        sub=diff[max(0,y0):y1,max(0,x0):x1]
        if sub.sum()<20: continue
        ys,xs=np.where(sub)
        vh=ys.max()-ys.min()+1; vw=xs.max()-xs.min()+1
        if vh<0.78*r.height or vw<0.78*r.width:
            found.append((i+1,key,round(vw/r.width,2),round(vh/r.height,2)))
for f in found: print("page",f[0],"img",f[1],"visible w/h",f[2],f[3])
print("found",len(found))
if dst:
    for pg in sorted({f[0] for f in found}):
        p=d[pg-1]
        for f in [f for f in found if f[0]==pg]:
            x0,y0,x1,y1=f[1]; p.add_redact_annot(pymupdf.Rect(x0,y0,x1,y1))
        p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_NONE)
    d.save(dst,garbage=4,deflate=True,clean=True)
