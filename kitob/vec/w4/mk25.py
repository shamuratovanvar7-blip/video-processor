import sys; sys.path.insert(0,"/home/user/video-processor/kitob/tools"); sys.path.insert(0,"/home/user/video-processor/kitob/vec/w4")
import cv2, numpy as np, pymupdf, vecsphere as vs
from det import detect
RS={"red":1.12,"black":1.06,"green":1.08}
def masks(ref):
    r,g,b=[ref[...,i].astype(int) for i in range(3)]
    return {"red":(r>120)&(r-g>60)&(r-b>50),"black":(r<85)&(g<85)&(b<90),"green":(g>130)&(g-r>30)&(g-b>20)}
def balls(ref, minr=30, drop=()):
    ds=[d for d in detect(ref) if d[3]>=minr]
    M=masks(ref); out=[]
    H,W=ref.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
    for k,cx,cy,rr,n in ds:
        if (k,round(cx)) in drop: continue
        # refine centre/radius using kind mask boundary: grid search maximizing mask inside - outside
        best=None; m=M[k]
        for dr in range(-6,9,2):
          for dx in range(-6,7,2):
            for dy in range(-6,7,2):
                R=rr*RS[k]+dr; d=np.hypot(xx-cx-dx,yy-cy-dy)
                # edge gradient score: mask-fraction on ring just inside minus just outside
                ins=m[(d<R)&(d>R-6)].mean(); outs=m[(d>R)&(d<R+6)].mean()
                s=ins-outs
                if best is None or s>best[0]: best=(s,cx+dx,cy+dy,R)
        out.append(dict(kind=k,c=(best[1],best[2]),r=best[3]))
    return out,M
def order_of(bs,M,shape):
    H,W=shape[:2]; yy,xx=np.mgrid[0:H,0:W]
    n=len(bs); front={i:0 for i in range(n)}
    for i in range(n):
        for j in range(i+1,n):
            di=np.hypot(xx-bs[i]['c'][0],yy-bs[i]['c'][1]); dj=np.hypot(xx-bs[j]['c'][0],yy-bs[j]['c'][1])
            lens=(di<bs[i]['r'])&(dj<bs[j]['r'])
            if lens.sum()<50: continue
            ci=M[bs[i]['kind']][lens].mean(); cj=M[bs[j]['kind']][lens].mean()
            if ci>cj: front[i]+=1
            else: front[j]+=1
    return sorted(range(n),key=lambda i:front[i])  # back first
def analyse(ref,bs,M):
    H,W=ref.shape[:2]; yy,xx=np.mgrid[0:H,0:W]; f=ref.astype(float); lum=f@np.array([.299,.587,.114])
    an={}
    for k,b in enumerate(bs):
        cx,cy=b['c']; r=b['r']; d=np.hypot(xx-cx,yy-cy)
        core=(d<r*0.9)&M[b['kind']]
        px=f[core]; l=lum[core]
        o=np.argsort(l); n=len(o)
        hi=px[o[int(n*.93):]].mean(0); mid=np.median(px,0); lo=px[o[:max(5,int(n*.08))]].mean(0)
        sm=cv2.GaussianBlur(np.where(core,lum,-1).astype(np.float32),(0,0),r*0.08)
        sm[~core]=-1
        fy,fx=np.unravel_index(int(np.argmax(sm)),sm.shape)
        # clamp focal inside ball
        v=np.array([fx-cx,fy-cy]); nv=np.hypot(*v)
        if nv>r*0.5: fx,fy=cx+v[0]/nv*r*.5,cy+v[1]/nv*r*.5
        edge=lo*0.7
        prof=np.array([hi*.8+mid*.2,mid*1.12,mid*1.08,mid*1.0,mid*.8+lo*.2,mid*.4+lo*.6,lo,edge])
        kind=b['kind']
        spec=None
        if kind!="black":
            spec=dict(c=(fx,fy),rx=r*0.17,ry=r*0.12,angle=-35.0)
        else:
            spec=dict(c=(fx,fy),rx=r*0.14,ry=r*0.10,angle=-35.0)
        an[k]=dict(c=(cx,cy),r=r,focal=(float(fx),float(fy)),prof=prof,rim=np.clip(edge,0,255),spec=spec,spec_edge=np.clip(hi,0,255)*.85)
        print(kind,round(cx),round(cy),round(r),'hi',hi.astype(int),'mid',mid.astype(int),'lo',lo.astype(int))
    return an
