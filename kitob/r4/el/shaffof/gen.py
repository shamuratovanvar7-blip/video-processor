# Elektroliz rasmlari: orqa fonni shaffof qilish va idish ichini ochartirish
import numpy as np,cv2,json,sys,os
from PIL import Image
k3=np.ones((3,3),np.uint8)
def rr(M,x0,y0,x1,y1,r=12,v=255):
    cv2.rectangle(M,(x0+r,y0),(x1-r,y1),v,-1);cv2.rectangle(M,(x0,y0+r),(x1,y1-r),v,-1)
    for cx,cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]: cv2.circle(M,(cx,cy),r,v,-1)
def beaker(M,b,v=255):
    cx=(b['x0']+b['x1'])//2;a=(b['x1']-b['x0'])//2
    cv2.ellipse(M,(cx,b['ty']),(a,b['b']),0,0,360,v,-1)
    cv2.rectangle(M,(b['x0'],b['ty']),(b['x1'],b['by']),v,-1)
    cv2.ellipse(M,(cx,b['by']),(a,b['bb']),0,0,360,v,-1)
def build(A,sp,dbg=None):
    h,w,_=A.shape;M=np.zeros((h,w),np.uint8)
    for b in sp['beakers']: beaker(M,b)
    for r in sp.get('rects',[]): cv2.rectangle(M,tuple(r[:2]),tuple(r[2:4]),255,-1)
    for r in sp.get('boxes',[]): cv2.rectangle(M,tuple(r[:2]),tuple(r[2:4]),255,-1)
    L=np.zeros_like(M)
    for r in sp['labels']: rr(L,*r)
    KP=np.zeros((h,w),np.float64)
    for r in sp.get('keep',[]): L[r[1]:r[3],r[0]:r[2]]=255;KP[r[1]:r[3],r[0]:r[2]]=1
    sat0=A.max(2).astype(int)-A.min(2)
    for r in sp.get('keepsat',[]):
        t=np.zeros_like(L);t[r[1]:r[3],r[0]:r[2]]=(sat0[r[1]:r[3],r[0]:r[2]]>35)*255
        t=cv2.morphologyEx(t,cv2.MORPH_CLOSE,k3,iterations=2);L|=cv2.dilate(t,k3,iterations=1)
    M|=L
    R,G,B=[A[...,i].astype(int) for i in range(3)]
    for x0,y0,x1,y1,kind in sp.get('wires',[]):
        sub=((R>110)&(R-G>50)) if kind=='red' else (A.mean(2)<80)
        wm=np.zeros((h,w),np.uint8);wm[y0:y1,x0:x1]=sub[y0:y1,x0:x1]*255
        M|=cv2.dilate(wm,k3,iterations=2)
    sure=cv2.erode(M,k3,iterations=9);maybe=cv2.dilate(M,k3,iterations=3)
    gm=np.full((h,w),cv2.GC_BGD,np.uint8);gm[maybe>0]=cv2.GC_PR_BGD;gm[M>0]=cv2.GC_PR_FGD;gm[sure>0]=cv2.GC_FGD
    for r in sp.get('hard',[]): gm[r[1]:r[3],r[0]:r[2]]=cv2.GC_FGD  # aniq oldingi plan
    bgm=np.zeros((1,65));fgm=np.zeros((1,65))
    cv2.grabCut(cv2.cvtColor(A,cv2.COLOR_RGB2BGR),gm,None,bgm,fgm,6,cv2.GC_INIT_WITH_MASK)
    F=((gm==cv2.GC_FGD)|(gm==cv2.GC_PR_FGD)).astype(np.uint8)*255
    BK=np.zeros_like(M)
    for b in sp['beakers']: beaker(BK,b)
    F=np.maximum(F,cv2.erode(BK,k3,iterations=3))
    F=np.maximum(F,L);F=cv2.morphologyEx(F,cv2.MORPH_OPEN,k3)
    # keep only components touching spec regions (drop islands)
    n,lab,st,_=cv2.connectedComponentsWithStats(F)
    keep=np.zeros(n,bool)
    for i in range(1,n):
        if st[i,4]>400: keep[i]=True
    F=(keep[lab]*255).astype(np.uint8)
    F=cv2.morphologyEx(F,cv2.MORPH_CLOSE,k3,iterations=2)
    # idish ichini ochartirish
    I=np.zeros_like(M)
    for b in sp['beakers']: beaker(I,b)
    I=cv2.erode(I,k3,iterations=sp.get('rim',5))
    ex=L.copy()
    for r in sp.get('noligt',[]): cv2.rectangle(ex,tuple(r[:2]),tuple(r[2:4]),255,-1)
    ex=cv2.dilate(ex,k3,iterations=2)
    I[ex>0]=0
    Af=A.astype(float);Lm=Af.mean(2);sat=Af.max(2)-Af.min(2)
    wgt=np.clip((Lm-60)/50,0,1)*np.clip((sp.get('satmax',75)-sat)/30,0,1)*(I/255.0)
    wgt=cv2.GaussianBlur(wgt,(0,0),1.5)*(cv2.GaussianBlur(I.astype(float),(0,0),3)/255)
    s=sp.get('lift',0.38)
    lit=np.clip(Af+((255-Lm)*(1-s))[...,None],0,255)
    out=Af*(1-wgt[...,None])+lit*wgt[...,None]
    al=np.maximum(cv2.GaussianBlur(F.astype(float)/255,(0,0),1.0),KP)
    sh=np.zeros((h,w),np.float32)
    for cx,cy,a,b in sp.get('shadow',[]): cv2.ellipse(sh,(cx,cy),(a,b),0,0,360,1.0,-1)
    sh=cv2.GaussianBlur(sh,(0,0),12)*0.30
    a=al+sh*(1-al)
    rgb=(out*al[...,None]+np.array([95,95,95])*(sh*(1-al))[...,None])/np.maximum(a,1e-3)[...,None]
    res=np.dstack([np.clip(rgb,0,255),np.clip(a*255,0,255)]).astype(np.uint8)
    if dbg is not None:
        ov=A.copy();ov[F==0]=(ov[F==0]*0.3+np.array([255,0,255])*0.7).astype(np.uint8);Image.fromarray(ov).save(dbg)
    return res
