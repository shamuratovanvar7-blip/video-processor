import sys,warnings,math;warnings.filterwarnings("ignore")
import fitz
R=fitz.Rect;P=fitz.Point
d=fitz.open("Kimyo_4-qism_yakuniy_v29.pdf")
s=476/(1373.77-38);T=lambda X,Y:P(67+(X-38)*s,348.6+(Y-120)*s)
c=T(1170,660);p=d[8]
def lobe(sh,c,ang,L,W,fill):
    a=math.radians(ang);ux,uy=math.cos(a),-math.sin(a);nx,ny=-uy,ux
    f=lambda u,v:P(c.x+ux*u+nx*v,c.y+uy*u+ny*v)
    sh.draw_bezier(f(0,0),f(L*0.15,W*0.62),f(L*1.0,W*0.72),f(L,0));sh.draw_bezier(f(L,0),f(L*1.0,-W*0.72),f(L*0.15,-W*0.62),f(0,0))
    sh.finish(color=(0.2,0.2,0.2),fill=fill,width=0.55,closePath=True)
sh=p.new_shape()
ANG=[97,-12,-163,-61]
for a in ANG: lobe(sh,c,a+180,12.5,8.5,(1.0,0.80,0.22))
sh.draw_circle(c,3.2);sh.finish(color=(0.42,0.25,0.63),fill=(0.79,0.65,0.93),width=0.5)
sh.commit()
d.save("r4/h3/out14.pdf",garbage=4,clean=True,deflate=True)
fitz.open("r4/h3/out14.pdf")[8].get_pixmap(dpi=300,clip=R(c.x-50,c.y-50,c.x+50,c.y+50)).save("r4/h3/z.png")
