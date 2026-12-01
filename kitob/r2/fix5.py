import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs
d=pymupdf.open("Kimyo_2-qism_yakuniy_v16.pdf")
CY=(0,0.8,1); YEL=(1,1,0.4); MAR=(0.5,0,0.125); HD=(0.7098,0.9176,0.9020); T2=(0.0745,0.7333,0.6863); BLUE=(0,0,0.9)
def rect(p,r,fill=None,line=None,w=0.75,dash=False,rad=None):
    sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(*r),radius=rad)
    sh.finish(color=line,fill=fill,width=w,dashes="[2.25 1.8] 0" if dash else None,closePath=True); sh.commit()
def hline(p,x0,x1,y):
    sh=p.new_shape(); sh.draw_line((x0,y),(x1,y)); sh.finish(color=CY,width=0.6,dashes="[2.25 1.8] 0"); sh.commit()
def vline(p,x,y0,y1):
    sh=p.new_shape(); sh.draw_line((x,y0),(x,y1)); sh.finish(color=CY,width=0.6,dashes="[2.25 1.8] 0"); sh.commit()
def RT(p,x,y,runs,size,col=(0,0,0)):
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
def header(p,X0,top,title,num):
    if num:
        sh=p.new_shape(); sh.draw_circle((X0+20.5,top+16),10.5); sh.finish(color=None,fill=MAR); sh.commit()
        w=RW([(str(num),"n")],12); RT(p,X0+20.5-w/2,top+20.2,[(str(num),"n")],12,(1,1,1)); px=X0+33
    else: px=X0+10
    hw=RW([(title,"n")],12.5)+24
    rect(p,(px,top+6,px+hw,top+26),fill=YEL,rad=0.5); RT(p,px+12,top+20.2,[(title,"n")],12.5)
def table_card(p,X0,X1,top,title,num,heads,colw,rows,fs=9.6,note=None):
    # row heights from wrapped text
    tot=sum(colw); sc=(X1-X0-20)/tot; cw=[c*sc for c in colw]
    xs=[X0+10]; 
    for c in cw: xs.append(xs[-1]+c)
    lines=[[wrap(c,fs,cw[j]-10) for j,c in enumerate(r)] for r in rows]
    rh=[max(len(l) for l in ls)*11.2+9 for ls in lines]
    nl=0
    if note: nl=len(wrap(note,fs,X1-X0-24))
    H=32+18+sum(rh)+8+(nl*11.2+6 if note else 0)+4
    rect(p,(X0,top,X1,top+H),line=CY,dash=True,rad=0.04)
    header(p,X0,top,title,num)
    y=top+32
    rect(p,(xs[0],y,xs[-1],y+18),fill=HD)
    for j,h in enumerate(heads):
        w=RW(rs.runs_of(h),fs+0.4); RT(p,(xs[j]+xs[j+1])/2-w/2,y+12.5,rs.runs_of(h),fs+0.4)
    y+=18
    for i,ls in enumerate(lines):
        hline(p,xs[0],xs[-1],y)
        for j,cl in enumerate(ls):
            for k,l in enumerate(cl):
                col=(0,0,0)
                if j==0: w=RW(rs.runs_of(l),fs); RT(p,(xs[j]+xs[j+1])/2-w/2,y+11+k*11.2,rs.runs_of(l),fs,(0.0784,0.1255,0.4157))
                else: RT(p,xs[j]+5,y+11+k*11.2,rs.runs_of(l),fs,col)
        y+=rh[i]
    for xv in xs[1:-1]: vline(p,xv,top+32+18,y)
    rect(p,(xs[0],top+32,xs[-1],y),line=CY,dash=True)
    if note:
        for k,l in enumerate(wrap(note,fs,X1-X0-24)): RT(p,X0+12,y+13+k*11.2,rs.runs_of(l),fs)
    return top+H
def grid_card(p,X0,X1,top,title,num,cards,BS=9.9,intro=None):
    CW=(X1-X0-20-6)/2; lines=[wrap(t,BS,CW-16) for _,t in cards]
    nrows=(len(cards)+1)//2; rh=[]
    for r in range(nrows):
        ls=[lines[i] for i in (2*r,2*r+1) if i<len(lines)]; rh.append(13+max(len(l) for l in ls)*11.8+9)
    il=wrap(intro,10,X1-X0-24) if intro else []
    H=32+len(il)*12+(4 if il else 0)+sum(rh)+(nrows-1)*5+8
    rect(p,(X0,top,X1,top+H),line=CY,dash=True,rad=0.04)
    header(p,X0,top,title,num)
    y0=top+32
    for k,l in enumerate(il): RT(p,X0+12,y0+9+k*12,rs.runs_of(l),10)
    y0+=len(il)*12+(4 if il else 0)
    for i,((hd,_),ls) in enumerate(zip(cards,lines)):
        r=i//2; cx=X0+10+(i%2)*(CW+6); cy=y0+sum(rh[:r])+r*5
        rect(p,(cx,cy,cx+CW,cy+rh[r]),line=CY,dash=True,rad=0.08)
        RT(p,cx+8,cy+13,[(hd,"n")],11)
        for k,l in enumerate(ls): RT(p,cx+8,cy+25.5+k*11.8,rs.runs_of(l),BS)
    return top+H

