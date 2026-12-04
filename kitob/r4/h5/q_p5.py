from q_lib import *
cw=(X1-X0-28-12)/2

def surface_step(p,x,y,w,stage):
    # catalyst surface
    box(p,R(x,y+40,x+w,y+52),(0.75,0.77,0.80),rad=0)
    for i in range(int(w//8)): line(p,(x+i*8+2,y+52),(x+i*8+8,y+58),GRAY,0.6)
    para(p,x+w/2-tw("katalizator",7.5)/2,y+49,100,"katalizator",7.5,color=(1,1,1))
    def m(cx,cy,c1,c2,bond=True):
        if bond: line(p,(cx-5,cy),(cx+5,cy),GRAY,2)
        for dx,c in ((-5,c1),(5,c2)):
            sh=p.new_shape();sh.draw_circle(P(cx+dx,cy),5);sh.finish(color=c[1],fill=c[0],width=0.9);sh.commit()
    A=(HF,HS);B=(IF,IS)
    if stage==1:
        m(x+w*0.3,y+12,A,A);m(x+w*0.72,y+12,B,B)
        arrow(p,(x+w*0.3,y+20),(x+w*0.3,y+32),ORG,1,4);arrow(p,(x+w*0.72,y+20),(x+w*0.72,y+32),ORG,1,4)
    elif stage==2:
        for cx,c in ((x+w*0.22,A),(x+w*0.38,A),(x+w*0.62,B),(x+w*0.80,B)):
            sh=p.new_shape();sh.draw_circle(P(cx,y+35),5);sh.finish(color=c[1],fill=c[0],width=0.9);sh.commit()
        line(p,(x+w*0.38+5,y+35),(x+w*0.62-5,y+35),GRAY,1,"[1.5 1.5] 0")
    else:
        m(x+w*0.3,y+14,A,B);m(x+w*0.72,y+14,A,B)
        arrow(p,(x+w*0.3,y+32),(x+w*0.3,y+22),ORG,1,4);arrow(p,(x+w*0.72,y+32),(x+w*0.72,y+22),ORG,1,4)

p=newpage();y=66
y=heading(p,y,"Kataliz turlari va ingibitorlar")
y0=y;y=card_head(p,y0,1,"Gomogen va geterogen kataliz")
cols=[("Gomogen kataliz",["Katalizator va reagentlar {p:bir fazada} (eritma yoki gaz aralashmasi).",
                          "Katalizator reagent bilan {p:oraliq birikma} hosil qiladi, so‘ng qayta ajraladi:\n$A + K → AK$,   $AK + B → AB + K$"],
       ["$CH3COOC2H5 + H2O ⇄ CH3COOH + C2H5OH$ (katalizator — $H^{+}$ ionlari)","$2H2O2 → 2H2O + O2$ (katalizator — eritmadagi $Fe^{3+}$ ionlari)"]),
      ("Geterogen kataliz",["Katalizator {p:qattiq}, reagentlar gaz yoki suyuqlik.",
                            "Reaksiya katalizator {p:sirtida} boradi, shuning uchun katalizator g‘ovak yoki kukun holida olinadi."],
       ["$N2 + 3H2 ⇄ 2NH3$ (katalizator — Fe)","$2SO2 + O2 ⇄ 2SO3$ (katalizator — $V2O5$)","$2H2O2 → 2H2O + O2$ (katalizator — $MnO2$)"])]
hs=[]
for k,(t,body,exs) in enumerate(cols):
    bx=X0+14+k*(cw+12);yy=para(p,bx+10,y+17,cw-20,t,11.5,color=NAVY,bold=True)+1
    for b in body: yy=para(p,bx+10,yy,cw-20,b,10,bullet=True,lead=13)+1
    yy=para(p,bx+10,yy+2,cw-20,"{t:Misollar:}",10)
    for e in exs: yy=para(p,bx+10,yy,cw-20,e,9.6,lead=12.5)+2
    hs.append(yy)
hb=max(hs)-y+2
for k in range(2): bx=X0+14+k*(cw+12);dashed(p,R(bx,y,bx+cw,y+hb),TEAL,0.05)
y+=hb+8
para(p,X0+14,y+10,470,"{n:Geterogen katalizning bosqichlari:}",10.5,bold=True);y+=18
sw=(X1-X0-28-2*30)/3
for k,(t) in enumerate(["1) {p:adsorbsiya} — molekulalar sirtga yopishadi, bog‘lari bo‘shashadi","2) {p:sirtdagi reaksiya} — atomlar yangi bog‘ hosil qiladi","3) {p:desorbsiya} — mahsulot sirtdan ajraladi, sirt bo‘shaydi"]):
    sx=X0+14+k*(sw+30)
    surface_step(p,sx,y,sw,k+1)
    if k<2: arrow(p,(sx+sw+5,y+30),(sx+sw+25,y+30),TEAL,1.6,6)
    para(p,sx,y+72,sw,t,9.4,align='c',lead=11.5)
y+=108;card_frame(p,y0,y);y+=8

y0=y;y=card_head(p,y0,2,"Fermentlar — biologik katalizatorlar")
# lock & key drawing
dx,dy=X1-14-150,y-6
poly(p,[(dx,dy+30),(dx+40,dy+30),(dx+52,dy+48),(dx+64,dy+30),(dx+120,dy+30),(dx+130,dy+60),(dx+110,dy+92),(dx+20,dy+92),(dx+2,dy+64)],(0.20,0.55,0.75),1.2,fill=(0.80,0.92,0.98),close=True)
poly(p,[(dx+42,dy+4),(dx+62,dy+4),(dx+52,dy+22)],(0.75,0.35,0.0),1.2,fill=(1,0.85,0.55),close=True)
para(p,dx+68,dy+16,90,"substrat",9,color=(0.65,0.30,0))
para(p,dx+30,dy+70,120,"ferment",10,color=(0.15,0.40,0.60),bold=True)
para(p,dx+30,dy+106,140,"«kalit — qulf» modeli",8.5,color=GRAY)
tx=X0+14;twd=X1-X0-28-165
for t in ["Fermentlar — {p:oqsil} tabiatli katalizatorlar; tirik hujayradagi deyarli barcha reaksiyalar ular ishtirokida boradi.",
          "Juda {p:tanlab ta’sir qiladi}: har bir ferment faqat o‘z moddasiga (substratiga) «kalit qulfga» mos kelgandek ta’sir qiladi.",
          "Juda {p:samarali}: 1 molekula katalaza sekundiga millionlab $H2O2$ molekulasini parchalaydi.",
          "Faqat {p:yumshoq sharoitda} ishlaydi: odam fermentlari uchun ≈37 °C va ma’lum pH.",
          "Sanoatda ham ishlatiladi: kir yuvish kukunlari (oqsil va yog‘ dog‘larini parchalaydi), non, pishloq, sharbat ishlab chiqarish."]:
    y=para(p,tx,y,twd,t,10,bullet=True,lead=13)+1
rows=[("katalaza","$2H2O2 → 2H2O + O2$","jigar, qon"),("amilaza","kraxmal → shakarlar","so‘lak"),("pepsin","oqsillar → peptidlar","oshqozon shirasi")]
y+=4;cws=[95,220,X1-X0-28-315];hx=X0+14
for k,r in enumerate([("ferment","nimani tezlashtiradi","qayerda")]+rows):
    yy=y+k*18
    box(p,R(hx,yy,X1-14,yy+17.5),PILL if k==0 else (LT if k%2 else (1,1,1)),rad=0)
    for j,t in enumerate(r): para(p,hx+sum(cws[:j])+8,yy+12.5,cws[j],t,9.8,bold=(k==0),color=NAVY if k==0 else BLK)
dashed(p,R(hx,y,X1-14,y+72),CY,0.02)
y+=80;card_frame(p,y0,y);print('p5 end',y)

# ================= PAGE 6 =================
p=newpage();y=66
y0=y;y=card_head(p,y0,3,"Ingibitorlar va katalitik zaharlar")
cols=[("Ingibitorlar",LY,ORG,"Reaksiyani {p:sekinlashtiradigan} moddalar. Ular ko‘pincha zararli jarayonlarni to‘xtatish uchun ataylab qo‘shiladi.",
       ["**korroziya ingibitorlari** — quvurlar, qozonlar, avtomobil sovutish suyuqligida temirning zanglashini sekinlashtiradi;",
        "**konservantlar va antioksidantlar** — oziq-ovqat va yog‘larning buzilishi, oksidlanishini sekinlashtiradi (masalan, C vitamini);",
        "**stabilizatorlar** — $H2O2$ eritmasining o‘z-o‘zidan parchalanishini sekinlashtiradi."]),
      ("Katalitik zaharlar",LR,RED,"Katalizator sirtini egallab, uning {p:faolligini yo‘qotadigan} moddalar.",
       ["**oltingugurt birikmalari** ($H2S$ va b.) Fe va Pt katalizatorlarni zaharlaydi — shuning uchun $NH3$ sintezida gazlar oldindan tozalanadi;",
        "**qo‘rg‘oshin birikmalari** avtomobil katalitik neytralizatorini ishdan chiqaradi — qo‘rg‘oshinli benzin shuning uchun ishlatilmaydi."])]
hs=[]
for k,(t,f,c,intro,items) in enumerate(cols):
    bx=X0+14+k*(cw+12);yy=para(p,bx+10,y+17,cw-20,t,11.5,color=c,bold=True)+1
    yy=para(p,bx+10,yy,cw-20,intro,10,lead=13)+2
    for it in items: yy=para(p,bx+10,yy,cw-20,it,9.8,bullet=True,lead=12.8)+2
    hs.append(yy)
hb=max(hs)-y+2
for k,(t,f,c,a,b) in enumerate(cols): bx=X0+14+k*(cw+12);dashed(p,R(bx,y,bx+cw,y+hb),c,0.05)
y+=hb+10
NOTE="{t:Esda tuting:} katalizator reaksiyada {p:sarflanmaydi}, ΔH ni o‘zgartirmaydi va muvozanatni siljitmaydi — faqat muvozanatga tezroq erishtiradi. Ingibitor esa katalizatorning «teskarisi» emas: u ko‘pincha faol zarrachalarni (masalan, erkin radikallarni) bog‘lab, reaksiya zanjirini uzadi."
hb=nlines(NOTE,10.2,450)*13.6+12
box(p,R(X0+14,y,X1-14,y+hb),LT,rad=0.1);para(p,X0+24,y+15,450,NOTE,10.2,lead=13.6)
y+=hb+8;card_frame(p,y0,y);y+=8

y0=y;y=card_head(p,y0,4,"Vant-Goff qoidasining chegarasi")
gx0,gx1=X0+44,X0+282;gy0,gy1=y+14,y+170
def r(T): return 2**((T-37)/10)/(1+math.exp((T-44)/2.2))
Ts=[i*0.25 for i in range(0,281)];rm=max(r(T) for T in Ts);Topt=max(Ts,key=r)
X=lambda T:gx0+(gx1-gx0)*T/70;Y=lambda v:gy1-(gy1-gy0)*v/1.35
c0=r(10)/2**((10-37)/10)
poly(p,[(X(T),Y(c0*2**((T-37)/10)/rm)) for T in Ts if c0*2**((T-37)/10)/rm<1.32],GRAY,1.1,dash="[4 2] 0")
poly(p,[(X(T),Y(r(T)/rm)) for T in Ts],OR2,2.2)
for T in (10,20,30,40,50,60):
    line(p,(X(T),gy1),(X(T),gy1+3),BLK,0.6);para(p,X(T)-5,gy1+12,30,str(T),8,color=GRAY)
line(p,(X(Topt),gy1),(X(Topt),Y(1)),MAR,0.8,"[2 2] 0")
para(p,X(Topt)-50,Y(0.93),80,"{r:optimum}",9)
axes(p,gx0,gy0,gx1,gy1,"t, °C","ferment ta’sirida tezlik")
para(p,X(50)+4,Y(1.20),100,"Vant-Goff",8.5,color=GRAY);para(p,X(50)+4,Y(1.20)+10,100,"bo‘yicha kutilgan",8.5,color=GRAY)
para(p,X(52),Y(0.32),100,"{r:denaturatsiya}",9)
lx=gx1+26;ly=gy0+6
for t in ["Qoida {p:taxminiy}: γ = 2–4 faqat taxminan 0–100 °C oralig‘ida va o‘rtacha $E_{a}$ li reaksiyalar uchun to‘g‘ri keladi.",
          "Ferment ishtirokidagi reaksiya avval qoidaga bo‘ysunadi, ≈37–40 °C da {p:eng tez} boradi.",
          "Yuqorida oqsil {p:denaturatsiyaga} uchraydi (shakli buziladi) — tezlik keskin tushadi, garchi qoida bo‘yicha ortishi kerak edi.",
          "Shuning uchun 41–42 °C dan yuqori isitma xavfli: organizm fermentlari ishlamay qoladi."]:
    ly=para(p,lx,ly,X1-14-lx,t,9.8,bullet=True,lead=12.8)+2
y=max(gy1+24,ly+2)
y=para(p,X0+14,y,470,"{t:Qo‘shimcha:} temperaturaning ta’sirini aniqroq {p:Arrenius tenglamasi} ifodalaydi: $k = A·e^{−Ea/RT}$. Unga ko‘ra $E_{a}$ qancha katta bo‘lsa, tezlik temperaturaga shuncha sezgir — shuning uchun γ har bir reaksiya uchun turlicha.",10.2)+3
y=para(p,X0+14,y,470,"{t:Hayotda:} muzlatgichda (+4 °C) ovqat xona temperaturasiga (+24 °C) nisbatan, γ = 2 bo‘lsa, $2^{2}$ = 4 marta sekin buziladi; bosimli qozonda suv ≈120 °C da qaynaydi — ovqat oddiy qozondagiga qaraganda bir necha marta tez pishadi.",10.2)
card_frame(p,y0,y-4);print('p6 end',y)
