import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
import q_lib as Q
from q_lib import box,dashed,line,poly,arrow,NAVY,PUR,BLK,YEL,PILL,MAR,TEAL,ORG,LT,LY
from lsp import lpara,lwidth
d=fitz.open();p=d.new_page(width=594.96,height=841.92)
X0,X1=43.1,538.1
GLS=(0.42,0.58,0.70);GRN=(0.10,0.60,0.30);RED=(0.84,0.16,0.16)
def head(y0,num,title):
    w=lwidth(title,12.5)
    box(p,R(X0+22,y0+8,X0+44+w,y0+27.5),YEL,rad=0.5)
    sh=p.new_shape();sh.draw_circle(P(X0+20.75,y0+17.75),10.65);sh.finish(color=None,fill=MAR);sh.commit()
    lpara(p,X0+20.75-lwidth(str(num),10.99,0)/2,y0+20.75,50,str(num),10.99,color=(1,1,1),sp=0)
    lpara(p,X0+36,y0+22.3,500,title,12.5,color=BLK)
def ct(cx,yb,t,size=10.99,col=NAVY,sp=0.5):
    lpara(p,cx-lwidth(t,size,sp)/2,yb,700,t,size,color=col,sp=sp)
def beaker(x,yt,w,h,lev,liq,edge=None):
    yb=yt+h;ly=yb-h*lev
    box(p,R(x+1,ly,x+w-1,yb-1),liq,rad=0.06)
    line(p,(x+1,ly),(x+w-1,ly),edge or liq,1.0)
    poly(p,[(x-4,yt),(x,yt+3),(x,yb-4),(x+4,yb),(x+w-4,yb),(x+w,yb-4),(x+w,yt+3),(x+w+4,yt)],GLS,1.5)
    for k in range(3): line(p,(x+w-9,yt+14+k*12),(x+w-1,yt+14+k*12),GLS,0.6)
    line(p,(x+6,yt+8),(x+6,yb-8),(1,1,1),2.0)
def flame(cx,yb):
    sh=p.new_shape()
    sh.draw_bezier(P(cx,yb),P(cx-11,yb-4),P(cx-6,yb-16),P(cx,yb-26))
    sh.draw_bezier(P(cx,yb-26),P(cx+6,yb-16),P(cx+11,yb-4),P(cx,yb))
    sh.finish(color=None,fill=(1.0,0.55,0.10),closePath=True);sh.commit()
    sh=p.new_shape()
    sh.draw_bezier(P(cx,yb),P(cx-5,yb-3),P(cx-3,yb-9),P(cx,yb-15))
    sh.draw_bezier(P(cx,yb-15),P(cx+3,yb-9),P(cx+5,yb-3),P(cx,yb))
    sh.finish(color=None,fill=(1.0,0.88,0.25),closePath=True);sh.commit()
def thermo(x,yt,h,frac,col):
    box(p,R(x-3,yt,x+3,yt+h),(1,1,1),GLS,rad=0.5,width=0.8)
    box(p,R(x-1.6,yt+h*(1-frac),x+1.6,yt+h-2),col,rad=0.4)
    sh=p.new_shape();sh.draw_circle(P(x,yt+h+3),4.5);sh.finish(color=GLS,fill=col,width=0.8);sh.commit()

y0=75;y1=y0+236
dashed(p,R(X0,y0,X1,y1))
head(y0,2,"Omillar ta’siri — rasmda")
# three panels
PW=(X1-X0-20-16)/3;py0=y0+34;py1=py0+160
cols=[X0+10+k*(PW+8) for k in range(3)]
titles=["Harorat","Suyultirish","Eritma muhiti"]
for k,x in enumerate(cols):
    box(p,R(x,py0,x+PW,py1),(0.97,0.995,0.995),Q.CY,rad=0.06,width=0.6)
    t=titles[k];w=lwidth(t,10.99,0.5)
    box(p,R(x+PW/2-w/2-8,py0+6,x+PW/2+w/2+8,py0+21),PILL,rad=0.5)
    ct(x+PW/2,py0+17.2,t)
