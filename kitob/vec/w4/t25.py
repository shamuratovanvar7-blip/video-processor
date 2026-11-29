from mk25 import *
import sys
x=int(sys.argv[1])
raw=cv2.cvtColor(cv2.imread(f"x{x}.png"),cv2.COLOR_BGR2RGB)
ref=cv2.resize(raw[:230],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
bs,M=balls(ref); od=order_of(bs,M,ref.shape); an=analyse(ref,bs,M)
pdf=vs.build_pdf(ref,od,an,stroke_frac=0.012)
pg=pymupdf.open("pdf",pdf)[0];H,W=ref.shape[:2]
pm=pg.get_pixmap(matrix=pymupdf.Matrix(W/pg.rect.width,H/pg.rect.height),alpha=True)
a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,4);a=cv2.resize(a,(W,H));al=a[...,3:]/255.
comp=(a[...,:3]*al+ref*(1-al)).astype(np.uint8)
cv2.imwrite(f"cmp{x}.png",cv2.cvtColor(np.hstack([ref,comp]),cv2.COLOR_RGB2BGR))
