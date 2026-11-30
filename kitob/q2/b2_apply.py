import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2')
from b2_comp import *
import json
OUT='/home/user/video-processor/kitob/q2'
d=pymupdf.open('/home/user/video-processor/kitob/q3/s3.pdf')
report=[]
def bbox(p,x): return [i['bbox'] for i in d[p-1].get_image_info(xrefs=True) if i['xref']==x][0]
def run(p,x,circles=None,labels=(),stroke=0.02,rect=None,hide=None,note=''):
    rect=pymupdf.Rect(rect if rect is not None else bbox(p,x))
    ref,_=vz.render_ref(d,p,rect)
    cs=circles if circles is not None else circles_from(ref)
    labs=[dict(text=t,c=cs[i]) for i,t in labels]
    ref,res=replace2(d,p,rect,cs,labs,hide or [x],f'/tmp/claude-0/s/v_{p}_{x}.png',True,stroke_frac=stroke)
    if res['applied']:
        finalize(d,p,rect,ref,labs,cs,navy=len(labs)>0 and any(l['text'] not in '+-' for l in labs) or navy_flag.get((p,x),False))
        draw_symbols(d,p,rect,ref,labs)
    res.update(page=p,xref=x,rect=[round(v,1) for v in rect],note=note,nsph=len(cs))
    print(res); report.append(res)
navy_flag={(51,828):1,(51,829):1,(51,830):1,(54,875):1,(55,890):1}
run(49,792,[(256,269,116),(391,269,115),(257,410,119),(391,410,125)],stroke=0.03,note='alpha (4 shar)')
run(49,794)
run(50,814,labels=[(0,'+')]); run(50,815); run(50,816,labels=[(0,'-')]); run(50,817,labels=[(0,'+')])
run(50,818,[(143,154,95),(242,154,85),(143,254,86),(242,256,95)],stroke=0.03)
run(51,828,labels=[(0,'U'),(1,'Th')])
run(51,829,labels=[(0,'N'),(2,'O')])
run(54,875,[(200.5,216.6,139.8),(619.5,216.6,71.9),(1263.9,216.6,132.1),(1661.3,216.8,56.2)],labels=[(0,'Al'),(2,'P')])
# 830: X sphere cut at bottom -> extend rect
r0=pymupdf.Rect(bbox(51,830)); rx=pymupdf.Rect(r0.x0,r0.y0,r0.x1,r0.y1+2.3)
refx,_=vz.render_ref(d,51,rx)
H,W=refx.shape[:2]
m=(refx.min(axis=2)<225).astype(np.uint8)*255
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,k)
cn,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
cn=sorted(cn,key=lambda c:cv2.boundingRect(c)[0])[0]
pts=cn[:,0,:].astype(float)
ybot=pts[:,1].max()
# image bottom row in extended render
cut=(r0.height/rx.height)*H
sel=pts[(pts[:,1]<cut-8)]
cx,cy,rr=fit_circle(sel)
print('830 X fit',cx,cy,rr,'cut',cut,'H',H)
other=[c for c in circles_from(refx) if c[0]>cx+rr]
cs830=[(cx,cy,rr)]+[tuple(c) for c in other]
print(cs830)
run(51,830,cs830,labels=[(0,'X'),(1,'Y')],rect=rx,hide=[830])
run(55,880); run(55,882)
run(55,890,labels=[(0,'N'),(2,'O')])
run(56,893,stroke=0.035); run(56,895)
run(56,897,[(179,178,95),(280,176,82),(181,277,84),(280,278,95)],stroke=0.03)
d.save(OUT+'/b2_vec_partial.pdf',garbage=3,deflate=True)
json.dump(report,open(OUT+'/b2_report.json','w'),default=str)
