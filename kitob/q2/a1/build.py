import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2/a1')
import pymupdf, numpy as np
import p9fix,p17fix,p27fix,p12fix,p18fix
Q='/home/user/video-processor/kitob/q2/'
d=pymupdf.open(Q+'s3.pdf'); d.select(list(range(28)))
p9fix.do9(d); p17fix.do17(d); p17fix.do18a(d); p18fix.do18cap(d); print(p27fix.do27(d)); p12fix.do12(d)
d.save(Q+'parts_a/a1.pdf',garbage=3,deflate=True)
base=pymupdf.open(Q+'s3.pdf'); new=pymupdf.open(Q+'parts_a/a1.pdf')
print(len(new))
import os
os.makedirs(Q+'render',exist_ok=True)
changed=[]
for i in range(28):
    a=base[i].get_pixmap(dpi=110); b=new[i].get_pixmap(dpi=110)
    A=np.frombuffer(a.samples,np.uint8); B=np.frombuffer(b.samples,np.uint8)
    if not np.array_equal(A,B):
        changed.append(i+1)
        base[i].get_pixmap(dpi=200).save(Q+f'render/a1_before_{i+1}.png'); new[i].get_pixmap(dpi=200).save(Q+f'render/a1_after_{i+1}.png')
print('changed',changed)
