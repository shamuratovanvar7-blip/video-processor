import sys; sys.path.insert(0,"/home/user/video-processor/kitob/tools"); sys.path.insert(0,"/home/user/video-processor/kitob/vec/w4")
import cv2, numpy as np, pymupdf, vectorize as vz
from det import detect
def prep(x, rows=230, sc=4):
    raw=cv2.cvtColor(cv2.imread(f"x{x}.png"),cv2.COLOR_BGR2RGB)
    ref=cv2.resize(raw[:rows],None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
    ds=[d for d in detect(ref) if d[3]>=30]
    return raw,ref,ds
if __name__=="__main__":
    for x in (1208,1209,1210):
        raw,ref,ds=prep(x)
        circ=[(cx,cy,rr+2) for k,cx,cy,rr,n in ds]
        pdf,sp,order,an=vz.build(ref,circ,refine_span=6,stroke_frac=0.018)
        sc,v=vz._score(ref,pdf)
        # composite vector over ref for look
        pg=pymupdf.open("pdf",pdf)[0]
        H,W=ref.shape[:2]
        pm=pg.get_pixmap(matrix=pymupdf.Matrix(W/pg.rect.width,H/pg.rect.height),alpha=True)
        a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,4)
        a=cv2.resize(a,(W,H)); al=a[...,3:]/255.
        comp=(a[...,:3]*al+ref*(1-al)).astype(np.uint8)
        cv2.imwrite(f"cmp{x}.png",cv2.cvtColor(np.hstack([ref,comp]),cv2.COLOR_RGB2BGR))
        print(x,len(circ),round(sc,2),[tuple(round(v) for v in (s['c'][0],s['c'][1],s['r'])) for s in sp])
