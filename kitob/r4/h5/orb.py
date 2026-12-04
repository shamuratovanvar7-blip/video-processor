import sys,math
sys.path.insert(0,"/home/user/video-processor/kitob/r4/h4");sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from mol import lobe,R,P
GR=(0.22,0.68,0.38);GRS=(0.08,0.42,0.20);DB=(0.30,0.52,0.88);DBS=(0.12,0.28,0.62);LB=(0.66,0.82,0.98);LBS=(0.35,0.55,0.85)
HR=(0.93,0.40,0.33);HRS=(0.65,0.15,0.12);NV=(0x1b/255,0x25/255,0x60/255);GREY=(0.3,0.3,0.35)
class O:
    def __init__(s,p): s.p=p;s.cv=rs.Canvas(p)
    def lab(s,x,y,t,size=10,col=NV,bold=True,center=True):
        runs=t if isinstance(t,list) else [(t,'n')];w=s.cv.width(runs,size,bold);s.cv.text(x-(w/2 if center else 0),y,runs,size,col,bold)
    def L(s,c,ang,Ln,W,f,sc,op=0.88,sw=0.7):
        sh=s.p.new_shape();lobe(sh,c,ang,Ln,W,f,sc,op,None,sw);sh.commit()
    def halo(s,c,rx,ry=None):
        ry=ry or rx;sh=s.p.new_shape();sh.draw_oval(R(c.x-rx,c.y-ry,c.x+rx,c.y+ry));sh.finish(color=None,fill=(0.88,0.89,0.92),fill_opacity=0.45);sh.commit()
    def ball(s,c,r=9.5):
        sh=s.p.new_shape();sh.draw_circle(c,r);sh.finish(color=HRS,fill=HR,width=0.8);sh.commit()
        sh=s.p.new_shape();sh.draw_circle(P(c.x-r*0.3,c.y-r*0.32),r*0.35);sh.finish(color=None,fill=(1,1,1),fill_opacity=0.45);sh.commit()
        sz=r*1.05;w=s.cv.width([('H','n')],sz,True);s.cv.text(c.x-w/2,c.y+sz*0.35,[('H','n')],sz,(0.1,0.12,0.15),True)
    def dot(s,c,r=2.2):
        sh=s.p.new_shape();sh.draw_circle(c,r);sh.finish(color=None,fill=(0.12,0.12,0.14));sh.commit()
    def el(s,c,ang,dist):
        a=math.radians(ang);q=P(c.x+math.cos(a)*dist,c.y-math.sin(a)*dist)
        sh=s.p.new_shape();sh.draw_oval(R(q.x-2.8,q.y-2,q.x+2.8,q.y+2));sh.finish(color=None,fill=(1,1,1),fill_opacity=0.85);sh.commit()
    def ell(s,a,b,w,f,sc,op=0.9,ext=0):
        dx,dy=b.x-a.x,b.y-a.y;l=math.hypot(dx,dy);ux,uy=dx/l,dy/l;m=P((a.x+b.x)/2,(a.y+b.y)/2);hl=l/2+ext;pts=[]
        for i in range(48):
            t=2*math.pi*i/48;x=hl*math.cos(t);y=w*math.sin(t);pts.append(P(m.x+ux*x-uy*y,m.y+uy*x+ux*y))
        sh=s.p.new_shape();sh.draw_polyline(pts);sh.finish(color=sc,fill=f,width=0.8,closePath=True,fill_opacity=op);sh.commit()
    def caps(s,a,b,r,f,sc,op,inset=12):
        dx,dy=b.x-a.x,b.y-a.y;l=math.hypot(dx,dy);ux,uy=dx/l,dy/l;a=P(a.x+ux*inset,a.y+uy*inset);b=P(b.x-ux*inset,b.y-uy*inset);nx,ny=-uy,ux;pts=[]
        for i in range(19):
            t=-math.pi/2+math.pi*i/18;pts.append(P(b.x+ux*r*math.cos(t)+nx*r*math.sin(t),b.y+uy*r*math.cos(t)+ny*r*math.sin(t)))
        for i in range(19):
            t=math.pi/2+math.pi*i/18;pts.append(P(a.x+ux*r*math.cos(t)+nx*r*math.sin(t),a.y+uy*r*math.cos(t)+ny*r*math.sin(t)))
        sh=s.p.new_shape();sh.draw_polyline(pts);sh.finish(color=sc,fill=f,width=0.7,closePath=True,fill_opacity=op);sh.commit()
    def ring(s,c,rx,ry,t,f,sc,op):
        sh=s.p.new_shape();sh.draw_oval(R(c.x-rx-t,c.y-ry-t,c.x+rx+t,c.y+ry+t));sh.draw_oval(R(c.x-rx+t,c.y-ry+t,c.x+rx-t,c.y+ry-t))
        sh.finish(color=sc,fill=f,width=0.7,even_odd=True,fill_opacity=op);sh.commit()
    def arrow(s,x0,x1,y):
        sh=s.p.new_shape();sh.draw_line(P(x0,y),P(x1-6,y));sh.finish(color=(0.2,0.2,0.25),width=1.1);sh.commit()
        sh=s.p.new_shape();sh.draw_polyline([P(x1-8,y-4),P(x1,y),P(x1-8,y+4)]);sh.finish(color=(0.2,0.2,0.25),fill=(0.2,0.2,0.25),closePath=True);sh.commit()
    def done(s): s.cv.flush()
def scr(c,th,L,k=0.5):
    """in-plane angle th (deg) on tilted floor -> screen point and screen angle"""
    a=math.radians(th);dx=math.cos(a)*L;dy=-math.sin(a)*L*k
    return P(c.x+dx,c.y+dy),math.degrees(math.atan2(-dy,dx)),math.hypot(dx,dy)
