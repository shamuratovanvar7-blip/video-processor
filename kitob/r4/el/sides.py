# Tok manbai qutisining yon flanetsini tiklash (panelli rasmlar):
# flanets ustunlari asl rasmdan olinadi, ulagich/sim tushgan qatorlar vertikal interpolyatsiya qilinadi
import numpy as np
from scipy import ndimage as ndi
def fix_sides(out,a,rm,geo,X,dbg=False,panel=True,wl=4,wr=22):
    out=out.astype(float);h,w,_=a.shape;rng=np.random.default_rng(X+7);M=np.zeros((h,w),bool)
    if not panel: return (out.astype(np.uint8),M) if dbg else out.astype(np.uint8)
    for (y0,y1,x0,x1,yc) in geo:
        for side in (-1,1):
            fc=(x1-22) if side>0 else (x0+22)
            col=a[:,fc-3:fc+3].mean(1);Lc=col.mean(1);sc=col.max(1)-col.min(1)
            face=(Lc>160)&(Lc<228)&(sc<30)
            ra=y0
            while ra<y1 and not face[ra:ra+4].all(): ra+=1
            rb=y1-4;ra+=1
            if rb-ra<30: continue
            s0,s1=((x1-wl,min(w,x1+wr)) if side>0 else (max(0,x0-wr),x0+wl))
            if not rm[ra:rb,s0-6:s1+6].any(): continue
            S=a[ra:rb,s0:s1];prof=np.median(S,0)
            dev=np.abs(S-prof).mean(2).max(1)
            RR=rm[ra:rb,s0:s1].any(1);bad=ndi.binary_dilation(RR|(dev>45),iterations=4)
            good=np.where(~bad)[0];idx=np.where(bad)[0]
            if len(good)<6: continue
            blk=S.copy()
            for c in range(s1-s0):
                for ch in range(3):
                    blk[idx,c,ch]=np.interp(idx,good,ndi.median_filter(S[good,c,ch],5))
            blk[idx]+=rng.normal(0,1.0,(len(idx),s1-s0,1))
            out[ra:rb,s0:s1]=blk;M[ra:rb,s0:s1]=True
            # blend 2px seam outward
            e=s1 if side>0 else s0-1
            for k in range(1,3):
                xx=e+k-1 if side>0 else e-k+1
                if 0<=xx<w: out[ra:rb,xx]=out[ra:rb,xx]*0.5+blk[:,-1 if side>0 else 0]*0.5
    # outer background zone: remove leftover specks/bumps (flat wall)
    for (y0,y1,x0,x1,yc) in geo:
        for side in (-1,1):
            if side>0: z0,z1=x1+4,min(w,x1+40)
            else: z0,z1=max(0,x0-40),x0-4
            ya,yb=max(0,y0-6),y1+24
            Z=out[ya:yb,z0:z1];A0=a[ya:yb,z0:z1]
            LBl=(A0.min(2)>200)|((A0.max(2)-A0.min(2))>45)|(Z.min(2)>200)|((Z.max(2)-Z.min(2))>45)
            LBl=ndi.binary_dilation(LBl,iterations=3)
            med=np.zeros((Z.shape[0],1,3))
            for yy in range(Z.shape[0]):
                ok=~LBl[yy]
                med[yy,0]=np.median(Z[yy,ok],0) if ok.sum()>5 else np.median(Z[yy],0)
            dev=np.abs(Z-med).mean(2)
            badz=ndi.binary_dilation(dev>18,iterations=2)&~LBl
            Z[badz]=np.broadcast_to(med,Z.shape)[badz];out[ya:yb,z0:z1]=Z;M[ya:yb,z0:z1]|=badz
    out=np.clip(out,0,255).astype(np.uint8)
    return (out,M) if dbg else out