src=pymupdf.open("Kimyo_2-qism_yakuniy_v16.pdf")
# ---- p36: asosli tuzlar summary, card 5 moves down ----
p=d[35]
C5=pymupdf.Rect(36,430,545,506)
p.add_redact_annot(C5); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
e=grid_card(p,42,538,384,"Asosli tuzlar — xulosa",None,
 [("Olinishi","Asos mo‘l, kislota kam olinganda: Cu(OH)2 + HCl → CuOHCl + H2O."),
  ("Eruvchanligi","Ko‘pchilik asosli tuzlar suvda yomon eriydi; (CuOH)2CO3 — malaxit tabiiy mineral."),
  ("Kislota bilan","Kislota qo‘shilsa, o‘rta tuzga aylanadi: MgOHCl + HCl → MgCl2 + H2O."),
  ("Qizdirilganda","Ko‘pincha parchalanadi: (CuOH)2CO3 → 2CuO + CO2 + H2O.")],
 intro="Asosli tuz asosdagi OH⁻ guruhlarining faqat bir qismi kislota qoldig‘iga almashganda hosil bo‘ladi.")
by=e+12
p.show_pdf_page(pymupdf.Rect(36,by,545,by+76),src,35,clip=C5)
print("p36 ends",by+76)
# ---- p45: more trivial names ----
p=d[44]
X0,X1=57,552; top=460
rows=[("NaCl","natriy xlorid","osh tuzi"),("NH4Cl","ammoniy xlorid","nashatir"),("AgNO3","kumush nitrat","lyapis (do‘zax toshi)"),
      ("KMnO4","kaliy permanganat","marganessa"),("K2Cr2O7","kaliy dixromat","xrompik"),
      ("CuSO4·5H2O","mis(II) sulfat pentagidrat","mis kuporosi"),("FeSO4·7H2O","temir(II) sulfat geptagidrat","temir kuporosi"),
      ("ZnSO4·7H2O","rux sulfat geptagidrat","rux kuporosi"),("MgSO4·7H2O","magniy sulfat geptagidrat","achchiq tuz"),
      ("Na2SO4·10H2O","natriy sulfat dekagidrat","Glauber tuzi"),("CaSO4·2H2O","kalsiy sulfat digidrat","gips"),
      ("KAl(SO4)2·12H2O","kaliy-alyuminiy sulfat dodekagidrat","achchiqtosh"),("Na2B4O7·10H2O","natriy tetraborat dekagidrat","bura")]
colw=[1.25,2.0,1.9]; tot=sum(colw); sc=(X1-X0-20)/tot; cw=[c*sc for c in colw]; xs=[X0+10]
for c in cw: xs.append(xs[-1]+c)
RH=19; fs=9.6; H=10+20+len(rows)*RH+10
rect(p,(X0,top,X1,top+H),line=CY,dash=True,rad=0.04)
y=top+10
rect(p,(xs[0],y,xs[-1],y+20),fill=YEL); RT(p,xs[0]+6,y+14,[("Kristallogidratlar va boshqa tuzlar","n")],10.5)
y+=20
for i,(f,n,t) in enumerate(rows):
    hline(p,xs[0],xs[-1],y)
    w=RW(rs.runs_of(f),fs); RT(p,(xs[0]+xs[1])/2-w/2,y+13,rs.runs_of(f),fs,(0.0784,0.1255,0.4157))
    w=RW(rs.runs_of(n),fs-0.4); RT(p,(xs[1]+xs[2])/2-w/2,y+13,rs.runs_of(n),fs-0.4)
    w=RW(rs.runs_of(t),fs); RT(p,(xs[2]+xs[3])/2-w/2,y+13,rs.runs_of(t),fs,BLUE)
    y+=RH
for xv in xs[1:-1]: vline(p,xv,top+30,y)
rect(p,(xs[0],top+10,xs[-1],y),line=CY,dash=True)
print("p45 ends",top+H)
d.save("r2/s4.pdf",garbage=4,deflate=True,clean=True)
for q in (36,45): d[q-1].get_pixmap(dpi=70).save(f"/tmp/claude-0/r2g_{q}.png")
