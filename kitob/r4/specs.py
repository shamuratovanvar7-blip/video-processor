import sys;sys.path.insert(0,"/home/user/video-processor/kitob/r4")
from mini import *
def n2h4(m):
    m.title("N2H4 — gidrazin"); N1,N2=(95,62),(133,62); m.bond(N1,N2,sh=8)
    H=[(66,42),(66,82),(162,42),(162,82)]
    for h,N in zip(H,(N1,N1,N2,N2)): m.bond(h,N)
    for t,p in [("N",N1),("N",N2)]+[("H",h) for h in H]: m.text(t,p[0],p[1],12)
    m.pill("N–N qutbsiz",114,34,"t");m.arrow((114,41),(114,54))
    m.pill("N–H qutbli ×4",114,98,"y");m.arrow((96,91),(80,84));m.arrow((132,91),(148,84))
    m.tags([("qutbli: 4","y"),("qutbsiz: 1","t"),("σ = 5","b")])
def s2cl2(m):
    m.title("S2Cl2 — oltingugurt(I) xlorid"); A=[("Cl",(46,76)),("S",(90,56)),("S",(138,56)),("Cl",(182,76))]
    for i in range(3): m.bond(A[i][1],A[i+1][1],sh=9 if i!=1 else 8)
    for t,p in A: m.text(t,p[0],p[1],12)
    m.pill("S–S qutbsiz",114,34,"t");m.arrow((114,41),(114,51))
    m.pill("S–Cl qutbli ×2",114,98,"y");m.arrow((92,91),(68,80));m.arrow((136,91),(160,80))
    m.tags([("qutbli: 2","y"),("qutbsiz: 1","t"),("σ = 3","b")])
def nh4cl(m):
    m.title("NH4Cl — ammoniy xlorid"); N=(70,62)
    for h in ((70,38),(44,62),(96,62),(70,86)): m.bond(h,N); m.text("H",h[0],h[1],12)
    m.text("N",N[0],N[1],12); m.text("+",86,48,9)
    m.bond((104,62),(166,62),dash=True,w=1.4,sh=0,sh2=0); m.ion("Cl⁻",188,62)
    m.pill("N–H qutbli ×4",160,30,"y");m.arrow((120,33),(86,45)) if False else m.arrow((130,36),(94,52))
    m.pill("ion bog'",146,92,"t");m.arrow((146,86),(146,68))
    m.tags([("ion: 1","b"),("kovalent: 4","y"),("σ = 4","b")])
def na2s2(m):
    m.title("Na2S2 — natriy disulfid"); S1,S2=(92,62),(136,62)
    m.bond(S1,S2,sh=8); m.text("S",*S1,12); m.text("S",*S2,12)
    m.ion("Na⁺",34,62,12); m.ion("Na⁺",194,62,12)
    m.bond((46,62),(84,62),dash=True,sh=0,sh2=0,w=1.3); m.bond((144,62),(182,62),dash=True,sh=0,sh2=0,w=1.3)
    m.pill("ion bog'",64,32,"t");m.arrow((64,39),(64,56)); m.pill("ion bog'",164,32,"t");m.arrow((164,39),(164,56))
    m.pill("S–S qutbsiz",114,96,"t");m.arrow((114,89),(114,70))
    m.tags([("ion: 2","b"),("qutbsiz: 1","t"),("σ = 1","b")])
def cac2(m):
    m.title("CaC2 — kalsiy karbid"); m.ion("Ca²⁺",42,62,13)
    C1,C2=(112,62),(158,62); m.bond(C1,C2,n=3,sh=8,gap=2.8); m.text("C",*C1,12); m.text("C",*C2,12); m.text("2−",178,52,9)
    m.bond((56,62),(104,62),dash=True,sh=0,sh2=0,w=1.3)
    m.pill("ion bog'",78,32,"t");m.arrow((78,39),(78,57)); m.pill("C≡C qutbsiz",150,32,"t");m.arrow((140,39),(135,52))
    m.tags([("ion: 1","b"),("qutbsiz: 1","t"),("σ = 1, π = 2","b")])