# --- panel 1: temperature (Na2CO3 + fenolftalein)
x=cols[0];cx=x+PW/2
bw,bh=40,52;by=py0+40
beaker(cx-bw-14,by,bw,bh,0.62,(1.0,0.80,0.90),(0.95,0.55,0.75))
beaker(cx+14,by,bw,bh,0.62,(0.86,0.10,0.48),(0.70,0.05,0.38))
thermo(cx-bw-14+bw/2,by-26,30,0.25,(0.20,0.45,0.95))
thermo(cx+14+bw/2,by-26,30,0.85,RED)
# tripod + flame under hot beaker
hx=cx+14+bw/2
line(p,(hx-24,by+bh+2),(hx+24,by+bh+2),GLS,1.4)
line(p,(hx-18,by+bh+2),(hx-22,by+bh+24),GLS,1.2);line(p,(hx+18,by+bh+2),(hx+22,by+bh+24),GLS,1.2)
flame(hx,by+bh+24)
ct(cx-bw/2-14-30,by-6,"20 °C",9.5,(0.20,0.45,0.95),0.3);ct(cx+14+bw/2+30,by-6,"80 °C",9.5,RED,0.3)
arrow(p,(cx-10,by+bh*0.55),(cx+10,by+bh*0.55),col=ORG,width=1.6,head=6)
yy=by+bh+34
for s in ["$Na2CO3$ + fenolftalein:","qizdirilganda rang to‘qlashadi —","[OH^{−}] ortadi, gidroliz {r:**kuchayadi**}"]:
    ct(cx,yy,s,9.6,BLK,0.2);yy+=12.5
# --- panel 2: dilution
x=cols[1];cx=x+PW/2
beaker(cx-50,by+12,34,46,0.42,(0.80,0.88,0.98),(0.55,0.70,0.92))
beaker(cx+8,by-4,46,62,0.80,(0.88,0.94,1.0),(0.65,0.80,0.95))
arrow(p,(cx-11,by+40),(cx+3,by+40),col=ORG,width=1.6,head=6)
ct(cx-4,by-10,"+ $H2O$",9.5,(0.12,0.45,0.85),0.3)
# drops
for dx,dy in [(-4,2),(-4,14)]:
    sh=p.new_shape();X=cx+dx;Y=by+dy
    sh.draw_bezier(P(X,Y-6),P(X-4,Y),P(X-3,Y+3.5),P(X,Y+3.5));sh.draw_bezier(P(X,Y+3.5),P(X+3,Y+3.5),P(X+4,Y),P(X,Y-6))
    sh.finish(color=None,fill=(0.30,0.62,0.95),closePath=True);sh.commit()
yy=by+bh+34
for s in ["Suv ham reaksiyaga kiradi:","suv ko‘paysa muvozanat o‘ngga","siljiydi — gidroliz {r:**kuchayadi**}"]:
    ct(cx,yy,s,9.6,BLK,0.2);yy+=12.5
# --- panel 3: medium (equilibrium shift)
x=cols[2];cx=x+PW/2
ct(cx,by+2,"$CO3$^{2−} + $H2O$ ⇌",10.5,NAVY,0.3)
ct(cx,by+17,"$HCO3$^{−} + {p:OH^{−}}",10.5,NAVY,0.3)
ay=by+34
arrow(p,(cx-38,ay),(cx+38,ay),col=GRN,width=2.0,head=8)
ct(cx,ay+14,"+ kislota ($H$^{+} + {p:OH^{−}} → $H2O$)",8.8,GRN,0.1)
ct(cx,ay+25,"o‘ngga — {r:**kuchayadi**}",9.6,GRN,0.2)
ay2=ay+44
arrow(p,(cx+38,ay2),(cx-38,ay2),col=RED,width=2.0,head=8)
ct(cx,ay2+14,"+ ishqor ({p:OH^{−}} ko‘payadi)",8.8,RED,0.1)
ct(cx,ay2+25,"chapga — {r:**susayadi**}",9.6,RED,0.2)
# summary strip
sy=py1+6
box(p,R(X0+10,sy,X1-10,sy+30),LY,ORG,rad=0.25,width=0.7)
lpara(p,X0+20,sy+12.4,X1-X0-40,"{r:**Xulosa:**} gidroliz qizdirilganda, suyultirilganda va hosil bo‘layotgan ionni (H^{+} yoki OH^{−}) bog‘lovchi modda qo‘shilganda kuchayadi; aksincha sovitilganda, bug‘latilganda va shu ion qo‘shilganda susayadi.",9.6,lead=11.6,color=BLK,sp=0.15)
print('panel bottom',py1,'card',y1)
d.save('om.pdf')
