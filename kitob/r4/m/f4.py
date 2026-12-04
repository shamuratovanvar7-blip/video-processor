import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
import q_lib as Q
from q_lib import *
d=fitz.open('s3.pdf');p=d[0]
box(p,R(40,230,555,781),(1,1,1),rad=0)
# ================= card 1
y0=236;y=card_head(p,y0,1,"Qaytmas va qaytar reaksiyalar")
CL=(58,292);CR=(303,537)
def colbox(x0,x1,title,fill,col):
    box(p,R(x0,y,x1,y+278),fill,rad=0.06)
    w=tw(title,11.5);bx=(x0+x1)/2-w/2-10
    box(p,R(bx,y-7,bx+w+20,y+11),col,rad=0.5)
    para(p,bx+10,y+6.6,300,title,11.5,color=(1,1,1),bold=True)
colbox(*CL,"Qaytmas reaksiya  →",(1,0.965,0.93),ORG)
colbox(*CR,"Qaytar reaksiya  ⇄",(0.92,0.975,0.975),TEAL)
def sbox(x,yy,t,w=70):
    box(p,R(x,yy,x+w,yy+24),(1,1,1),PUR,rad=0.25,width=0.9)
    para(p,x+w/2-tw(t,10.5)/2,yy+15.8,200,t,10.5,color=NAVY)
sy=y+16
GLS=(0.45,0.6,0.7);LIQ=(0.86,0.94,1);AIR=(0.96,0.985,1)
AGc=(0.75,0.77,0.8);CLc=(0.45,0.8,0.35);NB=(0.25,0.45,0.9);HW=(1,1,1)
def ball(x,yc,r,f,s=GRAY): 
    sh=p.new_shape();sh.draw_circle(P(x,yc),r);sh.finish(color=s,fill=f,width=0.6);sh.commit()
def beaker(x,yb,w,h):
    box(p,R(x+1.2,yb-h*0.62,x+w-1.2,yb-1),LIQ,rad=0.04)
    poly(p,[(x-3,yb-h),(x,yb-h+2),(x,yb-3),(x+3,yb),(x+w-3,yb),(x+w,yb-3),(x+w,yb-h+2),(x+w+3,yb-h)],GLS,1.4)
    for k in range(3): line(p,(x+w-9,yb-h*0.3-k*h*0.17),(x+w-1,yb-h*0.3-k*h*0.17),GLS,0.6)
def flask(cx,yb,w,h):
    nw=w*0.3
    pts=[(cx-w/2+3,yb),(cx+w/2-3,yb),(cx+nw/2,yb-h*0.62),(cx+nw/2,yb-h),(cx-nw/2,yb-h),(cx-nw/2,yb-h*0.62)]
    poly(p,pts,GLS,1.4,AIR,True)
    box(p,R(cx-nw/2-2,yb-h-9,cx+nw/2+2,yb-h+3),(0.55,0.33,0.2),rad=0.2)
def n2(x,yc): ball(x-3.3,yc,4,NB);ball(x+3.3,yc,4,NB)
def h2(x,yc): ball(x-2.3,yc,2.8,HW);ball(x+2.3,yc,2.8,HW)
def nh3(x,yc):
    for dx,dy in ((-5,3),(5,3),(0,-5.5)): ball(x+dx,yc+dy,2.6,HW)
    ball(x,yc,4.2,NB)
