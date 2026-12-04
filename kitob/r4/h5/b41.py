import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/r4/h4");sys.path.insert(0,"/home/user/video-processor/kitob/r4/h5");sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from mol import *
import orb
from orb import GR,GRS,DB,DBS,LB,LBS
d=fitz.open("r4/h5/out3.pdf");SRC=fitz.open("r4/h5/out3.pdf")
WH=(1,1,1);NV=(0x1b/255,0x25/255,0x60/255);CY=(0,.8,1);MAR=(0.5,0,0.125)
def wipe(p,y0,y1,x0=36,x1=545): p.draw_rect(R(x0,y0,x1,y1),color=None,fill=WH)
def move(p,spi,y0,y1,ny,x0=36,x1=545):
    r=R(x0,y0,x1,y1);p.show_pdf_page(R(x0,ny,x1,ny+(y1-y0)),SRC,spi,clip=r)
def num(p,cx,cy,n):
    sh=p.new_shape();sh.draw_circle(P(cx,cy),11.2);sh.finish(color=None,fill=MAR);sh.commit()
    cv=rs.Canvas(p);w=cv.width([(str(n),'n')],11,True);cv.text(cx-w/2,cy+3.9,[(str(n),'n')],11,WH,True);cv.flush()
def card(p,x0,top,bot,n,title):
    sh=p.new_shape();sh.draw_rect(R(x0,top,x0+495,bot),radius=0.02);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0",fill=WH);sh.commit()
    cv=rs.Canvas(p);tw=cv.width(title,12.5)
    sh=p.new_shape();sh.draw_rect(R(x0+22.1,top+12.4,x0+40+tw+14,top+31.8),radius=0.5);sh.finish(color=None,fill=(1,1,0.4));sh.commit()
    cv.text(x0+40,top+26.4,title,12.5,(0,0,0));cv.flush();num(p,x0+20.6,top+22.15,n)
def T_(p,x,y,runs,size=9.5,col=NV,bold=False,center=False):
    cv=rs.Canvas(p);runs=runs if isinstance(runs,list) else [(runs,'n')];w=cv.width(runs,size,bold)
    cv.text(x-(w/2 if center else 0),y,runs,size,col,bold);cv.flush();return w
def box(p,x,y,n=1,red=False,w=17,h=19):
    sh=p.new_shape()
    for i in range(n):
        sh.draw_rect(R(x+i*w,y,x+(i+1)*w,y+h),radius=0.15)
    sh.finish(color=(0.85,0.2,0.15) if red else (0.15,0.2,0.45),width=1.0 if red else 0.8,fill=(1,0.92,0.9) if red else (0.93,0.95,1));sh.commit()
    for i in range(n):
        cx=x+i*w+w/2;sh=p.new_shape();sh.draw_line(P(cx,y+h-3.5),P(cx,y+4.5));sh.finish(color=(0.15,0.35,0.8),width=1.1)
        sh.draw_polyline([P(cx-2.6,y+7.2),P(cx,y+3.6),P(cx+2.6,y+7.2)]);sh.finish(color=(0.15,0.35,0.8),width=1.1,closePath=False);sh.commit()
    return x+n*w
def bullet(p,x,y):
    sh=p.new_shape();sh.draw_polyline([P(x,y-7),P(x+6,y-3.5),P(x,y)]);sh.finish(color=None,fill=(0.1,0.55,0.55),closePath=True);sh.commit()
def lines(p,x,y,items,size=10.5,lh=14.5):
    for it in items:
        if it[0]=="B": bullet(p,x,y);it=it[1:]
        for k,ln in enumerate(it): T_(p,x+10,y+k*lh,ln,size)
        y+=len(it)*lh+5
    return y
