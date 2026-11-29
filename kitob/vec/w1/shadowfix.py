import sys; sys.path.insert(0,'.')
import numpy as np, cv2, pymupdf, vectorize as vz, vecsphere as vs
def _lum(a): return a@np.array([.299,.587,.114])
def measure(ref5, ref7, circles):
    H,W=ref5.shape[:2]
    yy,xx=np.mgrid[0:H,0:W]
    out=np.zeros((H,W),bool)
    for cx,cy,r in circles: out|=(xx-cx)**2+(yy-cy)**2<=(r*1.06)**2
    f=ref5.astype(float); l=_lum(f); sat=f.max(2)-f.min(2)
    lowest=max(c[1] for c in circles)  # centre of lowest ball
    m=(l>150)&(l<246)&(sat<20)&~out&(yy>min(c[1] for c in circles))
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)).astype(bool)
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8))
    if n<=1: return None
    i=1+int(np.argmax(st[1:,cv2.CC_STAT_AREA])); m=lab==i
    if st[i,cv2.CC_STAT_AREA]<0.01*W*H: return None
    ys,xs=np.where(m)
    cx,cy=xs.mean(),ys.mean(); sx,sy=xs.std(),ys.std()
    core=m&((xx-cx)**2/(sx*1.0)**2+(yy-cy)**2/(sy*1.0)**2<1.0)
    tgt=np.median(f[core],axis=0); cur=np.median(ref7.astype(float)[core],axis=0)
    mult=np.clip(tgt/np.maximum(cur,1),0.5,1.0)
    return dict(c=(cx,cy),rx=2.0*sx,ry=2.0*sy,mult=mult,tgt=tgt,cur=cur,mask=m)
def shadow_pdf(W,H,sh,circles):
    doc=pymupdf.open(); page=doc.new_page(width=W,height=H)
    col=np.clip(sh["mult"]*255,0,255)
    fx=doc.get_new_xref(); n=32
    t=np.linspace(0,1,n)
    # flat to 0.55 then fade
    a=np.clip((t-0.45)/0.55,0,1)[:,None]
    samp=col[None,:]*(1-a)+255*a
    doc.update_object(fx,f"<< /FunctionType 0 /Domain [0 1] /Range [0 1 0 1 0 1] /Size [{n}] /BitsPerSample 8 >>")
    doc.update_stream(fx,bytes(np.clip(np.round(samp),0,255).astype(np.uint8).ravel().tolist()))
    sx=doc.get_new_xref(); doc.update_object(sx,f"<< /ShadingType 3 /ColorSpace /DeviceRGB /Coords [0 0 0 0 0 1] /Function {fx} 0 R /Extend [true true] >>")
    gs=doc.get_new_xref(); doc.update_object(gs,"<< /Type /ExtGState /BM /Multiply >>")
    cx,cy=sh["c"]
    clip=f"0 0 {W} {H} re "+" ".join(vs._circle_path(x,y,r) for x,y,r in circles)
    ell=vs._circle_path(0,0,1)
    content=f"1 0 0 -1 0 {H} cm /G gs q {clip} W* n q 1 0 0 1 {cx:.3f} {cy:.3f} cm {sh['rx']:.3f} 0 0 {sh['ry']:.3f} 0 0 cm {ell} W n /S sh Q Q\n"
    cx_=doc.get_new_xref(); doc.update_object(cx_,"<< >>"); doc.update_stream(cx_,content.encode())
    doc.xref_set_key(page.xref,"Contents",f"{cx_} 0 R")
    doc.xref_set_key(page.xref,"Resources",f"<< /Shading << /S {sx} 0 R >> /ExtGState << /G {gs} 0 R >> >>")
    return doc.tobytes(garbage=3,deflate=True)
