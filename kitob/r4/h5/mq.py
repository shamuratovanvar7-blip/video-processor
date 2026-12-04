import q_lib
q_lib.BOOK0=383
from q_lib import *
MSRC=fitz.open("/home/user/video-processor/kitob/r4/m/s5.pdf")
def newpage():
    bk=q_lib.BOOK0+len(q_lib.doc)
    p=q_lib.doc.new_page(width=W,height=H)
    tpl=1 if bk%2 else 0
    p.show_pdf_page(R(0,0,W,60),MSRC,tpl,clip=R(0,0,W,60))
    p.show_pdf_page(R(0,783,W,H),MSRC,tpl,clip=R(0,783,W,H))
    cx=546.0 if bk%2 else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.85),17.9);sh.finish(color=(0,.8,1),fill=YEL,width=1.1);sh.commit()
    cv=rs.Canvas(p);s_=str(bk);w=cv.width([(s_,'n')],14);cv.text(cx-w/2,810.8,[(s_,'n')],14,BLK);cv.flush()
    return p
q_lib.newpage=newpage
def frac(p,cx,yb,num,den,size=11,col=NAVY):
    w=max(tw(num,size),tw(den,size))
    para(p,cx-tw(num,size)/2,yb-6,300,num,size,color=col)
    line(p,(cx-w/2-2,yb-2.5),(cx+w/2+2,yb-2.5),col,0.8)
    para(p,cx-tw(den,size)/2,yb+10,300,den,size,color=col)
    return cx+w/2+2
def info(p,x,y,w,s,fill=LY,edge=(0.95,0.8,0.2),size=9.8):
    h=nlines(s,size,w-16)*size*1.25+10
    box(p,R(x,y,x+w,y+h),fill,edge,rad=0.15,width=0.8)
    para(p,x+8,y+size+3.5,w-16,s,size,lead=size*1.25);return y+h
def steps(p,x,y,w,items,size=10.2,lead=13.4):
    for k,s in enumerate(items):
        sh=p.new_shape();sh.draw_circle(P(x+7,y-3.6),7);sh.finish(color=None,fill=TEAL);sh.commit()
        para(p,x+7-tw(str(k+1),9,True)/2,y-0.4,20,str(k+1),9,color=(1,1,1),bold=True)
        y=para(p,x+20,y,w-20,s,size,lead=lead)+3
    return y
# ======================= PAGE 383
p=newpage();y=heading(p,66,"15.7-§ Muvozanat masalalari",sub="Q va K, ulush va unum, sanoat, test",size=24)
# ---- card 1: Q va K
y0=y;y=card_head(p,y0,1,"Reaksiya qaysi tomonga boradi? (Q va K)")
y=para(p,X0+12,y+4,X1-X0-24,"{p:**Reaksiya nisbati (Q)**} K bilan bir xil yoziladi, lekin unga {p:hozirgi (ixtiyoriy)} konsentratsiyalar qo‘yiladi. Q ni K bilan solishtirib, reaksiya qaysi tomonga borishini oldindan aytish mumkin.",10.3,lead=13.4)
cx=X0+70;frac(p,cx-8,y+16,"[C]^{c}·[D]^{d}","[A]^{a}·[B]^{b}");para(p,X0+14,y+18,40,"Q =",11,color=NAVY)
bw=(X1-X0-150-16)/3;bx=X0+140
for k,(t1,t2,c,f) in enumerate((("Q < K","→ o‘ngga boradi",ORG,(1,0.95,0.9)),("Q = K","muvozanatda",TEAL,LT),("Q > K","← chapga boradi",PUR,(0.96,0.92,0.98)))):
    x=bx+k*(bw+8);box(p,R(x,y-2,x+bw,y+34),f,c,rad=0.2,width=0.9)
    para(p,x+bw/2-tw(t1,12,True)/2,y+13,100,t1,12,color=c,bold=True)
    para(p,x+bw/2-tw(t2,9.6)/2,y+27,200,t2,9.6,color=NAVY)
