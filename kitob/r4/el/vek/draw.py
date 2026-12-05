# Elektroliz rasmlarini namunadagi vektor uslubda chizish (koordinatalar: rasm pikseli, y pastga)
import fitz,math,numpy as np
P=fitz.Point;R=fitz.Rect
GLASS_ST=(0.56,0.66,0.76);GLASS_F=(0.93,0.96,0.985)
LIQ={'rangsiz':((0.83,0.91,0.97),0.55),'kok':((0.30,0.62,0.93),0.80),'kok2':((0.26,0.56,0.90),0.80),
     'yashilkok':((0.30,0.74,0.70),0.70),'sariq':((0.97,0.86,0.28),0.75),'pushti':((0.98,0.84,0.88),0.85)}
def sh(pg): return pg.new_shape()
def ell_pts(cx,cy,a,b,t0,t1,n=60):
    return [P(cx+a*math.cos(t),cy+b*math.sin(t)) for t in np.linspace(t0,t1,n)]
def region(cx,a,ytop,btop,ybot,bbot):
    # yuqori ellips (orqa yarmi, chapdan o'ngga yuqoridan) + pastki ellips old yarmi
    pts=ell_pts(cx,ytop,a,btop,math.pi,2*math.pi)+ell_pts(cx,ybot,a,bbot,0,math.pi)
    return pts
def poly(pg,pts,fill=None,color=None,width=1,fo=1,so=1):
    s=sh(pg);s.draw_polyline(pts);s.finish(color=color,fill=fill,width=width,closePath=True,fill_opacity=fo,stroke_opacity=so,lineJoin=1);s.commit()
def oval(pg,r,fill=None,color=None,width=1,fo=1,so=1):
    s=sh(pg);s.draw_oval(r);s.finish(color=color,fill=fill,width=width,fill_opacity=fo,stroke_opacity=so);s.commit()
def rrect(pg,r,fill=None,color=None,width=1,rad=0.1,fo=1):
    s=sh(pg);s.draw_rect(r,radius=rad);s.finish(color=color,fill=fill,width=width,fill_opacity=fo);s.commit()
def line(pg,a,b,color,width,so=1,cap=1):
    s=sh(pg);s.draw_line(a,b);s.finish(color=color,width=width,stroke_opacity=so,lineCap=cap);s.commit()
def mix(c,d,t): return tuple(c[i]*(1-t)+d[i]*t for i in range(3))

class Beaker:
    def __init__(s,x0,x1,ty,by,b=None,bb=None,liq=None,liqy=None):
        s.x0,s.x1,s.ty,s.by=x0,x1,ty,by;s.cx=(x0+x1)/2;s.a=(x1-x0)/2
        s.b=b or max(18,s.a*0.085);s.bb=bb or s.b*0.8
        s.liq=liq or 'rangsiz';s.ly=liqy or ty+s.b*1.4
    def back(s,pg):
        # soya
        for k in range(6):
            t=k/5;oval(pg,R(s.x0-10-24*t,s.by+s.bb-10-6*t,s.x1+10+24*t,s.by+s.bb+12+6*t),fill=(0.55,0.58,0.62),fo=0.05)
        poly(pg,region(s.cx,s.a,s.ty,s.b,s.by,s.bb),fill=GLASS_F)
        oval(pg,R(s.x0,s.ty-s.b,s.x1,s.ty+s.b),fill=(0.95,0.97,0.99),color=GLASS_ST,width=3)
        c,al=LIQ[s.liq]
        poly(pg,region(s.cx,s.a-4,s.ly,s.b*0.92,s.by,s.bb),fill=c,fo=al*0.55)
    def front(s,pg):
        c,al=LIQ[s.liq]
        # suyuqlik old qismi (elektrodlarni bo'yaydi)
        poly(pg,region(s.cx,s.a-4,s.ly,s.b*0.92,s.by,s.bb),fill=c,fo=al*0.30)
        oval(pg,R(s.x0+4,s.ly-s.b*0.92,s.x1-4,s.ly+s.b*0.92),fill=mix(c,(1,1,1),0.45),fo=0.55,color=mix(c,(0.3,0.4,0.5),0.35),width=1.6,so=0.7)
        # tub qalinligi
        oval(pg,R(s.x0+6,s.by-s.bb*0.55,s.x1-6,s.by+s.bb*0.95),fill=(1,1,1),fo=0.35,color=GLASS_ST,width=1.5,so=0.5)
        # konturlar
        s_=sh(pg);s_.draw_line(P(s.x0,s.ty),P(s.x0,s.by));s_.draw_line(P(s.x1,s.ty),P(s.x1,s.by))
        s_.draw_polyline(ell_pts(s.cx,s.by,s.a,s.bb,0,math.pi));s_.finish(color=GLASS_ST,width=3.2,lineCap=1,closePath=False);s_.commit()
        s_=sh(pg);s_.draw_polyline(ell_pts(s.cx,s.ty,s.a,s.b,0,math.pi));s_.finish(color=GLASS_ST,width=3.2,closePath=False);s_.commit()
        s_=sh(pg);s_.draw_polyline(ell_pts(s.cx,s.ty+7,s.a-6,s.b-3,0.15,math.pi-0.15));s_.finish(color=(1,1,1),width=3,stroke_opacity=0.8,closePath=False);s_.commit()
        # yaltiroq chiziqlar
        hx=s.x0+s.a*0.07
        rrect(pg,R(hx,s.ty+s.b+14,hx+9,s.by-s.bb*0.3),fill=(1,1,1),rad=0.5,fo=0.75)
        hx=s.x1-s.a*0.1
        rrect(pg,R(hx,s.ty+s.b+30,hx+5,s.by-s.bb),fill=(1,1,1),rad=0.5,fo=0.55)