def energy(p,x,y,nunh,hyb):
    T_(p,x,y,[("C* (qo‘zg‘algan holat)",'n')],10.5,NV,True)
    yy=y+10;T_(p,x,yy+14,"2s",10);box(p,x+16,yy);T_(p,x+42,yy+14,"2p",10);box(p,x+60,yy,3)
    # arrow
    sh=p.new_shape();sh.draw_line(P(x+60,yy+22),P(x+60,yy+40));sh.finish(color=(0.1,0.6,0.6),width=1.2)
    sh.draw_polyline([P(x+56,yy+35),P(x+60,yy+41),P(x+64,yy+35)]);sh.finish(color=(0.1,0.6,0.6),width=1.2,closePath=False);sh.commit()
    T_(p,x+68,yy+35,hyb+"-gibridlanish",9.5,(0.1,0.5,0.5),True)
    y2=yy+48;nh=4-nunh;xe=box(p,x,y2,nh)
    sh=p.new_shape();sh.draw_rect(R(x-2,y2-2,xe+2,y2+19));sh.finish(color=GRS,width=1.2,dashes="[2 1.5] 0");sh.commit()
    T_(p,x+8+nh*7.5-10,y2+31,[(f"{nh} ta ",'n'),("sp",'n')]+([("2",'sup')] if hyb=="sp²" else []),8.5,GRS,True,True) if False else None
    x2=xe+18;box(p,x2,y2,nunh,True)
    T_(p,x+(xe-x)/2,y2+31,[(f"{nh} ta {hyb}",'n')],9.5,GRS,True,True)
    T_(p,x2+nunh*7.5,y2+31,[(f"{nunh} ta p",'n')],9.5,(0.8,0.15,0.1),True,True)
    T_(p,x2+nunh*7.5,y2+43,"qatnashmaydi",9,(0.8,0.15,0.1),True,True)
    T_(p,xe+5,y2+13,"+",11,NV,True)
# =============== 318 (idx 3): sp p-card at top, asetilen & vakillari shift down
p=d[3];wipe(p,70,788)
TOP=75;BOT=281
card(p,43.1,TOP,BOT,3,[("sp: C atomida 2 ta p-orbital gibridlanishda qatnashmaydi",'n')])
energy(p,62,TOP+56,2,"sp")
o=orb.O(p);c=P(300,TOP+125)
o.L(c,215,40,19,LB,LBS,0.85);o.L(c,270,46,19,DB,DBS,0.88)
o.L(c,180,54,25,GR,GRS);o.L(c,0,54,25,GR,GRS);o.el(c,180,32);o.el(c,0,32)
o.L(c,90,46,19,DB,DBS,0.9);o.L(c,35,40,19,LB,LBS,0.85);o.dot(c)
o.lab(c.x-60,c.y-18,"sp",10.5);o.lab(c.x+60,c.y-18,"sp",10.5);o.lab(c.x+14,c.y-50,[("p",'n'),("z",'sub')],9.5);o.lab(c.x+40,c.y-26,[("p",'n'),("y",'sub')],9.5)
o.lab(c.x-8,c.y+16,"C",10);o.done()
T_(p,c.x,BOT-12,"sp – yashil, p – ko‘k (90°)",8.5,(0.3,0.3,0.35),False,True)
lines(p,380,TOP+60,[("B",[("2 ta sp-orbital",'n')],[("→ 2 ta σ-bog‘",'n')]),("B",[("2 ta p-orbital",'n')],[("→ 2 ta π-bog‘ (C≡C)",'n')]),
      ("B",[("p",'n'),("y",'sub'),(" va p",'n'),("z",'sub'),(" o‘zaro va sp",'n')],[("o‘qiga perpendikulyar",'n')])])
