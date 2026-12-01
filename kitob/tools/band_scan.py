import sys, json, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
from scipy import ndimage
src=sys.argv[1]; out=sys.argv[2]
d=pymupdf.open(src); res=[]
for i,p in enumerate(d):
    pm=p.get_pixmap(dpi=72,alpha=False); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]
    teal=(r<g-8)&(g>150)&(b>150)
    nz=(a.min(2)<255)&~teal
    nz[:64]=False; nz[778:]=False
    rows=nz[:,40:560].any(1)
    y=64
    while y<778:
        if rows[y]:
            s=y
            while y<778 and rows[y]: y+=1
            e=y; h=e-s
            if 5<=h<=34:
                m=nz[s:e,40:560]
                dark=((a[s:e,40:560].min(2)<90)&m).sum()/max(1,m.sum())
                lab,n=ndimage.label(ndimage.binary_closing(m,iterations=2))
                ws=[sl[1].stop-sl[1].start for sl in ndimage.find_objects(lab)]
                big=[w for w in ws if w>=12]
                if len(big)>=2 and len(big)>=0.7*len(ws) and dark<0.06 and m.sum()>60:
                    res.append((i+1,s,e))
        else: y+=1
json.dump(res,open(out,"w")); print(src,len(res))
