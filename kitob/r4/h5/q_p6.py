from q_lib import *
p=newpage();y=66
y0=y;y=card_head(p,y0,1,"Vant-Goff qoidasining chegarasi")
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
card_frame(p,y0,y-4);y+=4;print('vg end',y)

