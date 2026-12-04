import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/r4/h4");sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from mol import *
d=fitz.open("r4/h4/out4.pdf");SRC=fitz.open("r4/h4/out4.pdf")
def shift(pi,moves):
    p=d[pi]
    for y0,y1,dy in moves: p.draw_rect(R(36,y0-1,560,y1+1),color=None,fill=(1,1,1))
    for y0,y1,dy in moves:
        r=R(36,y0-1,560,y1+1);p.show_pdf_page(R(r.x0,r.y0+dy,r.x1,r.y1+dy),SRC,pi,clip=r)
shift(4,[(411,450,-28),(490,677,-50)]);shift(12,[(382,421,-10),(459,646,-34)])
def cell(p,col,yT,h,tg,cen,bonds,Lb,arcs,caption,Hr=8.5,Ar=11,dy=0):
    xL=62+col*238;tags(p,xL+2,yT+2,tg)
    c=P(xL+178,yT+(h-14)/2+dy);at={"X":(c,cen)}
    molecule(p,at,[("X",)+b for b in bonds],Lb,Hr=Hr,Ar=Ar)
    for (r,t0,t1,lab,dx,ddy) in arcs: arc(p,c,r,t0,t1,lab,c.x+dx,c.y+ddy,8)
    cv=rs.Canvas(p);w=cv.width(caption,10);cv.text(xL+119-w/2,yT+h-2,caption,10,(0,0,0));cv.flush()
def T(a,b,c,e): return [(a,Y,9.5,True),(b,G,8,False),(c,B,8,False),(e,B,8,False)]
n=lambda t:[(t,'n')]
hyb=lambda el,s:[(el+": "+s,'n')]
# ---- 319 top card: sp
p=d[4];p.draw_rect(R(60,80,546,270),color=None,fill=(1,1,1))
cell(p,0,94,172,T([("BeCl",'n'),("2",'sub'),(" (berilliy xlorid)",'n')],n("Be: sp-gibridlanish"),n("Geometriya: chiziqli"),n("∠Cl–Be–Cl = 180°")),
     "Be",[(0,"plane","@Cl"),(180,"plane","@Cl")],60,[(24,0,180,"180°",0,-30)],[("BeCl",'n'),("2",'sub'),(": 2 ta σ-bog‘, yolg‘iz juft yo‘q",'n')],dy=8)
cell(p,1,94,172,T([("CO",'n'),("2",'sub'),(" (karbonat angidrid)",'n')],n("C: sp-gibridlanish"),n("Geometriya: chiziqli"),[("O=C=O: 2σ + 2π",'n')]),
     "C",[(0,"plane","@O"),(180,"plane","@O")],60,[(22,0,180,"180°",0,-28)],[("CO",'n'),("2",'sub'),(": 2 ta σ-bog‘ va 2 ta π-bog‘",'n')],dy=8)
# ---- 319 bottom: sp2
p.draw_rect(R(56,630,546,792),color=None,fill=(1,1,1))
cell(p,0,636,148,T([("BF",'n'),("3",'sub'),(" (bor ftorid)",'n')],[("B: sp",'n'),("2",'sup'),("-gibridlanish",'n')],n("Teng tomonli uchburchak"),n("∠F–B–F = 120°")),
     "B",[(90,"plane","@F"),(210,"plane","@F"),(330,"plane","@F")],48,[(20,210,330,"120°",0,34)],[("BF",'n'),("3",'sub'),(": 3 ta σ-bog‘, yassi",'n')],dy=4)
cell(p,1,636,148,T([("H",'n'),("2",'sub'),("C=O (formaldegid)",'n')],[("C: sp",'n'),("2",'sup'),("-gibridlanish",'n')],n("Yassi uchburchak"),n("∠H–C–H ≈ 120°")),
     "C",[(90,"plane","@O"),(210,"plane","H"),(330,"plane","H")],48,[(20,210,330,"≈120°",0,34)],[("H",'n'),("2",'sub'),("CO: 3σ + 1π",'n')],dy=4)
# ---- 327 bottom: sp3d
p=d[12];p.draw_rect(R(56,615,546,792),color=None,fill=(1,1,1))
EQ=lambda a,b,c:[(180,"plane",a),(335,"front",b),(25,"back",c)]
cell(p,0,618,164,T([("PCl",'n'),("5",'sub'),(" (fosfor(V) xlorid)",'n')],[("P: sp",'n'),("3",'sup'),("d-gibridlanish",'n')],n("Trigonal bipiramida"),n("90° va 120°")),
     "P",[(90,"plane","@Cl"),(270,"plane","@Cl")]+EQ("@Cl","@Cl","@Cl"),44,[(18,90,180,"90°",-26,-22)],[("PCl",'n'),("5",'sub'),(": 5 ta σ-bog‘",'n')])
cell(p,1,618,164,T([("SF",'n'),("4",'sub'),(" (oltingugurt ftorid)",'n')],[("S: sp",'n'),("3",'sup'),("d-gibridlanish",'n')],n("Shakli: seesaw (qiyshiq)"),n("1 ta yolg‘iz juft (ekvatorda)")),
     "S",[(90,"plane","@F"),(270,"plane","@F")]+EQ("lp","@F","@F"),50,[],[("SF",'n'),("4",'sub'),(": 4 ta σ-bog‘ + 1 yolg‘iz juft",'n')])
# ---- 329 bottom: sp3d2
p=d[14];p.draw_rect(R(56,672,546,792),color=None,fill=(1,1,1))
OCT=lambda ax,f,b:[(90,"plane",ax),(270,"plane",ax),(0,"plane","@F"),(180,"plane","@F"),(222,"front",f),(42,"back",b)]
cell(p,0,668,116,T([("SF",'n'),("6",'sub'),(" (oltingugurt ftorid)",'n')],[("S: sp",'n'),("3",'sup'),("d",'n'),("2",'sup'),("-gibridlanish",'n')],n("Geometriya: oktaedr"),n("∠F–S–F = 90°")),
     "S",OCT("@F","@F","@F"),38,[],[("SF",'n'),("6",'sub'),(": 6 ta σ-bog‘",'n')],Hr=7.5,Ar=10)
cell(p,1,668,116,T([("XeF",'n'),("4",'sub'),(" (ksenon ftorid)",'n')],[("Xe: sp",'n'),("3",'sup'),("d",'n'),("2",'sup'),("-gibridlanish",'n')],n("Kvadrat (yassi)"),n("2 ta yolg‘iz juft (o‘qda)")),
     "Xe",OCT("lp","@F","@F"),38,[],[("XeF",'n'),("4",'sub'),(": 4 ta σ-bog‘ + 2 yolg‘iz juft",'n')],Hr=7.5,Ar=10)
d.save("r4/h4/out5.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h4/out5.pdf")
o[4].get_pixmap(dpi=110,clip=R(40,60,560,300)).save("r4/h4/z1.png")
for i,(a,b,nm) in enumerate(((4,655,"z2"),(12,630,"z3"),(14,665,"z4"))):
    o[a].get_pixmap(dpi=110,clip=R(40,b,560,800)).save(f"r4/h4/{nm}.png")
