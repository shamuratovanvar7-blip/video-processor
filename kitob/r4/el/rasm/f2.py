import numpy as np,sys,io,fitz,os
from PIL import Image
D='/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/fx/'
d=fitz.open('/home/user/video-processor/kitob/Kimyo_5-qism_elektroliz_v14.pdf')
def load(x):
    p=D+f'w{x}.npy'
    if os.path.exists(p): return np.load(p)
    return np.asarray(Image.open(io.BytesIO(d.extract_image(x)['image'])).convert('RGB')).astype(float)
C={235:(517,72),239:(517,72),238:(517,72),240:(517,72),262:(520,72),265:(520,72),263:(522,69),266:(522,69),264:(517,70),267:(517,70)}
for x,(cx,cy) in C.items():
    A=load(x)
    w=A[cy-40:cy+40,cx-40:cx+40];dk=w.mean(2)<60
    ys,xs=np.where(dk[:60]);cy2=cy-40+int(np.median(ys));cx2=cx-40+int(np.median(xs))
    yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]]
    disk=np.hypot(xx-cx2,yy-cy2)<50
    R,G,B=A[...,0],A[...,1],A[...,2]
    ring=(np.hypot(xx-cx2,yy-cy2)>54)&(np.hypot(xx-cx2,yy-cy2)<64)&(A.mean(2)>120)
    rg=np.median((R-G)[ring]);rb=np.median((R-B)[ring]);L0=np.median(A.mean(2)[ring])
    lum=(G+B)/2;sc=np.clip(lum/L0,0,1.2)
    tgt=np.minimum(G+rg*sc,B+rb*sc)+3
    red=disk&(R>tgt)
    A[...,0]=np.where(red,tgt,R)
    print(x,cx2,cy2,red.sum())
    np.save(D+f'w{x}.npy',A)
