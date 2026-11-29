import sys, inspect; sys.path.insert(0,"/home/user/video-processor/kitob/tools"); sys.path.insert(0,'.')
import numpy as np, pymupdf, vz7 as vz, vecsphere as vs, cv2, json
src=inspect.getsource(vs.build_pdf)
src=src.replace("def build_pdf(img, order, an,","def build_pdf2(img, order, an, pre=None,").replace('/ShadingType 3','/ShadingType {2 if len(coords)==4 else 3}').replace("    for k in order:\n        a = an[k]","    if pre: pre(add_shading, content)\n    for k in order:\n        a = an[k]",1)
ns=dict(vars(vs)); exec(src,ns); b2=ns['build_pdf2']
RODS=[((488,563),(899,563),32),((899,563),(1309,563),32),((898,119),(899,563),32),((899,563),(898,1009),32)]
GR=[(146,146,146),(158,158,158),(158,158,158),(146,146,146)]
def pre(add_shading, content):
    for i,(p,q,w) in enumerate(RODS):
        p=np.array(p,float);q=np.array(q,float);d=q-p;L=np.linalg.norm(d);d/=L;n=np.array([-d[1],d[0]])
        a=p;b=q;h=w/2
        pts=[a+n*h,b+n*h,b-n*h,a-n*h]
        c0=(p+n*h);c1=(p-n*h)
        add_shading(f"R{i}",[c0[0],c0[1],c1[0],c1[1]],GR)
        content.append("q "+f"{pts[0][0]:.2f} {pts[0][1]:.2f} m "+" ".join(f"{x:.2f} {y:.2f} l" for x,y in pts[1:])+f" h W n /R{i} sh Q\n")
circles=[(149,563,116),(488,563,92),(899,563,128),(1309,563,98),(1643,563,118),(898,119,92),(898,1009,98)]
LAB=[('Na',(0,0,0),100),('O',(0,0,0),120),('S',(0,0,0),130),('O',(0,0,0),120),('Na',(0,0,0),100),('O',(0,0,0),120),('O',(0,0,0),120)]
def lc(c): return (c[0]+0.40*c[2],c[1]+0.02*c[2])
ign=[[(lc(c)[0]-c[2]*(.6 if L[0]=='Na' else .4),lc(c)[1]-c[2]*.45,lc(c)[0]+c[2]*(.6 if L[0]=='Na' else .4),lc(c)[1]+c[2]*.45)] for c,L in zip(circles,LAB)]
def build(ref,circles,shadow=None,refine_span=6,stroke_frac=0.018,spec_scale=1.0,ignore=None):
    sp=[dict(c=(float(x),float(y)),r=float(r),ignore=ignore[i]) for i,(x,y,r) in enumerate(circles)]
    sp=[dict(a,**{'ignore':b['ignore']}) for a,b in zip(vs.refine(ref,sp,span=refine_span),sp)]
    order,an=vs.analyse(ref,sp)
    pdf=b2(ref,order,an,pre=pre,shadow=shadow,stroke_frac=stroke_frac,spec_scale=spec_scale)
    return pdf,sp,order,an
K="/home/user/video-processor/kitob/"
doc=pymupdf.open(K+"parts_w/w1.pdf"); doc.select([3])
vz.build=build
vz.ROMAN=K+'fonts/CMUSerif-Roman.ttf'
labels=[dict(text=t,c=lc(c),size_px=c[2]*(0.8 if t=='Na' else (1.1 if t=='S' else 1.25)),color=col) for (t,col,s),c in zip(LAB,circles)]
RECT=pymupdf.Rect(366,120,528,222)
hx=[im['xref'] for im in doc[0].get_image_info(xrefs=True) if im['xref'] and pymupdf.Rect(im['bbox']).intersects(RECT) and pymupdf.Rect(im['bbox']).width>60 and pymupdf.Rect(im['bbox']).width<200]
print('model image xrefs in w1 page 42:',hx, [ (im['xref'],[round(v) for v in im['bbox']]) for im in doc[0].get_image_info(xrefs=True) if im['xref'] and pymupdf.Rect(im['bbox']).intersects(RECT)])
r=vz.replace(doc,1,(366,120,528,222),circles=circles,hide_xrefs=hx,ignore=ign,labels=labels,check_png='chk42m.png',stroke_frac=0.03,spec_scale=0.6)
print(r)
doc.save('t42_merged.pdf')
