import pymupdf, numpy as np, cv2, sys
def cmp(n, rect, out, dpi=400, a="../../Kimyo_1-qism_yakuniy_v5.pdf", b="../../Kimyo_1-qism_yakuniy_v7.pdf"):
    ims=[]
    for f in (a,b):
        d=pymupdf.open(f); p=d[n-1].get_pixmap(dpi=dpi,clip=pymupdf.Rect(rect),alpha=False)
        ims.append(np.frombuffer(p.samples,np.uint8).reshape(p.height,p.width,3))
    h=min(i.shape[0] for i in ims)
    s=np.hstack([ims[0],np.full((ims[0].shape[0],10,3),200,np.uint8),ims[1]])
    cv2.imwrite(out,cv2.cvtColor(s,cv2.COLOR_RGB2BGR))
if __name__=="__main__":
    n=int(sys.argv[1]); r=tuple(map(float,sys.argv[2].split(','))); cmp(n,r,sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else 400)
