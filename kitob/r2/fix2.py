import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs

d=pymupdf.open("r2/s1.pdf")
CY=(0,0.8,1); YEL=(1,1,0.4); MAR=(0.5,0,0.125)
def rect(p,r,fill=None,line=None,w=0.75,dash=False,rad=None):
    sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(*r),radius=rad)
    sh.finish(color=line,fill=fill,width=w,dashes="[2.25 1.8] 0" if dash else None,closePath=True); sh.commit()
def RT(p,x,y,runs,size,col):
    cv=rs.Canvas(p); e=cv.text(x,y,runs,size,col); cv.flush(); return e
def RW(runs,size): return rs.Canvas(None).width(runs,size)
def wrap(txt,size,maxw):
    words=txt.split(" "); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if RW(rs.runs_of(t),size)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
p=d[1]; X0=57; X1=552
top=566
CARDS=[("Vodoroddan o‘ngdagi metallar","Cu, Hg, Ag, Pt, Au metallari HCl va suyultirilgan H2SO4 bilan reaksiyaga kirishmaydi (vodorod ajralmaydi)."),
       ("Passivlanuvchi metallar","Al, Cr, Fe metallari konsentrlangan HNO3 va H2SO4 bilan sovuqda ta’sirlashmaydi (sirtida oksid parda hosil bo‘ladi)."),
       ("Oksidlar","Kislotali oksidlar (CO2, SO2, SO3, P2O5, SiO2) va tuz hosil qilmaydigan oksidlar (CO, NO, N2O) kislotalar bilan reaksiyaga kirishmaydi."),
       ("Oltin va platina","Au va Pt hech qaysi kislotada erimaydi; faqat zar suvida (HNO3 + 3HCl aralashmasida) eriydi.")]
CW=(X1-X0-20-6)/2; BS=10; lines=[wrap(t,BS,CW-16) for _,t in CARDS]
rh=[13+max(len(lines[0]),len(lines[1]))*11.8+9, 13+max(len(lines[2]),len(lines[3]))*11.8+9]
H=32+sum(rh)+5+8
rect(p,(X0,top,X1,top+H),line=CY,dash=True,rad=0.04)
sh=p.new_shape(); sh.draw_circle((X0+20.5,top+16),10.5); sh.finish(color=None,fill=MAR); sh.commit()
w=RW([("7","n")],12); RT(p,X0+20.5-w/2,top+20.2,[("7","n")],12,(1,1,1))
title="Kislotalar bilan ta’sirlashmaydigan moddalar"; hw=RW([(title,"n")],12.5)+24
rect(p,(X0+33,top+6,X0+33+hw,top+26),fill=YEL,rad=0.5); RT(p,X0+45,top+20.2,[(title,"n")],12.5,(0,0,0))
for i,((hd,_),ls) in enumerate(zip(CARDS,lines)):
    r=i//2; cx=X0+10+(i%2)*(CW+6); cy=top+30+sum(rh[:r])+r*5
    rect(p,(cx,cy,cx+CW,cy+rh[r]),line=CY,dash=True,rad=0.08)
    RT(p,cx+8,cy+13,[(hd,"n")],11,(0,0,0))
    for k,l in enumerate(ls): RT(p,cx+8,cy+25.5+k*11.8,rs.runs_of(l),BS,(0,0,0))
print("ends",top+H)
d.save("r2/s2.pdf",garbage=4,deflate=True,clean=True)
d[1].get_pixmap(dpi=75).save("/tmp/claude-0/r2s_2.png")
