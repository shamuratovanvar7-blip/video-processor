# Tok manbai qutisining yon flanetsini tiklash (panelli rasmlar):
# flanets ustunlari asl rasmdan olinadi, ulagich/sim tushgan qatorlar vertikal interpolyatsiya qilinadi
import numpy as np
from scipy import ndimage as ndi
def fix_sides(out,a,rm,geo,X,dbg=False,panel=True,wl=4,wr=22):
    panel=a.shape[1]>1500
    out=out.astype(float);h,w,_=a.shape;rng=np.random.default_rng(X+7);M=np.zeros((h,w),bool)
    for (y0,y1,x0,x1,yc) in (geo if panel else []):
        for side in (-1,1):
            fc=(x1-22) if side>0 else (x0+22)
            col=a[:,fc-3:fc+3].mean(1);Lc=col.mean(1);sc=col.max(1)-col.min(1)
            face=(Lc>120)&(Lc<228)&(sc<30)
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
    # outer wall zone: remove connector knobs/stubs next to box side
    satA=a.max(2)-a.min(2)
    LBF=ndi.binary_fill_holes(ndi.binary_dilation(satA>45,iterations=1))
    LBF=ndi.binary_dilation(LBF,iterations=3)
    for (y0,y1,x0,x1,yc) in geo:
        for side in (-1,1):
            xg=x1 if side>0 else x0
            fc=xg-22*side
            col=a[:,fc-3:fc+3].mean(1);Lc=col.mean(1);sc=col.max(1)-col.min(1)
            face=(Lc>120)&(Lc<230)&(sc<32)
            ra=y0
            while ra<y1+20 and not face[ra:ra+4].all(): ra+=1
            rb=ra
            while rb<h-1 and face[rb]: rb+=1
            if rb-ra<25: continue
            if not panel:
                Lm=np.median(a[max(0,y0):y1].mean(2),0)
                wall=np.median(Lm[xg+30:xg+45]) if side>0 else np.median(Lm[xg-45:xg-30])
                xs=np.arange(xg-10,xg+26) if side>0 else np.arange(xg-25,xg+11)
                far=[x for x in xs if abs(Lm[x]-wall)>18]
                ex=(max(far) if side>0 else min(far)) if far else xg
                ec=a[:,ex-side*2].mean(1);wl=np.median(a[y0:y1,ex+side*20].mean(1))
                rb=y0+5
                while rb<h-1 and (abs(ec[rb]-wl)>14 or abs(ec[rb+1]-wl)>14 or abs(ec[rb+2]-wl)>14): rb+=1
                ra2,rb2=max(0,y0),rb-6
                if rb2-ra2<30: continue
                s0,s1=(ex-22,min(w,ex+30)) if side>0 else (max(0,ex-30),ex+22)
                S=out[ra2:rb2,s0:s1].copy()
                med=np.median(S,0);rd=np.abs(S-med).mean(2).mean(1)
                cl=rd<=np.percentile(rd,35)
                prof=np.median(S[cl],0)
                # lighting trend per row from the two ends (face side and wall side)
                fi=slice(0,6) if side>0 else slice(-6,None)
                wi=slice(-6,None) if side>0 else slice(0,6)
                fo=np.median(S[:,fi],1)-np.median(prof[fi],0)
                wo=np.median(S[:,wi],1)-np.median(prof[wi],0)
                fo=ndi.median_filter(fo,size=(9,1));wo=ndi.median_filter(wo,size=(9,1))
                t=np.linspace(0,1,s1-s0)[None,:,None]
                if side<0: t=1-t
                blk=prof[None]+fo[:,None,:]*(1-t)+wo[:,None,:]*t
                blk+=rng.normal(0,1.0,blk.shape[:2]+(1,))
                # feather top/bottom 4 rows
                for k in range(4):
                    al=(k+1)/5
                    blk[k]=blk[k]*al+S[k]*(1-al);blk[-1-k]=blk[-1-k]*al+S[-1-k]*(1-al)
                out[ra2:rb2,s0:s1]=blk;M[ra2:rb2,s0:s1]=True
                continue
            if side>0: z0,z1=xg+3,min(w,xg+34)
            else: z0,z1=max(0,xg-34),xg-3
            ya,yb=ra+2,rb-2
            Z=out[ya:yb,z0:z1];L=LBF[ya:yb,z0:z1]
            far=np.zeros(Z.shape[:2],bool)
            if side>0: far[:,14:]=True
            else: far[:,:Z.shape[1]-14]=True
            med=np.zeros((Z.shape[0],1,3))
            for yy in range(Z.shape[0]):
                ok=far[yy]&~L[yy]
                if ok.sum()<4: ok=~L[yy]
                med[yy,0]=np.median(Z[yy,ok],0) if ok.sum()>2 else np.median(Z[yy],0)
            med=ndi.median_filter(med,size=(9,1,1))
            dev=np.abs(Z-med).mean(2)
            badz=ndi.binary_dilation(dev>12,iterations=2)&~L
            # do not touch box edge line itself (first 2 px)
            if side>0: badz[:,:2]=False
            else: badz[:,-2:]=False
            Z[badz]=np.broadcast_to(med,Z.shape)[badz]+rng.normal(0,1.0,(badz.sum(),1))
            out[ya:yb,z0:z1]=Z;M[ya:yb,z0:z1]|=badz
    out=np.clip(out,0,255).astype(np.uint8)
    return (out,M) if dbg else out
