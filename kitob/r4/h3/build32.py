import sys,warnings,math;warnings.filterwarnings("ignore")
import fitz
R=fitz.Rect;P=fitz.Point
d=fitz.open("Kimyo_4-qism_yakuniy_v31.pdf");p=d[8]
s=476/(1373.77-38);T=lambda X,Y:P(67+(X-38)*s,348.6+(Y-120)*s)
OR=(1.0,0.45,0.08);ST=(0.80,0.30,0.05)
def lobe(sh,c,ang,L,W,op):
    a=math.radians(ang);ux,uy=math.cos(a),-math.sin(a);nx,ny=-uy,ux
    f=lambda u,v:P(c.x+ux*u+nx*v,c.y+uy*u+ny*v)
    sh.draw_bezier(f(0,0),f(L*0.15,W*0.62),f(L*1.0,W*0.72),f(L,0));sh.draw_bezier(f(L,0),f(L*1.0,-W*0.72),f(L*0.15,-W*0.62),f(0,0))
    sh.finish(color=ST,fill=OR,width=0.6,closePath=True,fill_opacity=op,stroke_opacity=0.9)
for x0 in (216.0,354.7,493.5,632.2):
    a=T(x0-4,563);b=T(x0+70.8,740.5);p.draw_rect(R(a.x,a.y,b.x,b.y),color=None,fill=(1,1,1))
    c=T(x0+33.4,679)
    sh=p.new_shape();lobe(sh,c,270,13,8.5,0.6);lobe(sh,c,90,40,27,0.6)
    sh.draw_circle(c,2.2);sh.finish(color=None,fill=(0.45,0.2,0.05));sh.commit()
d.save("r4/h3/out16.pdf",garbage=4,clean=True,deflate=True)
fitz.open("r4/h3/out16.pdf")[8].get_pixmap(dpi=200,clip=R(57,345,553,600)).save("Kimyo_4-qism_sp3_oldindan.png")
