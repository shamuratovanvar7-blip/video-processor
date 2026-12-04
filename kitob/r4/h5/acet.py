import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/r4/h4");sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from mol import lobe,R,P
src=sys.argv[1] if len(sys.argv)>1 else "Kimyo_4-qism_yakuniy_v35.pdf"
d=fitz.open(src);p=d[3]
p.draw_rect(R(46,119,535,303),color=None,fill=(1,1,1))
GR=(0.22,0.68,0.38);GRS=(0.08,0.42,0.20);DB=(0.30,0.52,0.88);DBS=(0.12,0.28,0.62);LB=(0.66,0.82,0.98);LBS=(0.35,0.55,0.85)
HR=(0.93,0.40,0.33);HRS=(0.65,0.15,0.12);NV=(0x1b/255,0x25/255,0x60/255)
AX=-28;ua=math.radians(AX);U=(math.cos(ua),-math.sin(ua));PY=35
def mv(c,ang,L):
    a=math.radians(ang);return P(c.x+math.cos(a)*L,c.y-math.sin(a)*L)
cv=rs.Canvas(p)
def lab(x,y,t,size=10,col=NV,bold=True,center=True):
    runs=t if isinstance(t,list) else [(t,'n')];w=cv.width(runs,size,bold);cv.text(x-(w/2 if center else 0),y,runs,size,col,bold)
def L(c,ang,Ln,W,f,s,op=0.85,sw=0.7):
    sh=p.new_shape();lobe(sh,c,ang,Ln,W,f,s,op,None,sw);sh.commit()
def halo(c,r):
    sh=p.new_shape();sh.draw_circle(c,r);sh.finish(color=None,fill=(0.88,0.89,0.92),fill_opacity=0.45);sh.commit()
def axis(c,ang,l0,l1,name,lx=0,ly=0):
    a=mv(c,ang,-l0);b=mv(c,ang,l1);sh=p.new_shape();sh.draw_line(a,b);sh.finish(color=(0.6,0.6,0.65),width=0.5);sh.commit()
    t=math.radians(ang);hx,hy=math.cos(t),-math.sin(t);nx,ny=-hy,hx
    sh=p.new_shape();sh.draw_polyline([P(b.x-hx*5+nx*2.2,b.y-hy*5+ny*2.2),b,P(b.x-hx*5-nx*2.2,b.y-hy*5-ny*2.2)]);sh.finish(color=(0.6,0.6,0.65),width=0.5,closePath=False);sh.commit()
    if name: lab(b.x+lx,b.y+ly,name,8.5,(0.35,0.35,0.4),False)
def ball(c,r):
    sh=p.new_shape();sh.draw_circle(c,r);sh.finish(color=HRS,fill=HR,width=0.8);sh.commit()
    sh=p.new_shape();sh.draw_circle(P(c.x-r*0.3,c.y-r*0.32),r*0.35);sh.finish(color=None,fill=(1,1,1),fill_opacity=0.45);sh.commit()
    dot(c,1.3)
def dot(c,r=2.2):
    sh=p.new_shape();sh.draw_circle(c,r);sh.finish(color=None,fill=(0.12,0.12,0.14));sh.commit()
def el(c,ang,dist):
    q=mv(c,ang,dist);sh=p.new_shape();sh.draw_oval(R(q.x-3,q.y-2.2,q.x+3,q.y+2.2));sh.finish(color=None,fill=(1,1,1),fill_opacity=0.85);sh.commit()
def caps(a,b,r,f,s,op):
    dx,dy=b.x-a.x,b.y-a.y;l=math.hypot(dx,dy);a=P(a.x+dx/l*12,a.y+dy/l*12);b=P(b.x-dx/l*12,b.y-dy/l*12)
    dx,dy=b.x-a.x,b.y-a.y;l=math.hypot(dx,dy);ux,uy=dx/l,dy/l;nx,ny=-uy,ux;pts=[]
    for i in range(19):
        t=math.pi/2+math.pi*i/18;pts.append(P(b.x+ (ux*math.cos(t-math.pi/2)*0+0) ,0))
    pts=[]
    for i in range(19):
        t=-math.pi/2+math.pi*i/18;pts.append(P(b.x+ux*r*math.cos(t)+nx*r*math.sin(t),b.y+uy*r*math.cos(t)+ny*r*math.sin(t)))
    for i in range(19):
        t=math.pi/2+math.pi*i/18;pts.append(P(a.x+ux*r*math.cos(t)+nx*r*math.sin(t),a.y+uy*r*math.cos(t)+ny*r*math.sin(t)))
    sh=p.new_shape();sh.draw_polyline(pts);sh.finish(color=s,fill=f,width=0.7,closePath=True,fill_opacity=op);sh.commit()
# ===== left panel: before
C1=P(118,192);C2=mv(C1,AX,96)
for c in (C1,C2): halo(c,44)
axis(C2,AX,60,52,"")
for c in (C1,C2):
    axis(c,90,40,46,"");axis(c,PY,40,46,"")
