import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2')
import b2_lib, vectorize as vz, pymupdf, numpy as np, cv2
def seg(doc,p,rect,minr=0.0,png=None):
    ref,dpi=vz.render_ref(doc,p,rect)
    hsv=cv2.cvtColor(ref,cv2.COLOR_RGB2HSV)
    # colored or grey sphere: not white; exclude dark navy (V<110 and thin) via opening later
    nonwhite=(ref.min(axis=2)<225)
    m=nonwhite.astype(np.uint8)*255
    r=max(3,int(min(ref.shape[:2])*0.04))
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,k)
    cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    out=[]
    vis=ref.copy()
    for c in cnts:
        a=cv2.contourArea(c)
        (x,y),rad=cv2.minEnclosingCircle(c)
        if a<20: continue
        out.append((round(x,1),round(y,1),round(rad,1),round(a/(np.pi*rad*rad),2)))
        cv2.circle(vis,(int(x),int(y)),int(rad),(0,200,0),2)
    if png: cv2.imwrite(png,cv2.cvtColor(vis,cv2.COLOR_RGB2BGR))
    return ref,out
