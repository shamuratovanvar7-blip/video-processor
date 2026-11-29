import sys; sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, vectorize as vz, cv2
doc=pymupdf.open("/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v7.pdf")
R=(245,468,298,516)
ref,cs=vz.propose(doc,13,R,png="/home/user/video-processor/kitob/vec/w2/p4_hough.png",minr=0.08,maxr=0.3,param2=30)
print(ref.shape,[tuple(round(v) for v in c) for c in cs])
cv2.imwrite("/home/user/video-processor/kitob/vec/w2/p4_ref.png",cv2.cvtColor(ref,cv2.COLOR_RGB2BGR))