def dcbox(pg,r,plus_left,tl,tr):
    rrect(pg,R(r.x0+4,r.y0+6,r.x1+4,r.y1+6),fill=(0.5,0.5,0.5),rad=0.12,fo=0.25)
    n=24
    for k in range(n):
        t=k/(n-1);c=mix((0.84,0.85,0.87),(0.56,0.57,0.60),t)
        y0=r.y0+(r.y1-r.y0)*k/n;y1=r.y0+(r.y1-r.y0)*(k+1)/n+0.6
        inset=0
        rad=12
        if y0<r.y0+rad: inset=rad-math.sqrt(max(0,rad*rad-(r.y0+rad-y0)**2))
        if y1>r.y1-rad: inset=max(inset,rad-math.sqrt(max(0,rad*rad-(y1-(r.y1-rad))**2)))
        s=sh(pg);s.draw_rect(R(r.x0+inset,y0,r.x1-inset,y1));s.finish(fill=c,color=None);s.commit()
    rrect(pg,r,color=(0.42,0.43,0.46),width=3,rad=12/min(r.width,r.height))
    line(pg,P(r.x0+10,r.y0+5),P(r.x1-10,r.y0+5),(1,1,1),2,so=0.7)
    for (x,y),pol in ((tl,'+' if plus_left else '-'),(tr,'-' if plus_left else '+')):
        rr=(r.y1-r.y0)*0.17
        if pol=='+':
            oval(pg,R(x-rr,y-rr,x+rr,y+rr),fill=(0.80,0.08,0.10),color=(0.55,0.03,0.05),width=1.5)
            oval(pg,R(x-rr*0.55,y-rr*0.55,x+rr*0.55,y+rr*0.55),fill=(0.95,0.30,0.30))
            sy=r.y0+(y-r.y0)*0.42;L=rr*0.95
            line(pg,P(x-L,sy),P(x+L,sy),(0.82,0.06,0.10),5,cap=0);line(pg,P(x,sy-L),P(x,sy+L),(0.82,0.06,0.10),5,cap=0)
        else:
            oval(pg,R(x-rr,y-rr,x+rr,y+rr),fill=(0.08,0.08,0.09),color=(0,0,0),width=1.5)
            oval(pg,R(x-rr*0.5,y-rr*0.5,x+rr*0.5,y+rr*0.5),fill=(0.30,0.30,0.32))
            sy=r.y0+(y-r.y0)*0.42;L=rr*0.95
            line(pg,P(x-L,sy),P(x+L,sy),(0.08,0.08,0.09),5,cap=0)

def wire(pg,a,b,red):
    c=(0.80,0.08,0.10) if red else (0.10,0.10,0.11)
    dy=b.y-a.y
    for w,cc,o in ((11,mix(c,(0,0,0),0.35),1),(8,c,1),(2.5,(1,1,1),0.35)):
        s=sh(pg);s.draw_bezier(a,P(a.x,a.y+dy*0.55),P(b.x,b.y-dy*0.6),b);s.finish(color=cc,width=w,stroke_opacity=o,lineCap=1,closePath=False);s.commit()

