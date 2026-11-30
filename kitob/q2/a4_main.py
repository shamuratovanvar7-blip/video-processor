import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2')
from a4_lib import *
from a4_img import *
import a4_A, a4_C, a4_vec as vz
import numpy as np

d=load()
a4_A.apply_all(d)
# ---- B
p=pg(d,99); xr=1130
o=get_rgb(d,xr); E=60
patch_image(d,p,xr,np.concatenate([o[:,-E:][:,::-1],o],axis=1),ext=(E,0,0,0))
p=pg(d,101); xr=1176; o=get_rgb(d,xr)
patch_image(d,p,xr,fade(o,'L',(540,780),26))
p=pg(d,107); xr=1241; o=get_rgb(d,xr)
patch_image(d,p,xr,complete_circle_bottom(o,[(425.5,980,148),(1210.5,980,148)],pad=30),ext=(0,0,0,30))
p=pg(d,109); xr=1258; o=get_rgb(d,xr)
patch_image(d,p,xr,np.concatenate([o[:,:-50],o[:,288:352][:,::-1]],axis=1),ext=(0,0,14,0))
p=pg(d,111); xr=1274; o=get_rgb(d,xr)
patch_image(d,p,xr,complete_troughs(o,[287.5,450,613.5],574.5,23.3,9),ext=(0,0,0,9))
# ---- C
page=d[0]; jobs=[]
for k in 'abc':
    r=pymupdf.Rect(a4_C.REG[k])
    ref,dpi=vz.render_ref(d,1,r); s_=ref.shape[1]/r.width
    pdf,sp,order,an=vz.build(ref,a4_C.CIRC[k])
    sc,_=vz._score(ref,pdf); print(k,round(sc,2))
    jobs.append((r,pdf))
    for q in sp:
        cx,cy=q['c']; rr=q['r']
        page.add_redact_annot(pymupdf.Rect(r.x0+(cx-rr-4)/s_,r.y0+(cy-rr-4)/s_,r.x0+(cx+rr+4)/s_,r.y0+(cy+rr+4)/s_),fill=(1,1,1))
page.add_redact_annot(pymupdf.Rect(225.5,277,228.3,324.5),fill=(1,1,1))
page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_PIXELS,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_NONE)
for r,pdf in jobs:
    page.show_pdf_page(r,pymupdf.open("pdf",pdf),0)
d.save('/home/user/video-processor/kitob/q2/parts_a/a4.pdf',garbage=3,deflate=True)
print('saved',len(d))
