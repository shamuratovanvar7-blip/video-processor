# Elektrod qalpoqchasi rangini sim rangiga moslash
import numpy as np
from scipy import ndimage as ndi
def fixcaps(o,X,geo):
    a=o.astype(float);h,w,_=a.shape;R,G,B=a[...,0],a[...,1],a[...,2];sat=a.max(2)-a.min(2)
    red=(R>110)&(G<0.5*R)&(B<0.55*R);dk=(a.max(2)<70)&(sat<35)
    log=[]
    for (y0,y1,x0,x1,yc) in geo:
        cx=(x0+x1)//2;bw=x1-x0
        for xa,xb in ((max(0,x0-int(bw*0.35)),cx),(cx,min(w,x1+int(bw*0.35)))):
            # wire colour: rows between box bottom and cap
            ys=slice(y1+15,yc-25);nr=red[ys,xa:xb].sum();nd=dk[ys,xa:xb].sum()
            wire='red' if nr>nd else 'dark'
            cy=slice(yc-12,yc+28)
            m=(red if wire=='dark' else dk)[cy,xa:xb]
            lab,n=ndi.label(m);best=None
            for k,sl in enumerate(ndi.find_objects(lab)):
                hh=sl[0].stop-sl[0].start;ww=sl[1].stop-sl[1].start;sz=(lab[sl]==k+1).sum()
                if ww>=18 and 5<=hh<=30 and sz>60 and (best is None or sz>best[0]): best=(sz,k+1,sl)
            if best is None: log.append((xa,wire,'ok'));continue
            reg=np.zeros((h,w),bool);reg[cy,xa:xb]=lab==best[1]
            sl=best[2];yy0,yy1=yc-12+sl[0].start,yc-12+sl[0].stop;xx0,xx1=xa+sl[1].start,xa+sl[1].stop
            box=np.zeros((h,w),bool);box[yy0-2:yy1+2,xx0-2:xx1+2]=True
            if wire=='dark':
                sel=box&(R>G+25)&(R>B+20)
                v=np.clip(8+G[sel]*0.55,0,255);a[sel]=np.stack([v,v,v],1)
            else:
                sel=box&(a.max(2)<120)&(sat<40)
                L=a.mean(2)[sel];a[sel]=np.stack([np.clip(70+L*2.6,0,255),np.clip(L*0.35,0,255),np.clip(L*0.4,0,255)],1)
            log.append((xa,wire,'fixed',int(sel.sum())))
    return np.clip(a,0,255).astype(np.uint8),log
