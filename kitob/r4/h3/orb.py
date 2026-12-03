import sys,math
sys.path.insert(0,"/home/user/video-processor/kitob/tools");sys.path.insert(0,"/home/user/video-processor/kitob/r4")
import fitz,reaction_style as rs
from mini import runs_of
R=fitz.Rect;P=fitz.Point
GF=(0.55,0.84,0.68);GL=(0.80,0.94,0.86);GS=(0.13,0.30,0.22);AX=(0.55,0.55,0.55)
SB=(0.15,0.38,0.90);PP=(0.55,0.20,0.78);DD=(0.85,0.42,0.08);HB=(0.10,0.36,0.56);K=(0.12,0.12,0.15)
EQF=(0.92,0.96,1.0);EQS=(0.16,0.36,0.56)

def lobe_pts(c,ang,L,W):
    """teardrop lobe from centre c along angle ang (deg, y up)"""
    a=math.radians(ang);ux,uy=math.cos(a),-math.sin(a);nx,ny=-uy,ux
    f=lambda u,v:P(c.x+ux*u+nx*v,c.y+uy*u+ny*v)
    return [f(0,0),f(L*0.25,W*0.55),f(L*0.75,W*0.62),f(L,W*0.18),f(L*1.04,0),f(L,-W*0.18),f(L*0.75,-W*0.62),f(L*0.25,-W*0.55)]
def lobe(sh,c,ang,L,W,fill=GF,width=0.8):
    a=math.radians(ang);ux,uy=math.cos(a),-math.sin(a);nx,ny=-uy,ux
    f=lambda u,v:P(c.x+ux*u+nx*v,c.y+uy*u+ny*v)
    sh.draw_bezier(f(0,0),f(L*0.18,W*0.62),f(L*0.95,W*0.75),f(L,0))
    sh.draw_bezier(f(L,0),f(L*0.95,-W*0.75),f(L*0.18,-W*0.62),f(0,0))
    sh.finish(color=GS,fill=fill,width=width,closePath=True)
def axes(sh,c,r,z=True):
    sh.draw_line(P(c.x-r,c.y),P(c.x+r,c.y));sh.draw_line(P(c.x,c.y-r),P(c.x,c.y+r))
    if z: sh.draw_line(P(c.x-r*0.6,c.y+r*0.6),P(c.x+r*0.6,c.y-r*0.6))
    sh.finish(color=AX,width=0.45)
def axlab(cv,c,r):
    for t,x,y in (("x",c.x+r+1,c.y+2.5),("y",c.x+1.5,c.y-r+3),("z",c.x+r*0.6+1,c.y-r*0.6+1)):
        cv.text(x,y,[(t,'n')],5.5,AX)
def text(cv,t,x,y,size,col,center=True,bold=False):
    ru=runs_of(t) if not isinstance(t,list) else t
    w=cv.width(ru,size,bold);cv.text(x-(w/2 if center else 0),y,ru,size,col,bold);return w
def brace(sh,x0,x1,y):
    sh.draw_polyline([P(x0,y-3),P(x0,y),P(x1,y),P(x1,y-3)]);sh.finish(color=K,width=0.6,closePath=False)

def orbital(sh,cv,kind,c,r):
    axes(sh,c,r,True)
    if kind=="s":
        sh.draw_circle(c,r*0.55);sh.finish(color=GS,fill=GL,width=0.8)
    elif kind=="px":
        lobe(sh,c,0,r*0.9,r*0.55);lobe(sh,c,180,r*0.9,r*0.55)
    elif kind=="py":
        lobe(sh,c,90,r*0.9,r*0.55);lobe(sh,c,270,r*0.9,r*0.55)
    elif kind=="pz":
        lobe(sh,c,45,r*0.85,r*0.55);lobe(sh,c,225,r*0.85,r*0.55)
    elif kind=="dz2":
        sh.draw_oval(R(c.x-r*0.55,c.y-r*0.17,c.x+r*0.55,c.y+r*0.17));sh.finish(color=GS,fill=GL,width=0.7)
        lobe(sh,c,90,r*0.95,r*0.5);lobe(sh,c,270,r*0.95,r*0.5)
    elif kind=="dx2":
        for a in (0,90,180,270): lobe(sh,c,a,r*0.85,r*0.45)
    elif kind=="dxy":
        for a in (45,135,225,315): lobe(sh,c,a,r*0.85,r*0.45)

def hybrid_icon(sh,c,h):
    lobe(sh,P(c.x,c.y+h*0.12),90,h*0.62,h*0.36);lobe(sh,P(c.x,c.y+h*0.12),270,h*0.28,h*0.18)

GEOM={"sp":([(0,1),(180,1)],"Chiziqli, burchak 180°",False),
      "sp2":([(90,1),(210,1),(330,1)],"Teng tomonli uchburchak, 120°",False),
      "sp3":([(90,1),(205,0.95),(335,0.95),(290,0.8)],"Tetraedr, burchak 109°28′",True),
      "sp3d":([(90,1),(270,1),(180,0.95),(330,0.8),(25,0.7)],"Trigonal bipiramida, 90° va 120°",True),
      "sp3d2":([(90,1),(270,1),(180,0.95),(0,0.95),(225,0.6),(45,0.6)],"Oktaedr, burchak 90°",True)}
