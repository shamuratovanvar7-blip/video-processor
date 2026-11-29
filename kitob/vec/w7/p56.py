import sys; sys.path.insert(0,'/home/user/video-processor/kitob/tools'); sys.path.insert(0,'.')
import pymupdf, vz7 as vz
doc=pymupdf.open('/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v7.pdf')
rect=(55,98,215,308)
ref,cs=vz.propose(doc,56,rect,minr=0.02,maxr=0.12,param2=30)
import numpy as np
idx=[2,1,0,4,3,9,10,6,30,20,25]
circ=[cs[i] for i in idx]
# ignore boxes for letters: square at centre
ign=[[(c[0]-c[2]*.45,c[1]-c[2]*.5,c[0]+c[2]*.45,c[1]+c[2]*.5)] for c in circ]
import json; json.dump(circ,open('c56.json','w'))
vz.ROMAN='/home/user/video-processor/kitob/fonts/CMUSerif-Bold.ttf'
labels=[dict(text='H',c=(c[0],c[1]),size_px=c[2]*1.15,color=(200,20,25)) for c in circ]
res=vz.replace(doc,56,rect,circ,ignore=ign,labels=labels,check_png='chk56.png',apply=True,max_score=60)
print(res)
doc.select([55]); doc.save('t56.pdf')
pymupdf.open('t56.pdf')[0].get_pixmap(dpi=250,clip=pymupdf.Rect(50,90,220,310)).save('t56_after.png')
pymupdf.open('/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v7.pdf')[55].get_pixmap(dpi=250,clip=pymupdf.Rect(50,90,220,310)).save('t56_before.png')
