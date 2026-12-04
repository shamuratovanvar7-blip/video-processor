import sys,warnings,math;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
d=fitz.open("r4/h4/out2.pdf")
NV=(0x1b/255,0x25/255,0x60/255);CY=(0,.8,1)
def bg(p,x,y):
    pix=p.get_pixmap(dpi=144,clip=R(x-0.5,y-0.5,x+0.5,y+0.5));return tuple(v/255 for v in pix.pixel(0,0)[:3])
# ---- item 3: 3-betda -> 331-bet
for idx,org,txt in ((13,(59.238,682.707),"Yolg‘iz juftli (331-bet): seesaw, T-shakl, chiziqli"),(15,(63.254,463.4),"Yolg‘iz juftli (331-bet)")):
    p=d[idx];sp=None
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            for s in l["spans"]:
                if "3-betda" in s["text"] and abs(s["origin"][1]-org[1])<0.5: sp=s
    bb=R(sp["bbox"]);col=bg(p,bb.x0-1.2,(bb.y0+bb.y1)/2)
    p.draw_rect(R(bb.x0-0.3,bb.y0+0.6,bb.x1+0.5,bb.y1-0.4),color=None,fill=col)
    c=sp["color"];c=((c>>16)/255,((c>>8)&255)/255,(c&255)/255)
    cv=rs.Canvas(p);cv.text(sp["origin"][0],sp["origin"][1],[(txt,'n')],sp["size"],c);cv.flush()
# ---- item 4: new card on 318
p=d[3];x0=43.1;top=554.8;bot=772.0;cx=x0+247.5
p.draw_rect(R(40,551,541,782),color=None,fill=(1,1,1))
sh=p.new_shape();sh.draw_rect(R(x0,top,x0+495,bot),radius=0.02);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1));sh.commit()
cv=rs.Canvas(p)
def t(x,y,runs,size,col=NV,bold=False,center=True):
    if isinstance(runs,str): runs=[(runs,'n')]
    w=cv.width(runs,size,bold);cv.text(x-(w/2 if center else 0),y,runs,size,col,bold);return w
title="Gibridlanish turini qanday aniqlaymiz?";tw=cv.width([(title,'n')],12.5,False)
sh=p.new_shape();sh.draw_rect(R(x0+22.1,top+12.4,x0+40+tw+14,top+31.8),radius=0.5);sh.finish(color=None,fill=(1,1,0.4))
sh.draw_circle(P(x0+20.6,top+22.15),10.65);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
cv.text(x0+40,top+26.4,[(title,'n')],12.5,(0,0,0));t(x0+20.6,top+26,"5",11,(1,1,1),True)
# steps
sy=top+42;bh=36
steps=[("1","σ-bog‘larni sanang","(π-bog‘lar sanalmaydi)",(0.90,0.95,1.0),(0.3,0.5,0.85)),
       ("2","Yolg‘iz juftlarni sanang","(markaziy atomda)",(1.0,0.95,0.88),(0.85,0.55,0.15)),
       ("3","Qo‘shing = soha soni","(jadvaldan turini toping)",(0.92,0.98,0.92),(0.3,0.62,0.35))]
bw=132;gap=24;xs=cx-(3*bw+2*gap)/2
for i,(n,a,b,f,c) in enumerate(steps):
    x=xs+i*(bw+gap)
    sh=p.new_shape();sh.draw_rect(R(x,sy,x+bw,sy+bh),radius=0.2);sh.finish(color=c,width=0.9,fill=f)
    sh.draw_circle(P(x+11,sy+bh/2),7.5);sh.finish(color=None,fill=c);sh.commit()
    t(x+11,sy+bh/2+3.6,n,10,(1,1,1),True);t(x+20,sy+15,a,9.5,NV,True,False);t(x+20,sy+28,b,8.5,(0.35,0.35,0.4),False,False)
    if i<2: t(x+bw+gap/2,sy+bh/2+5.5,"+" if i==0 else "=",15,(0.55,0.2,0.65),True)
# mapping chips
my=sy+bh+12
maps=[("2","sp",[]),("3","sp",[("2",'sup')]),("4","sp",[("3",'sup')]),("5","sp",[("3",'sup'),("d",'n')]),("6","sp",[("3",'sup'),("d",'n'),("2",'sup')])]
cw=82;cg=8;xm=cx-(5*cw+4*cg)/2
cols=[(0.85,0.93,1.0),(0.88,0.97,0.98),(0.93,0.88,0.99),(1.0,0.97,0.75),(0.80,0.93,0.92)]
for i,(n,a,rest) in enumerate(maps):
    x=xm+i*(cw+cg);sh=p.new_shape();sh.draw_rect(R(x,my,x+cw,my+19),radius=0.45);sh.finish(color=(0.45,0.55,0.7),width=0.6,fill=cols[i]);sh.commit()
    t(x+cw/2,my+13,[(n+" soha → ",'n'),(a,'n')]+rest,9.5,NV,True)
# examples
ey=my+34
t(x0+14,ey+8,"Misollar:",9.5,(0.5,0,0.125),True,False)
ex=[([("BeH",'n'),("2",'sub')],"2 + 0 = 2",[("sp",'n')]),([("BF",'n'),("3",'sub')],"3 + 0 = 3",[("sp",'n'),("2",'sup')]),
    ([("CH",'n'),("4",'sub')],"4 + 0 = 4",[("sp",'n'),("3",'sup')]),([("NH",'n'),("3",'sub')],"3 + 1 = 4",[("sp",'n'),("3",'sup')]),
    ([("H",'n'),("2",'sub'),("O",'n')],"2 + 2 = 4",[("sp",'n'),("3",'sup')]),([("PCl",'n'),("5",'sub')],"5 + 0 = 5",[("sp",'n'),("3",'sup'),("d",'n')]),
    ([("SF",'n'),("6",'sub')],"6 + 0 = 6",[("sp",'n'),("3",'sup'),("d",'n'),("2",'sup')])]
ew=53;eg=4.5;xe=x0+84
for i,(f,calc,r) in enumerate(ex):
    x=xe+i*(ew+eg);sh=p.new_shape();sh.draw_rect(R(x,ey-2,x+ew,ey+44),radius=0.15);sh.finish(color=(0.75,0.75,0.82),width=0.6,fill=(0.98,0.98,1.0));sh.commit()
    t(x+ew/2,ey+10,f,10,NV,True);t(x+ew/2,ey+24,calc,8.5,(0.35,0.35,0.4));t(x+ew/2,ey+38,[("→ ",'n')]+r,9.5,(0.15,0.5,0.2),True)
# tip
ty=bot-30
sh=p.new_shape();sh.draw_rect(R(x0+14,ty,x0+481,ty+18),radius=0.5);sh.finish(color=(0.85,0.3,0.25),width=0.7,fill=(1.0,0.94,0.92));sh.commit()
t(cx,ty+12.5,[("Diqqat: qo‘sh va uch bog‘da faqat 1 ta σ sanaladi. Masalan, CO",'n'),("2",'sub'),(" da C: 2σ + 0 juft = 2 → sp",'n')],9,(0.6,0.12,0.1),True)
cv.flush()
d.save("r4/h4/out3.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h4/out3.pdf")
o[3].get_pixmap(dpi=150,clip=R(38,545,545,780)).save("r4/h4/c318.png")
o[13].get_pixmap(dpi=120,clip=R(40,660,545,700)).save("r4/h4/c328.png");o[15].get_pixmap(dpi=120,clip=R(40,440,545,480)).save("r4/h4/c330.png")
