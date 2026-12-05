import numpy as np
def rrect_mask(h,w,x0,y0,x1,y1,r,pad=1.0):
    yy,xx=np.mgrid[0:h,0:w].astype(float)
    m=(xx>=x0-pad)&(xx<=x1+pad)&(yy>=y0-pad)&(yy<=y1+pad)
    for cx,cy,sx,sy in ((x0+r,y0+r,-1,-1),(x1-r,y0+r,1,-1),(x0+r,y1-r,-1,1),(x1-r,y1-r,1,1)):
        q=((xx-cx)*sx>0)&((yy-cy)*sy>0)
        m&=~(q&(np.hypot(xx-cx,yy-cy)>r+pad))
    return m
def bgfill(A,U,pad=25,seed=1,excl=None,deg=2):
    ys,xs=np.where(U);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    Y0,Y1,X0,X1=max(0,y0-pad),min(A.shape[0],y1+pad),max(0,x0-pad),min(A.shape[1],x1+pad)
    sub=A[Y0:Y1,X0:X1];u=U[Y0:Y1,X0:X1]
    from scipy import ndimage as ndi
    K=~ndi.binary_dilation(u,iterations=2)
    if excl is not None: K&=~excl[Y0:Y1,X0:X1]
    sat=sub.max(2)-sub.min(2);K&=sat<45
    yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(float)
    def feats(y,x):
        y=(y-Y0)/(Y1-Y0);x=(x-X0)/(X1-X0)
        f=[np.ones_like(x),x,y]
        if deg>=2: f+=[x*x,x*y,y*y]
        if deg>=3: f+=[x**3,x*x*y,x*y*y,y**3]
        return np.stack(f,-1)
    F=feats(yy[K],xx[K]);V=sub[K];ok=np.ones(len(V),bool)
    for it in range(4):
        c,*_=np.linalg.lstsq(F[ok],V[ok],rcond=None)
        res=np.abs(F@c-V).max(1);s=np.median(res[ok])*1.5+1;ok=res<3*s
    sd=(F[ok]@c-V[ok]).std(0)
    Fu=feats(yy[u],xx[u]);rng=np.random.default_rng(seed)
    n=rng.normal(0,1,(u.sum(),1))*min(1.6,sd.mean()*0.8)
    sub[u]=Fu@c+n
    A[Y0:Y1,X0:X1]=sub
    # feather 1px edge
    return A
