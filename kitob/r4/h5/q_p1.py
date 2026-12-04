from q_lib import *

def collision_panel(p,cx,ty,kind):
    if kind in ('A','C'):
        mol(p,[(cx-38,ty-9,'H'),(cx-38,ty+9,'H')]);mol(p,[(cx+22,ty-11,'I'),(cx+22,ty+11,'I')])
        if kind=='A':
            arrow(p,(cx-72,ty),(cx-49,ty),ORG,2.6,7);arrow(p,(cx+64,ty),(cx+36,ty),ORG,2.6,7)
        else:
            arrow(p,(cx-60,ty),(cx-49,ty),GRAY,1,4.5);arrow(p,(cx+48,ty),(cx+36,ty),GRAY,1,4.5)
    else:
        mol(p,[(cx-56,ty,'H'),(cx-42,ty,'H')]);mol(p,[(cx-24,ty,'I'),(cx-4,ty,'I')])
        arrow(p,(cx-70,ty-17),(cx-46,ty-17),ORG,2.6,7);arrow(p,(cx+18,ty-17),(cx-6,ty-17),ORG,2.6,7)
    arrow(p,(cx,ty+24),(cx,ty+40),TEAL,1.6,6)
    ry=ty+66
    if kind=='A':
        mol(p,[(cx-14,ry-13,'H'),(cx+3,ry-13,'I')]);mol(p,[(cx-14,ry+13,'H'),(cx+3,ry+13,'I')])
        arrow(p,(cx+18,ry-13),(cx+42,ry-22),ORG,1.6,5);arrow(p,(cx+18,ry+13),(cx+42,ry+22),ORG,1.6,5)
        para(p,cx+28,ry+4,60,"2HI",10,color=NAVY) if False else None
    elif kind=='B':
        mol(p,[(cx-52,ry,'H'),(cx-38,ry,'H')]);mol(p,[(cx+14,ry,'I'),(cx+34,ry,'I')])
        arrow(p,(cx-48,ry-17),(cx-72,ry-17),GRAY,1.6,5);arrow(p,(cx+18,ry-17),(cx+44,ry-17),GRAY,1.6,5)
    else:
        mol(p,[(cx-44,ry-9,'H'),(cx-44,ry+9,'H')]);mol(p,[(cx+30,ry-11,'I'),(cx+30,ry+11,'I')])
        arrow(p,(cx-54,ry),(cx-70,ry),GRAY,1,4.5);arrow(p,(cx+43,ry),(cx+60,ry),GRAY,1,4.5)

# ================= PAGE 1 =================
p=newpage();y=66
y=heading(p,y,"Faol to‘qnashuvlar nazariyasi","Nega har bir to‘qnashuv reaksiyaga olib kelmaydi?")
y0=y;y=card_head(p,y0,1,"Asosiy g‘oya")
y=para(p,X0+14,y,470,"Kimyoviy reaksiya boshlanishi uchun reagent zarrachalari (molekulalar, atomlar, ionlar) avvalo **to‘qnashishi** kerak. Lekin gazlarda 1 sekundda 1 litrda 10^{30} dan ortiq to‘qnashuv bo‘lsa ham, ularning juda kichik qismigina reaksiyaga olib keladi. Reaksiyaga olib kelgan to‘qnashuvlar {p:faol (samarali) to‘qnashuvlar} deyiladi.",10.5)
y+=2
bw=(X1-X0-28-10)/2
CONDS=[("1-shart: energiya yetarli","To‘qnashayotgan zarrachalar energiyasi {p:aktivlanish energiyasi} $E_{a}$ dan kam bo‘lmasligi kerak: $E ≥ E_{a}$. Shundagina eski bog‘lar bo‘shashib, uziladi."),
                         ("2-shart: yo‘nalish to‘g‘ri","Zarrachalar bir-biriga reaksiyaga kirishadigan {p:qismlari bilan} urilishi kerak. Noto‘g‘ri tomoni bilan urilsa, energiya yetarli bo‘lsa ham, ular qaytib ketadi.")]