for c in (C1,C2):
    L(c,PY+180,30,19,LB,LBS,0.85);L(c,270,32,19,DB,DBS,0.9)       # back/lower
for c,o in ((C1,AX+180),(C2,AX)):
    L(c,o,38,22,GR,GRS,0.9);el(c,o,22)                              # sp to H
for c,o in ((C1,AX),(C2,AX+180)):
    L(c,o,34,22,GR,GRS,0.9);el(c,o,20)                              # sp toward other C
for c in (C1,C2):
    L(c,90,32,19,DB,DBS,0.9);L(c,PY,30,19,LB,LBS,0.85);el(c,90,20);el(c,PY,19);el(c,270,20);el(c,PY+180,19)
for c in (C1,C2): dot(c)
H1=mv(C1,AX+180,40);H2=mv(C2,AX,40);ball(H1,10);ball(H2,10)
lab(H1.x-4,H1.y-14,"H",11);lab(H2.x+4,H2.y+22,"H",11)
lab(C1.x+16,C1.y-40,"C",11);lab(C2.x-30,C2.y+40,"C",11)
lab(C2.x+3,C2.y-38,[("p",'n'),("z",'sub')],9.5);lab(C2.x+40,C2.y-20,[("p",'n'),("y",'sub')],9.5)
lab(mv(C1,AX,48).x+2,mv(C1,AX,48).y-12,"sp",9.5);lab(H2.x-20,H2.y+16,"sp",9.5)
# arrow
sh=p.new_shape();sh.draw_line(P(268,212),P(312,212));sh.finish(color=(0.2,0.2,0.25),width=1.1);sh.commit()
sh=p.new_shape();sh.draw_polyline([P(305,208),P(313,212),P(305,216)]);sh.finish(color=(0.2,0.2,0.25),fill=(0.2,0.2,0.25),closePath=True);sh.commit()
# ===== right panel: after
D1=P(388,186);D2=mv(D1,AX,96)
mid=P((D1.x+D2.x)/2,(D1.y+D2.y)/2)
sh=p.new_shape();sh.draw_oval(R(mid.x-92,mid.y-62,mid.x+92,mid.y+62));sh.finish(color=None,fill=(0.88,0.89,0.92),fill_opacity=0.4);sh.commit()
axis(D2,AX,120,66,"x",4,4);axis(D2,90,44,60,"z",6,4);axis(D2,PY,40,58,"y",6,2)
def off(pt,ang,l): return mv(pt,ang,l)
# back pi lobes
caps(off(D1,PY,20),off(D2,PY,20),12,LB,LBS,0.8)
caps(off(D1,270,24),off(D2,270,24),12,DB,DBS,0.75)
# sigma + C-H
L(D1,AX+180,38,22,GR,GRS,0.9);L(D2,AX,38,22,GR,GRS,0.9);el(D1,AX+180,22);el(D2,AX,22)
sh=p.new_shape();sh.draw_oval(R(-1,-1,1,1));
a=math.radians(AX);
pts=[];
for i in range(40):
    t=2*math.pi*i/40;x=48*math.cos(t);y=14*math.sin(t);pts.append(P(mid.x+x*math.cos(a)+y*math.sin(a),mid.y-x*math.sin(a)+y*math.cos(a)))
sh=p.new_shape();sh.draw_polyline(pts);sh.finish(color=GRS,fill=GR,width=0.8,closePath=True,fill_opacity=0.9);sh.commit()
# front pi lobes
caps(off(D1,90,24),off(D2,90,24),12,DB,DBS,0.88)
caps(off(D1,PY+180,20),off(D2,PY+180,20),12,LB,LBS,0.85)
for c in (D1,D2): dot(c)
G1=mv(D1,AX+180,40);G2=mv(D2,AX,40);ball(G1,10);ball(G2,10)
lab(G1.x-4,G1.y-14,"H",11);lab(G2.x+2,G2.y+23,"H",11)
lab(D1.x+4,D1.y-44,"C",11);lab(D2.x-6,D2.y+46,"C",11)
lab(mid.x,mid.y+4,"σ",12,(1,1,1))
up=off(mid,90,24);lab(up.x,up.y+4,"π",12,(1,1,1));lo=off(mid,PY+180,20);lab(lo.x,lo.y+4,"π",12,(0.1,0.2,0.5))
# captions
lab(165,296,"sp-orbitallar (yashil) + p-orbitallar (ko‘k)",8.5,(0.3,0.3,0.35),False)
lab(432,296,"1 σ-bog‘ + 2 π-bog‘ (C≡C)",8.5,(0.3,0.3,0.35),False)
# info into purple box
lab(438,344,"C: sp-gibridlanish",9.5,NV,True);lab(438,360,"Chiziqli, ∠H–C–C = 180°",9.5,NV,False)
cv.flush()
d.save("r4/h5/out1.pdf",garbage=4,clean=True,deflate=True)
fitz.open("r4/h5/out1.pdf")[3].get_pixmap(dpi=150,clip=R(40,70,545,405)).save("r4/h5/a.png")
