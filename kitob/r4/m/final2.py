import sys;sys.path.insert(0,'/home/user/video-processor/kitob/tools')
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point;W,H=594.96,841.92
K='/home/user/video-processor/kitob/'
v47=fitz.open(K+'Kimyo_4-qism_yakuniy_v47.pdf');rt=fitz.open(K+'Kimyo_4-qism_reaksiya_tezligi_v7.pdf')
mv=fitz.open(K+'Kimyo_4-qism_muvozanat_v6.pdf');er=fitz.open(K+'r4/m/e1.pdf')
out=fitz.open()
out.insert_pdf(v47,from_page=0,to_page=30);out.insert_pdf(rt)
n0=len(out);out.insert_pdf(mv);n1=len(out);out.insert_pdf(er)
# template: odd/even header-footer for each chapter (original numbering: mv starts 362 even, er starts 383 odd)
TPL={'mv':{0:fitz.open(K+'Kimyo_4-qism_muvozanat_v6.pdf'),'even':0,'odd':1},'er':{0:fitz.open(K+'r4/m/e1.pdf'),'even':1,'odd':0}}
for i,p in enumerate(out):
    bk=315+i
    if i<n0: continue
    t=TPL['mv' if i<n1 else 'er'];src=t[0];ti=t['odd' if bk%2 else 'even']
    for r in (R(0,0,W,60),R(0,783,W,H)):
        sh=p.new_shape();sh.draw_rect(r);sh.finish(color=None,fill=(1,1,1));sh.commit()
        p.show_pdf_page(r,src,ti,clip=r)
    cx=546.0 if bk%2 else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.85),17.9);sh.finish(color=(0,.8,1),fill=(1,1,0.4),width=1.1);sh.commit()
    cv=rs.Canvas(p);s=str(bk);w=cv.width([(s,'n')],14);cv.text(cx-w/2,810.8,[(s,'n')],14,(0,0,0));cv.flush()
print(len(out),n0,n1)
out.save(K+'Kimyo_4-qism_yakuniy_v49.pdf',garbage=4,deflate=True)
