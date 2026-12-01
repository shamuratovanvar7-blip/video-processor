import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs
d=pymupdf.open("r2/in.pdf")
CY=(0,0.8,1); YEL=(1,1,0.4); LT=(0.8667,0.9608,0.9569); HD=(0.7098,0.9176,0.9020); MAR=(0.5,0,0.125)
NAVY=(0.0784,0.1255,0.4157); TEAL=(0.0549,0.5294,0.4941); RED=(0.8157,0.1882,0.1882); BLUE=(0,0,0.9)
def erase(p,r):
    p.add_redact_annot(pymupdf.Rect(*r)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
def rect(p,r,fill=None,line=None,w=0.75,dash=False,rad=None):
    sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(*r),radius=rad)
    sh.finish(color=line,fill=fill,width=w,dashes="[2.25 1.8] 0" if dash else None,closePath=True); sh.commit()
def hline(p,x0,x1,y):
    sh=p.new_shape(); sh.draw_line((x0,y),(x1,y)); sh.finish(color=CY,width=0.6,dashes="[2.25 1.8] 0"); sh.commit()
def circle_num(p,x,y,n):
    sh=p.new_shape(); sh.draw_circle((x,y),10.5); sh.finish(color=None,fill=MAR); sh.commit()
    cv=rs.Canvas(p); w=cv.width([(str(n),"n")],12); cv.text(x-w/2,y+4.2,[(str(n),"n")],12,(1,1,1)); cv.flush()
def T(p,x,y,runs,size,col,bold=False):
    cv=rs.Canvas(p); e=cv.text(x,y,runs,size,col,bold); cv.flush(); return e
# ---------- page 1: Ta'rif ----------
p=d[0]
erase(p,(46,141,536,205))
rect(p,(53,146,53+62,166),fill=YEL,rad=0.5)
T(p,63,160.5,[("Ta’rif","n")],12.5,(0,0,0))
T(p,56,184,[("Tarkibida vodorod atomi va kislota qoldig‘i tutgan murakkab moddalar","n")],11,(0,0,0))
e=T(p,56,199,[("kislotalar","n")],11,BLUE); T(p,e+2.5,199,[("deyiladi.","n")],11,(0,0,0))
rect(p,(392,144,528,204),fill=LT,rad=0.15)
x=410
cv=rs.Canvas(p)
x=cv.text(x,174,[("H","n")],28,RED); x=cv.text(x,174,[("n","n")],17,NAVY); cv.text(x+1,174,[("K","n")],28,TEAL); cv.flush()
T(p,402,188,[("K – kislota qoldig‘i","n")],9.2,(0,0,0)); T(p,402,198.5,[("n – uning valentligi","n")],9.2,(0,0,0))
# ---------- page 65: equivalent depends on the reaction ----------
p=d[64]
top=614; bot=766
rect(p,(43,top,538,bot),fill=None,line=CY,dash=True,rad=0.05)
circle_num(p,63.5,top+16,5)
rect(p,(76,top+6,76+200,top+26),fill=YEL,rad=0.5)
T(p,86,top+20.2,[("Ekvivalent reaksiyaga bog‘liq","n")],12.5,(0,0,0))
T(p,55,top+43,[("Ko‘p negizli kislotada ekvivalent E = M / (almashgan H⁺ soni) bo‘lib, reaksiya borishiga qarab o‘zgaradi:","n")],10,(0,0,0))
y0=top+52; xs=[53,338,418,527]
rect(p,(xs[0],y0,xs[3],y0+17),fill=HD)
for lab,xa in (("Reaksiya",xs[0]+6),("Almashgan H⁺",xs[1]+6),("E(H3PO4), g/ekv",xs[2]+6)): T(p,xa,y0+12,rs.runs_of(lab),10,(0,0,0))
rows=[("H3PO4 + NaOH → NaH2PO4 + H2O","1","98 / 1 = 98"),("H3PO4 + 2NaOH → Na2HPO4 + 2H2O","2","98 / 2 = 49"),("H3PO4 + 3NaOH → Na3PO4 + 3H2O","3","98 / 3 = 32,67")]
for i,(a,b,c) in enumerate(rows):
    yy=y0+17+i*17
    hline(p,xs[0],xs[3],yy)
    T(p,xs[0]+6,yy+12,rs.runs_of(a),10,(0,0,0)); T(p,xs[1]+30,yy+12,[(b,"n")],10,(0,0,0)); T(p,xs[2]+6,yy+12,[(c,"n")],10,(0,0,0))
yn=y0+17+3*17+14
T(p,55,yn,rs.runs_of("Xuddi shunday: H2SO4 + NaOH → NaHSO4, E = 98;  H2SO4 + 2NaOH → Na2SO4, E = 49."),10,(0,0,0))
d.save("r2/s1.pdf",garbage=4,deflate=True,clean=True)
for q in (1,65): d[q-1].get_pixmap(dpi=75).save(f"/tmp/claude-0/r2_{q}.png")
