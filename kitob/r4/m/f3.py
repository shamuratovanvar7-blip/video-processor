import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
import q_lib as Q
from q_lib import para,tri,poly,line,arrow,box,dashed,card_head,card_frame,NAVY,BLK,PUR,TEAL,TEALB,PILL,YEL,MAR
d=fitz.open('r4/m/s2.pdf');S=fitz.open('r4/m/s2.pdf')
W=(1,1,1)
def cover(p,r,c=W): p.draw_rect(r,color=None,fill=c)
RED2=(0.839,0.157,0.157);TE=(0.0745,0.7333,0.6863)
# ================= 374
p=d[12]
cover(p,R(40,62,556,786))
p.show_pdf_page(R(40,70,556,392),S,12,clip=R(40,70,556,392))
cover(p,R(68.6,135.3,329.7,347.7))
ax,ay=97,300
arrow(p,(ax,ay),(ax,145),NAVY,1.4,6);arrow(p,(ax,ay),(318,ay),NAVY,1.4,6)
para(p,ax-14,152,20,"E",11,color=NAVY);para(p,304,ay+12,40,"yo‘l",9.5,color=NAVY)
yR,yP=265,288
def prof(peak,col):
    sh=p.new_shape();sh.draw_line(P(100,yR),P(150,yR))
    sh.draw_bezier(P(150,yR),P(172,yR),P(186,peak),P(205,peak))
    sh.draw_bezier(P(205,peak),P(226,peak),P(242,yP),P(268,yP))
    sh.draw_line(P(268,yP),P(314,yP));sh.finish(color=col,width=2,closePath=False);sh.commit()
prof(170,RED2);prof(215,TE)
line(p,(120,170),(205,170),(0.5,0.5,0.5),0.6,"[2 2] 0");line(p,(145,215),(205,215),(0.5,0.5,0.5),0.6,"[2 2] 0")
arrow(p,(120,yR),(120,171),RED2,1.3,5);arrow(p,(145,yR),(145,216),TE,1.3,5)
para(p,101,224,30,"{r:E_{a}}",10.5);para(p,125,250,30,"E_{a}′",10.5,color=TE)
line(p,(232,150),(248,150),RED2,2);para(p,252,153.5,90,"katalizatorsiz",9,color=RED2)
line(p,(232,163),(248,163),TE,2);para(p,252,166.5,90,"katalizator bilan",9,color=TE)
for cx,t in ((128,"reagentlar"),(286,"mahsulotlar")):
    w=Q.tw(t,10.5)+16
    box(p,R(cx-w/2,318,cx+w/2,337),PILL,PUR,rad=0.15,width=0.8)
    para(p,cx-w/2+8,331.5,100,t,10.5,color=NAVY)
# card 4 moved up
p.show_pdf_page(R(40,401,556,640),S,12,clip=R(40,463,556,702))
y0=654;y=card_head(p,y0,5,"Sanoatda katalizator nima uchun kerak?",x0=57.4)
y=para(p,70,y,470,"Katalizator muvozanat holatini o‘zgartirmaydi va mahsulot unumini oshirmaydi — u faqat muvozanatga {p:tezroq} erishishga yordam beradi. Shuning uchun $NH3$ sintezida temir katalizatordan {p:vaqtni tejash} uchun foydalaniladi, unumni esa bosim, temperatura va konsentratsiyani o‘zgartirib oshirishadi (Le-Shatelye prinsipi).",10.99,lead=14.2)
card_frame(p,y0,y-4,x0=57.4,x1=552.4);print('374 end',y-4)
# ================= 376
p=d[14]
cover(p,R(40,140,556,786))
p.show_pdf_page(R(40,145,556,582),S,14,clip=R(40,208,556,645))
y0=596
w=Q.tw("Grafiklarni o‘qish qoidalari",12.5)
box(p,R(57.4+22,y0+8,57.4+44+w,y0+27.5),YEL,rad=0.5)
sh=p.new_shape();sh.draw_circle(P(57.4+21,y0+17.75),10);sh.finish(color=None,fill=MAR);sh.commit()
para(p,57.4+21-Q.tw("i",11,True)/2,y0+21.6,20,"i",11,color=(1,1,1),bold=True)
para(p,57.4+36,y0+22.3,400,"Grafiklarni o‘qish qoidalari",12.5)
y=y0+42
for t in ["Konsentratsiya yoki bosim o‘zgartirilganda egri chiziqda {p:sakrash} bo‘ladi; temperatura o‘zgarganda sakrash yo‘q — egri silliq o‘zgaradi.",
          "Muvozanat {p:o‘ngga} siljisa mahsulot ko‘payadi, reagentlar kamayadi; {p:chapga} siljisa — aksincha.",
          "O‘zgarishlar {p:koeffitsiyentlarga proporsional}: $2SO2 + O2 ⇄ 2SO3$ da [$SO2$] va [$SO3$] bir xil, [$O2$] esa 2 marta kam o‘zgaradi.",
          "Yangi muvozanatda K faqat temperatura o‘zgargandagina o‘zgaradi."]:
    tri(p,66,y,TEAL);y=para(p,78,y,462,t,10.5,lead=13.6)+2
card_frame(p,y0,y-4,x0=57.4,x1=552.4);print('376 end',y-4)
# ================= 379 H2+I2 graph
p=d[17]
cover(p,R(182.6,649,445,743.3))
t1,t2,xe=261.9,340.5,443.5
for x in (t1,t2): line(p,(x,654),(x,742),(0.2,0.2,0.2),0.7,"[3 2] 0")
def curve(y0,y1,col):
    pts=[(182.4,y0),(t1,y0)]
    for i in range(1,61):
        x=t1+(xe-t1)*i/60;f=1-math.exp(-(x-t1)/22)
        pts.append((x,y0+(y1-y0)*f))
    poly(p,pts,col,1.57)
    line(p,(t1,y0),(xe,y0),(0.2,0.2,0.2),0.6,"[3 2] 0")
import math
curve(688.6,681.6,(0.1216,0.2471,0.6275));curve(710.0,703.0,(0.0745,0.7333,0.6863));curve(727.9,741.9,(0.7529,0.1255,0.1647))
d.save('r4/m/s3.pdf',garbage=4,deflate=True)
