import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
d=fitz.open("Kimyo_4-qism_yakuniy_v31.pdf")
OR=(1.0,0.45,0.08);ST=(0.80,0.30,0.05);G=(0.35,0.35,0.35)
def lobe(sh,c,ang,L,W,op=0.6):
    a=math.radians(ang);ux,uy=math.cos(a),-math.sin(a);nx,ny=-uy,ux
    f=lambda u,v:P(c.x+ux*u+nx*v,c.y+uy*u+ny*v)
    sh.draw_bezier(f(0,0),f(L*0.15,W*0.62),f(L*1.0,W*0.72),f(L,0));sh.draw_bezier(f(L,0),f(L*1.0,-W*0.72),f(L*0.15,-W*0.62),f(0,0))
    sh.finish(color=ST,fill=OR,width=0.6,closePath=True,fill_opacity=op,stroke_opacity=0.9)
def dline(p,a,b):
    sh=p.new_shape();sh.draw_line(a,b);sh.finish(color=G,width=0.6,dashes="[2.4 1.8] 0",closePath=False);sh.commit()
def arc(p,c,r,t0,t1,lab,lx,ly):
    sh=p.new_shape();pts=[P(c.x+r*math.cos(math.radians(t)),c.y-r*math.sin(math.radians(t))) for t in [t0+(t1-t0)*i/30 for i in range(31)]]
    sh.draw_polyline(pts);sh.finish(color=(0.15,0.15,0.2),width=0.8,closePath=False);sh.commit()
    cv=rs.Canvas(p);w=cv.width([(lab,'n')],8.5,True);cv.text(lx-w/2,ly,[(lab,'n')],8.5,(0.1,0.1,0.15),True);cv.flush()
PAGES={ # idx: (bx0, fy, clipx1, rangli page, icons, geometry?)
 2:(67,401.825+7,1344.7,0),5:(52.7,81.6,1417.9,1),8:(67,348.6,1373.77,2),13:(52.7,81.6,1417.9,3),14:(67,406.65,1357.3,4)}
LOB={0:[(180,127),(0,127)],1:[(90,113),(-30,113),(-150,113)],3:[(133,79),(90,113),(-8,109),(-155,117),(-90,113)],
     4:[(45,73),(-135,73),(90,113),(174,101),(-6,101),(-90,113)]}
ICX={0:[354.7,493.5],1:[285.3,424.1,562.8],2:[216.0,354.7,493.5,632.2],3:[146.6,285.3,424.1,562.8,701.6],4:[71.6,210.3,349.1,487.8,626.6,765.3]}
CAP={2:646.95,5:307.09,13:307.09,14:642.49}
# --- sp page: bigger top row, no BeH2
RG=fitz.open("r4/h3/rangli.pdf");p=d[2];s0=476/(1344.7-38);K=1.35;top=401.825
p.draw_rect(R(54,top-4,557,782),color=None,fill=(1,1,1))
hT=290*s0*K;hB=400*s0;bot=top+7+hT+hB+7
sh=p.new_shape();sh.draw_rect(R(57.4,top,552.4,bot),radius=0.02);sh.finish(color=(0,.8,1),width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1));sh.commit()
cxp=67+(715-38)*s0;wT=490*s0*K
p.show_pdf_page(R(cxp-wT/2,top+7,cxp+wT/2,top+7+hT),RG,0,clip=R(470,122,960,412))
p.show_pdf_page(R(67,top+7+hT,543,top+7+hT+hB),RG,0,clip=R(38,412,1344.7,812))
fy2=top+7+hT-292*s0;CAP[2]+=fy2-408.825;PAGES[2]=(67,fy2,1344.7,0)
print("sp card bottom",bot)
for idx,(bx0,fy,x1,ri) in PAGES.items():
    p=d[idx];s=476/(x1-38);T=lambda X,Y:P(bx0+(X-38)*s,fy+(Y-120)*s)
    # hybrid icons
    for x0 in ICX[ri]:
        a=T(x0-4,563);b=T(x0+70.8,740.5);p.draw_rect(R(a.x,a.y,b.x,b.y),color=None,fill=(1,1,1))
        c=T(x0+33.4,679);sh=p.new_shape()
        lobe(sh,c,270,36.5*s,23.9*s);lobe(sh,c,90,112.3*s,75.8*s);sh.commit()
    if ri==2: continue
    # geometry
    c=T(1170,660);a=T(985,506);b=T(x1,0)
    p.draw_rect(R(a.x,a.y,b.x,CAP[idx]-0.8),color=None,fill=(1,1,1))
    Lm=max(L for _,L in LOB[ri])*s*0.95;Wd=Lm*0.675
    H=Lm+16
    dline(p,P(c.x-H,c.y),P(c.x+H,c.y))
    if ri!=0: dline(p,P(c.x,c.y-H+4),P(c.x,min(c.y+H-6,CAP[idx]-2)))
    if ri in (3,4): dline(p,P(c.x-H*0.72,c.y+H*0.62),P(c.x+H*0.72,c.y-H*0.62))
    sh=p.new_shape()
    lobs=LOB[ri]
    for ang,L in lobs: lobe(sh,c,ang+180,0.325*L*s*0.95,0.21*Lm/0.675*0.675*1.0 if False else 8.5*Lm/40)
    for ang,L in sorted(lobs,key=lambda t:t[1]): lobe(sh,c,ang,L*s*0.95,Wd)
    sh.draw_circle(c,2.2);sh.finish(color=None,fill=(0.45,0.2,0.05));sh.commit()
    r=Lm*0.62
    if ri==0: arc(p,c,r*0.75,0,180,"180°",c.x,c.y-r*0.75-4)
    if ri==1: arc(p,c,r,90,210,"120°",c.x-r-8,c.y-r*0.55)
    if ri==3: arc(p,c,r,-8,90,"90°",c.x+r+6,c.y-r*0.8)
    if ri==4: arc(p,c,r,-6,90,"90°",c.x+r+6,c.y-r*0.8)
d.save("r4/h3/out17.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h3/out17.pdf")
from PIL import Image
ims=[]
for idx,clip in ((2,R(57,395,553,700)),(5,R(43,72,539,330)),(8,R(57,340,553,600)),(13,R(43,72,539,330)),(14,R(57,398,553,672))):
    o[idx].get_pixmap(dpi=150,clip=clip).save("r4/h3/t.png");ims.append(Image.open("r4/h3/t.png").convert("RGB"))
Wm=max(i.width for i in ims);Hs=sum(i.height for i in ims)+20*len(ims)
S=Image.new("RGB",(Wm,Hs),"white");y=0
for im in ims:S.paste(im,(0,y));y+=im.height+20
S.save("Kimyo_4-qism_gibrid_oldindan.png")
