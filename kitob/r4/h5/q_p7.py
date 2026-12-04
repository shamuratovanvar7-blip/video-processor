from q_lib import *
GL=(0.35,0.45,0.55);LQ=(0.80,0.90,0.98)
def flask(p,fx,fy,liq=LQ,cloud=False):
    """conical flask, neck top at (fx,fy); body bottom at fy+78"""
    pts=[(fx-8,fy),(fx-8,fy+22),(fx-36,fy+74),(fx-34,fy+78),(fx+34,fy+78),(fx+36,fy+74),(fx+8,fy+22),(fx+8,fy)]
    lv=fy+48;wl=8+28*(lv-fy-22)/52
    poly(p,[(fx-wl,lv),(fx-36,fy+74),(fx-34,fy+78),(fx+34,fy+78),(fx+36,fy+74),(fx+wl,lv)],None,0,fill=liq,close=True)
    poly(p,pts,GL,1.3)
    for i in range(5):
        cx=fx-18+i*9;poly(p,[(cx-4,fy+77),(cx-2,fy+71),(cx+3,fy+70),(cx+4,fy+77)],GRAY,0.6,fill=(0.85,0.85,0.83),close=True)
    for bx,by in ((fx-10,fy+62),(fx+6,fy+58),(fx-2,fy+52),(fx+14,fy+66)):
        sh=p.new_shape();sh.draw_circle(P(bx,by),1.8);sh.finish(color=GL,width=0.5);sh.commit()

p=newpage();y=66
y=heading(p,y,"Tezlikni tajribada o‘lchash","Reaksiya tezligi qanday aniqlanadi?")
y=para(p,X0,y,X1-X0,"Tezlikni o‘lchash uchun vaqt o‘tishi bilan {p:oson o‘lchanadigan} kattalik kuzatiladi: ajralgan gaz hajmi, massa kamayishi, eritmaning loyqalanishi yoki rangining o‘zgarishi.",10.5)+4

# --- (a) gas syringe
y0=y;y=card_head(p,y0,1,"Ajralgan gaz hajmini o‘lchash")
fx,fy=X0+58,y+22
flask(p,fx,fy)
box(p,R(fx-9,fy-10,fx+9,fy+6),(0.55,0.35,0.20),rad=0.15)
poly(p,[(fx,fy-10),(fx,fy-24),(fx+60,fy-24),(fx+60,fy-6)],GL,1.6)
sx=fx+50
box(p,R(sx+8,fy-14,sx+12,fy+2),GL,rad=0)
box(p,R(sx+12,fy-10,sx+92,fy+14),(0.96,0.98,1),GL,rad=0.15)
box(p,R(sx+13,fy-9,sx+52,fy+13),(0.88,0.95,0.88),rad=0)
for i in range(1,8):
    line(p,(sx+12+i*10,fy-10),(sx+12+i*10,fy-10+(6 if i%5 else 9)),GL,0.6)
box(p,R(sx+52,fy-9,sx+56,fy+13),(0.3,0.3,0.3),rad=0)
line(p,(sx+56,fy+2),(sx+104,fy+2),(0.3,0.3,0.3),2.2)
box(p,R(sx+102,fy-8,sx+106,fy+12),(0.3,0.3,0.3),rad=0)
arrow(p,(sx+62,fy+24),(sx+90,fy+24),ORG,1.4,5)
para(p,sx+20,fy+40,120,"gaz shprisi",9,color=NAVY)
para(p,sx+30,fy+7,30,"$CO2$",8.5,color=GRN)
para(p,fx-30,fy+94,100,"marmar + HCl",9,color=NAVY)
tx=X0+232;twd=X1-14-tx
yy=para(p,tx,y,twd,"$CaCO3 + 2HCl → CaCl2 + H2O + CO2↑$",10.5,color=NAVY)+1
yy=para(p,tx,yy,twd,"Ajralgan $CO2$ shpris porshenini suradi. Har 10 s da gaz hajmi yoziladi va $V(CO2)$–t grafigi tuziladi: {p:v = ΔV/Δt} (ml/s).",10,lead=13)+3
rows=[["t, s","0","10","20","30","40"],["V, ml","0","24","40","50","55"]]
cwt=(twd)/6
for k,r in enumerate(rows):
    for j,t in enumerate(r):
        box(p,R(tx+j*cwt,yy+k*17,tx+(j+1)*cwt,yy+k*17+16.5),PILL if k==0 or j==0 else (1,1,1),rad=0)
        para(p,tx+j*cwt,yy+k*17+12,cwt,t,9.6,align='c',bold=(k==0 or j==0))
dashed(p,R(tx,yy,tx+twd,yy+34),CY,0.02)
yy=para(p,tx,yy+48,twd,"0–10 s: 2,4 ml/s;  30–40 s: 0,5 ml/s — kislota sarflangan sari {p:tezlik kamayadi}.",10,lead=13)
y=max(yy,fy+104)+2;card_frame(p,y0,y-4);y+=6