def geometry(sh,cv,kind,c,L):
    dirs,cap,dash=GEOM[kind]
    tips=[]
    for a,k in dirs:
        rad=math.radians(a);tips.append(P(c.x+math.cos(rad)*L*k*1.02,c.y-math.sin(rad)*L*k*1.02))
    if dash and len(tips)>=4:
        for i in range(len(tips)):
            for j in range(i+1,len(tips)):
                sh.draw_line(tips[i],tips[j])
        sh.finish(color=(0.45,0.45,0.45),width=0.45,dashes="[2 1.6] 0")
    order=sorted(range(len(dirs)),key=lambda i:-dirs[i][1])
    for i in order:
        a,k=dirs[i];lobe(sh,c,a,L*k,L*0.55*(0.8+0.2*k))
    sh.draw_circle(c,2.4);sh.finish(color=(0.4,0.2,0.6),fill=(0.78,0.65,0.95),width=0.6)
    return cap

SPEC={"sp":(["s","px"],[],2,"sp","sp-orbital"),
      "sp2":(["s","px","py"],[],3,"sp²","sp²-orbital"),
      "sp3":(["s","px","py","pz"],[],4,"sp³","sp³-orbital"),
      "sp3d":(["s","px","py","pz"],["dz2"],5,"sp³d","sp³d-orbital"),
      "sp3d2":(["s","px","py","pz"],["dz2","dx2"],6,"sp³d²","sp³d²-orbital")}
PLAB={"px":"pₓ","py":"p_y","pz":"p_z"}

def draw_B(page,box,kind,extra_bottom=0):
    """orbital row + equation + hybrids + geometry inside box"""
    ps,ds,n,hy,hyl=SPEC[kind]
    sh=page.new_shape();cv=rs.Canvas(page)
    W=box.width;x0=box.x0;y=box.y0
    icons=1+len(ps)-1+len(ds)
    r=min(24,(W-40-18*(1+(1 if ds else 0)))/(icons*2.25))
    cy=y+r+8
    # layout row1
    items=[("s",)]+[("+",)]+[(k,) for k in ps[1:]]+([("+",)] if ds else [])+[(k,) for k in ds]
    widths=[(r*2.25 if it[0]!="+" else 18) for it in items];tot=sum(widths);x=x0+(W-tot)/2
    centers={}
    for it,w in zip(items,widths):
        cx=x+w/2
        if it[0]=="+": text(cv,"+",cx,cy+5,15,K,bold=True)
        else:
            orbital(sh,cv,it[0],P(cx,cy),r);axlab(cv,P(cx,cy),r);centers.setdefault(it[0],cx)
            lab={"s":("s",SB),"px":("p",PP),"py":("p",PP),"pz":("p",PP),"dz2":("d",DD),"dx2":("d",DD),"dxy":("d",DD)}[it[0]]
            sub={"px":"x","py":"y","pz":"z","dz2":"z²","dx2":"x²−y²"}.get(it[0],"")
            ru=[(lab[0],'n')]+([(sub,'sub')] if sub else [])
            text(cv,ru,cx,cy+r+11,10,lab[1],bold=True)
        x+=w
    yb=cy+r+20
    # braces
    def grp(keys,label):
        xs=[centers[k] for k in keys]
        a,b=min(xs)-r*1.05,max(xs)+r*1.05
        if len(keys)>1: brace(sh,a,b,yb)
        text(cv,label,(a+b)/2,yb+10,9,K)
    grp(["s"],"1 ta s-orbital")
    if len(ps)>1: grp(ps[1:],f"{len(ps)-1} ta p-orbital")
    if ds: grp(ds,f"{len(ds)} ta d-orbital")
    # equation box
    ey=yb+17;eh=21
    eq=[("1 ta ",K),("s",SB),(" + ",K),(f"{len(ps)-1} ta ",K),("p",PP)]
    if ds: eq+= [(" + ",K),(f"{len(ds)} ta ",K),("d",DD)]
    eq+=[(" = ",K),(f"{n} ta ",K),(hy,HB)]
    ew=sum(cv.width(runs_of(t),12,c!=K) for t,c in eq)
    bw=max(ew+40,W*0.62);bx=x0+(W-bw)/2
    sh.draw_rect(R(bx,ey,bx+bw,ey+eh),radius=0.25);sh.finish(color=EQS,fill=EQF,width=0.8)
    xx=bx+(bw-ew)/2
    for t,c in eq: xx=cv.text(xx,ey+eh/2+4.2,runs_of(t),12,c,c!=K)
    # arrow
    ax=x0+W/2;sh.draw_line(P(ax,ey+eh+2),P(ax,ey+eh+11));sh.draw_polyline([P(ax-3,ey+eh+7.5),P(ax,ey+eh+11),P(ax+3,ey+eh+7.5)]);sh.finish(color=(0.2,0.5,0.25),width=0.9)
    # hybrids + geometry
    hy0=ey+eh+15;hh=box.y1-extra_bottom-hy0-24
    hw=min(26,hh*0.42);gap=hw*0.55;tw=n*hw+(n-1)*gap
    left=x0+W*0.30;gx=x0+W*0.76
    hx=left-tw/2
    for i in range(n): hybrid_icon(sh,P(hx+i*(hw+gap)+hw/2,hy0+hh*0.42),hh*0.82)
    brace(sh,hx-6,hx+tw+6,hy0+hh+4);text(cv,f"{n} ta {hyl}",left,hy0+hh+15,9.5,K)
    cap=geometry(sh,cv,kind,P(gx,hy0+hh*0.5),min(hh*0.48,W*0.11))
    text(cv,cap,gx,hy0+hh+15,9.5,K,bold=True)
    sh.commit();cv.flush()
    return hy0+hh+20
