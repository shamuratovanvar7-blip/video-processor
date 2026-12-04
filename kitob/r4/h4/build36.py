import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/r4/h4");sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from mol import *
d=fitz.open(sys.argv[1] if len(sys.argv)>1 else "r4/h4/out1.pdf")
W=lambda p,r:p.draw_rect(r,color=None,fill=(1,1,1))
def sp3(c,bonds,center="X"): return [(center,a,k,t) for a,k,t in bonds]
TET=lambda lp=0:[(90,"plane","lp" if lp>=1 else "H"),(210,"plane","H"),(355,"front","H"),(305,"back","H")]
# ===== 325
p=d[10]
# CH4
W(p,R(108,283,502,445));c=P(350,372)
tags(p,118,300,[([("CH",'n'),("4",'sub'),(" (metan)",'n')],Y,10,True),([("C: sp",'n'),("3",'sup'),("-gibridlanish",'n')],G,8.5,False),
                ([("Geometriya: tetraedr",'n')],B,8.5,False),([("∠H–C–H = 109,5°",'n')],B,8.5,False)])
molecule(p,{"X":(c,"C")},sp3(c,TET()),56,Hr=10,Ar=12);arc(p,c,28,90,210,"109,5°",c.x-44,c.y-24)
# NH3
W(p,R(108,472,502,603));c=P(350,528)
tags(p,118,486,[([("NH",'n'),("3",'sub'),(" (ammiak)",'n')],Y,10,True),([("N: sp",'n'),("3",'sup'),("-gibridlanish",'n')],G,8.5,False),
                ([("Geometriya: trigonal piramida",'n')],B,8.5,False),([("∠H–N–H ≈ 107°",'n')],B,8.5,False)])
molecule(p,{"X":(c,"N")},sp3(c,[(90,"plane","lp"),(210,"plane","H"),(345,"front","H"),(300,"back","H")]),50,Hr=10,Ar=12)
arc(p,c,26,210,345,"107°",c.x-4,c.y+46)
# H2O
W(p,R(108,618,502,761));c=P(350,678)
tags(p,118,640,[([("H",'n'),("2",'sub'),("O (suv)",'n')],Y,10,True),([("O: sp",'n'),("3",'sup'),("-gibridlanish",'n')],G,8.5,False),
                ([("Geometriya: burchakli",'n')],B,8.5,False),([("∠H–O–H = 104,5°",'n')],B,8.5,False)])
molecule(p,{"X":(c,"O")},sp3(c,[(110,"back","lp"),(70,"front","lp"),(215,"plane","H"),(325,"plane","H")]),52,Hr=10,Ar=12)
arc(p,c,28,215,325,"104,5°",c.x,c.y+50)
# ===== 326
p=d[11]
W(p,R(62,60,298,222));c=P(208,146)
tags(p,66,66,[([("NH",'n'),("4",'sub'),("+",'sup'),(" (ammoniy)",'n')],Y,9.5,True),([("N: sp",'n'),("3",'sup'),(", tetraedr",'n')],G,8,False),([("∠ = 109,5°",'n')],B,8,False)])
molecule(p,{"X":(c,"N")},sp3(c,TET()),46,Hr=9,Ar=11);bracket(p,c.x-56,c.y-62,c.x+62,c.y+58)
W(p,R(302,60,538,222));c=P(452,146)
tags(p,306,66,[([("H",'n'),("3",'sub'),("O",'n'),("+",'sup'),(" (gidroniy)",'n')],Y,9.5,True),([("O: sp",'n'),("3",'sup'),(", piramida",'n')],G,8,False),([("∠ ≈ 113°",'n')],B,8,False)])
molecule(p,{"X":(c,"O")},sp3(c,[(90,"plane","lp"),(210,"plane","H"),(345,"front","H"),(300,"back","H")]),44,Hr=9,Ar=11);bracket(p,c.x-56,c.y-62,c.x+60,c.y+58)
# HCl
W(p,R(108,250,502,393));c=P(360,322)
tags(p,118,262,[([("HCl (vodorod xlorid)",'n')],Y,10,True),([("Cl: sp",'n'),("3",'sup'),("-gibridlanish",'n')],G,8.5,False),
                ([("Bog‘: H(1s) + Cl(sp",'n'),("3",'sup'),(") → σ",'n')],B,8.5,False),([("Cl da 3 ta yolg‘iz juft",'n')],B,8.5,False)])
molecule(p,{"X":(c,"Cl")},sp3(c,[(180,"plane","H"),(60,"plane","lp"),(320,"front","lp"),(290,"back","lp")]),56,Hr=10,Ar=13)
# ethane
W(p,R(62,425,298,557));a1=P(150,497);a2=P(214,497)
molecule(p,{"A":(a1,"C"),"B":(a2,"C")},[("A",0,"plane","B"),("A",120,"plane","H"),("A",250,"front","H"),("A",215,"back","H"),
          ("B",180,"plane","A"),("B",60,"plane","H"),("B",290,"front","H"),("B",325,"back","H")],34,Hr=8,Ar=9.5)
tags(p,66,430,[([("Etan C",'n'),("2",'sub'),("H",'n'),("6",'sub')],Y,9,True)])
# propane
W(p,R(302,425,538,557));a1=P(366,482);a2=P(420,513);a3=P(474,482)
molecule(p,{"A":(a1,"C"),"B":(a2,"C"),"Cc":(a3,"C")},[("A",330,"plane","B"),("A",90,"plane","H"),("A",230,"front","H"),("A",190,"back","H"),
          ("B",150,"plane","A"),("B",30,"plane","Cc"),("B",290,"front","H"),("B",250,"back","H"),
          ("Cc",210,"plane","B"),("Cc",90,"plane","H"),("Cc",350,"front","H"),("Cc",310,"back","H")],29,Hr=7.5,Ar=9)
tags(p,306,430,[([("Propan C",'n'),("3",'sub'),("H",'n'),("8",'sub')],Y,9,True)])
d.save("r4/h4/out2.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h4/out2.pdf")
from PIL import Image
ims=[]
for k in (325,326):
    o[k-315].get_pixmap(dpi=90).save("r4/h4/t.png");ims.append(Image.open("r4/h4/t.png").convert("RGB"))
S=Image.new("RGB",(ims[0].width*2+20,ims[0].height),"white");S.paste(ims[0],(0,0));S.paste(ims[1],(ims[0].width+20,0));S.save("r4/h4/m.png")
