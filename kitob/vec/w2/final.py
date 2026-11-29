import sys, inspect; sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import numpy as np, pymupdf, vectorize as vz, vecsphere as vs, cv2
src=inspect.getsource(vs.build_pdf)
src=src.replace("def build_pdf(img, order, an,","def build_pdf2(img, order, an, pre=None,").replace('/ShadingType 3','/ShadingType {2 if len(coords)==4 else 3}').replace("    for k in order:\n        a = an[k]","    if pre: pre(add_shading, content)\n    for k in order:\n        a = an[k]",1)
ns=dict(vars(vs)); exec(src,ns); b2=ns['build_pdf2']
# rods: (x0,y0,x1,y1,width) ref px, back to front
RODS=[((225,430),(515,425),34),((330,185),(185,370),40),((440,185),(550,355),40),((190,455),(345,505),36),((500,480),(560,440),32),((385,180),(410,470),40)]
GR=[(95,95,100),(150,150,155),(228,228,232),(200,200,205),(140,140,146),(85,85,90)]
def pre(add_shading, content):
    for i,(p,q,w) in enumerate(RODS):
        p=np.array(p,float);q=np.array(q,float);d=q-p;L=np.linalg.norm(d);d/=L;n=np.array([-d[1],d[0]])
        # make rod slightly extend into balls (hidden)
        a=p-d*10; b=q+d*10; h=w/2
        pts=[a+n*h,b+n*h,b-n*h,a-n*h]
        c0=(p+n*h);c1=(p-n*h)
        add_shading(f"R{i}",[c0[0],c0[1],c1[0],c1[1]],GR)
        # axial shading: need type 2 -> patch dict afterwards
        content.append("q "+" m ".join(f"{x:.2f} {y:.2f}" for x,y in pts[:1])+" m "+" ".join(f"{x:.2f} {y:.2f} l" for x,y in pts[1:])+f" h W n /R{i} sh Q\n")
_b=vs.build_pdf
_orig=vz.build
circles=[(380,110,80),(135,435,78),(580,420,72),(422,535,80)]
def build(ref,circles,shadow=None,refine_span=6,stroke_frac=0.018,spec_scale=1.0,ignore=None):
    sp=[dict(c=(float(x),float(y)),r=float(r),ignore=list(ignore or [])) for x,y,r in circles]
    sp=[dict(a,**{'ignore':b['ignore']}) for a,b in zip(vs.refine(ref,sp,span=refine_span),sp)]
    order,an=vs.analyse(ref,sp)
    import copy
    T=copy.deepcopy(an[0]); print(np.round(np.asarray(T['prof'])[::5]),T['focal'],T['rim'],T['spec'])
    T['prof']=np.asarray(T['prof'],float)*np.array([1.0,0.86,0.35]); T['prof']=np.clip(T['prof'],0,255)
    an0=an[0]
    for k in range(len(an)):
        a=copy.deepcopy(T); (cx,cy),r=an[k]['c'],an[k]['r']; (tx,ty),tr=an0['c'],an0['r']
        a['c']=(cx,cy);a['r']=r;f=r/tr
        a['focal']=(cx+(T['focal'][0]-tx)*f,cy+(T['focal'][1]-ty)*f)
        if a['spec'] is not None:
            sp_=dict(a['spec']);sp_['c']=(cx+(sp_['c'][0]-tx)*f,cy+(sp_['c'][1]-ty)*f);sp_['rx']*=f;sp_['ry']*=f;a['spec']=sp_
        an[k]=a
    pdf=b2(ref,order,an,pre=pre,shadow=(470,560,150,40,(214,214,214)),stroke_frac=stroke_frac,spec_scale=spec_scale)
    return pdf,sp,order,an

import json
K="/home/user/video-processor/kitob/"
doc=pymupdf.open(K+"Kimyo_1-qism_yakuniy_v7.pdf")
vz.build=build
r1=vz.replace(doc,13,(245,468,298,516),circles=circles,hide_xrefs=[1014],check_png=K+"vec/w2/p4_check.png")
print(r1)
vz.build=_orig
vs.build_pdf=lambda ref,order,an,**k:_b(ref,[1,0],an,**k)
r2=vz.replace(doc,13,(466,432,544,472),circles=[(612,288,222),(868,290,145)],hide_xrefs=[2432,2434],ignore=[(500,205,700,350),(820,250,940,345)],
  labels=[dict(text="Hg",c=(598,288),size_px=140,color=(15,15,15)),dict(text="O",c=(922,292),size_px=105,color=(25,10,10))],check_png=K+"vec/w2/hgo_check.png")
print(r2)
pg=doc[12]
f=pymupdf.Font(fontfile=vz.ROMAN)
doc.select([12]); doc.save(K+"parts_w/w2.pdf",garbage=3,deflate=True)
json.dump([13],open(K+"parts_w/w2_pages.json","w"))