def etnh3cl(m):
    m.title("[C2H5NH3]Cl — etilammoniy xlorid")
    N=[("CH3",34),("CH2",80),("NH3",126)]
    for (t,x) in N: m.text(t,x,62,11.5)
    m.bond((46,62),(68,62),sh=0,sh2=0); m.bond((92,62),(114,62),sh=0,sh2=0); m.text("+",144,50,9)
    m.bond((148,62),(172,62),dash=True,sh=0,sh2=0,w=1.3); m.ion("Cl⁻",194,62)
    m.pill("C–C qutbsiz",57,34,"t");m.arrow((57,41),(57,56)); m.pill("C–N qutbli",103,92,"y");m.arrow((103,85),(103,68))
    m.pill("ion bog'",194,92,"t");m.arrow((194,85),(194,75))
    m.tags([("ion: 1","b"),("qutbli: 9","y"),("qutbsiz: 1","t"),("σ = 10","b")])
def na2s2o3(m):
    m.title("Na2S2O3 — natriy tiosulfat"); S=(110,67)
    O1,O2,O3,S2=(72,46),(72,88),(146,46),(146,88)
    m.bond(O1,S);m.bond(O2,S);m.bond(S,O3,n=2);m.bond(S,S2,n=2)
    for t,p in (("S",S),("O",O1),("O",O2),("O",O3),("S",S2)): m.text(t,p[0],p[1],12)
    m.ion("Na⁺",30,40,10);m.ion("Na⁺",30,90,10)
    m.bond((40,42),(64,46),dash=True,sh=0,sh2=0,w=1.2);m.bond((40,89),(64,88),dash=True,sh=0,sh2=0,w=1.2)
    m.pill("ion bog' ×2",34,65,"t")
    m.pill("S=O, S–O qutbli ×3",186,36,"y",left=False) if False else m.pill("qutbli ×3",192,52,"y");m.arrow((166,52),(154,48))
    m.pill("S=S qutbsiz",192,84,"t");m.arrow((166,84),(154,88))
    m.tags([("ion: 2","b"),("qutbli: 3","y"),("qutbsiz: 1","t"),("σ = 4, π = 2","b")])
def k2c2o4(m):
    m.title("K2C2O4 — kaliy oksalat"); C1,C2=(98,56),(130,56)
    m.bond(C1,C2,sh=8); Ot=[(98,32),(130,32)]; Ob=[(80,80),(148,80)]
    for o,c in zip(Ot,(C1,C2)): m.bond(c,o,n=2,sh=7)
    for o,c in zip(Ob,(C1,C2)): m.bond(c,o)
    for t,p in [("C",C1),("C",C2)]+[("O",o) for o in Ot+Ob]: m.text(t,p[0],p[1],12)
    m.ion("K⁺",40,92,10);m.ion("K⁺",188,92,10)
    m.bond((50,90),(72,84),dash=True,sh=0,sh2=0,w=1.2);m.bond((156,84),(178,90),dash=True,sh=0,sh2=0,w=1.2)
    m.pill("C–C qutbsiz",114,98,"t");m.arrow((114,91),(114,63))
    m.pill("qutbli ×4",186,40,"y");m.arrow((160,40),(139,36))
    m.pill("ion bog' ×2",44,52,"t");m.arrow((44,59),(44,82))
    m.tags([("ion: 2","b"),("qutbli: 4","y"),("qutbsiz: 1","t"),("σ = 5, π = 2","b")])