for k,(t,s) in enumerate(CONDS):
    bx=X0+14+k*(bw+10)
    hb=max(nlines(s2,10,bw-20) for t2,s2 in CONDS)*13.3+34
    box(p,R(bx,y-8,bx+bw,y-8+hb),LT,rad=0.08)
    para(p,bx+10,y+8,bw-20,t,11,color=NAVY,bold=True)
    para(p,bx+10,y+24,bw-20,s,10)
y+=hb-8
y=para(p,X0+14,y+12,470,"{t:Xulosa:} reaksiya tezligi vaqt birligidagi {p:faol to‘qnashuvlar soniga} bog‘liq: v ~ (to‘qnashuvlar soni) × (faol to‘qnashuvlar ulushi).",10.5)
card_frame(p,y0,y-4);y+=6

y0=y;y=card_head(p,y0,2,"To‘qnashuv turlari: $H2 + I2 → 2HI$ misolida")
pw=(X1-X0-28-16)/3;ty=y+26
labels=[("A","Energiya yetarli, yo‘nalish to‘g‘ri (yon tomoni bilan)","faol to‘qnashuv → 2HI",GRN,LG,"✓"),
        ("B","Energiya yetarli, lekin yo‘nalish noto‘g‘ri (uchi bilan)","qaytib ketadi",RED,LR,"✗"),
        ("C","Yo‘nalish to‘g‘ri, lekin energiya yetarli emas ($E < E_{a}$)","qaytib ketadi",RED,LR,"✗")]
for k,(kind,cap,res,cc,ff,mk) in enumerate(labels):
    px=X0+14+k*(pw+8);cx=px+pw/2
    dashed(p,R(px,y,px+pw,y+188),CY,0.06)
    collision_panel(p,cx,ty,kind)
    yy=para(p,px+8,ty+110,pw-16,cap,9.5,lead=11.5,align='c',color=NAVY)
    w=tw(mk+" "+res,10)+16
    box(p,R(cx-w/2,yy-6,cx+w/2,yy+12),ff,cc,rad=0.4,width=0.6)
    para(p,cx-w/2+8,yy+7,200,"{"+("g" if cc==GRN else "r")+":"+mk+"} "+res,10)
y+=196
lx=X0+20
atom(p,lx,y+2,6,HF,HS,'H',7);para(p,lx+10,y+5.5,100,"H atomi",9.5)
atom(p,lx+75,y+2,8,IF,IS,'I',8.5);para(p,lx+87,y+5.5,100,"I atomi",9.5)
arrow(p,(lx+150,y+2),(lx+178,y+2),ORG,2.4,6);para(p,lx+184,y+5.5,200,"tez harakat",9.5)
arrow(p,(lx+250,y+2),(lx+264,y+2),GRAY,1,4.5);para(p,lx+270,y+5.5,200,"sekin harakat",9.5)
y+=18
y=para(p,X0+14,y+4,470,"Faqat **A** holatda eski H–H va I–I bog‘lar uzilib, yangi H–I bog‘lar hosil bo‘ladi. Shuning uchun tezlikni oshirish uchun yo {p:to‘qnashuvlar sonini}, yo {p:faol to‘qnashuvlar ulushini} oshirish kerak.",10.5)
card_frame(p,y0,y-4);y+=6
y0=y;y=card_head(p,y0,3,"Hayotiy misol: gugurt nega o‘z-o‘zidan yonmaydi?")
y=para(p,X0+14,y,470,"Gugurt boshchasidagi moddalar havo kislorodi bilan doim to‘qnashib turadi, lekin xona temperaturasida deyarli hech bir to‘qnashuvda $E ≥ E_{a}$ bo‘lmaydi. Gugurt qutiga ishqalanganda {p:ishqalanish issiqligi} kichik bir joyni qizdiradi — faol molekulalar paydo bo‘ladi va reaksiya boshlanadi. Ajralgan issiqlik qo‘shni molekulalarni faollashtiradi, shuning uchun yonish o‘z-o‘zidan davom etadi.",10.5)
card_frame(p,y0,y-4)
print('p1 end',y)

