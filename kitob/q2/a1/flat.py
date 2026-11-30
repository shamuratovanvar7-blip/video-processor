import sys; sys.path.insert(0,'/home/user/video-processor/kitob/tools')
import numpy as np, pymupdf, vectorize as vz

def sample(ref, cx, cy, r):
    H,W=ref.shape[:2]
    yy,xx=np.mgrid[0:H,0:W]
    d=np.hypot(xx-cx,yy-cy)
    inner=(d<0.55*r)
    px=ref[inner]
    # ignore white (outside image / other)
    fill=np.median(px,axis=0)
    ring=(d>0.90*r)&(d<0.99*r)
    rp=ref[ring]
    lum=rp.sum(1)
    # darkest quartile median as stroke
    k=rp[lum<=np.percentile(lum,30)]
    stroke=np.median(k,axis=0)
    return fill/255, stroke/255

def draw_discs(doc,pg,rect,circles,hide=(),halo=True,fills=None,stroke=None,sw=0.035):
    """circles in ref px coords, in back-to-front order. fills: optional per-circle override (fill,stroke)."""
    rect=pymupdf.Rect(rect)
    ref,dpi=vz.render_ref(doc,pg,rect)
    H,W=ref.shape[:2]; sx=rect.width/W; sy=rect.height/H
    page=doc[pg-1]
    cols=[]
    for i,(cx,cy,r) in enumerate(circles):
        cols.append(fills[i] if fills and fills[i] else sample(ref,cx,cy,r))
    if stroke is not None: cols=[(f,stroke) for f,s in cols]
    for x in hide: page.delete_image(x)
    sh=page.new_shape()
    for (cx,cy,r),(f,s) in zip(circles,cols):
        c=pymupdf.Point(rect.x0+cx*sx, rect.y0+cy*sy); rr=r*sx
        if halo:
            sh.draw_circle(c, rr*1.035); sh.finish(color=(0.86,0.86,0.86),fill=None,width=rr*0.05)
        sh.draw_circle(c, rr*0.985); sh.finish(color=tuple(float(v) for v in s),fill=tuple(float(v) for v in f),width=rr*sw)
    sh.commit()
    return cols
