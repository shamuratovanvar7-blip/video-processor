import pymupdf, numpy as np, io
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d
SRC='/home/user/video-processor/kitob/q2/s3.pdf'
def load(d,x):
    pm=pymupdf.Pixmap(d,x)
    if pm.n>3: pm=pymupdf.Pixmap(pymupdf.csRGB,pm)
    return Image.frombytes('RGB',(pm.width,pm.height),pm.samples)
def png(im):
    b=io.BytesIO(); im.save(b,'PNG',optimize=True); return b.getvalue()
def fade_cut(im,minfrac=0.02,maxfrac=0.97,wfrac=0.11):
    a=np.array(im).astype(float); H,W,_=a.shape
    nw=(a.min(2)<235)
    w=int(round(wfrac*min(H,W)))
    out=a.copy(); log=[]
    def ramp(n): 
        t=np.clip(np.arange(n)/max(w,1),0,1); return t*t*(3-2*t)
    for side in ('left','right','top','bottom'):
        edge={'left':nw[:,:3].any(1),'right':nw[:,-3:].any(1),'top':nw[:3,:].any(0),'bottom':nw[-3:,:].any(0)}[side]
        fr=edge.mean()
        if not(minfrac<fr<maxfrac): continue
        log.append((side,round(fr,2)))
        prof=gaussian_filter1d(edge.astype(float),w*0.6); prof=np.clip(prof*1.6,0,1)
        L=len(edge)
        for k in range(w):
            f=ramp(w)[k]   # k=0 at edge -> 0
            fac=1-prof*(1-f)
            if side=='left': out[:,k]=255-(255-out[:,k])*fac[:,None]
            if side=='right': out[:,W-1-k]=255-(255-out[:,W-1-k])*fac[:,None]
            if side=='top': out[k,:]=255-(255-out[k,:])*fac[:,None]
            if side=='bottom': out[H-1-k,:]=255-(255-out[H-1-k,:])*fac[:,None]
    return Image.fromarray(out.clip(0,255).astype('uint8')),log

def round_cut(im,minfrac=0.02,maxfrac=0.97,cap=0.10,minrun=12):
    a=np.array(im).astype(float); H,W,_=a.shape
    nw=(a.min(2)<235)
    out=a.copy(); log=[]
    yy,xx=np.mgrid[0:H,0:W]
    for side in ('left','right','top','bottom'):
        o=0
        for o in range(0,13):
            sl={'left':nw[:,o],'right':nw[:,W-1-o],'top':nw[o,:],'bottom':nw[H-1-o,:]}[side]
            if sl.sum()>=minrun: break
        else: o=0
        edge={'left':nw[:,o:o+3].any(1),'right':nw[:,W-3-o:W-o].any(1),'top':nw[o:o+3,:].any(0),'bottom':nw[H-3-o:H-o,:].any(0)}[side]
        fr=edge.mean()
        if not(minfrac<fr<maxfrac): continue
        # runs
        runs=[];s0=None
        for i,v in enumerate(list(edge)+[False]):
            if v and s0 is None:s0=i
            if not v and s0 is not None:
                if i-s0>=minrun: runs.append((s0,i-1))
                s0=None
        for (r0,r1) in runs:
            c=(r0+r1)/2; hw=(r1-r0+1)/2
            d=min(0.45*hw,cap*min(H,W)); log.append((side,r0,r1,round(d,1)))
            if side in('left','right'): u=yy; t=(xx if side=='left' else (W-1-xx))-o
            else: u=xx; t=(yy if side=='top' else (H-1-yy))-o
            sc=np.clip(np.abs(u-c)/hw,0,1.0)
            lim=d*(1-np.sqrt(1-sc**2))
            # outside the run +- hw: sc=1 -> lim=d  (extend beyond run: clip handles)
            cut=(t<lim)&(np.abs(u-c)<=hw+d)
            alpha=np.clip((t-lim)+0.5,0,1)  # antialias
            f=np.where(np.abs(u-c)<=hw+d,alpha,1.0)
            out=255-(255-out)*f[:,:,None]
    return Image.fromarray(out.clip(0,255).astype('uint8')),log

if __name__=='__main__':
    d=pymupdf.open(SRC)
    for x in (1459,1463,1467,1469,1473,1461,1465,1475,1477,1486):
        im=load(d,x); n,log=fade_cut(im); print(x,log)
        n.save(f'/tmp/a2/f{x}.png')
