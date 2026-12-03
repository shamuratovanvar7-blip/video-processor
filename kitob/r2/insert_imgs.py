import sys, warnings, io; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs
from PIL import Image
IM="/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/images/"
d=pymupdf.open("Kimyo_3-qism_yakuniy_v31.pdf")
CY=(0,0.8,1); YEL=(1,1,0.4); MAR=(0.5,0,0.125); NAVY=(0.0784,0.1255,0.4157)
def png(path):
    im=Image.open(path).convert("RGB"); b=io.BytesIO(); im.save(b,"PNG",optimize=True); return b.getvalue(),im.size
def put(page,rect,path):
    data,(w,h)=png(path); s=min(rect.width/w,rect.height/h); W,H=w*s,h*s
    cx=(rect.x0+rect.x1)/2; cy=(rect.y0+rect.y1)/2
    page.insert_image(pymupdf.Rect(cx-W/2,cy-H/2,cx+W/2,cy+H/2),stream=data,overlay=True)
def white(page,r): page.draw_rect(r,color=None,fill=(1,1,1),overlay=True)
# A) p86 NH3 + H+ -> NH4+
p=d[85]; R=pymupdf.Rect(60,162,523,309); white(p,R); put(p,pymupdf.Rect(R.x0+4,R.y0+2,R.x1-4,R.y1-2),IM+"37.webp")
# B) p43 P / P*
p=d[42]; R=pymupdf.Rect(58,111,551,278); white(p,R)
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(58,113,551,133),radius=0.5); sh.finish(color=None,fill=YEL); sh.commit()
cv=rs.Canvas(p); cv.text(68,127.5,rs.runs_of("Fosfor atomi (P, Z = 15) — qo‘zg‘algan holatlar va valentlik (3-davr)"),11.5,(0,0,0)); cv.flush()
put(p,pymupdf.Rect(R.x0+6,136,R.x1-6,276),IM+"39.webp")
# C) p102 cube lattice
p=d[101]; R=pymupdf.Rect(320,68,548,217); white(p,R); put(p,pymupdf.Rect(R.x0+2,R.y0+2,R.x1-2,R.y1-2),IM+"40.webp")
cv=rs.Canvas(p); t="Metall kristall panjarasi"; w=cv.width([(t,"n")],9); cv.text(434-w/2,224.5,[(t,"n")],9,NAVY); cv.flush()
# D) p99 water network card
p=d[98]; top=562; H=205
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(43.1,top,538.2,top+H),radius=0.04); sh.finish(color=CY,fill=(1,1,1),width=0.75,dashes="[2.25 1.8] 0",closePath=True); sh.commit()
t="Suvda vodorod bog‘lar tarmog‘i"; cv=rs.Canvas(p); tw=cv.width(rs.runs_of(t),12.5)+24
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(55,top+6,55+tw,top+26),radius=0.5); sh.finish(color=None,fill=YEL); sh.commit()
cv.text(67,top+20.2,rs.runs_of(t),12.5,(0,0,0)); cv.flush()
put(p,pymupdf.Rect(60,top+30,521,top+H-8),IM+"38.webp")
d.save("r2/t3_img.pdf",garbage=4,deflate=True,clean=True)
d=pymupdf.open("r2/t3_img.pdf")
d[85].get_pixmap(dpi=80,clip=pymupdf.Rect(30,70,570,520)).save("/tmp/claude-0/i86.png")
d[42].get_pixmap(dpi=90,clip=pymupdf.Rect(30,70,570,330)).save("/tmp/claude-0/i43.png")
d[101].get_pixmap(dpi=80,clip=pymupdf.Rect(30,60,570,300)).save("/tmp/claude-0/i102.png")
d[98].get_pixmap(dpi=60,clip=pymupdf.Rect(30,490,570,790)).save("/tmp/claude-0/i99.png")
