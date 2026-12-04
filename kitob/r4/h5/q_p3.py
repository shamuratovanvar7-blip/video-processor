from q_lib import *

def edia(p,gx0,gy0,gx1,gy1,kind):
    w=gx1-gx0;h=gy1-gy0
    LR,LK,LP=(0.50,0.92,0.10) if kind=='ekzo' else (0.16,0.92,0.56)
    Yv=lambda v:gy1-h*v
    axes(p,gx0,gy0,gx1,gy1,"reaksiya borishi","energiya")
    xa=gx0+0.22*w;xm=gx0+0.48*w;xb=gx0+0.74*w;xe=gx1-4
    yR,yK,yP=Yv(LR),Yv(LK),Yv(LP)
    # guides
    line(p,(xa,yR),(gx1-2,yR),GRAY,0.6,"[2 2] 0")
    line(p,(xm-30,yK),(xm+30,yK),GRAY,0.6,"[2 2] 0")
    line(p,(xm+6,yP),(xb,yP),GRAY,0.6,"[2 2] 0")
    sh=p.new_shape();sh.draw_line(P(gx0+4,yR),P(xa,yR))
    sh.draw_bezier(P(xa,yR),P(xa+0.13*w,yR),P(xm-0.11*w,yK),P(xm,yK))
    sh.draw_bezier(P(xm,yK),P(xm+0.11*w,yK),P(xb-0.13*w,yP),P(xb,yP))
    sh.draw_line(P(xb,yP),P(xe,yP));sh.finish(color=NAVY,width=2.2,closePath=False);sh.commit()
    line(p,(xm+30,yK),(xb+2,yK),GRAY,0.6,"[2 2] 0")
    arrow(p,(xm-22,yR),(xm-22,yK),BLUE,1.2,5,both=True)
    para(p,xm-46,(yR+yK)/2+4,40,"{b:E_{a}}",11)
    arrow(p,(xb,yP),(xb,yK),PUR,1.2,5,both=True)
    para(p,xb+4,(yP+yK)/2+2,70,"{p:E_{a}}",10)
    para(p,xb+4,(yP+yK)/2+12,70,"{p:(teskari)}",8)
    xd=gx0+0.95*w
    arrow(p,(xd,yR),(xd,yP),RED,1.4,6)
    para(p,xd+4,(yR+yP)/2+4,60,"{r:ΔH}",10.5)
    para(p,xd+4,(yR+yP)/2+15,60,"{r:"+("< 0" if kind=='ekzo' else "> 0")+"}",9)
    para(p,xm-tw("aktivlangan kompleks ‡",8.5)/2,yK-6,200,"aktivlangan kompleks ‡",8.5,color=NAVY)
    para(p,gx0+6,yR-5,80,"reagentlar",9,color=TEAL)
    para(p,xb-20,yP+11,90,"mahsulotlar",9,color=TEAL)

p=newpage();y=66
y=heading(p,y,"Energiya diagrammalari","Ekzotermik va endotermik reaksiyalar")
y0=y;y=card_head(p,y0,1,"Ikki xil energiya profili")
cw=(X1-X0-28-12)/2
for k,(kind,t,c) in enumerate((("ekzo","Ekzotermik reaksiya (ΔH < 0)",RED),("endo","Endotermik reaksiya (ΔH > 0)",BLUE))):
    bx=X0+14+k*(cw+12)
    dashed(p,R(bx,y,bx+cw,y+226),CY,0.05)
    para(p,bx,y+17,cw,t,11,align='c',color=NAVY,bold=True)
    edia(p,bx+16,y+44,bx+cw-30,y+188,kind)
    para(p,bx,y+216,cw,"mahsulotlar energiyasi kam — issiqlik ajraladi" if kind=='ekzo' else "mahsulotlar energiyasi ko‘p — issiqlik yutiladi",9.3,align='c',color=c)
y+=244
for t in ["{b:Aktivlanish energiyasi E_{a}} — reagentlar energiyasidan cho‘qqigacha bo‘lgan «to‘siq». U ΔH ning ishorasiga bog‘liq emas: ekzotermik reaksiya ham boshlanishi uchun energiya talab qiladi.",
          "Cho‘qqida {p:aktivlangan kompleks} (‡) — eski bog‘lar yarim uzilgan, yangilari yarim hosil bo‘lgan beqaror holat. U bir zumda mahsulotga yoki qaytadan reagentlarga parchalanadi.",
          "{r:ΔH} — mahsulotlar va reagentlar energiyalari farqi: $ΔH = H_{mahsulot} − H_{reagent}$."]:
    y=para(p,X0+14,y,470,t,10.3,bullet=True)+2
