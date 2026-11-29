import sys; sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import cv2, numpy as np
from scipy import ndimage as ndi
def detect(ref, kinds=("red","black","green")):
    hsv=cv2.cvtColor(ref,cv2.COLOR_RGB2HSV).astype(int)
    r,g,b=[ref[...,i].astype(int) for i in range(3)]
    masks={"red":(r>140)&(g<95)&(b<105)&(r-g>80),
           "black":(r<75)&(g<75)&(b<80),
           "green":(g>150)&(g-r>45)&(g-b>35)}
    out=[]
    for k in kinds:
        m=masks[k].astype(np.uint8)
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
        lab,n=ndi.label(m)
        for i in range(1,n+1):
            ys,xs=np.nonzero(lab==i)
            if len(xs)<500: continue
            (cx,cy),rr=cv2.minEnclosingCircle(np.stack([xs,ys],1).astype(np.float32))
            out.append((k,cx,cy,rr,len(xs)))
    return out
if __name__=="__main__":
    import pymupdf
    for x in (1208,1209,1210):
        raw=cv2.cvtColor(cv2.imread(f"x{x}.png"),cv2.COLOR_BGR2RGB)[:230]
        ref=cv2.resize(raw,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
        ds=detect(ref); vis=ref.copy()
        for k,cx,cy,rr,n in ds:
            cv2.circle(vis,(int(cx),int(cy)),int(rr),(0,255,0),2); print(x,k,round(cx),round(cy),round(rr),n)
        cv2.imwrite(f"det{x}.png",cv2.cvtColor(vis,cv2.COLOR_RGB2BGR))
