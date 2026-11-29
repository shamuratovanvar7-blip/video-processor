import sys; sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import cv2, numpy as np
from scipy import ndimage as ndi
def lens(raw):
    r,g,b=[raw[...,i].astype(int) for i in range(3)]
    m=((r<45)&(g<85)&(b>50)&(b<150)&(b-r>30)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    lab,n=ndi.label(m); 
    best=max(range(1,n+1),key=lambda i:(lab==i).sum())
    ys,xs=np.nonzero(lab==best)
    (cx,cy),R=cv2.minEnclosingCircle(np.stack([xs,ys],1).astype(np.float32))
    return cx,cy,R
def det_red(ref,minA):
    r,g,b=[ref[...,i].astype(int) for i in range(3)]
    m=((r>150)&(r-g>90)&(r-b>70)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    lab,n=ndi.label(m); out=[]
    for i in range(1,n+1):
        mm=(lab==i); A=mm.sum()
        if A<minA: continue
        ys,xs=np.nonzero(mm)
        (cx,cy),R=cv2.minEnclosingCircle(np.stack([xs,ys],1).astype(np.float32))
        circ=A/(np.pi*R*R)
        out.append((cx,cy,R,A,circ))
    return out
if __name__=="__main__":
    for x in (1293,1298,1299):
        raw=cv2.cvtColor(cv2.imread(f"x{x}.png"),cv2.COLOR_BGR2RGB)
        L=lens(raw); print(x,[round(v) for v in L])
        ref=cv2.resize(raw,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
        vis=ref.copy()
        cv2.circle(vis,(int(L[0]*2),int(L[1]*2)),int(L[2]*2),(0,255,0),2)
        for cx,cy,R,A,c in det_red(ref,1500):
            cv2.circle(vis,(int(cx),int(cy)),int(R),(255,255,0),2); cv2.putText(vis,f"{c:.2f}",(int(cx)-20,int(cy)),0,0.6,(255,255,255),2)
        cv2.imwrite(f"d31_{x}.png",cv2.cvtColor(vis,cv2.COLOR_RGB2BGR))

def det_white(ref,lens_c,thr=228,sat=34,mind=14):
    cx,cy,R=lens_c
    f=ref.astype(int); mx=f.max(2); mn=f.min(2)
    m=((mn>thr)&(mx-mn<sat)).astype(np.uint8)
    H,W=m.shape; yy,xx=np.mgrid[0:H,0:W]
    m[(np.hypot(xx-cx,yy-cy)>R*0.93)]=0
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    dt=cv2.distanceTransform(m,cv2.DIST_L2,5)
    dt=cv2.GaussianBlur(dt,(0,0),2)
    mxf=ndi.maximum_filter(dt,size=2*mind+1)
    pk=np.argwhere((dt==mxf)&(dt>6))
    return [(float(x),float(y),float(dt[y,x])) for y,x in pk]