class Electrode:
    def __init__(s,x0,y0,x1,y1,red):
        s.x0,s.y0,s.x1,s.y1=x0,y0,x1,y1;s.red=red;s.cx=(x0+x1)/2;w=x1-x0
        s.rw=w*0.52;s.capb=y0+w*1.15
    def draw(s,pg):
        x0,x1,cx=s.x0,s.x1,s.cx;w=x1-x0;cy0=s.y0+w*0.22
        # sterjen
        rx0,rx1=cx-s.rw/2,cx+s.rw/2
        rrect(pg,R(rx0,s.capb-6,rx1,s.y1),fill=(0.13,0.13,0.14),rad=0.08)
        rrect(pg,R(rx0+s.rw*0.18,s.capb,rx0+s.rw*0.32,s.y1-8),fill=(0.45,0.45,0.48),rad=0.5,fo=0.7)
        # konnektor
        c=(0.78,0.07,0.10) if s.red else (0.10,0.10,0.11)
        rrect(pg,R(cx-w*0.30,s.y0,cx+w*0.30,cy0+4),fill=c,color=mix(c,(0,0,0),0.4),width=1.2,rad=0.2)
        # kumush qalpoq (vertikal gradient chiziqlar)
        n=16
        for k in range(n):
            t=abs((k+0.5)/n-0.35)/0.65;cc=mix((0.93,0.94,0.95),(0.48,0.50,0.53),t)
            xa=x0+w*k/n;s_=sh(pg);s_.draw_rect(R(xa,cy0,xa+w/n+0.6,s.capb));s_.finish(fill=cc,color=None);s_.commit()
        rrect(pg,R(x0,cy0,x1,s.capb),color=(0.38,0.39,0.42),width=2,rad=0.08)
        for f in (0.33,0.66):
            yy=cy0+(s.capb-cy0)*f;line(pg,P(x0+1,yy),P(x1-1,yy),(0.35,0.36,0.39),2)
            line(pg,P(x0+1,yy+2.5),P(x1-1,yy+2.5),(1,1,1),1.2,so=0.6)

def bubbles(pg,rng,cx,rw,y0,y1,n,col='clear',spread=52,rmax=15):
    if col=='clear': f,st,fo=(1,1,1),(0.55,0.65,0.75),0.55
    elif col=='cl2': f,st,fo=(0.86,0.93,0.40),(0.52,0.62,0.10),0.75
    for k in range(n):
        side=rng.choice([-1,1]);x=cx+side*(rw/2+rng.uniform(-2,spread))
        y=rng.uniform(y0,y1);r=rng.uniform(3,rmax)*(0.55+0.45*(1-(y-y0)/(y1-y0+1)))
        oval(pg,R(x-r,y-r,x+r,y+r),fill=f,color=st,width=1.2,fo=fo)
        if r>4:
            oval(pg,R(x-r*0.62,y-r*0.66,x-r*0.12,y-r*0.16),fill=(1,1,1),fo=0.95)
            s_=sh(pg);s_.draw_polyline(ell_pts(x,y,r*0.78,r*0.78,0.3,1.9,12));s_.finish(color=mix(st,(0,0,0),0.2),width=1.3,stroke_opacity=0.6,closePath=False);s_.commit()

def star(pg,x,y,r,fill,st):
    pts=[P(x+(r if k%2==0 else r*0.42)*math.cos(math.pi*k/5-math.pi/2),y+(r if k%2==0 else r*0.42)*math.sin(math.pi*k/5-math.pi/2)) for k in range(10)]
    poly(pg,pts,fill=fill,color=st,width=0.8)

def deposit(pg,rng,kind,cx,rw,y0,y1,bot=None):
    if kind=='cu':
        for k in range(900):
            x=cx+rng.uniform(-rw/2-5,rw/2+5);y=rng.uniform(y0,y1);r=rng.uniform(2,5.5)
            c=[(0.72,0.36,0.18),(0.84,0.50,0.28),(0.55,0.24,0.11),(0.93,0.62,0.40)][rng.integers(4)]
            oval(pg,R(x-r,y-r*0.8,x+r,y+r*0.8),fill=c)
    elif kind in ('ag','au','mn'):
        cols={'ag':[(0.80,0.82,0.85),(0.95,0.96,0.97),(0.62,0.64,0.68)],
              'au':[(0.90,0.70,0.18),(0.98,0.84,0.35),(0.75,0.55,0.10)],
              'mn':[(0.50,0.52,0.55),(0.66,0.68,0.70),(0.38,0.40,0.43)]}[kind]
        st={'ag':(0.45,0.47,0.50),'au':(0.55,0.38,0.05),'mn':(0.30,0.31,0.33)}[kind]
        for k in range(520 if kind!='mn' else 700):
            x=cx+rng.uniform(-rw/2-9,rw/2+9);y=rng.uniform(y0,y1)
            c=cols[rng.integers(3)]
            if kind=='mn':
                r=rng.uniform(2,4.5);oval(pg,R(x-r,y-r,x+r,y+r),fill=c)
            else: star(pg,x,y,rng.uniform(4,8.5),c,st)
    elif kind=='hg':
        for k in range(14):
            x=cx+rng.uniform(-rw/2-6,rw/2+6);y=rng.uniform(y0+30,y1-30);r=rng.uniform(3,8)
            hgdrop(pg,x,y,r,r)
        if bot: hgdrop(pg,cx,bot-14,rw*1.5,15)
    elif kind=='i2':
        for k in range(160):
            x=cx+rng.uniform(-rw/2-14,rw/2+14);y=rng.uniform(y0+20,y1)
            cryst(pg,rng,x,y,rng.uniform(4,10))
        if bot:
            for k in range(140):
                x=cx+rng.normal(0,rw*1.4);y=bot-abs(rng.normal(0,10))-6
                cryst(pg,rng,x,y,rng.uniform(5,12))
    elif kind=='br2':
        for k in range(70):
            x=cx+rng.choice([-1,1])*(rw/2+rng.uniform(0,30));y=rng.uniform(y0,y1);r=rng.uniform(3,8)
            oval(pg,R(x-r,y-r,x+r,y+r),fill=(0.62,0.20,0.06),color=(0.40,0.10,0.03),width=1,fo=0.9)
            oval(pg,R(x-r*0.5,y-r*0.6,x-r*0.1,y-r*0.2),fill=(1,0.8,0.6),fo=0.8)
