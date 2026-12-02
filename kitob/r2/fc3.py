import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
d=pymupdf.open("Kimyo_3-qism_yakuniy_v20.pdf")
# (page, y_start, y_end) regions that agents flagged as pure frame remnants
R=[(26,752,781),(27,752,781),(30,752,781),(35,731,781),(38,662,781),(39,754,781),(41,754,781),(44,755,781),(84,756,781),
   (85,774,781),(87,774,781),(89,774,781),(92,774,781),(93,774,781),(94,774,781),(95,774,781),(97,774,781),(98,774,781),(99,774,781),
   (100,774,781),(101,774,781),(102,774,781),(103,774,781),(104,774,781),
   (90,636,642),(94,431,437),(103,649,655)]
done=0
for pg,y0,y1 in R:
    p=d[pg-1]; pm=p.get_pixmap(dpi=144,alpha=False); A=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    sub=A[int(y0*2):int(y1*2),100:A.shape[1]-100]
    r,g,b=sub[...,0],sub[...,1],sub[...,2]
    cy=(b>185)&(b-r>30)
    ink=((sub.min(2)<235)&~cy).mean()
    if ink>0.004: print("skip (ink)",pg,y0,round(ink,4)); continue
    p.draw_rect(pymupdf.Rect(30,y0,565,y1),color=None,fill=(1,1,1),overlay=True); done+=1
print("covered",done)
d.save("r2/t3_fc3.pdf",garbage=4,deflate=True,clean=True)
