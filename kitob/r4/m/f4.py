import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
import q_lib as Q
from q_lib import *
d=fitz.open('s3.pdf');p=d[0]
box(p,R(40,230,555,781),(1,1,1),rad=0)
# ================= card 1
y0=236;y=card_head(p,y0,1,"Qaytmas va qaytar reaksiyalar")
CL=(58,292);CR=(303,537)
def colbox(x0,x1,title,fill,col):
    box(p,R(x0,y,x1,y+196),fill,rad=0.06)
    w=tw(title,11.5);bx=(x0+x1)/2-w/2-10
    box(p,R(bx,y-7,bx+w+20,y+11),col,rad=0.5)
    para(p,bx+10,y+6.6,300,title,11.5,color=(1,1,1),bold=True)
colbox(*CL,"Qaytmas reaksiya  →",(1,0.965,0.93),ORG)
colbox(*CR,"Qaytar reaksiya  ⇄",(0.92,0.975,0.975),TEAL)
def sbox(x,yy,t,w=70):
    box(p,R(x,yy,x+w,yy+24),(1,1,1),PUR,rad=0.25,width=0.9)
    para(p,x+w/2-tw(t,10.5)/2,yy+15.8,200,t,10.5,color=NAVY)
sy=y+20
# left scheme
sbox(66,sy,"reagentlar");sbox(214,sy,"mahsulotlar")
arrow(p,(140,sy+12),(210,sy+12),ORG,3.2,8)
para(p,175-tw("faqat oldinga",8.5)/2,sy+5,100,"faqat oldinga",8.5,color=ORG)
para(p,175-tw("oxirigacha",8.5)/2,sy+25,100,"oxirigacha",8.5,color=GRAY)
# right scheme
sbox(311,sy,"reagentlar");sbox(459,sy,"mahsulotlar")
arrow(p,(385,sy+8),(455,sy+8),ORG,2.6,7)
arrow(p,(455,sy+17),(385,sy+17),PUR,1.6,6)
para(p,420-tw("to‘g‘ri (v_{1})",8.5)/2,sy+2,100,"to‘g‘ri (v_{1})",8.5,color=ORG)
para(p,420-tw("teskari (v_{2})",8.5)/2,sy+28,100,"teskari (v_{2})",8.5,color=PUR)
# bullets
by=sy+48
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
y+=205
# comparison table
rows=[["Taqqoslash","Qaytmas","Qaytar"],
 ["Strelka belgisi","→","⇄"],
 ["Yo‘nalishi","faqat bir tomonga","ikki tomonga bir vaqtda"],
 ["Oxirigacha boradimi?","ha — reagent tugaydi","yo‘q — muvozanat qaror topadi"],
 ["Oxirida idishda","asosan mahsulotlar","reagentlar + mahsulotlar"]]
y=table(p,58,y,[130,174,175],rows,size=9.8,lead=12,pad=3.6,aligns=['l','c','c'])
y+=7
box(p,R(58,y,537,y+30),LY,(0.95,0.8,0.2),rad=0.2,width=0.8)
para(p,66,y+12.5,465,"**Eslab qoling:** qaytar reaksiya {p:yopiq idishda} muvozanatga keladi. Agar mahsulot (gaz, cho‘kma) sistemadan chiqib ketsa, teskari reaksiya bo‘lmaydi va reaksiya oxirigacha boradi.",9.6,lead=11.8)
y+=37
card_frame(p,y0,y)
# ================= card 2
y0=y+7;yy=card_head(p,y0,2,"Tezlik va muvozanat")
para(p,62,yy+6,255,"Boshida faqat reagentlar bor: {p:v_{1} eng katta}, v_{2} = 0.",10.3,lead=13,bullet=True)
para(p,62,yy+33,255,"Mahsulot to‘planadi: {p:v_{2} ortadi}, v_{1} esa kamayadi.",10.3,lead=13,bullet=True)
para(p,62,yy+60,255,"{p:v_{1} = v_{2}} bo‘lganda — {p:kimyoviy muvozanat}: reaksiya to‘xtamaydi (dinamik), konsentratsiyalar o‘zgarmaydi.",10.3,lead=13,bullet=True)
gx0,gy0,gx1,gy1=345,yy-6,525,yy+78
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
