import sys,json,numpy as np,cv2
from PIL import Image
CL={"dark":lambda im:im.max(2)<120,
    "pink":lambda im:(im[...,0]>170)&(im[...,1]<140)&(im[...,2]>70)&(im[...,2]<170),
    "blue":lambda im:(im[...,2]>190)&(im[...,0]<170)&(im[...,1]<170)&(im[...,0]>60),
    "any":lambda im:im.min(2)<150}
def comps(xref,region,cls="dark",gap=3,minpx=12):
    im=np.array(Image.open(f"x{xref}.png").convert("RGB")).astype(int)
    x0,y0,x1,y1=region
    sub=im[y0:y1,x0:x1]; m=CL[cls](sub).astype(np.uint8)
    d=cv2.dilate(m,np.ones((gap,gap),np.uint8)) if gap>1 else m
    n,lab,st,_=cv2.connectedComponentsWithStats(d)
    res=[]
    for i in range(1,n):
        ys,xs=np.where((lab==i)&(m>0))
        if len(xs)<minpx: continue
        res.append(dict(box=[int(xs.min()+x0),int(ys.min()+y0),int(xs.max()+1+x0),int(ys.max()+1+y0)],n=len(xs),
          col=[round(float(c),3) for c in np.median(sub[ys,xs],axis=0)/255]))
    res.sort(key=lambda r:(r["box"][0]))
    return res
if __name__=="__main__":
    xref=sys.argv[1];region=list(map(int,sys.argv[2:6]));cls=sys.argv[6];gap=int(sys.argv[7])
    for i,r in enumerate(comps(xref,region,cls,gap)):
        b=r["box"];print(i,b,b[2]-b[0],b[3]-b[1],"n=",r["n"],"fill=%.2f"%(r["n"]/((b[2]-b[0])*(b[3]-b[1]))),r["col"])
