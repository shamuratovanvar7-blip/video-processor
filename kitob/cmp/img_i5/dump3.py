import sys,numpy as np,cv2
from PIL import Image
sys.path.insert(0,".")
from comps import comps
x=sys.argv[1]; y0=int(sys.argv[2]); y1=int(sys.argv[3])
W=Image.open(f"x{x}.png").size[0]
for cls,gap in (("dark",3),("pink",7)):
    print("==",cls)
    for i,r in enumerate(comps(int(x),(0,y0,W,y1),cls,gap)):
        b=r["box"]; print(i,b,"%dx%d"%(b[2]-b[0],b[3]-b[1]),"fill=%.2f"%(r["n"]/((b[2]-b[0])*(b[3]-b[1]))))
im=np.array(Image.open(f"x{x}.png").convert("RGB")).astype(int)[y0:y1]
m=((im[...,0]<110)&(im[...,1]>100)&(im[...,1]<190)&(im[...,2]>100)&(im[...,2]<190)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((9,9),np.uint8)))
print("== teal")
for i in range(1,n):
    ys,xs=np.where((lab==i)&(m>0))
    if len(xs)>30: print(xs.min(),ys.min()+y0,xs.max()+1,ys.max()+1+y0)
