import sys,numpy as np
from PIL import Image
im=np.array(Image.open(f"x{sys.argv[1]}.png").convert("RGB")).astype(int)
x0,y0,x1,y1=map(int,sys.argv[2:6])
r=im[y0:y1,x0:x1].reshape(-1,3)
s=r.sum(1); idx=np.argsort(s)[:max(5,len(s)//40)]
print((np.median(r[idx],axis=0)/255).round(3), "darkest", (r[np.argmin(s)]/255).round(3))
