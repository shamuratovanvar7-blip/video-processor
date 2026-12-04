import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/r4/h4");sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from mol import *
d=fitz.open("r4/h5/out2.pdf")
def cell(p,x0,col,yT,h,tg,atoms,bonds,Lb,arcs,caption,Hr=9,Ar=11,brk=None,cw=238):
    xL=x0+col*cw;tags(p,xL+2,yT+2,tg)
    at={k:(P(xL+v[0],yT+v[1]),s) for k,(v,s) in atoms.items()}
    molecule(p,at,bonds,Lb,Hr=Hr,Ar=Ar)
    for (k,r,t0,t1,lab,dx,dy) in arcs: c=at[k][0];arc(p,c,r,t0,t1,lab,c.x+dx,c.y+dy,8.5)
    if brk:
        c=at["X"][0];x0b,y0b,x1b,y1b,ch=brk;bracket(p,c.x+x0b,c.y+y0b,c.x+x1b,c.y+y1b,ch)
    cv=rs.Canvas(p);w=cv.width(caption,10);cv.text(xL+cw/2-w/2,yT+h-2,caption,10,(0,0,0));cv.flush()
def T(a,b,c,e,s1=9.5,s2=8.5): return [(a,Y,s1,True),(b,G,s2,False),(c,B,s2,False),(e,B,s2,False)]
n=lambda t:[(t,'n')];sp2=lambda el:[(el+": sp",'n'),("2",'sup'),("-gibridlanish",'n')]
TRI=lambda a,b,c:[("X",90,"plane",a),("X",210,"plane",b),("X",330,"plane",c)]
# ---------- 321: remove table, add SO2 | SO3
p=d[6];p.draw_rect(R(50,633,560,792),color=None,fill=(1,1,1))
cell(p,62,0,640,148,T([("SO",'n'),("2",'sub'),(" (oltingugurt(IV) oksid)",'n')],sp2("S"),n("Shakli: burchakli"),n("∠O–S–O ≈ 119°")),
     {"X":((178,72),"S")},[("X",90,"plane","lp"),("X",210,"plane","@O"),("X",330,"plane","@O")],46,[("X",22,210,330,"119°",0,40)],
     [("SO",'n'),("2",'sub'),(": 2σ + 2π, 1 yolg‘iz juft",'n')])
cell(p,62,1,640,148,T([("SO",'n'),("3",'sub'),(" (oltingugurt(VI) oksid)",'n')],sp2("S"),n("Teng tomonli uchburchak"),n("∠O–S–O = 120°")),
     {"X":((178,72),"S")},TRI("@O","@O","@O"),46,[("X",22,210,330,"120°",0,40)],[("SO",'n'),("3",'sub'),(": 3σ + 3π, yassi",'n')])
# ---------- 322: remove 4 cards, sp2 gallery
p=d[7];p.draw_rect(R(36,70,545,792),color=None,fill=(1,1,1))
cv=rs.Canvas(p);tt=[("sp",'n'),("2",'sup'),(" gibridlangan molekulalar",'n')];w=cv.width(tt,16)
sh=p.new_shape();sh.draw_rect(R(290.5-w/2-22,78,290.5+w/2+22,106.5),radius=0.5);sh.finish(color=None,fill=(0.7098,0.9176,0.9020));sh.commit()
cv.text(290.5-w/2,98,tt,16,(0,0,0));cv.flush()
H=224;Y0=118;X0=50
cell(p,X0,0,Y0,H,T([("C",'n'),("2",'sub'),("H",'n'),("4",'sub'),(" (etilen)",'n')],n("Ikkala C: sp²-gibridlanish"),n("Yassi molekula"),n("∠H–C–H ≈ 120°"),10,9),
     {"A":((140,124),"C"),"B":((196,124),"C")},[("A",0,"plane","B"),("A",120,"plane","H"),("A",240,"plane","H"),("B",180,"plane","A"),("B",60,"plane","H"),("B",300,"plane","H")],
     46,[],[("C",'n'),("2",'sub'),("H",'n'),("4",'sub'),(": 5σ + 1π (C=C)",'n')],Hr=10,Ar=12)
cell(p,X0,1,Y0,H,T([("BCl",'n'),("3",'sub'),(" (bor xlorid)",'n')],sp2("B"),n("Teng tomonli uchburchak"),n("∠Cl–B–Cl = 120°"),10,9),
     {"X":((182,124),"B")},TRI("@Cl","@Cl","@Cl"),58,[("X",26,210,330,"120°",0,48)],[("BCl",'n'),("3",'sub'),(": 3σ, yolg‘iz juft yo‘q",'n')],Hr=10,Ar=12)
Y1=Y0+H
cell(p,X0,0,Y1,H,T([("NO",'n'),("3",'sub'),("−",'sup'),(" (nitrat ion)",'n')],sp2("N"),n("Teng tomonli uchburchak"),n("∠O–N–O = 120°"),9.5,8.2),
     {"X":((176,128),"N")},TRI("@O","@O","@O"),48,[("X",26,210,330,"120°",0,48)],[("NO",'n'),("3",'sub'),("−",'sup'),(": 3σ + 1π (delokallangan)",'n')],Hr=10,Ar=12,brk=(-54,-74,54,58,"−"))
cell(p,X0,1,Y1,H,T([("CO",'n'),("3",'sub'),("2−",'sup'),(" (karbonat ion)",'n')],sp2("C"),n("Teng tomonli uchburchak"),n("∠O–C–O = 120°"),9.5,8.2),
     {"X":((176,128),"C")},TRI("@O","@O","@O"),48,[("X",26,210,330,"120°",0,48)],[("CO",'n'),("3",'sub'),("2−",'sup'),(": 3σ + 1π (delokallangan)",'n')],Hr=10,Ar=12,brk=(-54,-74,54,58,"2−"))
Y2=Y1+H
cell(p,X0,0,Y2,H,T([("O",'n'),("3",'sub'),(" (ozon)",'n')],sp2("Markaziy O"),n("Shakli: burchakli"),n("∠O–O–O ≈ 117°"),10,9),
     {"X":((182,124),"O")},[("X",90,"plane","lp"),("X",210,"plane","@O"),("X",330,"plane","@O")],54,[("X",26,210,330,"117°",0,48)],[("O",'n'),("3",'sub'),(": 2σ + 1π, 1 yolg‘iz juft",'n')],Hr=10,Ar=12)
cell(p,X0,1,Y2,H,T([("COCl",'n'),("2",'sub'),(" (fosgen)",'n')],sp2("C"),n("Yassi uchburchak"),n("∠Cl–C–Cl ≈ 112°"),10,9),
     {"X":((182,124),"C")},TRI("@O","@Cl","@Cl"),56,[("X",26,214,326,"≈112°",0,48)],[("COCl",'n'),("2",'sub'),(": 3σ + 1π (C=O)",'n')],Hr=10,Ar=12)
d.save("r4/h5/out3.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h5/out3.pdf")
from PIL import Image
ims=[]
for i in (6,7):
    pix=o[i].get_pixmap(dpi=100);ims.append(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
S=Image.new('RGB',(ims[0].width*2,ims[0].height),'white')
for j,im in enumerate(ims):S.paste(im,(j*im.width,0))
S.save('Kimyo_4-qism_321_322_oldindan.png')
