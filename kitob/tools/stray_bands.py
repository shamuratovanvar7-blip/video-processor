#!/usr/bin/env python3
"""Find thin horizontal bands that hold only a row of small coloured pictures (no frame / text): leftover decoration.
    stray_bands.py SRC.pdf [DST.pdf]"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
src=sys.argv[1]; dst=sys.argv[2] if len(sys.argv)>2 else None
d=pymupdf.open(src); found=[]
for i,p in enumerate(d):
    pm=p.get_pixmap(dpi=72,alpha=False); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    body=a[:, 40:560]
    nz=(np.abs(body-255).max(2)>14)
    rows=nz.any(1)
    y=64
    while y<778:
        if rows[y]:
            s=y
            while y<778 and rows[y]: y+=1
            e=y
            h=e-s
            if 16<=h<=62:
                band=body[s:e]; m=nz[s:e]
                cyan=((band[:,:,0]<60)&(band[:,:,1]>170)&(band[:,:,2]>220)).sum()
                sat=(band.max(2)-band.min(2))
                spher=((sat>70)|(band.max(2)<110))&m
                if cyan<12 and m.sum()>200 and spher.sum()>=0.18*m.sum():
                    # blobs: columns with content separated by >=5 px
                    cols=m.any(0); blobs=0; inb=False; widths=[]
                    for c in cols:
                        if c and not inb: blobs+=1; inb=True; w=0
                        if c: w+=1
                        if not c and inb: inb=False; widths.append(w)
                    big=[w for w in widths if w>=14]
                    # text-like bands have many narrow blobs; picture rows have a few wide ones
                    if 3<=len(big)<=8 and len(big)>=0.6*len(widths):
                        found.append((i+1,s,e,len(big)))
        else: y+=1
for f in found: print("page",f[0],"y",f[1],f[2],"blobs",f[3])
print("found",len(found))
if dst:
    for pg in sorted({f[0] for f in found}):
        p=d[pg-1]
        for f in [f for f in found if f[0]==pg]: p.add_redact_annot(pymupdf.Rect(30,f[1]-3,570,f[2]+3))
        p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_NONE)
    d.save(dst,garbage=4,deflate=True,clean=True)