# ================= PAGE 2 =================
p=newpage();y=66
y0=y;y=card_head(p,y0,4,"Omillar to‘qnashuvlarga qanday ta’sir qiladi?")
bw=(X1-X0-28-10)/2
cols=[("To‘qnashuvlar SONI ortadi",LT,TEAL,[("Konsentratsiya","hajm birligida zarrachalar ko‘payadi"),("Bosim (gazlar)","gaz siqiladi — konsentratsiya ortadi"),("Sirt yuzasi","qattiq moddaning ko‘proq zarrachasi ochiladi")],"Faol to‘qnashuvlar ulushi o‘zgarmaydi, lekin umumiy son ortgani uchun faollari ham ko‘payadi."),
      ("Faol to‘qnashuvlar ULUSHI ortadi",LY,ORG,[("Temperatura","zarrachalarning o‘rtacha energiyasi ortadi, $E ≥ E_{a}$ bo‘lganlar keskin ko‘payadi"),("Katalizator","$E_{a}$ ni kamaytiradi — to‘siq pasayadi")],"Shuning uchun temperatura va katalizator tezlikka eng kuchli ta’sir qiladi.")]
hs=[]
for k,(t,f,c,items,note) in enumerate(cols):
    bx=X0+14+k*(bw+10);yy=y
    yy=para(p,bx+10,yy+16,bw-20,t,11,color=c,bold=True)+2
    for a,b in items: yy=para(p,bx+10,yy,bw-20,"**"+a+"** — "+b,10,bullet=True)+1
    yy=para(p,bx+10,yy+2,bw-20,"{n:"+note+"}",9.5)
    hs.append(yy)
hh=max(hs)-y+2
# draw boxes behind: redraw by inserting background first is not possible -> use transparent overlay frames
for k,(t,f,c,items,note) in enumerate(cols):
    bx=X0+14+k*(bw+10);dashed(p,R(bx,y,bx+bw,y+hh),c,0.06)
y+=hh+10;card_frame(p,y0,y);y+=8

# Maxwell-Boltzmann
y0=y;y=card_head(p,y0,5,"Maksvell–Bolsman taqsimoti: temperatura nega kuchli ta’sir qiladi?")
gx0,gx1=X0+40,X0+300;gy0,gy1=y+14,y+196
Emax=7.0;fmax=0.52
def f(E,T): return 2/math.sqrt(math.pi)*T**-1.5*math.sqrt(max(E,0))*math.exp(-E/T)
def X(E): return gx0+(gx1-gx0)*E/Emax
def Y(v): return gy1-(gy1-gy0)*v/fmax
Ea=3.5;Eac=2.3;T1,T2=1.0,1.4
N=220
for T,fc in ((T2,(1,0.80,0.72)),(T1,(1,0.60,0.45))):
    pts=[(X(Ea),gy1)]+[(X(Ea+(Emax-Ea)*i/N),Y(f(Ea+(Emax-Ea)*i/N,T))) for i in range(N+1)]+[(X(Emax),gy1)]
    poly(p,pts,None,0,fill=fc,close=True)
for T,c in ((T1,BLUE),(T2,OR2)):
    poly(p,[(X(Emax*i/N),Y(f(Emax*i/N,T))) for i in range(N+1)],c,1.8)
