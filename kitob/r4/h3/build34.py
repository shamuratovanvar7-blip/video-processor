import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
d=fitz.open("Kimyo_4-qism_yakuniy_v32.pdf")
W=lambda p,r:p.draw_rect(r,color=None,fill=(1,1,1))
NV=(0x1b/255,0x25/255,0x60/255);TE=(0.0745,0.733,0.686);CY=(0,.8,1)
def txt(cv,x,y,t,size,col,bold=False,center=True):
    w=cv.width([(t,'n')],size,bold);cv.text(x-(w/2 if center else 0),y,[(t,'n')],size,col,bold);return w
# ---------- nucleus blocks: numbers under shells
CARDS=[(8,145.875,"+6","C",[2,4]),(2,206.6,"+4","Be",[2,2]),(4,490.9,"+5","B",[2,3]),(12,460.1,"+15","P",[2,8,5]),(14,204.4,"+16","S",[2,8,6])]
for idx,top,Z,sym,sh_ in CARDS:
    p=d[idx];cx=57.4+247.5
    W(p,R(cx-130,top+39,cx+130,top+106.5))
    cv=rs.Canvas(p)
    wz=cv.width([(Z,'n')],13,False);ws=cv.width([(sym,'n')],24,False);n=len(sh_);step=10.5
    tot=wz+3.7+ws+7+(n-1)*step+7;x=cx-tot/2
    cv.text(x,top+67.1,[(Z,'n')],13,NV);x+=wz+3.7;cv.text(x,top+67.1,[(sym,'n')],24,NV);x+=ws+7
    ay=top+60;s=p.new_shape()
    for i,e in enumerate(sh_):
        ax=x+i*step;hh=12+1.6*i
        s.draw_bezier(P(ax,ay-hh),P(ax+6,ay-hh*0.55),P(ax+6,ay+hh*0.55),P(ax,ay+hh))
        s.finish(color=TE,width=2.0,closePath=False)
        txt(cv,ax+2.2,ay+hh+9.5,str(e),9,NV,True)
    s.commit()
    txt(cv,cx,top+101.5,f"Valent elektronlar: {sh_[-1]} ta (tashqi qavatda)",10,NV)
    cv.flush()
# ---------- card 1 redesign (page 315)
p=d[0];top=285.0;bot=625.0
W(p,R(54,281,556,629))
sh=p.new_shape();sh.draw_rect(R(57.4,top,552.4,bot),radius=0.02);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1));sh.commit()
cv=rs.Canvas(p);title="Bo‘yoq misoli: gibridlanish — bu aralashish";tw=cv.width([(title,'n')],12.5,False)
sh=p.new_shape();sh.draw_rect(R(79.5,top+12.4,97.4+tw+14,top+31.8),radius=0.5);sh.finish(color=None,fill=(1,1,0.4))
sh.draw_circle(P(78,top+22.15),10.65);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
cv.text(97.4,top+26.4,[(title,'n')],12.5,(0,0,0));txt(cv,78,top+26,"1",11,(1,1,1),True);cv.flush()
YEL=(1.0,0.84,0.10);BLU=(0.30,0.56,0.95);GRN=(0.30,0.76,0.38);GL=(0.40,0.45,0.55)
def cup(sh,cx,cy,col,lvl=0.68,w=30,h=40):
    t=cy-h/2;b=cy+h/2;tl,tr=cx-w/2,cx+w/2;bl,br=cx-w*0.38,cx+w*0.38
    ly=b-(b-t)*lvl;f=(ly-t)/(b-t);lx0=tl+(bl-tl)*f;lx1=tr+(br-tr)*f
    sh.draw_polyline([P(lx0,ly),P(lx1,ly),P(br,b),P(bl,b)]);sh.finish(color=None,fill=col,closePath=True)
    sh.draw_oval(R(lx0,ly-2.6,lx1,ly+2.6));sh.finish(color=None,fill=tuple(min(1,c+0.25) for c in col))
    sh.draw_polyline([P(tl,t),P(bl,b),P(br,b),P(tr,t)]);sh.finish(color=GL,width=1.1,closePath=False)
    sh.draw_oval(R(tl,t-2.2,tr,t+2.2));sh.finish(color=GL,width=0.8)
    sh.draw_line(P(tl+4,t+5),P(bl+3.5,b-6));sh.finish(color=(1,1,1),width=1.6,stroke_opacity=0.8)
def plus(cv,x,y): txt(cv,x,y+6,"+",20,(0.55,0.2,0.65),True)
def arrow(sh,cv,x0,x1,y,lab):
    sh.draw_line(P(x0,y),P(x1-8,y));sh.finish(color=(0.55,0.2,0.65),width=2.2)
    sh.draw_polyline([P(x1-9,y-5.5),P(x1,y),P(x1-9,y+5.5)]);sh.finish(color=None,fill=(0.55,0.2,0.65),closePath=True)
    txt(cv,(x0+x1)/2,y-7,lab,9.5,(0.55,0.2,0.65))
def lobe(sh,c,ang,L,Wd,col,op=0.75):
    a=math.radians(ang);ux,uy=math.cos(a),-math.sin(a);nx,ny=-uy,ux
    f=lambda u,v:P(c.x+ux*u+nx*v,c.y+uy*u+ny*v)
    sh.draw_bezier(f(0,0),f(L*0.15,Wd*0.62),f(L*1.0,Wd*0.72),f(L,0));sh.draw_bezier(f(L,0),f(L*1.0,-Wd*0.72),f(L*0.15,-Wd*0.62),f(0,0))
    sh.finish(color=tuple(c*0.65 for c in col),fill=col,width=0.7,closePath=True,fill_opacity=op)
