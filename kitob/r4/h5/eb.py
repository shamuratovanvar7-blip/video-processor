import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/r4/h5")
from orb import *
import mol
d=fitz.open("r4/h5/out1.pdf")
# ================= ETHYLENE (321, idx 6)
p=d[6];p.draw_rect(R(64,382,545,602),color=None,fill=(1,1,1));o=O(p)
def sp2C(c,toC,hs,before):
    for th in hs:
        q,ang,l=scr(c,th,48,0.72);o.L(c,ang,l-2,22,GR,GRS);o.el(c,ang,l*0.55)
    q,ang,l=scr(c,toC,40 if before else 1)
    if before: o.L(c,ang,l,22,GR,GRS);o.el(c,ang,l*0.55)
def Hs(c,hs):
    for th in hs: o.ball(scr(c,th,52,0.72)[0],10)
y0=482
# before
C1=P(128,y0);C2=P(240,y0)
for c in (C1,C2): o.halo(c,54,50)
for c in (C1,C2): o.L(c,270,38,19,LB,LBS,0.85);o.el(c,270,24)
sp2C(C1,0,(120,240),True);sp2C(C2,180,(60,300),True)
for c in (C1,C2): o.L(c,90,38,19,DB,DBS,0.9);o.el(c,90,24);o.dot(c)
Hs(C1,(120,240));Hs(C2,(60,300))
o.lab(C1.x-9,C1.y+15,"C",10);o.lab(C2.x+9,C2.y+15,"C",10)
o.lab(C1.x+16,C1.y-40,[("p",'n'),("z",'sub')],9.5);o.lab(C2.x+16,C2.y-40,[("p",'n'),("z",'sub')],9.5)
o.lab(C1.x+44,C1.y+22,[("sp",'n'),("2",'sup')],9.5);o.lab(C2.x+44,C2.y+30,[("sp",'n'),("2",'sup')],9.5)
o.arrow(300,330,y0)
# after
D1=P(400,y0);D2=P(488,y0)
o.halo(P(444,y0),100,74)
o.caps(P(D1.x,y0+30),P(D2.x,y0+30),13,DB,DBS,0.75,inset=6)
sp2C(D1,0,(120,240),False);sp2C(D2,180,(60,300),False)
o.ell(D1,D2,13,GR,GRS,0.92,ext=4)
o.caps(P(D1.x,y0-30),P(D2.x,y0-30),13,DB,DBS,0.9,inset=6)
for c in (D1,D2): o.dot(c)
Hs(D1,(120,240));Hs(D2,(60,300))
o.lab(444,y0+4,"σ",12,(1,1,1));o.lab(444,y0-26,"π",12,(1,1,1));o.lab(444,y0+34,"π",12,(1,1,1))
o.lab(D1.x+8,D1.y+16,"C",10);o.lab(D2.x-8,D2.y+16,"C",10)
o.lab(184,588,[("sp",'n'),("2",'sup'),("-orbitallar (yashil) + p",'n'),("z",'sub'),(" (ko‘k)",'n')],8.5,GREY,False)
o.lab(444,588,"5 σ-bog‘ + 1 π-bog‘ (C=C)",8.5,GREY,False)
o.done()
# ================= BENZENE (322, idx 7)
p=d[7];p.draw_rect(R(50,553,531,753),color=None,fill=(1,1,1));o=O(p)
K=0.55;RH=44
def benz(cx,cy,before):
    Cs=[scr(P(cx,cy),60*i,RH,K)[0] for i in range(6)]
    ths=[60*i for i in range(6)]
    far=[i for i in range(6) if math.sin(math.radians(ths[i]))>0.1]
    if before:
        for c in Cs: o.L(c,270,28,11,LB,LBS,0.8)
    # C-H
    for i,c in enumerate(Cs):
        q,ang,l=scr(c,ths[i],26,K);o.L(c,ang,l+1,14,GR,GRS)
    # C-C sigma
    for i in range(6):
        a,b=Cs[i],Cs[(i+1)%6]
        if before:
            for x,y in ((a,b),(b,a)):
                ang=math.degrees(math.atan2(-(y.y-x.y),y.x-x.x));l=math.hypot(y.x-x.x,y.y-x.y);o.L(x,ang,l*0.45,13,GR,GRS)
        else: o.ell(a,b,7.5,GR,GRS,0.92,ext=1)
    if before:
        for c in Cs: o.L(c,90,28,11,DB,DBS,0.88)
    for c in Cs: o.dot(c,1.8)
    for i,c in enumerate(Cs): o.ball(scr(c,ths[i],32,K)[0],8)
    return Cs
cy=664
benz(160,cy,True)
o.lab(160,cy-58,[("p",'n'),("z",'sub'),(" – har bir C da 1 ta",'n')],8.5,NV,True)
o.arrow(262,302,cy)
o.ring(P(410,cy+30),RH*0.95,RH*K*0.95,4,DB,DBS,0.55)
benz(410,cy,False)
o.ring(P(410,cy-30),RH*0.95,RH*K*0.95,4,DB,DBS,0.8)
o.lab(410,cy-62,"π-bulut (delokallangan)",8.5,NV,True)
o.lab(160,746,[("sp",'n'),("2",'sup'),(" σ-skelet + 6 ta p",'n'),("z",'sub'),("-orbital",'n')],8.5,GREY,False)
o.lab(410,746,"12 σ-bog‘ + umumiy π-bulut (6e⁻)",8.5,GREY,False)
o.done()
# ================= ETHANE (324, idx 9)
p=d[9];p.draw_rect(R(48,106,284,224),color=None,fill=(1,1,1))
mol.OR=GR;mol.ORS=GRS;mol.ATC["H"]=(HR,HRS)
a1=P(124,158);a2=P(198,158)
mol.molecule(p,{"A":(a1,"C"),"B":(a2,"C")},[("A",0,"plane","B"),("A",120,"plane","H"),("A",235,"front","H"),("A",200,"back","H"),
   ("B",180,"plane","A"),("B",60,"plane","H"),("B",305,"front","H"),("B",340,"back","H")],37,Hr=9,Ar=10.5)
o=O(p);o.lab(160,218,[("sp",'n'),("3",'sup'),(" (yashil) + 1s H (qizil): 7 ta σ-bog‘",'n')],8.5,GREY,False);o.done()
d.save("r4/h5/out2.pdf",garbage=4,clean=True,deflate=True)
q=fitz.open("r4/h5/out2.pdf")
q[6].get_pixmap(dpi=120,clip=R(50,370,560,625)).save("r4/h5/e.png")
q[7].get_pixmap(dpi=120,clip=R(40,540,545,780)).save("r4/h5/b.png")
q[9].get_pixmap(dpi=120,clip=R(40,50,560,250)).save("r4/h5/t.png")