move(p,3,70,403,TOP+216-5+5-0+0 if False else 291-5);num(p,63.75,320.2,4)
move(p,3,409,549,626-5);num(p,63.75,444.0-3.9+212+3.9,5)
# =============== 320 (idx 5): sp2 p-card after row card; Fazoviy shifts; aniqlash -> 322
p=d[5];wipe(p,331,788)
TOP=337;BOT=587
card(p,43.1,TOP,BOT,2,[("sp",'n'),("2",'sup'),(": C atomida 1 ta p-orbital gibridlanishda qatnashmaydi",'n')])
energy(p,62,TOP+62,1,"sp²")
o=orb.O(p);c=P(298,TOP+132)
o.L(c,270,52,20,LB,LBS,0.85)
for th in (90,210,330):
    q,ang,l=orb.scr(c,th,62,0.45);o.L(c,ang,l,27,GR,GRS);o.el(c,ang,l*0.55)
o.L(c,90,52,20,DB,DBS,0.9);o.el(c,90,30);o.dot(c)
o.lab(c.x+16,c.y-58,[("p",'n'),("z",'sub')],10.5);o.lab(c.x-66,c.y+30,[("sp",'n'),("2",'sup')],9.5);o.lab(c.x-10,c.y+16,"C",10)
o.done();T_(p,c.x,BOT-12,"sp² – bir tekislikda (120°), p – unga perpendikulyar",8.5,(0.3,0.3,0.35),False,True)
lines(p,385,TOP+66,[("B",[("3 ta sp",'n'),("2",'sup'),("-orbital",'n')],[("→ 3 ta σ-bog‘ (120°)",'n')]),("B",[("1 ta p-orbital",'n')],[("→ 1 ta π-bog‘ (C=C, C=O)",'n')]),
      ("B",[("p",'n'),("z",'sub'),(" sp",'n'),("2",'sup'),(" tekisligiga",'n')],[("perpendikulyar",'n')])])
move(p,5,332,492,597-5);num(p,63.75,597+21.1,3)
# =============== 321: Vakillari 2 -> 4
num(d[6],77.7,94.3,4)
# =============== 322 (idx 7): aniqlash sp2 card on top + 2-row gallery
p=d[7];wipe(p,70,792)
move(p,5,520,766,70);num(p,63.75,547.4-450,5)
cv=rs.Canvas(p);tt=[("sp",'n'),("2",'sup'),(" gibridlangan molekulalar",'n')];w=cv.width(tt,16)
sh=p.new_shape();sh.draw_rect(R(290.5-w/2-22,326,290.5+w/2+22,354.5),radius=0.5);sh.finish(color=None,fill=(0.7098,0.9176,0.9020));sh.commit()
cv.text(290.5-w/2,346,tt,16,(0,0,0));cv.flush()
def cell(p,x0,col,yT,h,tg,atoms,bonds,Lb,arcs,caption,Hr=10,Ar=12,brk=None,cw=238):
    xL=x0+col*cw;tags(p,xL+2,yT+2,tg)
    at={k:(P(xL+v[0],yT+v[1]),s) for k,(v,s) in atoms.items()}
    molecule(p,at,bonds,Lb,Hr=Hr,Ar=Ar)
    for (k,r,t0,t1,lab,dx,dy) in arcs: c=at[k][0];arc(p,c,r,t0,t1,lab,c.x+dx,c.y+dy,8.5)
    if brk: c=at["X"][0];bracket(p,c.x+brk[0],c.y+brk[1],c.x+brk[2],c.y+brk[3],brk[4])
    cv=rs.Canvas(p);w=cv.width(caption,10);cv.text(xL+cw/2-w/2,yT+h-4,caption,10,(0,0,0));cv.flush()
def T(a,b,c,e,s1=10,s2=9): return [(a,Y,s1,True),(b,G,s2,False),(c,B,s2,False),(e,B,s2,False)]
n=lambda t:[(t,'n')];sp2=lambda el:[(el+": sp",'n'),("2",'sup'),("-gibridlanish",'n')]
TRI=lambda a,b,c:[("X",90,"plane",a),("X",210,"plane",b),("X",330,"plane",c)]
Y0=362;H=213
cell(p,50,0,Y0,H,T([("C",'n'),("2",'sub'),("H",'n'),("4",'sub'),(" (etilen)",'n')],n("Ikkala C: sp²-gibridlanish"),n("Yassi molekula"),n("∠H–C–H ≈ 120°")),
     {"A":((140,118),"C"),"B":((196,118),"C")},[("A",0,"plane","B"),("A",120,"plane","H"),("A",240,"plane","H"),("B",180,"plane","A"),("B",60,"plane","H"),("B",300,"plane","H")],
     46,[],[("C",'n'),("2",'sub'),("H",'n'),("4",'sub'),(": 5σ + 1π (C=C)",'n')])
