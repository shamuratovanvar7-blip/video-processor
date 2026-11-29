import sys; sys.path.insert(0,'/home/user/video-processor/kitob/tools')
import pymupdf, vectorize as vz
doc=pymupdf.open('/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v7.pdf')
balls=[('O',63,268,343,58),('Na',224,258,339,62),('N',383,272,345,58)]
for nm,x0,cx,cy,r in balls:
    cxp=x0+cx*0.144; cyp=140+cy*0.144; rp=r*0.144
    rect=(cxp-rp-2,cyp-rp-2,cxp+rp+2,cyp+rp+2)
    ref,dpi=vz.render_ref(doc,50,rect)
    k=dpi/72
    c=[((cxp-rect[0])*k,(cyp-rect[1])*k,rp*k)]
    res=vz.replace(doc,50,rect,c,apply=False,check_png=f'chk50_{nm}.png',ignore=None)
    print(nm,res)
