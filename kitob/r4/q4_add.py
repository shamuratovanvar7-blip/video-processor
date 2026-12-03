import sys,io,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools");sys.path.insert(0,"/home/user/video-processor/kitob/r4")
import fitz,numpy as np,reaction_style as rs
from mini import runs_of
from PIL import Image,ImageDraw
R=fitz.Rect
IM="/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/images/"
TQ=(0.7098,0.9176,0.9020);MAR=(0.5,0,0.125);YEL=(1,1,0.4);TEAL=(0.07,0.733,0.686);K=(0,0,0);BLU=(0.184,0.435,0.753);PINK=(0.93,0.1,0.55);NAVY=(0.12,0.16,0.36)
def png(im):
    b=io.BytesIO();im.save(b,"PNG",optimize=True);return b.getvalue()
def rgb(n):
    im=Image.open(IM+f"{n}.png").convert("RGBA");bg=Image.new("RGBA",im.size,"white");bg.alpha_composite(im);return bg.convert("RGB")
# ---- images
im47=rgb(47).crop((0,60,433,393))
a=np.array(rgb(48)).astype(int);r,g,b=a[...,0],a[...,1],a[...,2]
a[(g>=r)&(g>=b+8)&(r>235)]=255
im48=Image.fromarray(a.astype("uint8"));d8=ImageDraw.Draw(im48)
for bx in [(40,205,112,265),(340,205,425,265),(900,205,1035,265),(40,535,925,650)]: d8.rectangle(bx,fill="white")
SRC="Kimyo_4-qism_yakuniy_v7.pdf"
d=fitz.open(SRC);p=d[32]
cv=rs.Canvas(p)
def frame(r_):
    sh=p.new_shape();sh.draw_rect(r_,radius=0.02);sh.finish(color=(0,.8,1),width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1));sh.commit()
def tw(t,size,bold=False): return cv.width(runs_of(t),size,bold)
def put(t,x,y,size,col=K,bold=False): cv.text(x,y,runs_of(t),size,col,bold)
def header(top,num,title):
    y0=top+11.5;sh=p.new_shape()
    w=tw(title,12.5)+26
    sh.draw_rect(R(79.5,y0+0.9,79.5+w,y0+20.3),radius=0.5);sh.finish(color=None,fill=YEL)
    sh.draw_circle((78,y0+10.65),10.7);sh.finish(color=None,fill=MAR);sh.commit()
    put(str(num),78-tw(str(num),11,True)/2,y0+14.5,11,(1,1,1),True)
    put(title,97.4,y0+14.4,12.5)
def wrap(words,x0,x1,y,size,lh):
    sp=tw(" ",size);x=x0
    for wd,col in words:
        ww=tw(wd,size)
        if x+ww>x1+0.1: x=x0;y+=lh
        put(wd,x,y,size,col);x+=ww+sp
    return y
def bullet(items,x0,x1,y,size=10.5,lh=13.6):
    for it in items:
        sh=p.new_shape();sh.draw_polyline([(x0,y-6.5),(x0,y-0.5),(x0+5,y-3.5),(x0,y-6.5)]);sh.finish(color=TEAL,fill=TEAL,width=.3);sh.commit()
        words=[]
        for txt,col in it:
            for w in txt.split(" "):
                if w: words.append((w,col))
        y=wrap(words,x0+10,x1,y,size,lh)+lh+3
    return y
# ---- card A
tA=258;wA=im47.width and 165;hA_img=wA*im47.height/im47.width
HA=40+hA_img+22
frame(R(57.4,tA,552.4,tA+HA))
header(tA,1,"Molekulyar kristall panjara (I2)")
ix,iy=72,tA+42
p.insert_image(R(ix,iy,ix+wA,iy+hA_img),stream=png(im47))
put("qizil sharlar — atomlar",ix+wA/2-tw("qizil sharlar — atomlar",8.5)/2,iy+hA_img+11,8.5,PINK)
bullet([[("Tugunlarda ",K),("neytral molekulalar ",BLU),("(I2, CO2, H2O, P4, S8) joylashadi.",K)],
 [("Molekulalar orasida ",K),("kuchsiz van der Vaals kuchlari ",BLU),("ta’sir qiladi.",K)],
 [("Moddalar ",K),("yumshoq, oson suyuqlanadi ",BLU),("va uchuvchan bo‘ladi.",K)],
 [("Qattiq holatda ham, suyuqlanmada ham elektr tokini o‘tkazmaydi.",K)]],
 ix+wA+18,538,iy+14)
# ---- card B
tB=tA+HA+12;wB=477;hB_img=wB*im48.height/im48.width;HB=40+hB_img+12
frame(R(57.4,tB,552.4,tB+HB))
header(tB,2,"sp³-gibridlanish: 1 ta s + 3 ta p → 4 ta sp³")
bx,by=66,tB+38;sc=wB/im48.width
p.insert_image(R(bx,by,bx+wB,by+hB_img),stream=png(im48))
def lab(t,xpx,ypx,size,right=False,col=NAVY,bold=True):
    w=tw(t,size,bold);put(t,bx+xpx*sc-(w if right else 0),by+ypx*sc,size,col,bold)
lab("1 ta s",118,250,11.5,True);lab("3 ta p",432,250,11.5,True);lab("4 ta sp³",1050,250,11.5,True)
lab("Bunda uglerod atomi 4 ta boshqa atom bilan",50,578,10.5,False,K,False)
lab("4 ta σ-bog‘ hosil qiladi:",50,636,10.5,False,K,False)
cv.flush()
print(tA,tA+HA,tB,tB+HB)
d.save("r4/q4_e1.pdf",garbage=4,clean=True,deflate=True)
fitz.open("r4/q4_e1.pdf")[32].get_pixmap(dpi=110).save("r4/q4_e1.png")