card_frame(p,y0,y);y+=8

y0=y;y=card_head(p,y0,2,"Teskari reaksiyaning aktivlanish energiyasi")
fw=tw("E_{a}(teskari) = E_{a}(to‘g‘ri) − ΔH",15)+40
dashed(p,R(297.5-fw/2,y-4,297.5+fw/2,y+26),PUR,0.3)
para(p,297.5-fw/2+20,y+16,400,"E_{a}(teskari) = E_{a}(to‘g‘ri) − ΔH",15)
y+=42
ex=[("1-misol (ekzotermik)","$E_{a}$ = 50 kJ/mol, ΔH = −120 kJ/mol","$E_{a}$(teskari) = 50 − (−120) = **170 kJ/mol**","Teskari reaksiyaning to‘sig‘i ancha baland — u qiyin boradi."),
    ("2-misol (endotermik)","$E_{a}$ = 75 kJ/mol, ΔH = +25 kJ/mol","$E_{a}$(teskari) = 75 − 25 = **50 kJ/mol**","Bu yerda teskari reaksiya osonroq boradi.")]
for k,(t,a,b,c) in enumerate(ex):
    bx=X0+14+k*(cw+12)
    box(p,R(bx,y,bx+cw,y+86),LT,rad=0.08)
    yy=para(p,bx+10,y+16,cw-20,t,10.5,color=NAVY,bold=True)
    yy=para(p,bx+10,yy,cw-20,a,10.2);yy=para(p,bx+10,yy,cw-20,b,10.2);para(p,bx+10,yy,cw-20,"{t:"+c+"}",9.6)
y+=98
y=para(p,X0+14,y,470,"{t:Muhim:} katalizator to‘g‘ri va teskari reaksiyalarning $E_{a}$ sini {p:bir xil miqdorga} kamaytiradi, ΔH esa o‘zgarmaydi. Shuning uchun katalizator ikkala reaksiyani teng tezlashtiradi va {p:muvozanatni siljitmaydi}.",10.3)
card_frame(p,y0,y-4);print('p3 end',y)

# ================= PAGE 4 =================
p=newpage();y=66
y0=y;y=card_head(p,y0,3,"Konsentratsiya–vaqt grafigi")
gx0,gx1=X0+46,X0+290;gy0,gy1=y+14,y+196
X=lambda t:gx0+(gx1-gx0)*t/30;Y=lambda c:gy1-(gy1-gy0)*c/1.08
for c in (0.25,0.5,0.75,1.0):
    line(p,(gx0,Y(c)),(gx1,Y(c)),(0.85,0.9,0.9),0.5)
    para(p,gx0-24,Y(c)+3,30,("%.2f"%c).replace('.',','),8,color=GRAY)
for t in (10,20,30):
    line(p,(X(t),gy1),(X(t),gy1+3),BLK,0.6)
    if t<30: para(p,X(t)-5,gy1+11,30,str(t),8,color=GRAY)
N=150
poly(p,[(X(30*i/N),Y(1-math.exp(-0.08*30*i/N))) for i in range(N+1)],BLUE,1.3,dash="[4 2] 0")
for k,c in ((0.08,BLUE),(0.2,OR2),(0.35,GRN)):
    poly(p,[(X(30*i/N),Y(math.exp(-k*30*i/N))) for i in range(N+1)],c,2)
t0=5;c0=math.exp(-0.08*t0);sl=-0.08*c0
ta,tb=0.5,15
line(p,(X(ta),Y(c0+sl*(ta-t0))),(X(tb),Y(c0+sl*(tb-t0))),MAR,1.1)
sh=p.new_shape();sh.draw_circle(P(X(t0),Y(c0)),2.6);sh.finish(color=None,fill=MAR);sh.commit()
para(p,X(tb)-4,Y(c0+sl*(tb-t0))+12,120,"{r:urinma}",9)
axes(p,gx0,gy0,gx1,gy1,"vaqt, s","C, mol/l")
para(p,X(13),Y(0.86),120,"{b:mahsulot}",9)
lx=gx1+24;ly=gy0+8
for t,c in (("oddiy sharoit",BLUE),("temperatura oshirilgan",OR2),("katalizator qo‘shilgan",GRN)):
    line(p,(lx,ly-3.5),(lx+20,ly-3.5),c,2);ly=para(p,lx+26,ly,150,t,9.6)+1
