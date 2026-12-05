# Ortiqcha (quti yonidan chiqqan) simlarni o'chirish
import fitz,numpy as np,PIL.Image as I,io,cv2,sys
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/w2/'
XS=[194,195,209,210,239,240,265,266,267,275,276,296,297,313,314,319]
def boxes(a):
    h,w,_=a.shape;sat=a.max(2)-a.min(2);m=a.mean(2)
    g=(sat<22)&(m>120)&(m<240);g[int(h*0.35):]=False
    g=ndi.binary_opening(g,np.ones((7,7)))
    lab,n=ndi.label(g);out=[]
    for k,sl in enumerate(ndi.find_objects(lab)):
        hh=sl[0].stop-sl[0].start;ww=sl[1].stop-sl[1].start
        if ww>w*0.12 and hh>h*0.05 and ww<w*0.5 and sl[0].start<h*0.12:
            out.append((sl[0].start,sl[0].stop,sl[1].start,sl[1].stop))
    return out
def wires(a):
    R,G,B=a[...,0],a[...,1],a[...,2];sat=a.max(2)-a.min(2)
    red=(R>80)&(G<0.6*R)&(B<0.65*R)
    dk=(a.max(2)<75)&(sat<40)
    return red|dk
def runs(row):
    d=np.diff(np.r_[0,row.astype(int),0]);s=np.where(d==1)[0];e=np.where(d==-1)[0]
    return [(x0,x1) for x0,x1 in zip(s,e) if x1-x0>=2]
SINGLE=[(0,102,450,757,176)]
GEOM={297:[(95,186,318,582,262),(95,186,1222,1470,262)],313:[(95,186,318,580,262),(95,186,1205,1452,262)],
      314:[(95,186,315,580,262),(95,186,1215,1467,262)],319:[(95,186,318,582,262),(95,186,1210,1462,262)]}
def fix(a,X):
    h,w,_=a.shape;R,G,B=a[...,0],a[...,1],a[...,2];sat=a.max(2)-a.min(2)
    W=((R>80)&(G<0.6*R)&(B<0.65*R))|((a.max(2)<80)&(sat<40))
    lb=(a.min(2)>140)&((sat>25)|(a.min(2)>238));lab,n=ndi.label(lb);LB=np.zeros((h,w),bool)
    for k,sl in enumerate(ndi.find_objects(lab)):
        if (sl[0].stop-sl[0].start)*(sl[1].stop-sl[1].start)>2500 and ndi.sum(lb[sl],lab[sl],k+1)>2000: LB[sl[0].start:sl[0].stop,sl[1].start:sl[1].stop]=True
    LB=ndi.binary_dilation(LB,iterations=2)
    geo=GEOM.get(X,SINGLE);w0=11 if X in GEOM else 15;mr=4
    rm=np.zeros((h,w),bool);keep=np.zeros((h,w),bool)
    for (y0,y1,x0,x1,yc) in geo:
        bw=x1-x0;cut=yc-22
        for side in (-1,1):
            reg=np.zeros((h,w),bool)
            if side<0: xa,xb=max(0,x0-int(bw*0.45)),x0-1
            else: xa,xb=x1+1,min(w,x1+int(bw*0.45))
            reg[y0:cut,xa:xb]=True
            M=W&reg&~LB;lab,n=ndi.label(M,np.ones((3,3)))
            # seeds: rows y0..y1 near box edge
            sx=slice(max(xa,x0-30),xb) if side<0 else slice(xa,min(xb,x1+30))
            ids=set(np.unique(lab[y0:y1,sx]))-{0}
            bc=slice(xb-3,xb) if side<0 else slice(xa,xa+3)
            inner=set(np.unique(lab[y1:cut,bc]))-{0}
            sz=ndi.sum(M,lab,range(1,n+1))
            for k in range(1,n+1):
                if k in ids or (k not in inner and sz[k-1]>30): rm|=lab==k
            # tail rows near collar
            for y in range(cut,yc+3):
                if side<0: ta,tb=max(0,x0-int(bw*0.45)),(x0+x1)//2
                else: ta,tb=(x0+x1)//2,min(w,x1+int(bw*0.45))
                rs=[r for r in runs(W[y,ta:tb]) if r[1]-r[0]>=mr]
                if not rs: continue
                if side<0: inner=rs[-1];outer=rs[:-1]
                else: inner=rs[0];outer=rs[1:]
                for r in outer: rm[y,ta+r[0]:ta+r[1]]=True
                a0,a1=ta+inner[0],ta+inner[1]
                if a1-a0>1.5*w0:
                    if side<0: rm[y,a0:a1-w0]=True;keep[y,a1-w0:a1]=True
                    else: rm[y,a0+w0:a1]=True;keep[y,a0:a0+w0]=True
                else: keep[y,a0:a1]=True
    rm=ndi.binary_dilation(rm,iterations=4)&~LB&~ndi.binary_dilation(keep,iterations=1)
    # don't touch inside the box
    for (y0,y1,x0,x1,yc) in geo: rm[y0:y1,x0+2:x1-2]=False
    out=cv2.inpaint(np.clip(a,0,255).astype(np.uint8),rm.astype(np.uint8)*255,7,cv2.INPAINT_TELEA)
    return out,geo,rm
if __name__=='__main__':
    d=fitz.open(sys.argv[1]);res={}
    for X in XS:
        pm=fitz.Pixmap(d,X);a=np.frombuffer(pm.samples,dtype=np.uint8).reshape(pm.h,pm.w,pm.n)[...,:3].astype(float)
        out,info,rm=fix(a,X);print(X,info,rm.sum())
        I.fromarray(out).save(S+f'{X}.png');res[X]=out
    if len(sys.argv)>2:
        for X,o in res.items():
            buf=io.BytesIO();I.fromarray(o).save(buf,'JPEG',quality=92)
            for p in d:
                if any(i[0]==X for i in p.get_images()): p.replace_image(X,stream=buf.getvalue());break
        d.save(sys.argv[2],garbage=3,deflate=True)