y+=46
box(p,R(X0+10,y,X1-10,y+64),(0.97,0.99,1),CY,rad=0.08,width=0.6)
para(p,X0+18,y+14,300,"{n:**Misol.**} $H2$ + $I2$ ⇄ 2HI, K = 16.",10.3)
para(p,X0+18,y+30,300,"Idishda: [$H2$] = [$I2$] = 0,2; [HI] = 0,4 mol/l.",10.3)
xx=frac(p,X0+310,y+30,"[HI]^{2}","[$H2$]·[$I2$]",10.5);para(p,X0+268,y+32,40,"Q =",10.5,color=NAVY)
para(p,xx+4,y+32,200,"= 0,16 / 0,04 = {p:**4**}",10.5,color=NAVY)
para(p,X0+18,y+54,470,"Q = 4 < K = 16 → reaksiya {p:o‘ngga} boradi: HI yana hosil bo‘ladi, $H2$ va $I2$ kamayadi.",10.3)
y+=74;card_frame(p,y0,y)
# ---- card 2: K dan konsentratsiya
y0=y+8;y=card_head(p,y0,2,"K ma’lum: muvozanat konsentratsiyalarini topish")
y=para(p,X0+12,y+4,X1-X0-24,"Reagentdan {p:x} mol/l sarflangan deb olamiz, hamma moddalarni x orqali yozamiz va K ifodasiga qo‘yamiz.",10.3,lead=13.4)
y+=2;yq=para(p,X0+12,y+10,X1-X0-24,"{n:**Masala.**} $H2$ + $I2$ ⇄ 2HI, K = 16. Dastlab C($H2$) = C($I2$) = 1 mol/l. Muvozanat konsentratsiyalarini toping.",10.3)
y=yq-4
yt=table(p,X0+12,y,[92,62,62,62],[["modda","$H2$","$I2$","HI"],["D (dastlab)","1","1","0"],["S / hosil","−x","−x","+2x"],["M (muvozanat)","1 − x","1 − x","2x"]],size=9.8,lead=12,pad=4,aligns=['l','c','c','c'])
sx=X0+310
yy=y+16
para(p,sx,yy+2,40,"K =",10.5,color=NAVY);xx=frac(p,sx+52,yy,"(2x)^{2}","(1 − x)^{2}",10.5);para(p,xx+4,yy+2,100,"= 16",10.5,color=NAVY)
yy=steps(p,sx,yy+30,X1-12-sx,["Ikkala tomondan ildiz: 2x / (1 − x) = 4","2x = 4 − 4x → 6x = 4 → {p:x ≈ 0,67}","[$H2$] = [$I2$] = {p:0,33}; [HI] = {p:1,33} mol/l"],10,13)
y=max(yt,yy)+4
y=info(p,X0+12,y,X1-X0-24,"**Tekshirish:** 1,33² / (0,33 · 0,33) ≈ 16 ✔.  Agar K ifodasining ikkala qismi to‘liq kvadrat bo‘lsa — ildiz olib, kvadrat tenglamadan qochamiz.")
y+=8;card_frame(p,y0,y)
# ---- card: algoritm
y0=y+8;y=card_head(p,y0,"★","Muvozanat masalasini yechish algoritmi")
st=[("1","Tenglama","koeffitsiyentlarni tekshiring"),("2","D–S–M jadvali","dastlab / sarflandi / muvozanat"),("3","x orqali","koeffitsiyent nisbatida yozing"),("4","K ga qo‘yish","x ni toping"),("5","Tekshirish","javobni K ga qo‘yib ko‘ring")]
bw=(X1-X0-24-4*12)/5
for k,(n,t,s_) in enumerate(st):
    x=X0+12+k*(bw+12)
    box(p,R(x,y,x+bw,y+62),LT if k%2==0 else (1,0.97,0.9),TEAL if k%2==0 else ORG,rad=0.15,width=0.8)
    sh=p.new_shape();sh.draw_circle(P(x+bw/2,y+12),8);sh.finish(color=None,fill=MAR);sh.commit()
    para(p,x+bw/2-tw(n,9.5,True)/2,y+15.4,20,n,9.5,color=(1,1,1),bold=True)
    para(p,x+3,y+33,bw-6,t,9.6,lead=11.5,bold=True,align='c',color=NAVY)
    para(p,x+3,y+46,bw-6,s_,8.4,lead=10,align='c',color=GRAY)
    if k<4: arrow(p,(x+bw+1.5,y+31),(x+bw+10.5,y+31),ORG,1.6,5)
y+=70
y=info(p,X0+12,y,X1-X0-24,"**Maslahat:** jadvalda reagentlar uchun «−», mahsulotlar uchun «+» ishorasi qo‘yiladi; o‘zgarishlar (S) doim {p:koeffitsiyentlarga proporsional}, dastlabki va muvozanat konsentratsiyalari esa ixtiyoriy bo‘lishi mumkin.")
y+=8;card_frame(p,y0,y)
print('383 end',y)
# ======================= PAGE 384
p=newpage();y=66
y0=y;y=card_head(p,y0,3,"Reaksiyaga kirgan ulush (%) va unum")
y=para(p,X0+12,y+4,X1-X0-24,"{p:**Reaksiyaga kirgan ulush**} (α) — reagentning necha foizi sarflanganini ko‘rsatadi. {p:**Unum**} (η) — haqiqatda hosil bo‘lgan mahsulotning nazariy (to‘liq reaksiyadagi) miqdorga nisbati.",10.3,lead=13.4)
for k,(a,num,den) in enumerate((("α =","S","D"),("η =","amaliy miqdor","nazariy miqdor"))):
    x=X0+60+k*220;para(p,x,y+16,40,a,11,color=NAVY);xx=frac(p,x+28+tw(num,11)/2,y+14,num,den,11);para(p,xx+4,y+16,80,"· 100%",11,color=NAVY)
