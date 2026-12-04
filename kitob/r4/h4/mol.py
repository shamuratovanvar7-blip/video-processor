import sys,math
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
NV=(0x1b/255,0x25/255,0x60/255)
OR=(0.22,0.68,0.38);ORS=(0.08,0.42,0.20);LP=(0.80,0.93,0.82);LPS=(0.20,0.50,0.28)
ATC={"C":((0.78,0.78,0.82),(0.35,0.35,0.42)),"N":((0.66,0.75,1.0),(0.25,0.35,0.75)),"O":((1.0,0.66,0.66),(0.75,0.2,0.2)),
     "Cl":((0.60,0.88,0.30),(0.22,0.48,0.05)),"H":((0.93,0.40,0.33),(0.65,0.15,0.12)),"Si":((0.95,0.85,0.66),(0.62,0.45,0.18)),"Be":((0.86,0.96,0.72),(0.40,0.60,0.20)),"F":((0.78,0.95,0.95),(0.20,0.55,0.60)),"B":((1.0,0.82,0.76),(0.70,0.35,0.25)),"P":((1.0,0.80,0.58),(0.75,0.42,0.10)),"S":((1.0,0.94,0.55),(0.70,0.58,0.10)),"Xe":((0.84,0.76,0.97),(0.45,0.30,0.70)),"Br":((0.88,0.66,0.50),(0.55,0.30,0.15))}
def lobe(sh,c,ang,L,W,fill,stroke,op,dash=None,sw=0.7):
    a=math.radians(ang);ux,uy=math.cos(a),-math.sin(a);nx,ny=-uy,ux
    f=lambda u,v:P(c.x+ux*u+nx*v,c.y+uy*u+ny*v)
    sh.draw_bezier(f(0,0),f(L*0.15,W*0.62),f(L*1.0,W*0.72),f(L,0));sh.draw_bezier(f(L,0),f(L*1.0,-W*0.72),f(L*0.15,-W*0.62),f(0,0))
    sh.finish(color=stroke,fill=fill,width=sw,closePath=True,fill_opacity=op,dashes=dash)
def ball(p,cv,c,sym,r,faded=False):
    f,s=ATC[sym];sh=p.new_shape();sh.draw_circle(c,r)
    sh.finish(color=s,fill=f,width=0.9,fill_opacity=0.55 if faded else 1,stroke_opacity=0.6 if faded else 1);sh.commit()
    sh=p.new_shape();sh.draw_circle(P(c.x-r*0.32,c.y-r*0.35),r*0.28);sh.finish(color=None,fill=(1,1,1),fill_opacity=0.6);sh.commit()
    sz=r*1.05 if len(sym)==1 else r*0.85
    w=cv.width([(sym,'n')],sz,True);cv.text(c.x-w/2,c.y+sz*0.35,[(sym,'n')],sz,(0.1,0.12,0.15),True)
KIND={"plane":(1.0,1.0,0.75,None),"front":(1.05,1.22,0.9,None),"back":(0.80,0.85,0.35,"[2 1.5] 0")}
def molecule(p,atoms,bonds,Lb,Hr=8,Ar=10):
    """atoms: name->(Point,sym); bonds: (atom, angle, kind, target) target 'H','lp' or atom name"""
    cv=rs.Canvas(p);hs=[]
    order=sorted(bonds,key=lambda b:{"back":0,"plane":1,"front":2}[b[2]])
    for ph in ("back","plane","front"):
        sh=p.new_shape()
        for at,ang,kind,tg in order:
            if kind!=ph: continue
            c=atoms[at][0];kl,kw,op,dash=KIND[kind]
            if tg=="lp":
                lobe(sh,c,ang,Lb*0.82*kl,Lb*0.62*kw,LP,LPS,op+0.05,dash)
            elif tg=="H" or tg.startswith("@"):
                lobe(sh,c,ang,Lb*kl-Hr*0.2,Lb*0.5*kw,OR,ORS,op,dash)
            else:
                t=atoms[tg][0];L=abs(t-c)/2+1.5
                lobe(sh,c,ang,L,Lb*0.5,OR,ORS,op,dash)
        sh.commit()
        for at,ang,kind,tg in order:
            if kind!=ph: continue
            c=atoms[at][0];kl=KIND[kind][0];a=math.radians(ang)
            if tg=="H" or tg.startswith("@"):
                hp=P(c.x+math.cos(a)*Lb*kl,c.y-math.sin(a)*Lb*kl);sym="H" if tg=="H" else tg[1:]
                ball(p,cv,hp,sym,(Hr if sym=="H" else Hr*1.2)*(0.85 if kind=="back" else (1.08 if kind=="front" else 1)),kind=="back")
            if tg=="lp":
                d=Lb*0.55*kl;q=P(c.x+math.cos(a)*d,c.y-math.sin(a)*d);nx,ny=-math.sin(a),-math.cos(a)
                sh=p.new_shape()
                for s in (-1,1): sh.draw_circle(P(q.x+nx*2.6*s,q.y+ny*2.6*s),1.3)
                sh.finish(color=None,fill=(0.1,0.1,0.3),fill_opacity=0.5 if kind=="back" else 1);sh.commit()
    for n,(c,sym) in atoms.items(): ball(p,cv,c,sym,Ar)
    cv.flush()
def arc(p,c,r,t0,t1,lab,lx,ly,size=8.5):
    sh=p.new_shape();pts=[P(c.x+r*math.cos(math.radians(t)),c.y-r*math.sin(math.radians(t))) for t in [t0+(t1-t0)*i/30 for i in range(31)]]
    sh.draw_polyline(pts);sh.finish(color=(0.2,0.3,0.7),width=0.8,closePath=False,dashes="[2 1.2] 0")
    sh.commit();cv=rs.Canvas(p);w=cv.width([(lab,'n')],size,True);cv.text(lx-w/2,ly,[(lab,'n')],size,(0.15,0.25,0.6),True);cv.flush()
def tags(p,x,y,items):
    """items: (runs, fill, size, bold)"""
    cv=rs.Canvas(p)
    for runs,fill,size,bold in items:
        w=cv.width(runs,size,bold);h=size+5
        sh=p.new_shape();sh.draw_rect(R(x,y,x+w+10,y+h),radius=0.2);sh.finish(color=None,fill=fill);sh.commit()
        cv.text(x+5,y+h-3.6,runs,size,(0.08,0.1,0.2),bold);y+=h+3
    cv.flush();return y
def bracket(p,x0,y0,x1,y1,charge="+"):
    sh=p.new_shape()
    sh.draw_polyline([P(x0+5,y0),P(x0,y0),P(x0,y1),P(x0+5,y1)]);sh.draw_polyline([P(x1-5,y0),P(x1,y0),P(x1,y1),P(x1-5,y1)])
    sh.finish(color=NV,width=1.2,closePath=False);sh.commit()
    cv=rs.Canvas(p);cv.text(x1+2,y0+9,[(charge,'n')],12,(0.8,0.1,0.1),True);cv.flush()
Y,G,B=(1,0.92,0.45),(0.80,0.95,0.80),(0.82,0.90,1.0)
