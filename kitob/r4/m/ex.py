import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
import q_lib as Q
from q_lib import box,dashed,card_head,tri,NAVY,PUR,BLK,PILL,YEL,CY,RED,LT
from lsp import lpara,lwidth
d=fitz.open();p=d.new_page(width=594.96,height=841.92)
X0,X1=43.1,538.1
# --- yellow note (H3O+) at y 80..
box(p,R(X0,80,X1,80+54),YEL,rad=0.28)
lpara(p,X0+12,97,X1-X0-24,"{r:**Eslatma:**} suvli eritmada H^{+} ioni erkin holda bo‘lmaydi — u suv molekulasiga birikadi: {p:H^{+} + $H2O$ → $H3O$^{+}} (gidroksoniy ioni). Masalan: HCl + $H2O$ → $H3O$^{+} + Cl^{−}. Soddalik uchun tenglamalarda H^{+} deb yoziladi.",10.99,lead=14.5,color=BLK,sp=0.23)
# --- card: bosqichli konstantalar at y 200
def head(y0,num,title):
    w=lwidth(title,12.5)
    box(p,R(X0+22,y0+8,X0+44+w,y0+27.5),YEL,rad=0.5)
    sh=p.new_shape();sh.draw_circle(P(X0+20.75,y0+17.75),10.65);sh.finish(color=None,fill=Q.MAR);sh.commit()
    lpara(p,X0+20.75-lwidth(str(num),10.99,0)/2,y0+20.75,50,str(num),10.99,color=(1,1,1),sp=0)
    lpara(p,X0+36,y0+22.3,500,title,12.5,color=BLK)
    return y0+42
y=head(200,5,"Bosqichli dissotsilanish konstantalari")
tri(p,X0+12,y+2)
y=lpara(p,X0+24,y+2,X1-X0-34,"Ko‘p negizli kislotaning har bir bosqichi o‘z {p:dissotsilanish konstantasi} (K) bilan ifodalanadi. $H3PO4$ misolida (25 °C):",10.99,lead=14,color=BLK,sp=0.23)
cw=[70,250,155];tx=X0+(X1-X0-sum(cw))/2;ty=y-4
rows=[("Bosqich","Tenglama","K"),("1","$H3PO4$ ⇌ H^{+} + $H2PO4$^{−}","K_{1} = 7,1·10^{−3}"),("2","$H2PO4$^{−} ⇌ H^{+} + $HPO4$^{2−}","K_{2} = 6,2·10^{−8}"),("3","$HPO4$^{2−} ⇌ H^{+} + $PO4$^{3−}","K_{3} = 4,4·10^{−13}")]
for k,r in enumerate(rows):
    h=21
    xx=tx
    for j,t in enumerate(r):
        rr=R(xx,ty,xx+cw[j],ty+h)
        box(p,rr,PILL if k==0 else ((1,1,1) if k%2 else LT),rad=0)
        sh=p.new_shape();sh.draw_rect(rr);sh.finish(color=CY,width=0.6,dashes="[2 1.6] 0");sh.commit()
        col=NAVY if k==0 or j<2 else PUR
        lpara(p,xx+cw[j]/2-lwidth(t,10.5,0.4)/2,ty+14.3,400,t,10.5,color=col,sp=0.4)
        xx+=cw[j]
    ty+=h
y=ty+10
# K1>K2>K3 pill
t="K_{1} > K_{2} > K_{3}";w=lwidth(t,13.5,0.6)
box(p,R((X0+X1)/2-w/2-18,y,(X0+X1)/2+w/2+18,y+24),(1,1,1),PUR,rad=0.35,width=0.9)
lpara(p,(X0+X1)/2-w/2,y+16.6,300,t,13.5,color=NAVY,sp=0.6)
y+=38
for s in ["Har keyingi bosqichda K taxminan {p:10^{5} marta kichik}: manfiy zaryadi ortgan ion H^{+} ni kuchliroq tortadi — «Nega keyingi bosqich qiyinroq?» savoliga raqamli javob.",
          "Shuning uchun $H3PO4$ eritmasida asosan H^{+} va $H2PO4$^{−} bo‘ladi, $PO4$^{3−} ionlari juda kam.",
          "Boshqa misollar: $H2CO3$ — K_{1} = 4,5·10^{−7}, K_{2} = 4,7·10^{−11}; $H2SO3$ — K_{1} = 1,4·10^{−2}, K_{2} = 6,3·10^{−8}."]:
    tri(p,X0+12,y)
    y=lpara(p,X0+24,y,X1-X0-34,s,10.99,lead=14,color=BLK,sp=0.23)+3
print('card bottom',y)
d.save('ex.pdf')