ALL=[n2h4,s2cl2,nh4cl,na2s2,cac2,etnh3cl,na2s2o3,k2c2o4]
if __name__=="__main__":
    d=fitz.open();p=d.new_page(width=595,height=842)
    for i,f in enumerate(ALL):
        m=Mini(p,57+(i%2)*243,40+(i//2)*136);f(m);m.done()
    p.get_pixmap(dpi=110,clip=fitz.Rect(40,30,560,590)).save("/home/user/video-processor/kitob/r4/mt.png")
BLU=(0.15,0.40,0.80)
def h2o2(m):
    m.title("H2O2 — vodorod peroksid");O1,O2=(92,56),(136,56);H1,H2=(66,84),(162,84)
    m.bond(O1,O2,sh=8);m.bond(O1,H1);m.bond(O2,H2)
    for t,p in (("O",O1),("O",O2),("H",H1),("H",H2)): m.text(t,p[0],p[1],12)
    m.pill("O–O qutbsiz",114,34,"t");m.arrow((114,41),(114,50))
    m.pill("O–H qutbli ×2",114,94,"y");m.arrow((98,88),(80,84));m.arrow((130,88),(148,84))
    m.tags([("qutbli: 2","y"),("qutbsiz: 1","t"),("σ = 3","b")])
def ch4(m):
    m.title("CH4 — metan");C=(80,62);Hs=[(80,36),(50,62),(110,62),(80,88)]
    for h in Hs: m.bond(h,C,sh=8);m.text("H",h[0],h[1],12)
    m.text("C",C[0],C[1],12)
    m.pill("C–H qutbli ×4",170,62,"y");m.arrow((136,56),(100,42));m.arrow((136,68),(100,84))
    m.tags([("qutbli: 4","y"),("σ = 4","b")])
def c2h6(m):
    m.title("C2H6 — etan");C1,C2=(96,64),(134,64)
    m.bond(C1,C2,sh=8)
    Hs=[((96,44),C1),((96,86),C1),((134,44),C2),((134,86),C2),((66,64),C1),((164,64),C2)]
    for h,c in Hs: m.bond(h,c,sh=8);m.text("H",h[0],h[1],12)
    m.text("C",*C1,12);m.text("C",*C2,12)
    m.pill("C–C qutbsiz",114,30,"t");m.arrow((114,37),(114,58))
    m.pill("C–H qutbli ×6",190,98,"y");m.arrow((166,93),(142,86))
    m.tags([("qutbli: 6","y"),("qutbsiz: 1","t"),("σ = 7","b")])
def c2h2(m):
    m.title("C2H2 — etin (asetilen)");C1,C2=(88,62),(140,62);H1,H2=(50,62),(178,62)
    m.bond(C1,C2,n=3,sh=8,gap=2.8);m.bond(H1,C1,sh=8);m.bond(C2,H2,sh=8)
    for t,p in (("C",C1),("C",C2),("H",H1),("H",H2)): m.text(t,p[0],p[1],12)
    m.pill("C≡C qutbsiz",114,34,"t");m.arrow((114,41),(114,54))
    m.pill("C–H qutbli ×2",114,94,"y");m.arrow((96,88),(70,70));m.arrow((132,88),(158,70))
    m.tags([("qutbli: 2","y"),("qutbsiz: 1","t"),("σ = 3, π = 2","b")])
def na2o2(m):
    m.title("Na2O2 — natriy peroksid");O1,O2=(92,62),(136,62)
    m.bond(O1,O2,sh=9);m.text("O⁻",*O1,12);m.text("O⁻",*O2,12)
    m.ion("Na⁺",34,62,12);m.ion("Na⁺",194,62,12)
    m.bond((46,62),(80,62),dash=True,sh=0,sh2=0,w=1.3);m.bond((148,62),(182,62),dash=True,sh=0,sh2=0,w=1.3)
    m.pill("ion bog'",64,32,"t");m.arrow((64,39),(64,56));m.pill("ion bog'",164,32,"t");m.arrow((164,39),(164,56))
    m.pill("O–O qutbsiz",114,96,"t");m.arrow((114,89),(114,70))
    m.tags([("ion: 2","b"),("qutbsiz: 1","t"),("σ = 1","b")])
def nano3(m):
    m.title("NaNO3 — natriy nitrat");N=(118,62);O1,O2,O3=(118,36),(82,84),(154,84)
    m.bond(N,O1,n=2,sh=8);m.bond(N,O2,sh=8);m.bond(N,O3,sh=8,sh2=9)
    for t,p in (("N",N),("O",O1),("O⁻",O2),("O",O3)): m.text(t,p[0],p[1],12)
    m.ion("Na⁺",40,92,11);m.bond((51,89),(68,86),dash=True,sh=0,sh2=0,w=1.3)
    m.pill("N=O qutbli",182,34,"y");m.arrow((156,34),(126,36))
    m.pill("N→O: D–A",190,62,"b");m.arrow((166,66),(158,76))
    m.pill("ion bog'",40,58,"t");m.arrow((46,65),(52,80))
    m.tags([("ion: 1","b"),("kovalent: 3","y"),("σ = 3, π = 1","b")])
OLD6=[h2o2,ch4,c2h6,c2h2,na2o2,nano3]
if __name__=="__main__":
    d=fitz.open();p=d.new_page(width=595,height=842)
    for i,f in enumerate(OLD6):
        m=Mini(p,57+(i%2)*243,40+(i//2)*136);f(m);m.done()
    p.get_pixmap(dpi=110,clip=fitz.Rect(40,30,560,460)).save("/home/user/video-processor/kitob/r4/mt.png")
