import sys, inspect; sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import numpy as np, pymupdf, vectorize as vz, vecsphere as vs, cv2, copy
src=inspect.getsource(vs.build_pdf)
src=src.replace("def build_pdf(img, order, an,","def build_pdf2(img, order, an, pre=None,").replace('/ShadingType 3','/ShadingType {2 if len(coords)==4 else 3}').replace("    for k in order:\n        a = an[k]","    if pre: pre(add_shading, content)\n    for k in order:\n        a = an[k]",1)
ns=dict(vars(vs)); exec(src,ns); b2=ns['build_pdf2']
O=np.array((682,408.)); HL=np.array((300,846.)); HR=np.array((1076,846.))
W=80
GR=[(110,112,120),(150,152,160),(222,225,232),(190,193,200),(120,122,130)]
def pre(add_shading, content):
    for i,H in enumerate((HL,HR)):
        d=(H-O);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])
        a=O+d*250;b=H-d*150;h=W/2
        pts=[a+n*h,b+n*h,b-n*h,a-n*h]
        c0=a+n*h;c1=a-n*h
        add_shading(f"R{i}",[c0[0],c0[1],c1[0],c1[1]],GR)
        content.append("q "+f"{pts[0][0]:.2f} {pts[0][1]:.2f} m "+" ".join(f"{x:.2f} {y:.2f} l" for x,y in pts[1:])+f" h W n /R{i} sh Q\n")
def build(ref,circles,shadow=None,refine_span=6,stroke_frac=0.018,spec_scale=1.0,ignore=None):
    sp=[dict(c=(float(x),float(y)),r=float(r),ignore=[]) for x,y,r in circles]
    sp=[dict(a,ignore=[]) for a in vs.refine(ref,sp,span=refine_span)]
    order,an=vs.analyse(ref,sp)
    pdf=b2(ref,order,an,pre=pre,shadow=(698,1070,640,56,(196,199,208)),stroke_frac=stroke_frac,spec_scale=0.8)
    return pdf,sp,order,an
if __name__=="__main__":
    K="/home/user/video-processor/kitob/"
    doc=pymupdf.open(K+"Kimyo_1-qism_yakuniy_v7.pdf")
    vz.build=build
    r=vz.replace(doc,14,(233.25,90,333,175.5),circles=[(682,408,307),(300,846,218.6),(1076,846,218.5)],hide_xrefs=[1024],check_png=K+"vec/w6/h2o_check.png")
    print(r)
    doc.save(K+"vec/w6/h2o_tmp.pdf")
