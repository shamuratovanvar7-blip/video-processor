import sys; sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, vectorize as vz, cv2
doc=pymupdf.open("/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v7.pdf")
R=(466,432,544,472)
ref,cs=vz.propose(doc,13,R,png="/home/user/video-processor/kitob/vec/w2/hgo_hough.png",minr=0.2,maxr=0.6)
print(ref.shape,cs)
cv2.imwrite("/home/user/video-processor/kitob/vec/w2/hgo_ref.png",cv2.cvtColor(ref,cv2.COLOR_RGB2BGR))
