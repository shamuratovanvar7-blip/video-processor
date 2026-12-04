import mq
from q_lib import *
import q_lib
Q=[("Kimyoviy muvozanat holatida:",["reaksiya to‘xtaydi","v_{1} = v_{2}","konsentratsiyalar teng","faqat mahsulot bor"]),
("Qaysi reaksiya qaytmas?",["$N2$ + 3$H2$","$H2$ + $I2$","2$SO2$ + $O2$","$AgNO3$ + NaCl"]),
("Berilgan reaksiyaning K qiymati qaysi omilga bog‘liq?",["konsentratsiya","bosim","temperatura","katalizator"]),
("$N2$ + 3$H2$ ⇄ 2$NH3$ + Q. Muvozanatni o‘ngga siljitadi:",["t° ↑","p ↓","$NH3$ qo‘shish","p ↑"]),
("Bosim muvozanatga ta’sir qilmaydigan reaksiya:",["$N2$ + 3$H2$ ⇄ 2$NH3$","$N2O4$ ⇄ 2$NO2$","$H2$ + $I2$ ⇄ 2HI","2$SO2$ + $O2$ ⇄ 2$SO3$"]),
("Katalizator muvozanatga qanday ta’sir qiladi?",["siljitmaydi, tezroq erishiladi","o‘ngga siljitadi","chapga siljitadi","K ni oshiradi"]),
("$CaCO3$(q) ⇄ CaO(q) + $CO2$(g) − Q. O‘ngga siljitadi:",["p ↑","t° ↑","$CO2$ qo‘shish","CaO qo‘shish"]),
("$H2$ + $I2$ ⇄ 2HI: [$H2$] = [$I2$] = 0,2; [HI] = 0,8 mol/l. K = ?",["4","8","16","20"]),
("A + B ⇄ C, K = 5. C ⇄ A + B uchun K = ?",["5","0,2","25","−5"]),
("2A ⇄ B, K = 9. A ⇄ ½B uchun K = ?",["3","4,5","81","1/3"]),
("$N2$ + 3$H2$ ⇄ 2$NH3$; C($N2$) = 1 mol/l; muvozanatda [$NH3$] = 0,4. [$N2$] = ?",["0,8","0,6","0,4","0,2"]),
("$H2$ + $I2$ ⇄ 2HI, K = 16, Q = 4. Reaksiya:",["o‘ngga boradi","chapga boradi","muvozanatda","to‘xtaydi"]),
("2$SO2$ + $O2$ ⇄ 2$SO3$; C($SO2$) = 4 mol/l, 60% i sarflandi. [$SO3$] = ?",["1,6","1,2","2,4","4"]),
("Endotermik reaksiyada temperatura pasaytirilsa, muvozanat:",["o‘ngga siljiydi","siljimaydi","K ortadi","chapga siljiydi"]),
("$N2O4$ (rangsiz) ⇄ 2$NO2$ (jigarrang) − Q. Qizdirilsa rang:",["o‘chadi","to‘qlashadi","o‘zgarmaydi","oqaradi"])]
KEY="1B 2D 3C 4D 5C 6A 7B 8C 9B 10A 11A 12A 13C 14D 15B"
qw=(X1-X0-14)/2
def qh(q,o):
    ow=(qw-28)/2
    return nlines(q,9.8,qw-20)*12.4+max(nlines("A) "+o[0],9.5,ow-4),nlines("B) "+o[1],9.5,ow-4))*12+max(nlines("C) "+o[2],9.5,ow-4),nlines("D) "+o[3],9.5,ow-4))*12+8
def drawq(p,x,y,n,q,o):
    para(p,x,y,20,"{r:**"+str(n)+".**}",9.8)
    y=para(p,x+18,y,qw-20,q,9.8,lead=12.4)
    ow=(qw-28)/2
    for r in range(2):
        ys=[]
        for c in range(2):
            k=r*2+c;ys.append(para(p,x+22+c*ow,y,ow-4,"{n:"+"ABCD"[k]+")} "+o[k],9.5,lead=12))
        y=max(ys)
    return y+8
p=newpage();y=heading(p,66,"Mustaqil ishlash uchun test",size=22)
i=0
while i<len(Q):
    h=max(qh(*Q[j]) for j in range(i,min(i+2,len(Q))))
    if y+h>770: p=newpage();y=66
    for k in range(2):
        if i+k<len(Q): drawq(p,X0+4+k*(qw+14),y+10,i+k+1,*Q[i+k])
    if i: line(p,(X0+4,y-2),(X1-4,y-2),(0.80,0.90,0.92),0.5)
    y+=h;i+=2
y+=6
y0=y;y=card_head(p,y0,"✎","Qo‘shimcha masalalar (javoblari bilan)")
M=["A + B ⇄ 2C; dastlab [A] = [B] = 1 mol/l, muvozanatda [C] = 1 mol/l. K = ?  {t:(K = 4)}",
"$H2$ + $I2$ ⇄ 2HI, K = 64; dastlab C($H2$) = C($I2$) = 1 mol/l. [HI] = ?  {t:(1,6 mol/l)}",
"CO + $H2O$ ⇄ $CO2$ + $H2$, K = 1; dastlab C(CO) = C($H2O$) = 2 mol/l. [$CO2$] = ?  {t:(1 mol/l)}",
"$N2$ + 3$H2$ ⇄ 2$NH3$; dastlab C($N2$) = 4, C($H2$) = 9; muvozanatda [$NH3$] = 2 mol/l. α($H2$) = ?  {t:(33,3%)}"]
y=mq.steps(p,X0+12,y+4,X1-X0-24,M,10,13)
y+=2;card_frame(p,y0,y)
y+=8
box(p,R(X0,y,X1,y+44),LY,(0.89,0.72,0.0),rad=0.2,width=0.8)
para(p,X0+14,y+17,200,"{n:**Javoblar:**}",11)
ks=KEY.split();cw_=(X1-X0-110)/8
for k,t in enumerate(ks):
    para(p,X0+100+(k%8)*cw_,y+17+(k//8)*16,cw_,"{r:"+t[:-1]+"}"+t[-1],10.5,bold=True)
print('test end',y+44,len(q_lib.doc))
save('/home/user/video-processor/kitob/r4/h5/mq.pdf')
d=fitz.open('/home/user/video-processor/kitob/r4/h5/mq.pdf')
for i,pg in enumerate(d): pg.get_pixmap(dpi=100).save(f'/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/mq{i}.png')
