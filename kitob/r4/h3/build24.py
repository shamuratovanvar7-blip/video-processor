import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools");sys.path.insert(0,"/home/user/video-processor/kitob/r4")
import fitz,reaction_style as rs
R=fitz.Rect
V="Kimyo_4-qism_yakuniy_v23.pdf"
d=fitz.open(V);S=fitz.open(V);RG=fitz.open("r4/h3/rangli.pdf");H2=fitz.open("r4/h2/hammasi2.pdf")
W=lambda p,r:p.draw_rect(r,color=None,fill=(1,1,1))
def frame(p,r,fill=True):
    sh=p.new_shape();sh.draw_rect(r,radius=0.02);sh.finish(color=(0,.8,1),width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1) if fill else None);sh.commit()
def rclip(i):
    r=RG[i];x1=max([x["rect"].x1 for x in r.get_drawings() if x["rect"].width<1400 and x["rect"].y0>95]+[b[2] for b in r.get_text("blocks") if b[1]>95])
    return R(38,120,min(1417.9,x1+8),812)
def figcard(p,top,i,maxbot=779.6,extra=0):
    c=rclip(i);w=476;h=w/c.width*c.height
    bot=top+7+h+7+extra
    frame(p,R(57.4,top,552.4,bot))
    p.show_pdf_page(R(67,top+7,543,top+7+h),RG,i,clip=c)
    assert bot<=maxbot,(bot,maxbot);return top+7+h
def move(p,k,clip,y):
    p.show_pdf_page(R(clip.x0,y,clip.x1,y+clip.height),S,k-315,clip=clip)
def renum(p,rect,n):
    sh=p.new_shape();sh.draw_oval(rect);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
    cv=rs.Canvas(p);cx=(rect.x0+rect.x1)/2;cy=(rect.y0+rect.y1)/2
    w=cv.width([(str(n),'n')],11,True);cv.text(cx-w/2,cy+3.9,[(str(n),'n')],11,(1,1,1),True);cv.flush()
# 317 sp
p=d[2];W(p,R(54,200,557,782))
fb=figcard(p,206.6,0,extra=44)
mc=R(1965,230,2295,305);mh=36;mw=mh*mc.width/mc.height
p.show_pdf_page(R(305-mw/2,fb+2,305+mw/2,fb+2+mh),H2,0,clip=mc)
# 319 sp2
p=d[4];W(p,R(54,485,557,782));figcard(p,490.9,1)
# 320 shift up
p=d[5];dy=229;W(p,R(40,131,541,782))
move(p,320,R(40,365,541,778),365-dy)
W(p,R(40,70,541,106));frame(p,R(43.1,96.6,538.1,476.6-dy),fill=False)
renum(p,R(53.1,107.85,74.4,129.15),1);renum(p,R(53.1,548.1-dy,74.4,569.4-dy),2)
# 327 sp3d
p=d[12];W(p,R(54,425,557,782));figcard(p,460.1,3)
# 328
p=d[13];dy=654.4-331.9;W(p,R(40,325,541,782))
move(p,328,R(40,650,541,782),650-dy)
renum(p,R(53.1,81.6,74.4,102.9),1);renum(p,R(53.1,662.1-dy,74.4,683.4-dy),2)
# 329 sp3d2
p=d[14];W(p,R(54,198,557,782));figcard(p,204.4,4)
d.save("r4/h3/out10.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h3/out10.pdf")
from PIL import Image
ims=[]
for k in (317,319,320,323,327,328,329):
    o[k-315].get_pixmap(dpi=55).save("r4/h3/t.png");ims.append(Image.open("r4/h3/t.png").copy())
Sx=Image.new("RGB",(ims[0].width*4,ims[0].height*2),"white")
for j,im in enumerate(ims):Sx.paste(im,((j%4)*ims[0].width,(j//4)*ims[0].height))
Sx.save("r4/h3/B24.png")
