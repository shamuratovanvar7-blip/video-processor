import sys; sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, vectorize as vz, cv2
doc=pymupdf.open("/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v7.pdf")
R=(466,432,544,472)
res=vz.replace(doc,13,R,circles=[(612,288,222),(868,290,145)],hide_xrefs=[], ignore=[(500,205,700,350),(820,250,940,345)],
  labels=[dict(text="Hg",c=(598,288),size_px=140,color=(15,15,15)),dict(text="O",c=(885,292),size_px=125,color=(25,10,10))],
  check_png="/home/user/video-processor/kitob/vec/w2/hgo_check.png",apply=False)
print(res)
