import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools");sys.path.insert(0,"/home/user/video-processor/kitob/r4/h3")
import fitz
R=fitz.Rect;P=fitz.Point
V="Kimyo_4-qism_yakuniy_v28.pdf"
d=fitz.open(V);S=fitz.open(V)
W=lambda p,r:p.draw_rect(r,color=None,fill=(1,1,1))
CY=(0,.8,1)
DJB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def frame(p,r):
    sh=p.new_shape();sh.draw_rect(r,radius=0.02);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1));sh.commit()
def move(p,k,clip,y): p.show_pdf_page(R(clip.x0,y,clip.x1,y+clip.height),S,k-315,clip=clip)
def renum(p,cx,cy,n):
    import reaction_style as rs
    sh=p.new_shape();sh.draw_circle(P(cx,cy),10.65);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
    cv=rs.Canvas(p);w=cv.width([(str(n),'n')],11,True);cv.text(cx-w/2,cy+3.9,[(str(n),'n')],11,(1,1,1),True);cv.flush()
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
def ellipse(sh,c,a,b,ang):
    k=0.5523;t=math.radians(ang);ux,uy=math.cos(t),-math.sin(t);vx,vy=-uy,ux
    f=lambda u,v:P(c.x+ux*u+vx*v,c.y+uy*u+vy*v)
    pts=[(a,0),(0,b),(-a,0),(0,-b)]
    for i in range(4):
        (u0,v0),(u1,v1)=pts[i],pts[(i+1)%4]
        sh.draw_bezier(f(u0,v0),f(u0+k*u1 if u0==0 else u0, v0+k*v1 if v0==0 else v0) if False else f(u0+(k*u1 if u0==0 else 0),v0+(k*v1 if v0==0 else 0)),
                       f(u1+(k*u0 if u1==0 else 0),v1+(k*v0 if v1==0 else 0)),f(u1,v1))
PB=(0.62,0.86,1.0);PBS=(0.30,0.62,0.92);OR=(1.0,0.62,0.18);ORS=(0.78,0.38,0.05)
def blob(sh,c,a,b,ang,fill,stroke):
    ellipse(sh,c,a,b,ang);sh.finish(color=stroke,fill=fill,width=0.7,closePath=True)
    ellipse(sh,P(c.x,c.y),a*0.45,b*0.35,ang);sh.finish(color=None,fill=(1,1,1),fill_opacity=0.55,closePath=True)
def lobeO(sh,c,ang,L,Wd):
    a=math.radians(ang);ux,uy=math.cos(a),-math.sin(a);nx,ny=-uy,ux
    f=lambda u,v:P(c.x+ux*u+nx*v,c.y+uy*u+ny*v)
    sh.draw_bezier(f(0,0),f(L*0.2,Wd*0.6),f(L*0.98,Wd*0.75),f(L,0));sh.draw_bezier(f(L,0),f(L*0.98,-Wd*0.75),f(L*0.2,-Wd*0.6),f(0,0))
    sh.finish(color=ORS,fill=OR,width=0.7,closePath=True)
    sh.draw_oval(R(f(L*0.62,0).x-L*0.16,f(L*0.62,0).y-Wd*0.16,f(L*0.62,0).x+L*0.16,f(L*0.62,0).y+Wd*0.16));sh.finish(color=None,fill=(1,1,1),fill_opacity=0.45)
def spfig(p,c):
    sh=p.new_shape()
    # p_z (perspective, behind)
    for s in (1,-1): blob(sh,P(c.x+s*11,c.y-s*8),12,5.2,35,PB,PBS)
    for s in (1,-1): lobeO(sh,c,90-90*s+0,44,19) if False else None
    lobeO(sh,c,0,44,19);lobeO(sh,c,180,44,19)
    for s in (1,-1): blob(sh,P(c.x,c.y-s*15.5),6,14,0,PB,PBS)
    sh.draw_circle(c,2.2);sh.finish(color=None,fill=(0.1,0.1,0.1));sh.commit()
    def t(x,y,s,col,size): p.insert_text(P(x,y),s,fontsize=size,fontname="djb",fontfile=DJB,color=col)
    BL=(0x1f/255,0x5f/255,0x8b/255);RD=(0xfe/255,0x42/255,0x0f/255)
    t(c.x-44,c.y-9,"sp",BL,6.9);t(c.x+33,c.y-9,"sp",BL,6.9)
    t(c.x+6,c.y-24,"p",RD,7.8);t(c.x+21,c.y+18,"p",RD,7.8)
# ---- 330
p=d[15];W(p,R(40,62,541,782))
frame(p,R(43.1,74.6,538.1,306));move(p,330,R(44,104,537,320),82.25)
frame(p,R(43.1,316,538.1,505));move(p,330,R(44,466,537,640),323.15)
frame(p,R(43.1,515,538.1,733));dyC=512.9-80;move(p,318,R(44,80,537,292),512.9)
renum(p,78,96.75+dyC,4)
W(p,R(342,196+dyC,446,266+dyC));spfig(p,P(393,233+dyC))
# ---- 318
p=d[3];W(p,R(40,62,541,782));dy=234.8
move(p,318,R(40,300,541,781),300-dy)
renum(p,63.75,339-dy,3);renum(p,63.75,678.75-dy,4)
d.save("r4/h3/out13.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h3/out13.pdf")
o[15].get_pixmap(dpi=70).save("r4/h3/a330.png");o[3].get_pixmap(dpi=50).save("r4/h3/a318.png")
o[15].get_pixmap(dpi=200,clip=R(290,540+0,540,730)).save("r4/h3/z.png")
