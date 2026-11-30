import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2')
import b2_lib, vectorize as vz, pymupdf, numpy as np, cv2
from PIL import ImageFont
STIX='/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin.ttf'
def circles_from(ref, minratio=0.93):
    m=(ref.min(axis=2)<225).astype(np.uint8)*255
    r=max(3,int(min(ref.shape[:2])*0.04))
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,k)
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    out=[]
    for c in cs:
        a=cv2.contourArea(c)
        (x,y),rad=cv2.minEnclosingCircle(c)
        if a>50 and a/(np.pi*rad*rad)>=minratio and rad>ref.shape[0]*0.1: out.append([x,y,rad])
    return sorted(out)
def fit_circle(pts):
    A=np.c_[2*pts[:,0],2*pts[:,1],np.ones(len(pts))]
    b=(pts**2).sum(1)
    cx,cy,c=np.linalg.lstsq(A,b,rcond=None)[0]
    return cx,cy,float(np.sqrt(c+cx*cx+cy*cy))
def white_bbox(ref,c,thr=222,frac=0.8):
    x,y,r=c
    H,W=ref.shape[:2]
    yy,xx=np.mgrid[:H,:W]
    inside=((xx-x)**2+(yy-y)**2)<(r*frac)**2
    w=(ref.min(axis=2)>thr)&inside
    # drop pixels belonging to specular highlight: keep only connected comps whose size is small
    n,lab,st,_=cv2.connectedComponentsWithStats(w.astype(np.uint8))
    keep=np.zeros_like(w)
    for i in range(1,n):
        if st[i,4]>=6: keep|=(lab==i)
    ys,xs=np.nonzero(keep)
    if len(xs)==0: return None
    return xs.min(),ys.min(),xs.max()+1,ys.max()+1
def navy_polys(ref,circles,eps=0.012):
    R,G,B=[ref[...,i].astype(int) for i in range(3)]
    m=((np.maximum(np.maximum(R,G),B)<150)&(B>R+10)).astype(np.uint8)*255
    H,W=m.shape
    yy,xx=np.mgrid[:H,:W]
    for x,y,r in circles:
        m[((xx-x)**2+(yy-y)**2)<(r+4)**2]=0
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    res=[]
    for c in cs:
        if cv2.contourArea(c)<40: continue
        ap=cv2.approxPolyDP(c,eps*cv2.arcLength(c,True),True)[:,0,:]
        mm=np.zeros_like(m);cv2.drawContours(mm,[c],-1,255,-1)
        mm=cv2.erode(mm,np.ones((5,5),np.uint8))
        col=np.median(ref[mm>0],axis=0)/255 if (mm>0).any() else np.array([.1,.12,.4])
        res.append((ap,tuple(col)))
    return res
def do(doc,p,rect,circles,labels,hide,check,apply,shadow=None,stroke_frac=0.03,pad_px=(0,0,0,0),draw_navy=True,ref_circles_for_navy=None):
    rect=pymupdf.Rect(rect)
    ref,dpi=vz.render_ref(doc,p,rect)
    H,W=ref.shape[:2]
    sx,sy=rect.width/W,rect.height/H
    ign=[]
    labs=[]
    for lb in labels:
        bb=white_bbox(ref,lb['circle'] if 'circle' in lb else lb['c'])
        lb['bb']=bb
        if bb:
            pw=(bb[2]-bb[0])*0.25+6; ph=(bb[3]-bb[1])*0.25+6
            ign.append((bb[0]-pw,bb[1]-ph,bb[2]+pw,bb[3]+ph))
    res=vz.replace(doc,p,rect,circles,hide_xrefs=hide,check_png=check,apply=apply,stroke_frac=stroke_frac,ignore=ign,shadow=shadow,max_score=40)
    return ref,res,(sx,sy,rect)