def hgdrop(pg,x,y,a,b):
    oval(pg,R(x-a,y-b,x+a,y+b),fill=(0.62,0.64,0.68),color=(0.32,0.33,0.36),width=1.2)
    oval(pg,R(x-a*0.85,y-b*0.85,x+a*0.6,y+b*0.3),fill=(0.85,0.86,0.89))
    oval(pg,R(x-a*0.55,y-b*0.65,x-a*0.05,y-b*0.25),fill=(1,1,1),fo=0.95)
def cryst(pg,rng,x,y,r):
    n=rng.integers(4,7);ang=np.sort(rng.uniform(0,2*math.pi,n))
    pts=[P(x+r*rng.uniform(0.6,1)*math.cos(t),y+r*rng.uniform(0.6,1)*math.sin(t)) for t in ang]
    c=[(0.22,0.10,0.30),(0.35,0.18,0.48),(0.15,0.07,0.20)][rng.integers(3)]
    poly(pg,pts,fill=c,color=(0.08,0.03,0.12),width=0.8)
    poly(pg,pts[:3],fill=(0.70,0.55,0.85),fo=0.35)

def cloud(pg,cx,y0,y1,w,col,al):
    for k in range(10):
        t=k/9;ww=w*(1-0.6*t)
        oval(pg,R(cx-ww,y0+(y1-y0)*t*0.2,cx+ww,y1),fill=col,fo=al/10)

def hollow_arrow(pg,a,b,col,shaft=13,head=34,hl=32):
    dx,dy=b.x-a.x,b.y-a.y;L=math.hypot(dx,dy);ux,uy=dx/L,dy/L;nx,ny=-uy,ux
    c=P(b.x-ux*hl,b.y-uy*hl)
    pts=[P(a.x+nx*shaft/2,a.y+ny*shaft/2),P(c.x+nx*shaft/2,c.y+ny*shaft/2),P(c.x+nx*head/2,c.y+ny*head/2),b,
         P(c.x-nx*head/2,c.y-ny*head/2),P(c.x-nx*shaft/2,c.y-ny*shaft/2),P(a.x-nx*shaft/2,a.y-ny*shaft/2)]
    poly(pg,pts,fill=(1,1,1),color=col,width=3.2)
def black_arrow(pg,a,b,w=4.2,hl=22,hw=17):
    dx,dy=b.x-a.x,b.y-a.y;L=math.hypot(dx,dy);ux,uy=dx/L,dy/L;nx,ny=-uy,ux
    c=P(b.x-ux*hl,b.y-uy*hl)
    line(pg,a,c,(0.08,0.08,0.09),w,cap=0)
    poly(pg,[b,P(c.x+nx*hw/2,c.y+ny*hw/2),P(c.x-nx*hw/2,c.y-ny*hw/2)],fill=(0.08,0.08,0.09))
def label(pg,r,fill,border,head=None,split=None,rad=14,bw=3):
    rr=rad/min(r.width,r.height)
    rrect(pg,R(r.x0+3,r.y0+4,r.x1+3,r.y1+4),fill=(0.4,0.4,0.4),rad=rr,fo=0.18)
    rrect(pg,r,fill=fill,rad=rr)
    if head:
        # yuqori rangli qism
        s=sh(pg);s.draw_rect(R(r.x0,r.y0,r.x1,split),radius=(rr*min(r.width,r.height)/r.width,rr*min(r.width,r.height)/(split-r.y0)));s.finish(fill=head,color=None);s.commit()
        s=sh(pg);s.draw_rect(R(r.x0,split-rad,r.x1,split));s.finish(fill=head,color=None);s.commit()
    rrect(pg,r,color=border,width=bw,rad=rr)
