import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/r4/h4");sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from mol import *
d=fitz.open("r4/h4/out3.pdf");p=d[10]
p.draw_rect(R(56,285,545,781),color=None,fill=(1,1,1))
def cap(xL,yT,runs):
    cv=rs.Canvas(p);w=cv.width(runs,10);cv.text(xL+119-w/2,yT+152,runs,10,(0,0,0));cv.flush()
def cell(col,row,tg,atoms,bonds,Lb,arcs,caption,Hr=9,Ar=11):
    xL=62+col*238;yT=288+row*163
    tags(p,xL+2,yT+4,tg)
    at={k:(P(xL+v[0],yT+v[1]),s) for k,(v,s) in atoms.items()}
    molecule(p,at,bonds,Lb,Hr=Hr,Ar=Ar)
    for (k,r,t0,t1,lab,dx,dy) in arcs:
        c=at[k][0];arc(p,c,r,t0,t1,lab,c.x+dx,c.y+dy,8)
    cap(xL,yT,caption)
s3=lambda t:[(t,'n')]
def T(title,hyb,geo,ang):
    return [(title,Y,9.5,True),(hyb,G,8,False),(geo,B,8,False),(ang,B,8,False)]
sp3=lambda e:[(e,'n'),("-sp",'n'),("3",'sup')]
TET=lambda tip="H":[("X",90,"plane",tip),("X",210,"plane",tip),("X",355,"front",tip),("X",305,"back",tip)]
# row 0
cell(0,0,T([("CH",'n'),("4",'sub'),(" (metan)",'n')],[("C: sp",'n'),("3",'sup'),("-gibridlanish",'n')],s3("Geometriya: tetraedr"),s3("∠H–C–H = 109,5°")),
     {"X":((178,76),"C")},TET(),50,[("X",25,90,210,"109,5°",-40,-22)],[("CH",'n'),("4",'sub'),(" da 4 ta σ-bog‘ bor",'n')])
cell(1,0,T([("SiH",'n'),("4",'sub'),(" (silan)",'n')],[("Si: sp",'n'),("3",'sup'),("-gibridlanish",'n')],s3("Geometriya: tetraedr"),s3("∠H–Si–H = 109,5°")),
     {"X":((178,76),"Si")},TET(),51,[("X",26,90,210,"109,5°",-41,-22)],[("SiH",'n'),("4",'sub'),(" da 4 ta σ-bog‘ bor",'n')])
# row 1
cell(0,1,T([("NH",'n'),("3",'sub'),(" (ammiak)",'n')],[("N: sp",'n'),("3",'sup'),("-gibridlanish",'n')],s3("Trigonal piramida"),s3("∠H–N–H ≈ 107°")),
     {"X":((178,76),"N")},[("X",90,"plane","lp"),("X",210,"plane","H"),("X",345,"front","H"),("X",300,"back","H")],48,
     [("X",22,210,345,"107°",-4,44)],[("NH",'n'),("3",'sub'),(": 3 ta σ-bog‘ + 1 erkin juft",'n')])
cell(1,1,T([("H",'n'),("2",'sub'),("O (suv)",'n')],[("O: sp",'n'),("3",'sup'),("-gibridlanish",'n')],s3("Geometriya: burchakli"),s3("∠H–O–H = 104,5°")),
     {"X":((178,70),"O")},[("X",110,"back","lp"),("X",70,"front","lp"),("X",215,"plane","H"),("X",325,"plane","H")],50,
     [("X",24,215,325,"104,5°",0,48)],[("H",'n'),("2",'sub'),("O: 2 ta σ-bog‘ + 2 erkin juft",'n')])
# row 2
cell(0,2,T([("CCl",'n'),("4",'sub'),(" (tetraxlormetan)",'n')],[("C: sp",'n'),("3",'sup'),("-gibridlanish",'n')],s3("Geometriya: tetraedr"),s3("∠Cl–C–Cl = 109,5°")),
     {"X":((178,78),"C")},TET("@Cl"),48,[],[("CCl",'n'),("4",'sub'),(" da 4 ta σ-bog‘ (C–Cl) bor",'n')])
cell(1,2,[([("CH",'n'),("3",'sub'),("OH (metanol)",'n')],Y,9.5,True),([("C va O: sp",'n'),("3",'sup')],G,8,False),([("C – tetraedr",'n')],B,8,False),([("O – burchakli",'n')],B,8,False)],
     {"A":((146,80),"C"),"B":((208,80),"O")},
     [("A",0,"plane","B"),("A",120,"plane","H"),("A",250,"front","H"),("A",215,"back","H"),
      ("B",180,"plane","A"),("B",60,"plane","H"),("B",290,"front","lp"),("B",325,"back","lp")],38,[],
     [("CH",'n'),("3",'sub'),("OH: 5 ta σ-bog‘ + 2 erkin juft",'n')],Hr=8,Ar=10)
d.save("r4/h4/out4.pdf",garbage=4,clean=True,deflate=True)
fitz.open("r4/h4/out4.pdf")[10].get_pixmap(dpi=110).save("Kimyo_4-qism_325_oldindan.png")
