import sys; sys.path.insert(0,'.')
import pymupdf, numpy as np, vectorize as vz, cv2
doc=pymupdf.open("../../Kimyo_1-qism_yakuniy_v5.pdf")
icons=[("H",107,314,1401),("C",224,314,1403),("N",341,314,1405),("O",458,314,1406),("Na",107,419,1407),("Al",224,419,1408),("Ca",341,419,1409),("Fe",458,419,1410)]
res={}
for t,x,y,xr in icons:
    rect=(x,y,x+45,y+37)
    ref,_=vz.render_ref(doc,51,rect)
    s=ref.shape[1]/45
    cx,cy,r=22.5*s,19.1*s,15.1*s
    # letter ignore box
    ig=[(cx-0.6*r,cy-0.45*r,cx+0.6*r,cy+0.45*r)]
    ex=[dict(rim=(112,112,132),rim_w=0.013)]
    if t=='H': ex=[dict(rim=(165,165,180),rim_w=0.02,spec_manual=dict(c=(cx-0.30*r,cy-0.37*r),rx=0.40*r/1.25,ry=0.40*r/1.25),spec_core=1,focal=(cx-0.25*r,cy-0.35*r))]
    # shared ignore only: pass via extra
    ex[0]['ignore']=ig
    if t in('O','Al'): ex=[dict(rim=(112,112,132),rim_w=0.013,ignore=[(cx-1.1*r,cy-1.1*r,cx+0.15*r,cy+0.1*r),(cx-0.55*r,cy-0.45*r,cx+0.6*r,cy+0.45*r)],focal=(cx+0.1*r,cy+0.0*r),blob=[dict(c=(cx-0.25*r,cy-0.3*r),r=1.05*r,color=(200,150,150),sig=0.6,a0=0.95),dict(c=(cx-0.3*r,cy-0.4*r),r=0.6*r,color=(150,228,178),sig=0.45)])]
    col=(26,35,126) if t=="H" else (255,255,255)
    lab=[dict(text=t,c=(cx,cy),size_px=10.8*s,color=col)]
    lab=[dict(text=t,c=(cx,cy),size_px=9.77*s,color=col)]
    r_=vz.replace(doc,51,rect,[(cx,cy,r)],hide_xrefs=[xr],labels=lab,check_png=f"p51_{t}.png",refine_span=10,extra=ex)
    print(t,r_)
    pg=doc[50]; yb=353.0 if y<400 else 458.0
    pg.draw_rect(pymupdf.Rect(x+1.4,yb,x+43.7,yb+3),color=None,fill=(71/255,78/255,96/255),radius=0.5)

doc.select([50]); doc.save("p51_new.pdf",garbage=3,deflate=True)