def cap(cx,yy,t,c=NAVY): para(p,cx-tw(t,8.8)/2,yy,200,t,8.8,color=c)
yb=sy+90
# ---- left: qaytmas
beaker(72,yb,64,76);beaker(211,yb,64,76)
import random;random.seed(4)
for k in range(7):
    xx=78+(k%4)*14+(k//4)*7;yy=yb-40+(k//4)*14+random.uniform(-2,2)
    ball(xx,yy,3,AGc);ball(xx+5,yy+6,3,CLc)
for k,(xx,yy) in enumerate(((228,yb-6),(236,yb-6),(244,yb-6),(252,yb-6),(260,yb-6),(232,yb-11.5),(240,yb-11.5),(248,yb-11.5),(256,yb-11.5),(236,yb-17),(244,yb-17),(252,yb-17))):
    ball(xx,yy,3,AGc if k%2 else CLc)
cap(104,yb-80,"Ag^{+} + Cl^{−}",NAVY);cap(243,yb-80,"AgCl↓",NAVY)
arrow(p,(144,yb-34),(204,yb-34),ORG,3.2,8)
cap(174,yb-41,"faqat oldinga",ORG);cap(174,yb-21,"oxirigacha",GRAY)
cap(103,yb+12,"Boshida: ionlar");cap(244,yb+12,"Oxirida: cho‘kma")
# ---- right: qaytar
flask(344,yb,74,80);flask(496,yb,74,80)
n2(326,yb-8);n2(352,yb-26)
for xx,yy in ((344,yb-9),(362,yb-10),(331,yb-23),(344,yb-36),(343,yb-50)): h2(xx,yy)
n2(476,yb-8);h2(497,yb-48);h2(514,yb-9);h2(484,yb-30)
nh3(497,yb-10);nh3(503,yb-29)
arrow(p,(390,yb-40),(450,yb-40),ORG,2.6,7)
arrow(p,(450,yb-30),(390,yb-30),PUR,1.6,6)
cap(420,yb-46,"to‘g‘ri (v_{1})",ORG);cap(420,yb-15,"teskari (v_{2})",PUR)
cap(344,yb+12,"Boshida: $N2$ + $H2$");cap(496,yb+12,"Muvozanatda")
# legend
lx=318;ly=yb+22
n2(lx,ly);para(p,lx+10,ly+3,60,"$N2$",8.3,color=NAVY)
h2(lx+44,ly);para(p,lx+52,ly+3,60,"$H2$",8.3,color=NAVY)
nh3(lx+90,ly);para(p,lx+99,ly+3,60,"$NH3$",8.3,color=NAVY)
para(p,lx+138,ly+3,100,"yopiq idish",8.3,color=GRAY)
ball(72,ly,3,AGc);para(p,78,ly+3,60,"Ag^{+}",8.3,color=NAVY)
ball(105,ly,3,CLc);para(p,111,ly+3,60,"Cl^{−}",8.3,color=NAVY)
para(p,140,ly+3,120,"ochiq idish, eritma",8.3,color=GRAY)
# bullets
by=sy+132
para(p,64,by,222,"Reaksiya {p:bir yo‘nalishda} boradi va reagentlardan biri {p:tugaguncha} davom etadi.",10,lead=12.6,bullet=True)
para(p,309,by,222,"Bir vaqtning o‘zida {p:ikki yo‘nalishda} boradi: mahsulotlar qayta reagentlarga aylanadi.",10,lead=12.6,bullet=True)
para(p,64,by+28,222,"Belgisi: {p:cho‘kma ↓}, {p:gaz ↑} yoki {p:suv} (kam dissotsiyalanuvchi modda) hosil bo‘ladi.",10,lead=12.6,bullet=True)
para(p,309,by+28,222,"Reagentlar {p:to‘liq sarflanmaydi} — idishda doim barcha moddalar bo‘ladi.",10,lead=12.6,bullet=True)
def eqrow(x0,x1,yy,eq,tag,tc):
    dashed(p,R(x0,yy,x1,yy+21),PUR,0.3,(1,1,1))
    tw_=tw(tag,8.3)+10
    box(p,R(x1-tw_-3,yy+4,x1-3,yy+17),tc,rad=0.5)
    para(p,x1-tw_+2,yy+13.4,100,tag,8.3,color=(1,1,1))
    ew=tw(eq,10.5);para(p,x0+(x1-x0-tw_-3)/2-ew/2,yy+14.6,300,eq,10.5,color=NAVY)
ey=by+52
for k,(e,t) in enumerate((("$AgNO3$ + NaCl → AgCl↓ + $NaNO3$","cho‘kma"),("HCl + NaOH → NaCl + $H2O$","suv"),("$CaCO3$ + 2HCl → $CaCl2$ + $H2O$ + $CO2$↑","gaz"))):
    eqrow(64,286,ey+k*25,e,t,ORG)
for k,(e,t) in enumerate((("$N2$ + 3$H2$ ⇄ 2$NH3$","ammiak"),("2$SO2$ + $O2$ ⇄ 2$SO3$","kontakt usul"),("$H2$ + $I2$ ⇄ 2HI","gaz fazada"))):
    eqrow(309,531,ey+k*25,e,t,TEAL)
y+=287
# comparison table
y+=2
box(p,R(58,y,537,y+30),LY,(0.95,0.8,0.2),rad=0.2,width=0.8)
para(p,66,y+12.5,465,"**Eslab qoling:** qaytar reaksiya {p:yopiq idishda} muvozanatga keladi. Agar mahsulot (gaz, cho‘kma) sistemadan chiqib ketsa, teskari reaksiya bo‘lmaydi va reaksiya oxirigacha boradi.",9.6,lead=11.8)
y+=37
card_frame(p,y0,y)
# ================= card 2
y0=y+10;yy=card_head(p,y0,2,"Tezlik va muvozanat")
para(p,62,yy+6,255,"Boshida faqat reagentlar bor: {p:v_{1} eng katta}, v_{2} = 0.",10.3,lead=13,bullet=True)
para(p,62,yy+36,255,"Mahsulot to‘planadi: {p:v_{2} ortadi}, v_{1} esa kamayadi.",10.3,lead=13,bullet=True)
para(p,62,yy+66,255,"{p:v_{1} = v_{2}} bo‘lganda — {p:kimyoviy muvozanat}: reaksiya to‘xtamaydi (dinamik), konsentratsiyalar o‘zgarmaydi.",10.3,lead=13,bullet=True)
gx0,gy0,gx1,gy1=345,yy-6,525,yy+84
axes(p,gx0,gy0,gx1,gy1,"t","v")
tm=gx0+105;lv=gy0+44
pts1=[(gx0+2+i*(tm-gx0-2)/30,lv-(lv-gy0-4)*(1-i/30)**2) for i in range(31)]
pts2=[(gx0+2+i*(tm-gx0-2)/30,lv+(gy1-1-lv)*(1-i/30)**2) for i in range(31)]
poly(p,pts1,ORG,2);poly(p,pts2,PUR,2)
line(p,(tm,lv),(gx1,lv),TEAL,2.4)
line(p,(tm,gy0),(tm,gy1),GRAY,0.7,"[2 2] 0")
para(p,gx0+16,gy0+10,100,"v_{1}",9.5,color=ORG);para(p,gx0+16,gy1-6,100,"v_{2}",9.5,color=PUR)
para(p,tm+6,lv-5,100,"v_{1} = v_{2}",9,color=TEAL)
para(p,tm+4,gy0+8,100,"muvozanat",8.5,color=GRAY)
y=gy1+18
card_frame(p,y0,y)
print('bottom',y)
d.save('s4.pdf',garbage=4,deflate=True)
d2=fitz.open('s4.pdf');d2[0].get_pixmap(dpi=130).save('/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/m1.png')