cell(p,50,1,Y0,H,T([("BCl",'n'),("3",'sub'),(" (bor xlorid)",'n')],sp2("B"),n("Teng tomonli uchburchak"),n("∠Cl–B–Cl = 120°")),
     {"X":((182,118),"B")},TRI("@Cl","@Cl","@Cl"),56,[("X",26,210,330,"120°",0,48)],[("BCl",'n'),("3",'sub'),(": 3σ, yolg‘iz juft yo‘q",'n')])
Y1=Y0+H
cell(p,50,0,Y1,H,T([("NO",'n'),("3",'sub'),("−",'sup'),(" (nitrat ion)",'n')],sp2("N"),n("Teng tomonli uchburchak"),n("∠O–N–O = 120°"),9.5,8.2),
     {"X":((176,122),"N")},TRI("@O","@O","@O"),48,[("X",26,210,330,"120°",0,48)],[("NO",'n'),("3",'sub'),("−",'sup'),(": 3σ + 1π (delokallangan)",'n')],brk=(-54,-74,54,58,"−"))
cell(p,50,1,Y1,H,T([("CO",'n'),("3",'sub'),("2−",'sup'),(" (karbonat ion)",'n')],sp2("C"),n("Teng tomonli uchburchak"),n("∠O–C–O = 120°"),9.5,8.2),
     {"X":((176,122),"C")},TRI("@O","@O","@O"),48,[("X",26,210,330,"120°",0,48)],[("CO",'n'),("3",'sub'),("2−",'sup'),(": 3σ + 1π (delokallangan)",'n')],brk=(-54,-74,54,58,"2−"))
# =============== 324 (idx 9): drop card5, shift 6,7 up, add aniqlash card from 318
p=d[9];wipe(p,244,792)
move(p,9,509,710,509-263);num(p,63.75,534.0-20.2+22.15-263-0.0 if False else 251+18.2,5)
move(p,9,714,786,714-263);num(p,63.75,456+18.2,6)
move(p,3,550,777,527-4.8);num(p,63.75,527+22.15,7)
# =============== 325 (idx 10): CH4|NH3, H2O|CH3OH bigger
p=d[10];wipe(p,285,786,56,548)
def cell5(col,row,tg,atoms,bonds,Lb,arcs,caption,Hr=11,Ar=13):
    xL=62+col*238;yT=290+row*247;tags(p,xL+2,yT+4,tg)
    at={k:(P(xL+v[0],yT+v[1]),s) for k,(v,s) in atoms.items()};molecule(p,at,bonds,Lb,Hr=Hr,Ar=Ar)
    for (k,r,t0,t1,lab,dx,dy) in arcs: c=at[k][0];arc(p,c,r,t0,t1,lab,c.x+dx,c.y+dy,9)
    cv=rs.Canvas(p);w=cv.width(caption,10.5);cv.text(xL+119-w/2,yT+232,caption,10.5,(0,0,0));cv.flush()
def T5(a,b,c,e): return [(a,Y,10.5,True),(b,G,9,False),(c,B,9,False),(e,B,9,False)]
TET=[("X",90,"plane","H"),("X",210,"plane","H"),("X",355,"front","H"),("X",305,"back","H")]
cell5(0,0,T5([("CH",'n'),("4",'sub'),(" (metan)",'n')],[("C: sp",'n'),("3",'sup'),("-gibridlanish",'n')],n("Geometriya: tetraedr"),n("∠H–C–H = 109,5°")),
      {"X":((150,130),"C")},TET,62,[("X",30,90,210,"109,5°",-48,-26)],[("CH",'n'),("4",'sub'),(" da 4 ta σ-bog‘ bor",'n')])
