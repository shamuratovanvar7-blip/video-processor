import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
d=fitz.open("Kimyo_4-qism_yakuniy_v33.pdf")
NV=(0x1b/255,0x25/255,0x60/255);CY=(0,.8,1)
YEL=(1.0,0.80,0.05);BLU=(0.30,0.56,0.95);GRN=(0.30,0.76,0.38);RED=(0.82,0.15,0.15);DG=(0.12,0.55,0.22)
def txt(cv,x,y,t,size,col,bold=False,center=True):
    w=cv.width([(t,'n')],size,bold);cv.text(x-(w/2 if center else 0),y,[(t,'n')],size,col,bold);return w
def lobe(sh,c,ang,L,Wd,col,op=0.8):
    a=math.radians(ang);ux,uy=math.cos(a),-math.sin(a);nx,ny=-uy,ux
    f=lambda u,v:P(c.x+ux*u+nx*v,c.y+uy*u+ny*v)
    sh.draw_bezier(f(0,0),f(L*0.15,Wd*0.62),f(L*1.0,Wd*0.72),f(L,0));sh.draw_bezier(f(L,0),f(L*1.0,-Wd*0.72),f(L*0.15,-Wd*0.62),f(0,0))
    sh.finish(color=tuple(c*0.6 for c in col),fill=col,width=0.7,closePath=True,fill_opacity=op)
def atom(p,cv,c,lab,r,fill,stroke):
    sh=p.new_shape();sh.draw_circle(c,r);sh.finish(color=stroke,fill=fill,width=0.9);sh.commit()
    txt(cv,c.x,c.y+3.3,lab,9 if len(lab)>1 else 10,(0.1,0.15,0.1),True)
HF,HS=(0.80,0.93,0.82),(0.25,0.55,0.32);BF,BS=(0.88,0.84,0.97),(0.45,0.35,0.65)
def molecule(p,cv,x0,y,gap,cols,labs,bondlabs=None):
    """x0 = centre (Be); gap = H distance; cols=(left Be orbital col, right Be orbital col)"""
    Lb=34;Lh=22
    cH1=P(x0-gap,y);cB=P(x0,y);cH2=P(x0+gap,y)
    sh=p.new_shape()
    lobe(sh,cH1,0,Lh,15,YEL);lobe(sh,cH2,180,Lh,15,YEL)
    lobe(sh,cB,180,Lb,20,cols[0]);lobe(sh,cB,0,Lb,20,cols[1]);sh.commit()
    atom(p,cv,cH1,"H",8,HF,HS);atom(p,cv,cH2,"H",8,HF,HS);atom(p,cv,cB,"Be",9,BF,BS)
    if bondlabs:
        for x,(t,col) in zip((x0-gap/2-2,x0+gap/2+2),bondlabs): txt(cv,x,y-16,t,10,col,True)
    else:
        for x,(t,col) in zip((cH1.x+15,x0-22,x0+22,cH2.x-15),labs): txt(cv,x,y-15,t,9.5,col,True)
p=d[1];x0=43.1;top=482.5;bot=779.5
p.draw_rect(R(40,top-3.5,541,782),color=None,fill=(1,1,1))
sh=p.new_shape();sh.draw_rect(R(x0,top,x0+495,bot),radius=0.02);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1));sh.commit()
cv=rs.Canvas(p);title="Nega orbitallar gibridlanadi?";tw=cv.width([(title,'n')],12.5,False)
sh=p.new_shape();sh.draw_rect(R(x0+22.1,top+12.4,x0+40+tw+14,top+31.8),radius=0.5);sh.finish(color=None,fill=(1,1,0.4))
sh.draw_circle(P(x0+20.6,top+22.15),10.65);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
cv.text(x0+40,top+26.4,[(title,'n')],12.5,(0,0,0));txt(cv,x0+20.6,top+26,"5",11,(1,1,1),True)
# fact banner
fy=top+42
sh=p.new_shape();sh.draw_rect(R(x0+12,fy,x0+483,fy+34),radius=0.25);sh.finish(color=(0.3,0.5,0.8),width=0.8,fill=(0.92,0.96,1.0));sh.commit()
txt(cv,x0+247.5,fy+14,"Tajriba: BeH₂ molekulasida ikkala Be–H bog‘i mutlaqo bir xil —",10,NV)
txt(cv,x0+247.5,fy+27,"uzunligi ham, mustahkamligi ham teng, burchak 180°. Buni qanday tushuntiramiz?",10,NV)
# columns
L0,L1,R0,R1=x0+10,x0+240,x0+255,x0+485
sh=p.new_shape();sh.draw_line(P(x0+247.5,fy+44),P(x0+247.5,bot-48));sh.finish(color=(0.7,0.7,0.7),width=0.6,dashes="[2 2] 0");sh.commit()
cy=fy+56
txt(cv,(L0+L1)/2,cy,"✗  Agar gibridlanmasa",11,RED,True);txt(cv,(R0+R1)/2,cy,"✓  Gibridlanganda",11,DG,True)
txt(cv,(L0+L1)/2,cy+14,"Be bog‘ uchun 1 ta s va 1 ta p orbital beradi",9,(0.3,0.3,0.35))
txt(cv,(R0+R1)/2,cy+14,"Be: 1 ta s + 1 ta p → 2 ta bir xil sp orbital",9,(0.3,0.3,0.35))
# legend colours row 1 (separate), row 2 (bonded)
r1=cy+48;r2=cy+98
lc=(L0+L1)/2;rc=(R0+R1)/2
molecule(p,cv,lc,r1,92,(YEL,BLU),[("s",(0.6,0.45,0)),("s",(0.6,0.45,0)),("p",BLU),("s",(0.6,0.45,0))])
molecule(p,cv,rc,r1,92,(GRN,GRN),[("s",(0.6,0.45,0)),("sp",DG),("sp",DG),("s",(0.6,0.45,0))])
for xc in (lc,rc):
    sh=p.new_shape();sh.draw_line(P(xc,r1+16),P(xc,r2-24));sh.draw_polyline([P(xc-3,r2-28),P(xc,r2-24),P(xc+3,r2-28)]);sh.finish(color=(0.45,0.45,0.5),width=0.9,closePath=False);sh.commit()
molecule(p,cv,lc,r2,50,(YEL,BLU),None,[("s–s",(0.6,0.45,0)),("s–p",BLU)])
molecule(p,cv,rc,r2,50,(GRN,GRN),None,[("s–sp",DG),("s–sp",DG)])
v=r2+26
txt(cv,lc,v,"Ikki xil bog‘ hosil bo‘lardi:",9.5,NV);txt(cv,lc,v+12,"s–s va s–p — tajribaga mos emas",9.5,RED,True)
txt(cv,rc,v,"Ikkala bog‘ bir xil:",9.5,NV);txt(cv,rc,v+12,"s–sp va s–sp — tajribaga mos",9.5,DG,True)
# conclusion
cy2=bot-36
sh=p.new_shape();sh.draw_rect(R(x0+12,cy2,x0+483,cy2+26),radius=0.5);sh.finish(color=(0.55,0.2,0.65),width=0.8,fill=(0.95,0.92,0.98));sh.commit()
txt(cv,x0+247.5,cy2+16.5,"Xulosa: atom bir xil bog‘lar hosil qilishi uchun uning orbitallari gibridlanadi.",10,NV,True)
cv.flush()
d.save("r4/h3/out19.pdf",garbage=4,clean=True,deflate=True)
fitz.open("r4/h3/out19.pdf")[1].get_pixmap(dpi=150,clip=R(38,470,545,785)).save("Kimyo_4-qism_karta5_oldindan.png")
