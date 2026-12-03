import sys, warnings, io; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs
from PIL import Image
IM="/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/images/"
SRC="Kimyo_3-qism_yakuniy_v32.pdf"
d=pymupdf.open(SRC); s2=pymupdf.open(SRC)
CY=(0,0.8,1); YEL=(1,1,0.4); MAR=(0.5,0,0.125); DK=(0.1,0.1,0.1)
def enc(im): b=io.BytesIO(); im.save(b,"PNG",optimize=True); return b.getvalue()
def white(p,r): p.draw_rect(r,color=None,fill=(1,1,1),overlay=True)
def put(p,rect,im):
    w,h=im.size; s=min(rect.width/w,rect.height/h); W,H=w*s,h*s
    cx=(rect.x0+rect.x1)/2; cy=(rect.y0+rect.y1)/2
    r=pymupdf.Rect(cx-W/2,cy-H/2,cx+W/2,cy+H/2)
    p.insert_image(r,stream=enc(im),overlay=True); return r,s
def tr(p,r,s,im,items,px_size):
    """items: (cx,cy,text,sizepx) in image px -> vector text"""
    cv=rs.Canvas(p)
    for cx,cy,t,sz in items:
        fs=sz*s; run=rs.runs_of(t); w=cv.width(run,fs)
        cv.text(r.x0+cx*s-w/2, r.y0+cy*s+fs*0.33, run, fs, DK)
    cv.flush()
def wipe(im,boxes):
    from PIL import ImageDraw
    dr=ImageDraw.Draw(im)
    for x0,y0,x1,y1,sx,sy in boxes: dr.rectangle((x0,y0,x1,y1),fill=im.getpixel((sx,sy)))
def card(p,x0,x1,top,H,num,t):
    sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(x0,top,x1,top+H),radius=0.03); sh.finish(color=CY,fill=(1,1,1),width=0.75,dashes="[2.25 1.8] 0",closePath=True); sh.commit()
    cx=x0+20.5; sh=p.new_shape(); sh.draw_circle((cx,top+16),10.5); sh.finish(color=None,fill=MAR); sh.commit()
    cv=rs.Canvas(p); w=cv.width([(num,"n")],12); cv.text(cx-w/2,top+20.2,[(num,"n")],12,(1,1,1))
    tw=cv.width(rs.runs_of(t),12.5)+24
    sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(x0+33,top+6,x0+33+tw,top+26),radius=0.5); sh.finish(color=None,fill=YEL); sh.commit()
    cv.text(x0+45,top+20.2,rs.runs_of(t),12.5,(0,0,0)); cv.flush()
# 1) p80 scheme of bond types (42)
p=d[79]; white(p,pymupdf.Rect(45,77,536,193))
im=Image.open(IM+"42.webp").convert("RGB")
wipe(im,[(640,105,1400,205,600,150),(280,300,600,385,230,340),(890,300,1090,385,830,340),(1390,300,1770,385,1330,340),(350,490,590,565,300,527),(1100,490,1410,565,1040,527),(350,615,650,690,300,650)])
r,s=put(p,pymupdf.Rect(50,79,531,191),im)
tr(p,r,s,im,[(1025,157,"Kimyoviy bog‘lanish turi",72),(436,342,"kovalent",58),(991,342,"ionli",58),(1580,342,"metall",58),(469,527,"qutbli",58),(1252,527,"vodorod",58),(498,650,"qutbsiz",58)],0)
# 2) p80 mechanisms (43)
p=d[79]; white(p,pymupdf.Rect(45,424,536,560))
im=Image.open(IM+"43.webp").convert("RGB")
wipe(im,[(700,60,1470,150,670,105),(100,275,700,350,60,312),(1000,275,1900,350,960,312)])
r,s=put(p,pymupdf.Rect(50,427,531,557),im)
tr(p,r,s,im,[(1078,105,"Kovalent bog‘lanish",64),(406,312,"Almashinuv mexanizmi",58),(1457,312,"Donor-akseptor mexanizmi",58)],0)
# 3) p99 water network (44)
p=d[98]; white(p,pymupdf.Rect(45,590,536,764)); im=Image.open(IM+"44.webp").convert("RGB"); put(p,pymupdf.Rect(60,592,521,764),im)
# 4) p100: tighten + new card with table (45)
p=d[99]; white(p,pymupdf.Rect(48,299,562,781))
p.show_pdf_page(pymupdf.Rect(50,305,560,347),s2,99,clip=pymupdf.Rect(50,369,560,411))
p.show_pdf_page(pymupdf.Rect(50,356,560,578),s2,99,clip=pymupdf.Rect(50,479,560,701))
card(p,57,552,586,189,"3","Qaysi moddalarda uchraydi")
im=Image.open(IM+"45.webp").convert("RGB").crop((20,20,1960,1180)); put(p,pymupdf.Rect(70,616,540,771),im)
# 5) p106 sigma (46)
p=d[105]; white(p,pymupdf.Rect(69,437,542,496)); im=Image.open(IM+"46.webp").convert("RGB"); put(p,pymupdf.Rect(72,439,539,494),im)
d.save("r3/t3_v33.pdf",garbage=4,deflate=True,clean=True)
d=pymupdf.open("r3/t3_v33.pdf")
for n,c in ((80,(30,60,570,580)),(100,(30,60,570,800)),(99,(30,550,570,780)),(106,(30,320,570,560))):
    d[n-1].get_pixmap(dpi=70,clip=pymupdf.Rect(*c)).save(f"r3p/o{n}.png")
