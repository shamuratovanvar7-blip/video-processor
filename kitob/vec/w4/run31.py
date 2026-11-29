import sys; sys.path.insert(0,"/home/user/video-processor/kitob/tools"); sys.path.insert(0,"/home/user/video-processor/kitob/vec/w4")
import cv2, numpy as np, pymupdf, vecsphere as vs
from d31 import lens, det_red
import mk25
from mk25 import masks, order_of, analyse
SRC="/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v7.pdf"
SC=2
def refine_local(m,cx,cy,r0):
    H,W=m.shape; best=None
    for dr in range(-5,9,1):
        R=r0+dr
        for dx in range(-5,6,1):
            for dy in range(-5,6,1):
                x0,y0=int(cx+dx-R-8),int(cy+dy-R-8); x1,y1=int(cx+dx+R+9),int(cy+dy+R+9)
                x0=max(x0,0);y0=max(y0,0);x1=min(x1,W);y1=min(y1,H)
                yy,xx=np.mgrid[y0:y1,x0:x1]; d=np.hypot(xx-cx-dx,yy-cy-dy); sub=m[y0:y1,x0:x1]
                a=sub[(d<R)&(d>R-5)]; b=sub[(d>R)&(d<R+5)]
                if len(a)==0 or len(b)==0: continue
                s=a.mean()-b.mean()
                if best is None or s>best[0]: best=(s,cx+dx,cy+dy,R)
    return best
def process(raw,mincirc=0.3,minA=1500):
    L=lens(raw); ref=cv2.resize(raw,None,fx=SC,fy=SC,interpolation=cv2.INTER_CUBIC)
    M=masks(ref); Lx,Ly,LR=[v*SC for v in L]
    bs=[]
    for cx,cy,R,A,c in det_red(ref,minA):
        if c<mincirc or np.hypot(cx-Lx,cy-Ly)>LR*0.97-R: continue
        s,x,y,Rr=refine_local(M['red'].astype(float),cx,cy,R*1.05)
        yy,xx=np.mgrid[int(y-Rr*.5):int(y+Rr*.5),int(x-Rr*.5):int(x+Rr*.5)]
        core=ref[yy.clip(0,ref.shape[0]-1),xx.clip(0,ref.shape[1]-1)].reshape(-1,3).astype(float)
        if np.median(core[:,1])>75 or Rr<34: continue
        bs.append(dict(kind='red',c=(x,y),r=Rr))
    return L,ref,M,bs
if __name__=="__main__":
    doc=pymupdf.open(SRC); pg=doc[30]
    for x,hides in ((1293,[1293]),(1298,[1295,1298]),(1299,[1297,1299])):
        raw=cv2.cvtColor(cv2.imread(f"x{x}.png"),cv2.COLOR_BGR2RGB)
        L,ref,M,bs=process(raw); print(x,len(bs),[ (round(b['c'][0]),round(b['c'][1]),round(b['r'])) for b in bs])
        od=order_of(bs,M,ref.shape); an=analyse(ref,bs,M)
        for k in an: an[k]['spec']['rx']*=1.0
        pdf=vs.build_pdf(ref,od,an,stroke_frac=0.012)
        # inpaint + H overlay layer
        mask=np.zeros(raw.shape[:2],np.uint8)
        for b in bs: cv2.circle(mask,(int(round(b['c'][0]/SC)),int(round(b['c'][1]/SC))),int(np.ceil(b['r']/SC))+1,255,-1)
        inp=cv2.inpaint(raw,mask,3,cv2.INPAINT_TELEA)
        f=raw.astype(int); mn=f.min(2); mx=f.max(2)
        hm=(((mn>215)&(mx-mn<40))).astype(np.uint8)*255
        hm=cv2.morphologyEx(hm,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
        hm=cv2.GaussianBlur(hm,(0,0),0.8)
        dil=cv2.dilate(mask,np.ones((5,5),np.uint8))
        alpha=np.minimum(hm,dil)
        cv2.imwrite(f"inp{x}.png",cv2.cvtColor(inp,cv2.COLOR_RGB2BGR)); cv2.imwrite(f"alpha{x}.png",alpha)
        open(f"vec{x}.pdf","wb").write(pdf)
        r=pg.get_image_rects(x)[0]
        jb=cv2.imencode(".jpg",cv2.cvtColor(inp,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,93])[1].tobytes()
        pg.replace_image(x,stream=jb)
        pg.show_pdf_page(r,pymupdf.open("pdf",pdf),0)
        # H-in-front layer
        ys,xs=np.nonzero(alpha>0); X0,X1,Y0,Y1=max(xs.min()-2,0),min(xs.max()+3,raw.shape[1]),max(ys.min()-2,0),min(ys.max()+3,raw.shape[0])
        sx=r.width/raw.shape[1]; sy=r.height/raw.shape[0]
        rr=pymupdf.Rect(r.x0+X0*sx,r.y0+Y0*sy,r.x0+X1*sx,r.y0+Y1*sy)
        pg.insert_image(rr,stream=cv2.imencode(".png",cv2.cvtColor(raw[Y0:Y1,X0:X1],cv2.COLOR_RGB2BGR))[1].tobytes(),mask=cv2.imencode(".png",alpha[Y0:Y1,X0:X1])[1].tobytes())
    doc.select([30]); doc.save("p31_out.pdf",garbage=3,deflate=True)
