import sys,json,numpy as np,cv2
from PIL import Image
xref=sys.argv[1]
im=np.array(Image.open(f"x{xref}.png").convert("RGB")).astype(int)
x0,y0,x1,y1=map(int,sys.argv[2:6]); gap=int(sys.argv[6]) if len(sys.argv)>6 else 12; thr=int(sys.argv[7]) if len(sys.argv)>7 else 110
sub=im[y0:y1,x0:x1]
m=((sub.max(2)<thr)).astype(np.uint8)
d=cv2.dilate(m,np.ones((gap,gap),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(d)
res=[]
for i in range(1,n):
    ys,xs=np.where((lab==i)&(m>0))
    if len(xs)<15: continue
    res.append((int(ys.min()+y0),int(xs.min()+x0),int(xs.max()+1+x0),int(ys.max()+1+y0),len(xs)))
res.sort(key=lambda r:(round(r[0]/40),r[1]))
for r in res: print(r[1],r[0],r[2],r[3],"n=",r[4])