y+=33
box(p,R(X0+10,y,X1-10,y+78),(0.97,0.99,1),CY,rad=0.06,width=0.6)
para(p,X0+18,y+15,470,"{n:**Misol 1.**} $N2$ + 3$H2$ ⇄ 2$NH3$; dastlab C($N2$) = 2, C($H2$) = 6 mol/l; muvozanatda [$NH3$] = 1,6 mol/l.",10.3)
steps(p,X0+20,y+34,460,["$NH3$ hosil bo‘ldi 1,6 → S($N2$) = 1,6 · 1/2 = {p:0,8}; S($H2$) = 1,6 · 3/2 = {p:2,4}",
 "α($N2$) = 0,8 / 2 · 100% = {p:40%};  α($H2$) = 2,4 / 6 · 100% = {p:40%}",
 "Nazariy: 2 mol/l $N2$ to‘liq reaksiyaga kirsa 4 mol/l $NH3$ → η = 1,6 / 4 · 100% = {p:40%}"],10,13.4)
y+=84
box(p,R(X0+10,y,X1-10,y+78),(0.97,0.99,1),CY,rad=0.06,width=0.6)
para(p,X0+18,y+15,470,"{n:**Misol 2.**} 2$SO2$ + $O2$ ⇄ 2$SO3$; dastlab C($SO2$) = 4, C($O2$) = 3 mol/l; $SO2$ ning {p:60%} i sarflandi. K = ?",10.3)
steps(p,X0+20,y+34,460,["S($SO2$) = 4 · 0,6 = 2,4;  S($O2$) = 1,2;  hosil bo‘lgan $SO3$ = 2,4",
 "[$SO2$] = 4 − 2,4 = {p:1,6};  [$O2$] = 3 − 1,2 = {p:1,8};  [$SO3$] = {p:2,4} mol/l",
 "K = 2,4² / (1,6² · 1,8) = 5,76 / 4,608 = {p:1,25}"],10,13.4)
y+=84;card_frame(p,y0,y)
# ---- card 4: ammiak sanoati
y0=y+6;y=card_head(p,y0,4,"Ammiak sintezi: nazariya va zavod sharoiti")
para(p,X0+12,y+2,470,"$N2$(g) + 3$H2$(g) ⇄ 2$NH3$(g) + Q    (ekzotermik, 4 mol gaz → 2 mol gaz)",10.5,color=NAVY)
y=table(p,X0+10,y+10,[86,118,108,163],[["Omil","Le-Shatelye bo‘yicha","Zavodda","Nima uchun?"],
 ["Temperatura","past bo‘lsin (ekzotermik)","450–500 °C","past t° da reaksiya juda sekin — murosa tanlanadi"],
 ["Bosim","yuqori bo‘lsin (4 → 2 mol)","200–300 atm","unum ortadi; juda yuqori bosim qimmat va xavfli"],
 ["Katalizator","muvozanatni siljitmaydi","Fe (+ $K2O$, $Al2O3$)","muvozanatga tez erishiladi"],
 ["Konsentratsiya","$NH3$ ni chiqarish","$NH3$ suyultirib ajratiladi","$N2$ va $H2$ qayta aylanadi (sirkulyatsiya)"]],size=9.4,lead=11.3,pad=3.4)
y+=8;card_frame(p,y0,y)
# ---- card 5: inert gaz
y0=y+6;y=card_head(p,y0,5,"Inert gaz (Ar, He) qo‘shilsa nima bo‘ladi?")
cw=(X1-X0-34)/2
for k,(t,s,c) in enumerate((("Hajm o‘zgarmas (V = const)","Moddalar konsentratsiyasi o‘zgarmaydi → muvozanat {p:siljimaydi}.",TEAL),("Bosim o‘zgarmas (p = const)","Hajm ortadi, gazlar suyuladi — bu {p:bosim kamayishi} kabi: gaz mollari {p:ko‘p} tomonga siljiydi.",ORG))):
    x=X0+12+k*(cw+10)
    dashed(p,R(x,y,x+cw,y+52),c,0.12,(1,1,1))
    box(p,R(x+6,y+5,x+cw-6,y+21),c,rad=0.5);para(p,x+cw/2-tw(t,9.8,True)/2,y+16.6,300,t,9.8,color=(1,1,1),bold=True)
    para(p,x+8,y+33,cw-16,s,10,lead=12)
y+=58;card_frame(p,y0,y)
# ---- card 6: qisqa jadval
y0=y+6;y=card_head(p,y0,6,"Le-Shatelye prinsipi — bir qarashda")
L=[("Reagent C ↑","→ o‘ngga"),("Mahsulot C ↑","← chapga"),("t° ↑","endotermik tomonga"),("t° ↓","ekzotermik tomonga")]
Rr=[("p ↑","gaz mollari kam tomonga"),("p ↓","gaz mollari ko‘p tomonga"),("Katalizator","siljimaydi"),("Inert gaz (V = const)","siljimaydi")]
cws=[(X1-X0-24)*f for f in (0.2,0.3,0.2,0.3)]
yb=table(p,X0+12,y,cws,[["Ta’sir","Siljish","Ta’sir","Siljish"]]+[[L[k][0],L[k][1],Rr[k][0],Rr[k][1]] for k in range(4)],size=9.4,lead=11,pad=3)
y=yb+8;card_frame(p,y0,y)
print('384 end',y)
