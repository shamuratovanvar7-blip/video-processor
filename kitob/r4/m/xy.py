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
y=lpara(p,X0+24,y,X1-X0-34,"Oksidlovchi ($KMnO4$) oldiga {p:x}, qaytaruvchi ($HCl$) oldiga {p:y} koeffitsient qo‘yamiz. Qolgan moddalarning koeffitsientlari atomlar balansidan x va y orqali topiladi:",10.99,lead=14.2,color=BLK,sp=0.23)
by=y-4;box(p,R(X0+12,by,X1-12,by+26),(1,1,1),PUR,rad=0.35,width=0.9)
ctr(by+17.5,"{p:x} $KMnO4$ + {p:y} $HCl$ → $KCl$ + $MnCl2$ + $Cl2$ + $H2O$",11.5)
sy=by+36
steps=["{r:**1.**} K va Mn balansidan: $KCl$ — {p:x}; $MnCl2$ — {p:x}.",
"{r:**2.**} O balansidan: 4x = n($H2O$) ⇒ n($H2O$) = {p:4x}.",
"{r:**3.**} H balansidan: y = 2·4x ⇒ {p:y = 8x}.",
"{r:**4.**} Cl balansidan: y = x + 2x + 2·n($Cl2$) ⇒ n($Cl2$) = (8x − 3x) : 2 = {p:2,5x}.",
"{r:**5.**} Butun son bo‘lishi uchun {p:x = 2} ⇒ {p:y = 16}; n($Cl2$) = 5; n($H2O$) = 8."]
yy=sy+16
for s in steps: yy=lpara(p,X0+22,yy,X1-X0-44,s,10.99,lead=14.2,color=NAVY,sp=0.3)+2
box(p,R(X0+12,sy,X1-12,yy-6),(0.93,0.975,0.975),Q.CY,rad=0.06,width=0.6)
yy=sy+16
for s in steps: yy=lpara(p,X0+22,yy,X1-X0-44,s,10.99,lead=14.2,color=NAVY,sp=0.3)+2
print('split',yy+1);by=yy+8;box(p,R(X0+12,by,X1-12,by+26),(1,1,1),PUR,rad=0.35,width=0.9)
ctr(by+17.5,"2$KMnO4$ + 16$HCl$ → 2$KCl$ + 2$MnCl2$ + 5$Cl2$ + 8$H2O$",11.5)
y=by+44;tri(X0+12,y-1)
y=lpara(p,X0+24,y,X1-X0-34,"Tekshirish (Cl): chapda 16; o‘ngda 2 + 4 + 10 = 16. 16 ta $HCl$ dan {p:10 tasi} qaytaruvchi (5$Cl2$ hosil qiladi), {p:6 tasi} esa tuz hosil qilishga (muhit) sarflanadi. Elektronlar: 2·5 = 10·1 = 10 e^{−}.",10.99,lead=14.2,color=BLK,sp=0.23)
y1=y+4;dashed(p,R(X0,y0,X1,y1))
print('card',y0,y1)
d.save('xy.pdf')