# --- (b) balance
y0=y;y=card_head(p,y0,2,"Massa kamayishini o‘lchash")
bx0,by0=X0+20,y+20
fx,fy=bx0+70,by0
flask(p,fx,fy)
sh=p.new_shape()
for cx,cy in ((fx-5,fy-3),(fx+4,fy-4),(fx,fy-9)): sh.draw_circle(P(cx,cy),5.5)
sh.finish(color=(0.7,0.7,0.7),fill=(0.97,0.97,0.97),width=0.6);sh.commit()
box(p,R(bx0+16,fy+78,bx0+124,fy+84),(0.6,0.62,0.65),rad=0.3)
box(p,R(bx0,fy+84,bx0+140,fy+112),(0.85,0.87,0.9),GL,rad=0.15)
box(p,R(bx0+40,fy+89,bx0+100,fy+106),(0.12,0.18,0.20),rad=0.15)
para(p,bx0+46,fy+101.5,80,"152,40 g",10,color=(0.4,1,0.6))
arrow(p,(fx+20,fy-8),(fx+40,fy-26),GRAY,1,4);para(p,fx+38,fy-26,60,"$CO2$",9,color=GRN)
para(p,fx-12,fy-16,60,"paxta",8,color=GRAY)
yy=para(p,tx,y,twd,"$CaCO3 + 2HCl → CaCl2 + H2O + CO2↑$",10.5,color=NAVY)+1
for t in ["Kolba tarozida turadi, og‘zi {p:paxta} bilan yopiladi: kislota sachramaydi, $CO2$ esa chiqib ketadi.",
          "Massaning kamayishi — ajralgan $CO2$ massasi. Tezlik: {p:v = Δm/Δt} (g/s).",
          "Usul qulay: tarozi ko‘rsatkichi uzluksiz yozib boriladi."]:
    yy=para(p,tx,yy,twd,t,10,bullet=True,lead=13)+2
y=max(yy,fy+118)+2;card_frame(p,y0,y-4);y+=6

# --- (c) X method
y0=y;y=card_head(p,y0,3,"Loyqalanish vaqtini o‘lchash («X» usuli)")
bx0=X0+40;by0=y+30
# paper with X
poly(p,[(bx0-20,by0+80),(bx0+110,by0+80),(bx0+128,by0+102),(bx0-2,by0+102)],GRAY,0.6,fill=(0.98,0.98,0.95),close=True)
line(p,(bx0+46,by0+88),(bx0+62,by0+99),BLK,2);line(p,(bx0+62,by0+88),(bx0+46,by0+99),BLK,2)
# beaker
box(p,R(bx0+20,by0+30,bx0+88,by0+84),(1,0.96,0.72),rad=0)
poly(p,[(bx0+18,by0+8),(bx0+20,by0+12),(bx0+20,by0+84),(bx0+88,by0+84),(bx0+88,by0+12),(bx0+90,by0+8)],GL,1.3)
for i in range(18):
    cx=bx0+26+(i*37)%58;cy=by0+36+(i*23)%44
    sh=p.new_shape();sh.draw_circle(P(cx,cy),1.1);sh.finish(color=None,fill=(0.85,0.75,0.2));sh.commit()
# eye
ex,ey=bx0+54,by0-18
sh=p.new_shape();sh.draw_oval(R(ex-14,ey-7,ex+14,ey+7));sh.finish(color=NAVY,fill=(1,1,1),width=1);sh.commit()
sh=p.new_shape();sh.draw_circle(P(ex,ey),4.5);sh.finish(color=None,fill=(0.2,0.45,0.7));sh.commit()
line(p,(ex,ey+8),(ex,by0+80),NAVY,0.7,"[2 2] 0")
para(p,bx0+96,by0+50,60,"S↓",10,color=(0.6,0.5,0.0))
yy=para(p,tx,y,twd,"$Na2S2O3 + 2HCl → 2NaCl + S↓ + SO2↑ + H2O$",10.2,color=NAVY)+1
for t in ["Hosil bo‘lgan oltingugurt eritmani {p:loyqa} qiladi.",
          "Stakan ostidagi qog‘ozdagi «X» belgisi yuqoridan qaraganda ko‘rinmay qolguncha vaqt {p:τ} o‘lchanadi.",
          "Tezlik vaqtga teskari proporsional: {p:v ~ 1/τ}."]:
    yy=para(p,tx,yy,twd,t,10,bullet=True,lead=13)+2
rows=[["t, °C","20","30","40"],["τ, s","64","32","16"]]
cwt=twd/4
for k,r in enumerate(rows):
    for j,t in enumerate(r):
        box(p,R(tx+j*cwt,yy+k*17,tx+(j+1)*cwt,yy+k*17+16.5),PILL if k==0 or j==0 else (1,1,1),rad=0)
        para(p,tx+j*cwt,yy+k*17+12,cwt,t,9.6,align='c',bold=(k==0 or j==0))
dashed(p,R(tx,yy,tx+twd,yy+34),CY,0.02)
yy=para(p,tx,yy+48,twd,"Har 10 °C da vaqt 2 marta qisqardi — demak, γ = 2.",10,lead=13)
y=max(yy,by0+110)+2;card_frame(p,y0,y-4);print('p7 end',y)