def finalize(doc,p,rect,ref,labels,circles,navy=True,extra_polys=None):
    rect=pymupdf.Rect(rect); H,W=ref.shape[:2]
    sx,sy=rect.width/W,rect.height/H
    pg=doc[p-1]
    if navy:
        sh=pg.new_shape()
        for ap,col in navy_polys(ref,circles):
            pts=[pymupdf.Point(rect.x0+x*sx,rect.y0+y*sy) for x,y in ap]
            sh.draw_polyline(pts+[pts[0]]); sh.finish(fill=col,color=None,closePath=True)
        sh.commit()
    font=pymupdf.Font(fontfile=STIX)
    pil=ImageFont.truetype(STIX,200)
    for lb in labels:
        bb=lb.get('bb')
        if not bb: continue
        t=lb['text']
        if t in ('+','-'): continue
        l,tp,r_,b=pil.getbbox(t,anchor='ls')   # relative to baseline origin
        h_ink=-tp          # ink height above baseline at size 200
        meas_h=bb[3]-bb[1]; meas_w=bb[2]-bb[0]
        size=200*meas_h/ (b-tp if False else (-tp-0) ) if False else 200*meas_h/(-tp)
        # horizontal: center ink bbox
        ink_w=(r_-l)*size/200
        x0=(bb[0]+bb[2])/2-ink_w/2-l*size/200
        base=bb[3]
        col=tuple(c/255 for c in lb.get('color',(255,255,255)))
        tw=pymupdf.TextWriter(pg.rect,color=col)
        tw.append((rect.x0+x0*sx,rect.y0+base*sy),t,font=font,fontsize=size*sy)
        tw.write_text(pg)

def replace2(doc,p,rect,circles,labels,hide,check=None,apply=True,stroke_frac=0.03,spec_scale=1.0,shadow=None,max_score=40,refine_span=6,extra_mask=None):
    rect=pymupdf.Rect(rect)
    ref,dpi=vz.render_ref(doc,p,rect)
    mask=np.zeros(ref.shape[:2],np.uint8)
    for lb in labels:
        bb=white_bbox(ref,lb['c']); lb['bb']=bb
        if bb:
            x0,y0,x1,y1=[int(v) for v in bb]
            sub=(ref[y0:y1,x0:x1].min(axis=2)>150)
            mask[y0:y1,x0:x1][sub]=255
            lb['cnt']=float((ref[y0:y1,x0:x1].min(axis=2)>170).sum())
    if extra_mask is not None: mask|=extra_mask
    mask=cv2.dilate(mask,np.ones((7,7),np.uint8))
    ref_in=cv2.inpaint(ref,mask,5,cv2.INPAINT_TELEA) if mask.any() else ref
    pdf,sp,order,an=vz.build(ref_in,circles,shadow,refine_span,stroke_frac,spec_scale,None)
    score,vimg=vz._score(ref_in,pdf)
    if check:
        H,W=ref.shape[:2]
        side=np.hstack([ref,np.full((H,12,3),190,np.uint8),vimg])
        cv2.imwrite(check,cv2.cvtColor(side,cv2.COLOR_RGB2BGR))
    res=dict(score=round(score,2),applied=False,circles=[(round(a['c'][0]),round(a['c'][1]),round(a['r'])) for a in sp],order=list(order) if hasattr(order,'__iter__') else order)
    if apply and score<=max_score:
        pg=doc[p-1]
        for x in hide: pg.delete_image(x)
        pg.show_pdf_page(rect,pymupdf.open('pdf',pdf),0)
        res['applied']=True
    return ref,res

def draw_symbols(doc,p,rect,ref,labels):
    rect=pymupdf.Rect(rect); H,W=ref.shape[:2]; sx,sy=rect.width/W,rect.height/H
    pg=doc[p-1]; sh=pg.new_shape()
    for lb in labels:
        if lb['text'] not in ('+','-') or not lb.get('bb'): continue
        x0,y0,x1,y1=[float(v) for v in lb['bb']]
        cnt=lb['cnt']
        w,h=x1-x0,y1-y0
        cx,cy=(x0+x1)/2,(y0+y1)/2
        if lb['text']=='+':
            th=cnt/(w+h)
            rs=[(x0,cy-th/2,x1,cy+th/2),(cx-th/2,y0,cx+th/2,y1)]
        else:
            th=cnt/w; rs=[(x0,cy-th/2,x1,cy+th/2)]
        for r in rs:
            sh.draw_rect(pymupdf.Rect(rect.x0+r[0]*sx,rect.y0+r[1]*sy,rect.x0+r[2]*sx,rect.y0+r[3]*sy))
            sh.finish(fill=(1,1,1),color=None)
    sh.commit()
