import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from q_lib import YEL,BLK
SRC=fitz.open('../../Kimyo_5-qism_yakuniy_v7.pdf');BK0=421
W,H=SRC[0].rect.width,SRC[0].rect.height
odd=lambda n:n%2==1
xr=lambda n:(43.1,538.1) if odd(n) else (57.1,552.1)
def number(p,bk):
    cx=546.0 if odd(bk) else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.85),17.9);sh.finish(color=(0,.8,1),fill=YEL,width=1.1);sh.commit()
    cv=rs.Canvas(p);s=str(bk);w=cv.width([(s,'n')],14);cv.text(cx-w/2,810.8,[(s,'n')],14,BLK);cv.flush()
TPL={22:(481,482),23:(491,492)}
out=fitz.open();m=477
for o in range(480,520):
    ch=22 if o<490 else 23
    p=out.new_page(width=W,height=H)
    if odd(m)==odd(o):
        p.show_pdf_page(p.rect,SRC,o-BK0);number(p,m)
    else:
        t=TPL[ch][0] if odd(m) else TPL[ch][1]
        p.show_pdf_page(R(0,0,W,66),SRC,t-BK0,clip=R(0,0,W,66))
        p.show_pdf_page(R(0,782,W,H),SRC,t-BK0,clip=R(0,782,W,H))
        number(p,m)
        dx=xr(m)[0]-xr(o)[0]
        p.show_pdf_page(R(dx,66,W+dx,782),SRC,o-BK0,clip=R(0,66,W,782))
    m+=1
out.save('o1.pdf',garbage=3,deflate=True);print(len(out),m-1)