X1,XP,X2,A0,A1,G1,G2=118,168,218,258,338,405,478
# row A: paint
y=top+75
sh=p.new_shape();cup(sh,X1,y,YEL);cup(sh,X2,y,BLU);cup(sh,G1,y,GRN,0.68);cup(sh,G2,y,GRN,0.68);arrow(sh,cv,A0,A1,y,"aralashtiramiz");sh.commit()
plus(cv,XP,y)
for x,a,b in ((X1,"1 stakan","sariq bo‘yoq"),(X2,"1 stakan","ko‘k bo‘yoq")):
    txt(cv,x,y+33,a,9.5,NV);txt(cv,x,y+44,b,9.5,NV)
txt(cv,(G1+G2)/2,y+33,"2 stakan",9.5,NV);txt(cv,(G1+G2)/2,y+44,"BIR XIL yashil bo‘yoq",9.5,(0.15,0.5,0.2),True)
# bridge pill
by=top+137
sh=p.new_shape();sh.draw_rect(R(110,by-10,500,by+8),radius=0.5);sh.finish(color=(0.55,0.2,0.65),width=0.8,fill=(0.95,0.92,0.98));sh.commit()
txt(cv,305,by+3,"Orbitallar ham xuddi shunday: 2 xil orbital aralashib, 2 ta bir xil orbital hosil bo‘ladi",9.5,NV)
# row C: orbitals
y=top+192
sh=p.new_shape()
sh.draw_circle(P(X1,y),15);sh.finish(color=(0.6,0.5,0.05),width=0.8,fill=YEL)
lobe(sh,P(X2,y),0,24,17,BLU,0.9);lobe(sh,P(X2,y),180,24,17,BLU,0.9)
arrow(sh,cv,A0,A1,y,"gibridlanish")
for gx in (G1,G2): lobe(sh,P(gx,y+9),270,10,7,GRN);lobe(sh,P(gx,y+9),90,32,22,GRN)
sh.commit();plus(cv,XP,y)
txt(cv,X1,y+33,"s",12,(0.6,0.45,0.0),True);txt(cv,X2,y+33,"p",12,BLU,True);txt(cv,(G1+G2)/2,y+33,"2 ta sp",12,(0.15,0.5,0.2),True)
# chips
cy0=top+243;chips=[("Soni saqlanadi: 1 + 1 = 2",(0.90,0.96,1.0),(0.3,0.5,0.8)),("Shakli bir xil",(0.92,0.98,0.92),(0.3,0.6,0.35)),("Energiyasi bir xil (o‘rtacha)",(1.0,0.96,0.88),(0.8,0.55,0.15))]
ws=[cv.width([(t,'n')],9.5,True)+18 for t,_,_ in chips];gap=8;x=305-(sum(ws)+gap*2)/2
for (t,f,c),w in zip(chips,ws):
    sh=p.new_shape();sh.draw_rect(R(x,cy0,x+w,cy0+20),radius=0.4);sh.finish(color=c,width=0.8,fill=f);sh.commit()
    txt(cv,x+w/2,cy0+13.5,t,9.5,NV,True);x+=w+gap
# energy mini diagram
e0=top+282;e1=top+330;ax=150
sh=p.new_shape();sh.draw_line(P(ax,e1),P(ax,e0));sh.finish(color=(0.35,0.35,0.4),width=0.9)
sh.draw_polyline([P(ax-3,e0+4),P(ax,e0),P(ax+3,e0+4)]);sh.finish(color=(0.35,0.35,0.4),width=0.9,closePath=False)
lv={"s":e1-4,"p":e0+8,"sp":(e1-4+e0+8)/2}
def bar(x,y,col):sh.draw_line(P(x,y),P(x+34,y));sh.finish(color=col,width=3.2,lineCap=1)
bar(190,lv["s"],(0.85,0.68,0.0));bar(250,lv["p"],BLU);bar(380,lv["sp"],GRN);bar(430,lv["sp"],GRN)

sh.draw_line(P(226,lv["s"]),P(378,lv["sp"]));sh.draw_line(P(286,lv["p"]),P(378,lv["sp"]));sh.finish(color=(0.55,0.2,0.65),width=0.8,dashes="[3 2] 0")
sh.commit()
cv.text(ax-6-cv.width([("Energiya",'n')],8,False),e0+8,[("Energiya",'n')],8,(0.35,0.35,0.4))
txt(cv,207,lv["s"]-5,"s",9.5,(0.6,0.45,0.0),True);txt(cv,267,lv["p"]-5,"p",9.5,BLU,True)
txt(cv,422,lv["sp"]-5,"sp     sp",9.5,(0.15,0.5,0.2),True)
cv.text(482,lv["sp"]+3,[("o‘rtacha",'n')],8.5,(0.3,0.3,0.35))
cv.flush()
d.save("r4/h3/out18.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h3/out18.pdf")
o[0].get_pixmap(dpi=150,clip=R(50,280,560,630)).save("Kimyo_4-qism_karta1_oldindan.png")
from PIL import Image
ims=[]
for idx,top,*_ in CARDS:
    o[idx].get_pixmap(dpi=120,clip=R(150,top+36,460,top+175)).save("r4/h3/t.png");ims.append(Image.open("r4/h3/t.png").convert("RGB"))
S=Image.new("RGB",(ims[0].width,sum(i.height for i in ims)+10*len(ims)),"white");yy=0
for im in ims:S.paste(im,(0,yy));yy+=im.height+10
S.save("Kimyo_4-qism_elektronlar_oldindan.png")
