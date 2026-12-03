import sys;sys.path.insert(0,"/home/user/video-processor/kitob/r4")
import fitz;from mini import *
def cards(page,x,y):
    # returns dict name->callable placing at x,y
    pass
def n2h4(m):
    m.title("N2H4 — gidrazin")
    N1,N2=(92,62),(136,62);m.bond(N1,N2)
    for (hx,hy),N in (((62,42),N1),((62,84),N1),((166,42),N2),((166,84),N2)): m.bond((hx+6*(1 if hx<N[0] else -1),hy+(4 if hy<N[1] else -4)) if False else (hx,hy),N)
    for t,p in (("N",N1),("N",N2),("H",(62,42)),("H",(62,84)),("H",(166,42)),("H",(166,84))): m.text(t,p[0],p[1],12)
    m.pill("N–N qutbsiz",114,34,"t");m.arrow((114,41),(114,56))
    m.pill("N–H qutbli ×4",114,92,"y");m.arrow((90,86),(74,88));m.arrow((140,86),(158,88))
    m.tags([("qutbli: 4","y"),("qutbsiz: 1","t"),("σ = 5","b")])
def s2cl2(m):
    m.title("S2Cl2 — oltingugurt(I) xlorid")
    A=[("Cl",(48,72)),("S",(88,54)),("S",(140,54)),("Cl",(180,72))]
    for i in range(3): m.bond(A[i][1],A[i+1][1])
    for t,p in A: m.text(t,p[0],p[1],12)
    m.pill("S–S qutbsiz",114,34,"t");m.arrow((114,41),(114,50))
    m.pill("S–Cl qutbli ×2",114,98,"y");m.arrow((90,92),(66,80));m.arrow((140,92),(164,80))
    m.tags([("qutbli: 2","y"),("qutbsiz: 1","t"),("σ = 3","b")])
if __name__=="__main__":
    d=fitz.open();p=d.new_page(width=595,height=842)
    m=Mini(p,57,80);n2h4(m);m.done()
    m=Mini(p,300,80);s2cl2(m);m.done()
    p.get_pixmap(dpi=130,clip=fitz.Rect(40,70,560,220)).save("/home/user/video-processor/kitob/r4/mt.png")
