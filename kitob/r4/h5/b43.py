import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
d=fitz.open("r4/h5/out5.pdf");SRC=fitz.open("r4/h5/out5.pdf")
def wipe(p,y0,y1): p.draw_rect(R(30,y0,565,y1),color=None,fill=(1,1,1))
def move(p,spi,y0,y1,ny): p.show_pdf_page(R(30,ny,565,ny+(y1-y0)),SRC,spi,clip=R(30,y0,565,y1))
def num(p,cx,cy,n):
    sh=p.new_shape();sh.draw_circle(P(cx,cy),11.2);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
    cv=rs.Canvas(p);w=cv.width([(str(n),'n')],11,True);cv.text(cx-w/2,cy+3.9,[(str(n),'n')],11,(1,1,1),True);cv.flush()
A0,A1=int(sys.argv[1]),int(sys.argv[2])  # 337 continuation card y-range
p=d[21];wipe(p,68,790)
DY=-228
move(p,21,298,787,298+DY)
num(p,63.75,384.0-3.9+DY,5);num(p,63.75,552.8-3.9+DY,6)
p=d[21]
p.draw_rect(R(30,537.2,565,790),color=None,fill=(1,1,1))
for rr in (R(40,299,46.5,537.5),R(534.7,299,541.5,537.5),R(40,299.5,541.5,304)): p.draw_rect(rr,color=None,fill=(1,1,1))
Y0=537.0;Y1=Y0+36
for x in (53.2,132.0,249.0,393.0,526.5):
    sh=p.new_shape();sh.draw_line(P(x+0.4,Y0),P(x+0.4,Y1));sh.finish(color=(0,.8,1),width=.75,dashes="[2.25 1.8] 0");sh.commit()
sh=p.new_shape();sh.draw_line(P(53.6,Y1),P(526.9,Y1));sh.finish(color=(0,.8,1),width=.75,dashes="[2.25 1.8] 0");sh.commit()
cv=rs.Canvas(p)
def cell(x0,x1,ls,col=(0,0,0)):
    n=len(ls);y=Y0+18-(n-1)*7+3.8
    for k,t in enumerate(ls):
        w=cv.width([(t,'n')],11);cv.text((x0+x1)/2-w/2,y+k*14,[(t,'n')],11,col)
cell(53.2,132.0,["Hammasi","birga"],(0x8b/255,0x1f/255,0xa9/255));cell(132.0,249.0,["yuqoridagilar","yig‘indisi"])
cell(249.0,393.0,["jami gibrid – barcha","juft elektronlar"]);cell(393.0,526.5,["barcha gibridlangan","atomdagi juft elektronlar"])
cv.flush()
p.show_pdf_page(R(57.4-14.3,Y1+2,552.4-14.3,Y1+2+(210-174)),SRC,22,clip=R(57.4,174,552.4,210))
sh=p.new_shape();sh.draw_rect(R(43.1,301.9,538.1,Y1+2+36+6),radius=0.02);sh.finish(color=(0,.8,1),width=.75,dashes="[2.25 1.8] 0");sh.commit()
p=d[22];wipe(p,68,790);D2=75-(A1+6)
move(p,22,A1+6,787,75)
num(p,77.7,279.0-3.9+D2,7);num(p,77.7,544.5-3.9+D2,8)
d.save("r4/h5/out6.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h5/out6.pdf")
from PIL import Image
ims=[]
for i in (21,22):
    pix=o[i].get_pixmap(dpi=90);ims.append(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
S=Image.new('RGB',(ims[0].width*2,ims[0].height),'white')
for j,im in enumerate(ims):S.paste(im,(j*im.width,0))
S.save('r4/h5/s336.png')
