import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
d=fitz.open("r4/h5/out8.pdf");SRC=fitz.open("r4/h5/out8.pdf")
CY=(0,.8,1)
def W(p,x0,y0,x1,y1,c=(1,1,1)): p.draw_rect(R(x0,y0,x1,y1),color=None,fill=c)
def mv(p,spi,y0,y1,ny,dx=0,x0=30,x1=565): p.show_pdf_page(R(x0+dx,ny,x1+dx,ny+(y1-y0)),SRC,spi,clip=R(x0,y0,x1,y1))
def frame(p,r):
    sh=p.new_shape();sh.draw_rect(r,radius=0.02);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0");sh.commit()
def num(p,cx,cy,n):
    sh=p.new_shape();sh.draw_circle(P(cx,cy),11.2);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
    cv=rs.Canvas(p);w=cv.width([(str(n),'n')],11,True);cv.text(cx-w/2,cy+3.9,[(str(n),'n')],11,(1,1,1),True);cv.flush()
# 343
p=d[28];W(p,30,108,565,790)
mv(p,28,370,528,126.6);num(p,78.0,156.75,7)
mv(p,29,71,126,290,dx=14.3)
mv(p,29,131,498.4,353,dx=14.3,x0=36,x1=545);num(p,78.0,328.5-167.4+222,8)
# 344
p=d[29];W(p,30,62,565,790)
mv(p,29,503,767.6,73,x0=36,x1=545);num(p,63.75,533.1-430,9)
D=343.6-315.6;mv(p,30,315.6,579.8,343.6,dx=-14.3,x0=50,x1=559);num(p,63.75,558.0-201.8+D,10)
mv(p,31,74,106,611.5)
DY=655.1-137;mv(p,31,137,249,655.1,x0=44,x1=537);num(p,63.75,164.25+DY,11)
frame(p,R(43.1,651.0,538.1,772.5))
# 345
p=d[30];W(p,30,62,565,790)
mv(p,31,249,512,80,dx=14.3,x0=44,x1=537);frame(p,R(57.4,72.6,552.4,80+(512-249)+6))
T=80+(512-249)+18
mv(p,31,547,757,T+1.4,dx=14.3,x0=44,x1=537);num(p,78.0,574.5+(T+1.4-547),12)
mv(p,32,84.8,230.6,T+1.4+210+6,x0=58,x1=551)
frame(p,R(57.4,T,552.4,T+1.4+210+6+145.8+9))
print('345 end',T+1.4+210+6+145.8+9)
d.delete_pages([31,32])
for i in range(31,len(d)):
    p=d[i];bk=i+315;odd=bk%2==1;cx=546.0 if odd else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.85),17.9);sh.finish(color=(0.0745,0.7333,0.6863),fill=(1,1,0.4),width=1.1);sh.commit()
    cv=rs.Canvas(p);s=str(bk);w=cv.width([(s,'n')],14);cv.text(cx-w/2,810.8,[(s,'n')],14,(0,0,0));cv.flush()
d.save("r4/h5/out9.pdf",garbage=4,clean=True,deflate=True)
print(len(d))
