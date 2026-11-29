import sys, inspect; sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import numpy as np, pymupdf, vectorize as vz, vecsphere as vs
src=inspect.getsource(vs.build_pdf)
src=src.replace("def build_pdf(img, order, an,","def build_pdf2(img, order, an, pre=None,").replace("    for k in order:\n        a = an[k]","    if pre: pre(add_shading, content)\n    for k in order:\n        a = an[k]",1)
ns=dict(vars(vs)); exec(src,ns); b2=ns['build_pdf2']
ARC=[(394,333),(402,346),(409,360),(414,374),(416,390),(416,406),(413,421),(407,436),(399,450),(390,463),(379,474),(367,484),(354,493),(341,501),(328,507),(314,512),(299,516),(285,519),(271,522),(257,524),(243,525),(228,524),(214,522),(200,519),(186,516),(171,512),(157,507),(144,501),(130,494),(117,485),(105,475),(95,463),(86,450),(78,436),(72,421),(69,406),(69,390),(71,374),(75,360),(83,346),(90,333)]
from scipy.signal import savgol_filter
_a=np.array(ARC,float)
ARC=[(round(x,1),round(y,1)) for x,y in zip(savgol_filter(_a[:,0],17,3),savgol_filter(_a[:,1],17,3))]
def arrow(y,x0,xb,xt,hh,th=3.6):
    return (f"0.04 0.04 0.04 rg {x0} {y-th} m {xb+4} {y-th} l {xb} {y-hh} l {xt} {y} l {xb} {y+hh} l {xb+4} {y+th} l {x0} {y+th} l h f\n")
def pre(add_shading, content):
    # slightly-flattened ends: arc as thick round-capped polyline
    p=" ".join(f"{x} {y} {'m' if i==0 else 'l'}" for i,(x,y) in enumerate(ARC))
    content.append(f"q 1 J 1 j 0.19 0.19 0.20 RG 25 w {p} S Q\n")
    content.append(arrow(123,442,538,583,19))
    content.append(arrow(395,457,553,598,19))
def build(ref,circles,shadow=None,refine_span=6,stroke_frac=0.018,spec_scale=1.0,ignore=None):
    sp=[dict(c=(float(x),float(y)),r=float(r),ignore=[]) for x,y,r in circles]
    sp=[dict(a,ignore=[]) for a in vs.refine(ref,sp,span=refine_span)]
    order,an=vs.analyse(ref,sp)
    return b2(ref,order,an,pre=pre,stroke_frac=stroke_frac,spec_scale=spec_scale),sp,order,an
if __name__=="__main__":
    K="/home/user/video-processor/kitob/"
    doc=pymupdf.open(K+"Kimyo_1-qism_yakuniy_v7.pdf")
    vz.build=build
    C=[(160,122,71),(337,124,70),(713,123,72),(799,122,69),(163,395,72),(326,395,70),(728,395,72),(814,395,70)]
    r=vz.replace(doc,64,(398.25,400.5,466.5,443.25),circles=C,hide_xrefs=[1999],check_png=K+"vec/w6/cat_check.png")
    print(r)
    doc.save(K+"vec/w6/cat_tmp.pdf")
