import sys,io,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from PIL import Image,ImageDraw
R=fitz.Rect
IM="/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/images/"
BLUE=(0.30,0.30,0.95);BLK=(0,0,0);LB=(0.184,0.435,0.753);RD=(0.816,0.188,0.188)
def prep(n,boxes):
    im=Image.open("r4/i77_clean.png" if n==77 else IM+f"{n}.png").convert("RGBA");bg=Image.new("RGBA",im.size,"white");bg.alpha_composite(im);im=bg.convert("RGB")
    d=ImageDraw.Draw(im)
    for b in boxes:d.rectangle(b,fill="white")
    b=io.BytesIO();im.save(b,"PNG",optimize=True);return b.getvalue(),im.size
SRC="Kimyo_3-qism_yakuniy_v50.pdf"
s=fitz.open(SRC);d=fitz.open(SRC);p=d[101]
p.draw_rect(R(40,148,541,730),color=None,fill=(1,1,1))
def frame(y0,y1,x0=43.0,x1=538.0,rad=0.02):
    sh=p.new_shape();sh.draw_rect(R(x0,y0,x1,y1),radius=rad);sh.finish(color=(0,.8,1),width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1));sh.commit()
def clip(y0,y1,dy,x0=46,x1=535):
    p.show_pdf_page(R(x0,y0+dy,x1,y1+dy),s,101,clip=R(x0,y0,x1,y1))
def picture(n,boxes,y0,labels):
    png,(W,H)=prep(n,boxes);sc=456/W;ih=H*sc
    frame(y0,y0+ih+10,53.1,527.1,0.03)
    ix,iy=58,y0+5;p.insert_image(R(ix,iy,ix+456,iy+ih),stream=png)
    cv=rs.Canvas(p)
    for t,x,y,size,col,right in labels:
        w=cv.width([(t,'n')],size)
        cv.text(ix+x*sc-(w if right else 0),iy+y*sc,[(t,'n')],size,col)
    cv.flush();return y0+ih+10
# ---- layout numbers
W1,H1=1396,258;W2,H2=1297,359
ih1=H1*456/W1;ih2=H2*456/W2
c1=258;e1=c1+ih1+10
dy1=e1-322.1;B1=366.6+dy1
T2=B1+11.3;dy2=T2-377.9
c2=481.1+dy2+3.4;e2=c2+ih2+10
TXT0=e2+3.4;TXT1=TXT0+57;B2=TXT1+11.5
# ---- card 1
frame(151.4,B1);clip(152.5,256,0)
cvt=rs.Canvas(p)
picture(76,[(205,20,345,57),(56,166,176,206),(1068,48,1303,92)],c1,[
 ("bog‘lanish",275-0.5*cvt.width([("bog‘lanish",'n')],7.5)/(456/W1),46,7.5,BLUE,False),
 ("yadrolar",174,196,7.5,BLUE,True),
 ("Bog‘lanish chizig‘i",1300,86,8.5,BLK,True)])
clip(323,357,dy1)
# ---- card 2
frame(T2,B2);clip(379.5,482,dy2)
picture(77,[(5,162,112,188),(800,282,932,343)],c2,[
 ("bog‘lanish",2,182,6.8,BLUE,False),
 ("Tugun",812,300,7.5,BLK,False),
 ("tekisligi",812,328,7.5,BLK,False)])
frame(TXT0,TXT1,53.1,527.1,0.03)
cv=rs.Canvas(p);SP=cv.width([(" ",'n')],11)
paras=[[("Qoplanish turlari:",LB),(" pπ–pπ (p–p), pπ–dπ (p–d), dπ–dπ (d–d).",BLK)],
 [("Qoplanish sohasi tugun tekisligining ikki tomonida, ya’ni bog‘ o‘qidan tashqarida joylashadi. σ-bog‘ga nisbatan π-bog‘ ",BLK),("kuchsizroq",RD),(" va reaksiyaga ",BLK),("oson",RD),(" kirishadi.",BLK)]]
y=TXT0+15;X0=62;XM=518
for para in paras:
    x=X0;words=[]
    for txt,col in para:
        for w in txt.split(" "):
            if w: words.append((w,col))
    for w,col in words:
        ww=cv.width([(w,'n')],11)
        if x+ww>XM: x=X0;y+=14.3
        cv.text(x,y,[(w,'n')],11,col);x+=ww+SP
    y+=14.3
cv.flush()
print(B2,y)
d.save("r4/e10.pdf",garbage=4,clean=True,deflate=True)
