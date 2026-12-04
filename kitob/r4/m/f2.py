import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
import q_lib as Q
from q_lib import para,tri,poly,line,NAVY,BLK,PUR
d=fitz.open('r4/m/s1.pdf')
W=(1,1,1)
def cover(p,r,c=W): p.draw_rect(r,color=None,fill=c)
def eqline(p,cx,yb,s,size=10.99,sp=1.7,color=NAVY):
    segs=Q.parse(s,color)
    cv=rs.Canvas(p);chars=[]
    for t,st,b,c in segs:
        for chh in t: chars.append((chh,st,b,c))
    ws=[cv.width([(c[0],c[1])],size,c[2]) for c in chars]
    tot=sum(ws)+sp*(len(chars)-1);x=cx-tot/2
    for (chh,st,b,c),w in zip(chars,ws):
        cv.text(x,yb,[(chh,st)],size,c,b);x+=w+sp
    cv.flush()
# ---------- 375 table equations
p=d[13]
CELL={'L':(196,360.5),'R':(361.5,526.5)}
for side,ytop,kind in (('R',291.2,'nh'),('L',375.9,'nh'),('L',460.7,'no'),('L',559.7,'no'),('L',643.7,'nh')):
    x0,x1=CELL[side];cover(p,R(x0+1,ytop+0.3,x1-1,ytop+29.6))
    cx=(x0+x1)/2
    if kind=='nh': eqline(p,cx,ytop+11.4,"$N2$(g) + 3$H2$(g) ⇄ 2$NH3$(g)");eqline(p,cx,ytop+25.4,"+ Q")
    else: eqline(p,cx,ytop+11.4,"$N2$(g) + $O2$(g) ⇄ 2NO(g)");eqline(p,cx,ytop+25.4,"− Q")
# ---------- 379 text
rep(d[17],"keyinchalik yana kamayadi","keyinchalik kamayadi")
# ---------- 365
p=d[3]
cover(p,R(55,233.5,525,284.5))
para(p,60,248.2,462,"Muvozanat konstantasi (K) deb muvozanat holatida mahsulotlar konsentratsiyalari ko‘paytmasining reagentlar konsentratsiyalari ko‘paytmasiga nisbatiga aytiladi; har bir konsentratsiya tenglamadagi {p:koeffitsiyentiga teng darajaga} ko‘tariladi.",10.99,lead=14.3,color=NAVY)
cover(p,R(52,287,526,336.5))
tri(p,53.6,300.3,BLK)
para(p,66,300.3,455,"Berilgan reaksiya uchun {p:K} faqat **temperaturaga** bog‘liq; konsentratsiya va bosimga bog‘liq emas. Har bir reaksiyaning K qiymati moddalar **tabiatiga** bog‘liq.",10.99,lead=14)
tri(p,53.6,331.8,BLK)
para(p,66,331.8,455,"{p:K} ni ifodalashda **faqat muvozanat holatidagi** konsentratsiyalardan foydalaniladi.",10.99)
cover(p,R(52,692,527,737))
para(p,53.2,703.5,470,"A va B o‘zaro reaksiyaga kirishib C va D hosil bo‘lganda, bitta moddaning o‘zgarishidan qolganlarining o‘zgarishini koeffitsiyentlar nisbati bo‘yicha topamiz. Reagentlar uchun {p:S} — sarflangan, mahsulotlar uchun — {p:hosil bo‘lgan} konsentratsiya. Dastlab mahsulot bo‘lmasa, hosil bo‘lgani uning muvozanat konsentratsiyasiga ({p:M}) teng.",10.99,lead=14.2)
# ---------- 363 box
p=d[1]
cover(p,R(55,657.5,319,747.5))
y=674
for t in ["Muvozanat {p:dinamik}: to‘g‘ri va teskari reaksiyalar to‘xtamaydi.","Konsentratsiyalar {p:o‘zgarmaydi}, lekin ular {p:teng bo‘lishi shart emas}.","Muvozanat faqat {p:yopiq sistemada} va o‘zgarmas sharoitda saqlanadi."]:
    tri(p,59,y,BLK);y=para(p,71,y,240,t,10,lead=13)+3
# ---------- 371 icons
p=d[9]
cover(p,R(52,552,134,612));cover(p,R(138,550,202,640))
# rocks + flame
for pts,c in (([(72,588),(76,578),(86,575),(92,582),(90,590)],(0.86,0.85,0.80)),([(88,590),(92,577),(102,573),(110,581),(108,590)],(0.80,0.79,0.74)),([(80,586),(86,566),(96,563),(100,574),(94,586)],(0.92,0.91,0.87))):
    poly(p,pts,(0.45,0.45,0.42),0.8,fill=c,close=True)
sh=p.new_shape();sh.draw_polyline([P(84,598),P(88,591),P(92,596),P(96,589),P(100,598)]);sh.finish(color=None,fill=(0.95,0.45,0.1),closePath=True);sh.commit()
line(p,(74,599),(110,599),(0.45,0.3,0.2),2)
para(p,92-Q.tw("Ohaktoshning",10)/2,611,100,"Ohaktoshning",10,color=BLK)
para(p,92-Q.tw("parchalanishi",10)/2,623,100,"parchalanishi",10,color=BLK)
# cloud + lightning
sh=p.new_shape()
for cx,cy,r in ((160,566,8),(171,562,10),(181,567,7)): sh.draw_circle(P(cx,cy),r)
sh.finish(color=None,fill=(0.78,0.80,0.84));sh.commit()
poly(p,[(170,572),(163,586),(169,586),(164,600),(178,582),(171,582),(176,572)],(0.85,0.55,0.0),0.8,fill=(1,0.85,0.1),close=True)
para(p,170-Q.tw("$N2 + O2 → 2NO$",9.5)/2,611,100,"$N2 + O2 → 2NO$",9.5,color=BLK)
para(p,170-Q.tw("(chaqmoqda)",10)/2,623,100,"(chaqmoqda)",10,color=BLK)
d.save('r4/m/s2.pdf',garbage=4,deflate=True)
