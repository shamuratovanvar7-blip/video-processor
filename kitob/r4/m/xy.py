import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
import q_lib as Q
from q_lib import box,dashed,NAVY,PUR,BLK,YEL,PILL,MAR
from lsp import lpara,lwidth
d=fitz.open();p=d.new_page(width=594.96,height=841.92)
X0,X1=43.1,538.1
def head(y0,num,title):
    w=lwidth(title,12.5)
    box(p,R(X0+22,y0+8,X0+44+w,y0+27.5),YEL,rad=0.5)
    sh=p.new_shape();sh.draw_circle(P(X0+20.75,y0+17.75),10.65);sh.finish(color=None,fill=MAR);sh.commit()
    lpara(p,X0+20.75-lwidth(str(num),10.99,0)/2,y0+20.75,50,str(num),10.99,color=(1,1,1),sp=0)
    lpara(p,X0+36,y0+22.3,500,title,12.5,color=BLK)
def tri(x,y):
    sh=p.new_shape();sh.draw_polyline([P(x,y-7.5),P(x+6.5,y-3.75),P(x,y)]);sh.finish(color=None,fill=Q.TEAL,closePath=True);sh.commit()
def ctr(y,s,size=12,col=NAVY,sp=0.75):
    lpara(p,(X0+X1)/2-lwidth(s,size,sp)/2,y,700,s,size,color=col,sp=sp)
y0=75
head(y0,2,"Algebraik usul: oksidlovchi — x, qaytaruvchi — y")
y=y0+46;tri(X0+12,y-1)
y=lpara(p,X0+24,y,X1-X0-34,"Oksidlovchi ($KMnO4$) oldiga {p:x}, qaytaruvchi ($C2H5OH$) oldiga {p:y} koeffitsient qo‘yamiz. Qolgan moddalarning koeffitsientlari atomlar balansidan x va y orqali topiladi:",10.99,lead=14.2,color=BLK,sp=0.23)
by=y-4;box(p,R(X0+12,by,X1-12,by+26),(1,1,1),PUR,rad=0.35,width=0.9)
ctr(by+17.5,"{p:x} $KMnO4$ + {p:y} $C2H5OH$ + $H2SO4$ → $MnSO4$ + $CH3COOH$ + $K2SO4$ + $H2O$",11.5)
sy=by+36
steps=["{r:**1.**} Mn, K va C balansidan: $MnSO4$ — {p:x}; $K2SO4$ — {p:0,5x}; $CH3COOH$ — {p:y}.",
"{r:**2.**} S balansidan: $H2SO4$ = x + 0,5x = {p:1,5x}.",
"{r:**3.**} H balansidan: 6y + 2·1,5x = 4y + 2·n($H2O$) ⇒ n($H2O$) = {p:y + 1,5x}.",
"{r:**4.**} O balansidan: 4x + y + 4·1,5x = 4x + 2y + 4·0,5x + n($H2O$) ⇒ n($H2O$) = {p:4x − y}.",
"{r:**5.**} y + 1,5x = 4x − y ⇒ 2y = 2,5x ⇒ y = 1,25x. Butun son bo‘lishi uchun {p:x = 4}, {p:y = 5}."]
yy=sy+16
for s in steps: yy=lpara(p,X0+22,yy,X1-X0-44,s,10.99,lead=14.2,color=NAVY,sp=0.3)+2
box(p,R(X0+12,sy,X1-12,yy-6),(0.93,0.975,0.975),Q.CY,rad=0.06,width=0.6)
yy=sy+16
for s in steps: yy=lpara(p,X0+22,yy,X1-X0-44,s,10.99,lead=14.2,color=NAVY,sp=0.3)+2
print('split',yy+1);by=yy+8;box(p,R(X0+12,by,X1-12,by+26),(1,1,1),PUR,rad=0.35,width=0.9)
ctr(by+17.5,"4$KMnO4$ + 5$C2H5OH$ + 6$H2SO4$ → 4$MnSO4$ + 5$CH3COOH$ + 2$K2SO4$ + 11$H2O$",11.5)
y=by+44;tri(X0+12,y-1)
y=lpara(p,X0+24,y,X1-X0-34,"Tekshirish (O): chapda 16 + 5 + 24 = 45; o‘ngda 16 + 10 + 8 + 11 = 45. Koeffitsientlar nisbati {p:x : y = 4 : 5} — bu oksidlovchi va qaytaruvchi o‘rtasidagi elektronlar almashinuvi (4·5 = 5·4 = 20 e^{−}) bilan mos keladi.",10.99,lead=14.2,color=BLK,sp=0.23)
y1=y+4;dashed(p,R(X0,y0,X1,y1))
print('card',y0,y1)
d.save('xy.pdf')