cell5(1,0,T5([("NH",'n'),("3",'sub'),(" (ammiak)",'n')],[("N: sp",'n'),("3",'sup'),("-gibridlanish",'n')],n("Trigonal piramida"),n("∠H–N–H ≈ 107°")),
      {"X":((150,128),"N")},[("X",90,"plane","lp"),("X",210,"plane","H"),("X",345,"front","H"),("X",300,"back","H")],60,[("X",28,210,345,"107°",-4,54)],
      [("NH",'n'),("3",'sub'),(": 3 ta σ-bog‘ + 1 erkin juft",'n')])
cell5(0,1,T5([("H",'n'),("2",'sub'),("O (suv)",'n')],[("O: sp",'n'),("3",'sup'),("-gibridlanish",'n')],n("Geometriya: burchakli"),n("∠H–O–H = 104,5°")),
      {"X":((150,118),"O")},[("X",110,"back","lp"),("X",70,"front","lp"),("X",215,"plane","H"),("X",325,"plane","H")],62,[("X",30,215,325,"104,5°",0,58)],
      [("H",'n'),("2",'sub'),("O: 2 ta σ-bog‘ + 2 erkin juft",'n')])
cell5(1,1,[([("CH",'n'),("3",'sub'),("OH (metanol)",'n')],Y,10.5,True),([("C va O: sp",'n'),("3",'sup')],G,9,False),([("C – tetraedr",'n')],B,9,False),([("O – burchakli",'n')],B,9,False)],
      {"A":((118,130),"C"),"B":((190,130),"O")},
      [("A",0,"plane","B"),("A",120,"plane","H"),("A",250,"front","H"),("A",215,"back","H"),("B",180,"plane","A"),("B",60,"plane","H"),("B",290,"front","lp"),("B",325,"back","lp")],
      44,[],[("CH",'n'),("3",'sub'),("OH: 5 ta σ-bog‘ + 2 erkin juft",'n')],Hr=10,Ar=12)
# =============== 330 (idx 15): remove p-orbital card
p=d[15];wipe(p,509,790)
OCT=lambda ax,dn,f,b:[("X",90,"plane",ax),("X",270,"plane",dn),("X",0,"plane","@F"),("X",180,"plane","@F"),("X",222,"front",f),("X",42,"back",b)]
cell(p,50,0,520,262,T([("BrF",'n'),("5",'sub'),(" (brom ftorid)",'n')],[("Br: sp",'n'),("3",'sup'),("d",'n'),("2",'sup'),("-gibridlanish",'n')],n("Kvadrat piramida"),n("1 ta yolg‘iz juft (pastda)")),
     {"X":((168,132),"Br")},OCT("@F","lp","@F","@F"),56,[],[("BrF",'n'),("5",'sub'),(": 5 ta σ-bog‘ + 1 yolg‘iz juft",'n')],Hr=9.5,Ar=13)
cell(p,50,1,520,262,T([("[SiF",'n'),("6",'sub'),("]",'n'),("2−",'sup'),(" (geksaftorosilikat)",'n')],[("Si: sp",'n'),("3",'sup'),("d",'n'),("2",'sup'),("-gibridlanish",'n')],n("Geometriya: oktaedr"),n("∠F–Si–F = 90°")),
     {"X":((168,132),"Si")},OCT("@F","@F","@F","@F"),56,[],[("[SiF",'n'),("6",'sub'),("]",'n'),("2−",'sup'),(": 6 ta σ-bog‘",'n')],Hr=9.5,Ar=13,brk=(-76,-86,76,86,"2−"))
d.save("r4/h5/out4.pdf",garbage=4,clean=True,deflate=True)
