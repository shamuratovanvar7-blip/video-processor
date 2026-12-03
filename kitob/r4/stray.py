import warnings; warnings.filterwarnings("ignore")
import fitz,numpy as np,sys
src,dst=sys.argv[1:3]
d=fitz.open(src); S=100/72; cov=[]
for i,p in enumerate(d):
    pm=p.get_pixmap(dpi=100); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3].astype(int)
    cy=(a[:,:,0]<90)&(a[:,:,1]>160)&(a[:,:,2]>210)
    nonw=(a.min(axis=2)<235)
    x0,x1=int(43*S),int(538.5*S)
    for y in range(int(778.4*S),int(779.8*S)):
        if cy[y,x0:x1+int(14*S)].sum()>0.35*(x1-x0):
            above=int(cy[y-int(16*S):y-3,x0-3:x0+4].any(axis=1).sum())
            clear=nonw[y-int(16*S):y-int(3*S),int(50*S):int(530*S)].mean()
            if above<3 and clear<0.01:
                p.draw_rect(fitz.Rect(40,y/S-8,542,y/S+2.2),color=None,fill=(1,1,1),overlay=True); cov.append((i+1,round(y/S,1))); break
print(cov); d.save(dst,garbage=3,deflate=True)