line(p,(X(Ea),gy0-2),(X(Ea),gy1),MAR,1.1,"[4 2] 0")
line(p,(X(Eac),gy0+40),(X(Eac),gy1),GRN,1.1,"[4 2] 0")
axes(p,gx0,gy0,gx1,gy1,"energiya, E","molekulalar ulushi")
para(p,X(Ea)+3,gy0+6,80,"$E_{a}$",11,color=MAR)
para(p,X(Eac)+3,gy0+52,80,"$E_{a}$′",11,color=GRN)
para(p,X(0.55)+12,Y(f(0.5,T1))-2,80,"{b:T_{1}}",11)
para(p,X(0.55),Y(0.39),120,"{o:T_{2}}",11)
para(p,X(4.6),Y(0.16),90,"faol",9,color=MAR)
para(p,X(4.6),Y(0.16)+10,90,"molekulalar",9,color=MAR)
arrow(p,(X(4.7),Y(0.16)+14),(X(3.95),gy1-6),MAR,0.8,4)
lx=gx1+22;ly=gy0+6
for t in ["{b:T_{1}} — past temperatura","{o:T_{2}} — yuqori temperatura","{r:■} — faol ulush ($E ≥ E_{a}$)","{g:E_{a}′} — katalizator bilan"]:
    ly=para(p,lx,ly,180,t,9.5)+1
ly+=4
for t in ["T oshganda egri chiziq {p:o‘ngga siljiydi va pasayadi} (yuza o‘zgarmaydi — molekulalar soni bir xil).",
          "$E_{a}$ dan o‘ngdagi yuza — {p:faol molekulalar ulushi}. Grafikda u taxminan 7 % dan 17 % gacha, ya’ni ≈2,4 marta ortgan.",
          "Katalizator $E_{a}$ ni chapga ($E_{a}$′) suradi — faol ulush yana keskin ortadi."]:
    ly=para(p,lx,ly,X1-14-lx,t,9.8,bullet=True)+2
y=max(gy1+26,ly)
NOTE="**Nega 10 °C 2–4 marta?** 298 K dan 308 K gacha qizdirilganda to‘qnashuvlar soni faqat √(308/298) ≈ 1,017 marta (≈2 %) ortadi. Ammo $E ≥ E_{a}$ bo‘lgan molekulalar ulushi 2–4 marta ortadi. Demak, Vant-Goff qoidasini {p:faol to‘qnashuvlar ulushining} ortishi tushuntiradi."
hb=nlines(NOTE,10,450)*13.3+12
box(p,R(X0+14,y-4,X1-14,y-4+hb),LY,rad=0.1)
para(p,X0+24,y+11,450,NOTE,10)
y+=hb+4;card_frame(p,y0,y);y+=8
y0=y;y=card_head(p,y0,6,"Aktivlanish energiyasi va reaksiya tezligi")
rows=[("$E_{a}$ < 40 kJ/mol","juda tez, bir zumda","ionlar orasidagi reaksiyalar: $AgNO3 + NaCl$"),
      ("$E_{a}$ = 40–120 kJ/mol","o‘rtacha, o‘lchash mumkin","$Zn + HCl$, $CaCO3 + HCl$"),
      ("$E_{a}$ > 120 kJ/mol","oddiy sharoitda juda sekin","$N2 + 3H2$ (qizdirish va katalizator kerak)")]
cw=[130,135,X1-X0-28-265];hx=X0+14
for k,(a,b,c) in enumerate([("Aktivlanish energiyasi","Tezlik","Misol")]+rows):
    yy=y+k*20
    box(p,R(hx,yy,X1-14,yy+19),PILL if k==0 else (LT if k%2 else (1,1,1)),rad=0.0)
    for j,t in enumerate((a,b,c)):
        para(p,hx+sum(cw[:j])+6,yy+13.5,cw[j]-8,t,10,color=NAVY if k==0 else BLK,bold=(k==0))
dashed(p,R(hx,y,X1-14,y+80),CY,0.02)
y=para(p,X0+14,y+96,470,"{t:Qoida:} $E_{a}$ qanchalik katta bo‘lsa, faol molekulalar ulushi shunchalik kichik va reaksiya shunchalik sekin boradi.",10.5)
card_frame(p,y0,y-4);print('p2 end',y)
