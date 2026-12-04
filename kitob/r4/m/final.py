import sys;sys.path.insert(0,'/home/user/video-processor/kitob/tools')
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
K='/home/user/video-processor/kitob/'
parts=[(K+'Kimyo_4-qism_yakuniy_v47.pdf',0,30),(K+'Kimyo_4-qism_reaksiya_tezligi_v7.pdf',None,None),(K+'Kimyo_reaksiya_tezligi_qoshimcha.pdf',None,None),(K+'Kimyo_4-qism_muvozanat_v6.pdf',None,None),(K+'r4/m/e1.pdf',None,None)]
out=fitz.open()
for f,a,b in parts:
    s=fitz.open(f)
    if a is None: out.insert_pdf(s)
    else: out.insert_pdf(s,from_page=a,to_page=b)
print(len(out))
for i,p in enumerate(out):
    bk=315+i
    if i<31+17: continue  # already correct
    cx=546.0 if bk%2 else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.85),17.9);sh.finish(color=(0,.8,1),fill=(1,1,0.4),width=1.1);sh.commit()
    cv=rs.Canvas(p);t=str(bk);w=cv.width([(t,'n')],14);cv.text(cx-w/2,810.8,[(t,'n')],14,(0,0,0));cv.flush()
out.save(K+'Kimyo_4-qism_yakuniy_v48.pdf',garbage=4,deflate=True)
