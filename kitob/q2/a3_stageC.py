import sys
sys.path.insert(0,'/home/user/video-processor/kitob/tools'); sys.path.insert(0,'/home/user/video-processor/kitob/q2')
import pymupdf, numpy as np, cv2, vectorize as vz
import a3_fit82 as F
S='/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/'
doc=pymupdf.open('/home/user/video-processor/kitob/q2/a3_B2.pdf'); pg=doc[81]
info={i['xref']:pymupdf.Rect(i['bbox']) for i in pg.get_image_info(xrefs=True)}
results={}
STUB={903:((40,95,205),(10,40,130),0.42),905:((70,70,74),(20,20,22),0.42),911:((150,40,50),(95,20,30),0.3)}
only=set(map(int,sys.argv[1:])) if len(sys.argv)>1 else None
manual={909:dict(ext=(0,0,60,0),circles=lambda c:[c[0],c[1],(557,373,97)]),
        905:dict(circles=lambda c:[c[0],c[1],c[2],(298,101,68),(309,477,68)]),
        }
for x,n in F.names.items():
    if only and x not in only: continue
    rect=pymupdf.Rect(info[x]); ref,dpi=vz.render_ref(doc,82,rect)
    cs,_=F.fit(ref)
    m=manual.get(x,{})
    if 'circles' in m:
        cs=m['circles'](cs)
        if 905==x: cs=[cs[0],cs[1],cs[2],(298,101,68),(309,477,68)]
        if 909==x: cs=cs[:2]+[(557,373,97)]
    if 'ext' in m:
        sc=rect.width/ref.shape[1]
        e=m['ext']; rect=pymupdf.Rect(rect.x0-e[0]*sc,rect.y0-e[1]*sc,rect.x1+e[2]*sc,rect.y1+e[3]*sc)
    if x in STUB:
        col,edge,wf=STUB[x]; sc=rect.width/ref.shape[1]; big=cs[0]
        pdf,sp,order,an=vz.build(ref,cs); score=vz._score(ref,pdf)[0]
        pg.delete_image(x)
        P=lambda px,py:pymupdf.Point(rect.x0+px*sc,rect.y0+py*sc)
        for (a_,b_,c_) in cs[1:]:
            pg.draw_line(P(big[0],big[1]),P(a_,b_),color=tuple(v/255 for v in edge),width=wf*1.35*c_*sc,lineCap=1)
            pg.draw_line(P(big[0],big[1]),P(a_,b_),color=tuple(v/255 for v in col),width=wf*c_*sc,lineCap=1)
        pg.show_pdf_page(rect,pymupdf.open('pdf',pdf),0)
        r=dict(score=round(score,2),applied=True)
    else:
        r=vz.replace(doc,82,rect,circles=cs,hide_xrefs=[x],check_png=S+f'chk_{x}.png')
    results[x]=(n,r['score'],r['applied'],[tuple(map(int,c)) for c in cs],[round(v,1) for v in rect])
    print(x,n,r)
doc.save('/home/user/video-processor/kitob/q2/a3_C.pdf',garbage=3,deflate=True)