line(p,(lx,ly-3.5),(lx+20,ly-3.5),BLUE,1.3,"[4 2] 0");ly=para(p,lx+26,ly,150,"mahsulot (oddiy sharoit)",9.6)+5
for t in ["Egri chiziq qanchalik {p:tik} tushsa, tezlik shuncha katta.",
          "Vaqt o‘tishi bilan reagent kamayadi — egri yotiqlashadi, {p:tezlik kamayadi}.",
          "{p:Oniy tezlik} — urinmaning qiyaligi; {p:o‘rtacha tezlik} — $ΔC/Δt$."]:
    ly=para(p,lx,ly,X1-14-lx,t,9.8,bullet=True)+2
y=max(gy1+22,ly)
y=para(p,X0+14,y,470,"Masalan, grafikdagi nuqtada (t = 5 s) urinma 0,94 mol/l dan 0 gacha taxminan 17,5 s da tushadi: $v ≈ 0,94 / 17,5 ≈ 0,054$ mol/(l·s). O‘rtacha tezlik 0–10 s oralig‘ida: (1,00 − 0,45) / 10 ≈ 0,055 mol/(l·s).",10.2)+4
rows=[["t, s","0","5","10","20","30","v(0–10 s), mol/(l·s)"],
      ["{b:oddiy}","1,00","0,67","0,45","0,20","0,09","0,055"],
      ["{o:t° oshgan}","1,00","0,37","0,14","0,02","≈0","0,087"],
      ["{g:katalizator}","1,00","0,17","0,03","≈0","≈0","0,097"]]
cws=[92,52,52,52,52,52,X1-X0-28-352];hx=X0+14
for k,r in enumerate(rows):
    yy=y+k*19
    box(p,R(hx,yy,X1-14,yy+18.5),PILL if k==0 else (LT if k%2 else (1,1,1)),rad=0)
    for j,t in enumerate(r):
        para(p,hx+sum(cws[:j]),yy+13,cws[j],t,9.8,align='c',bold=(k==0 or j==6 and k>0),color=NAVY if k==0 else BLK)
dashed(p,R(hx,y,X1-14,y+76),CY,0.02)
y=para(p,X0+14,y+92,470,"Bir xil vaqt oralig‘ida temperatura yoki katalizator ta’sirida reagent tezroq sarflanadi — o‘rtacha tezlik ortadi.",10.2)
card_frame(p,y0,y-4);y+=6

y0=y;y=card_head(p,y0,4,"Turli moddalar bo‘yicha tezlik")
y=para(p,X0+14,y,470,"Bitta reaksiyaning tezligini istalgan modda bo‘yicha o‘lchash mumkin. Lekin moddalar koeffitsientlarga mos ravishda sarflanadi va hosil bo‘ladi, shuning uchun tezliklar har xil chiqadi. $aA + bB → cC + dD$ reaksiya uchun:",10.3)
fw=tw("v(A) / a = v(B) / b = v(C) / c = v(D) / d",15)+40
box(p,R(297.5-fw/2,y-4,297.5+fw/2,y+26),YEL,rad=0.4)
para(p,297.5-fw/2+20,y+15.5,500,"v(A) / a = v(B) / b = v(C) / c = v(D) / d",15)
y+=40
ex=[("1-misol","$4NH3 + 5O2 → 4NO + 6H2O$. v($NH3$) = 0,4 mol/(l·s). Qolgan moddalar bo‘yicha tezlik?",
     ["v / 4 = 0,4 / 4 = 0,1","v($O2$) = 0,1 · 5 = **0,5**","v($NO$) = 0,1 · 4 = **0,4**","v($H2O$) = 0,1 · 6 = **0,6** mol/(l·s)"]),
    ("2-misol","$2SO2 + O2 → 2SO3$. 20 s da [$SO3$] 0,6 mol/l ga ortdi. Tezliklar?",
     ["v($SO3$) = 0,6 / 20 = **0,03**","v($SO2$) = v($SO3$) = **0,03**","v($O2$) = 0,03 / 2 = **0,015** mol/(l·s)"])]
hs=[]
for k,(t,q,sol) in enumerate(ex):
    bx=X0+14+k*(cw+12)
    yy=para(p,bx+10,y+16,cw-20,t,10.5,color=NAVY,bold=True)
    yy=para(p,bx+10,yy,cw-20,q,10)+2
    for s_ in sol: yy=para(p,bx+18,yy,cw-28,s_,10)
    hs.append(yy)
hb=max(hs)-y
for k in range(2):
    bx=X0+14+k*(cw+12);dashed(p,R(bx,y,bx+cw,y+hb),TEAL,0.06)
y+=hb+12
y=para(p,X0+14,y,470,"{t:Eslatma:} shuning uchun masalada tezlik qaysi modda bo‘yicha berilganiga e’tibor bering. Reagentlar kamayadi, mahsulotlar ko‘payadi, lekin tezlik har doim musbat son.",10.3)
card_frame(p,y0,y-4);print('p4 end',y)
