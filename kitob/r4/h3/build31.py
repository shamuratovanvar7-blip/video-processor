import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
d=fitz.open("Kimyo_4-qism_yakuniy_v29.pdf")
s=476/(1373.77-38);T=lambda X,Y:P(67+(X-38)*s,348.6+(Y-120)*s)
c=T(1170,660);p=d[8]
a0=T(980,515);a1=T(1373,758)
p.draw_rect(R(a0.x,a0.y,a1.x,594),color=None,fill=(1,1,1))
OR=(1.0,0.45,0.08);ST=(0.80,0.30,0.05)
def lobe(sh,c,ang,L,W,op):
    a=math.radians(ang);ux,uy=math.cos(a),-math.sin(a);nx,ny=-uy,ux
    f=lambda u,v:P(c.x+ux*u+nx*v,c.y+uy*u+ny*v)
    sh.draw_bezier(f(0,0),f(L*0.15,W*0.62),f(L*1.0,W*0.72),f(L,0));sh.draw_bezier(f(L,0),f(L*1.0,-W*0.72),f(L*0.15,-W*0.62),f(0,0))
    sh.finish(color=ST,fill=OR,width=0.6,closePath=True,fill_opacity=op,stroke_opacity=0.9)
# axes
G=(0.35,0.35,0.35)
for q0,q1 in ((P(c.x-58,c.y),P(c.x+62,c.y)),(P(c.x,c.y-50),P(c.x,c.y+36)),(P(c.x-44,c.y+32),P(c.x+46,c.y-34))):
    sh=p.new_shape();sh.draw_line(q0,q1);sh.finish(color=G,width=0.6,dashes="[2.4 1.8] 0",closePath=False);sh.commit()
ANG=[97,-12,-163,-61]
sh=p.new_shape()
for a in ANG: lobe(sh,c,a+180,13,8.5,0.6)
for a in ANG: lobe(sh,c,a,40,27,0.6)
sh.draw_circle(c,2.2);sh.finish(color=None,fill=(0.45,0.2,0.05))
# angle arc 97 -> 197
r=31;pts=[P(c.x+r*math.cos(math.radians(t)),c.y-r*math.sin(math.radians(t))) for t in range(97,198,4)]
sh.draw_polyline(pts);sh.finish(color=(0.15,0.15,0.2),width=0.8,closePath=False)
sh.commit()
cv=rs.Canvas(p);t="109°28′";w=cv.width([(t,'n')],8.5,True)
cv.text(c.x-r-6-w,c.y-22,[(t,'n')],8.5,(0.1,0.1,0.15),True);cv.flush()
p.insert_text(P(400.64,590.47),'Tetraedr, burchak 109°28′',fontsize=9.6212,fontname='djb',fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',color=(0x22/255,)*3)
d.save("r4/h3/out15.pdf",garbage=4,clean=True,deflate=True)
fitz.open("r4/h3/out15.pdf")[8].get_pixmap(dpi=250,clip=R(c.x-110,c.y-60,c.x+80,c.y+60)).save("r4/h3/z.png")
