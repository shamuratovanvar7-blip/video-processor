import sys; sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, vectorize as vz, vecsphere as vs
_b=vs.build_pdf
vs.build_pdf=lambda ref,order,an,**k:_b(ref,[1,0],an,**k)
doc=pymupdf.open("/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v7.pdf")
R=(466,432,544,472)
res=vz.replace(doc,13,R,circles=[(612,288,222),(868,290,145)],hide_xrefs=[], ignore=[(500,205,700,350),(820,250,940,345)],
  check_png="/home/user/video-processor/kitob/vec/w2/hgo_check.png",apply=False)
print(res)
