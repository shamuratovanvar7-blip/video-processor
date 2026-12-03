import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools");sys.path.insert(0,"/home/user/video-processor/kitob/r4")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
V="Kimyo_4-qism_yakuniy_v25.pdf"
d=fitz.open(V);S=fitz.open(V);RG=fitz.open("r4/h3/rangli.pdf")
W=lambda p,r:p.draw_rect(r,color=None,fill=(1,1,1))
CY=(0,.8,1);NV=(0x1b/255,0x25/255,0x60/255);TE=(0.0745,0.733,0.686);BX=(0.165,0.235,0.43)
UP=(0.24,0.47,0.82);DN=(0.85,0.25,0.27)
def frame(p,r,fill=True):
    sh=p.new_shape();sh.draw_rect(r,radius=0.02);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1) if fill else None);sh.commit()
def rclip(i):
    r=RG[i];x1=max([x["rect"].x1 for x in r.get_drawings() if x["rect"].width<1400 and x["rect"].y0>95]+[b[2] for b in r.get_text("blocks") if b[1]>95])
    return R(38,120,min(1417.9,x1+8),812)
def figcard(p,top,i,x0):
    c=rclip(i);h=476/c.width*c.height;bot=top+14+h
    frame(p,R(x0,top,x0+495,bot));p.show_pdf_page(R(x0+9.6,top+7,x0+485.6,top+7+h),RG,i,clip=c);return bot
def move(p,k,clip,y): p.show_pdf_page(R(clip.x0,y,clip.x1,y+clip.height),S,k-315,clip=clip)
def header(p,x0,top,n,title):
    cv=rs.Canvas(p);tw=cv.width([(title,'n')],12.5,False)
    sh=p.new_shape();sh.draw_rect(R(x0+22.1,top+12.4,x0+40+tw+14,top+31.8),radius=0.5);sh.finish(color=None,fill=(1,1,0.4))
    sh.draw_oval(R(x0+9.9,top+11.45,x0+31.3,top+32.85));sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
    cv.text(x0+40,top+26.4,[(title,'n')],12.5,(0,0,0))
    w=cv.width([(str(n),'n')],11,True);cv.text(x0+20.6-w/2,top+26,[(str(n),'n')],11,(1,1,1),True);cv.flush()
def renum(p,cx,cy,n):
    sh=p.new_shape();sh.draw_circle(P(cx,cy),10.65);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
    cv=rs.Canvas(p);w=cv.width([(str(n),'n')],11,True);cv.text(cx-w/2,cy+3.9,[(str(n),'n')],11,(1,1,1),True);cv.flush()
def earrow(sh,x,y0,y1,up):
    if up: sh.draw_line(P(x,y1),P(x,y0));sh.draw_polyline([P(x-2.7,y0+3.2),P(x,y0),P(x+2.7,y0+3.2)])
    else: sh.draw_line(P(x,y0),P(x,y1));sh.draw_polyline([P(x-2.7,y1-3.2),P(x,y1),P(x+2.7,y1-3.2)])
    sh.finish(color=UP if up else DN,width=1.15,closePath=False)
def group(p,cv,x,by,bs,step,gg,subs,n):
    """subs: list of (label,[cells]); returns end x"""
    sh=p.new_shape()
    for lab,cells in subs:
        gx=x
        for c in cells:
            sh.draw_rect(R(x,by,x+bs,by+bs),radius=0.18);sh.finish(color=BX,width=1.44,fill=(1,1,1))
            if c=="ud": earrow(sh,x+bs*0.32,by+bs*0.17,by+bs*0.83,True);earrow(sh,x+bs*0.68,by+bs*0.17,by+bs*0.83,False)
            elif c=="u": earrow(sh,x+bs/2,by+bs*0.17,by+bs*0.83,True)
            x+=step
        x=x-step+bs
        lw=cv.width([(n+lab if False else lab,'n')],11,False);cv.text((gx+x)/2-lw/2,by-5.1,[(lab,'n')],11,NV)
        x+=gg
    sh.commit();return x-gg
def gwidth(subs,bs,step,gg): return sum((len(c)-1)*step+bs for _,c in subs)+gg*(len(subs)-1)
def qcard(p,x0,top,num,title,Z,sym,shells,val,nn,ground,exc,bs=19.2,step=22.1,gg=10.8):
    frame(p,R(x0,top,x0+495,top+185.25))
    sh=p.new_shape();sh.draw_rect(R(x0+9.3,top+35.5,x0+485.1,top+174.4),radius=0.06);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0");sh.commit()
    header(p,x0,top,num,title)
    cv=rs.Canvas(p);cx=x0+247.5
    wz=cv.width([(Z,'n')],13,False);ws=cv.width([(sym,'n')],24,False);tot=wz+3.7+ws+6+shells*7.1+4
    x=cx-tot/2;cv.text(x,top+67.1,[(Z,'n')],13,NV);x+=wz+3.7;cv.text(x,top+67.1,[(sym,'n')],24,NV);x+=ws+6
    sh=p.new_shape();ay=top+65.5
    for i in range(shells):
        hh=13.3+1.8*i;ax=x+i*7.1
        sh.draw_bezier(P(ax,ay-hh),P(ax+6,ay-hh*0.55),P(ax+6,ay+hh*0.55),P(ax,ay+hh))
    sh.finish(color=TE,width=2.13,closePath=False);sh.commit()
    w=cv.width([(val,'n')],11,False);cv.text(cx-w/2,top+95.6,[(val,'n')],11,NV)
    G=gwidth(ground,bs,step,gg);nl=cv.width([(f"n={nn}",'n')],11,False)
    total=nl+12+G+16+46+16+G;x=cx-total/2;by=top+122.4+(19.2-bs)/2
    cv.text(x,top+139.1,[(f"n={nn}",'n')],11,NV);x+=nl+12
    g0=x;x=group(p,cv,x,by,bs,step,gg,ground,nn)
    lab="asosiy holat";w=cv.width([(lab,'n')],11,False);cv.text((g0+x)/2-w/2,top+161.6,[(lab,'n')],11,NV)
    a0=x+16;a1=a0+46;y=top+140.6
    sh=p.new_shape();sh.draw_line(P(a0,y),P(a1-10,y));sh.finish(color=TE,width=2.6,dashes="[1.3 1.3] 0");sh.draw_polyline([P(a1-10,y-5),P(a1,y),P(a1-10,y+5)]);sh.finish(color=None,fill=TE,closePath=True);sh.commit()
    w=cv.width([("+E",'n')],11,False);cv.text((a0+a1)/2-w/2,top+130.1,[("+E",'n')],11,TE)
    x=a1+16;g0=x;x=group(p,cv,x,by,bs,step,gg,exc,nn)
    lab="qo‘zg‘algan holat";w=cv.width([(lab,'n')],11,False);cv.text((g0+x)/2-w/2,top+161.6,[(lab,'n')],11,NV)
    cv.flush();return top+185.25
# ---- 319/320 Bor (sp2)
p=d[4];W(p,R(54,485,557,782))
qcard(p,57.4,490.9,1,"Borning qo‘zg‘algan holati","+5","B",2,"2 va 3 (valent elektronlar)",2,
      [("s",["ud"]),("p",["u","",""])],[("s",["u"]),("p",["u","u",""])])
p=d[5];W(p,R(40,62,541,782))
fb=figcard(p,74.6,1,43.1)
t1=fb+10;move(p,320,R(40,92,541,252),t1-4.6)
t2=t1-4.6+160+10;move(p,320,R(40,280,541,548),t2-5.1)
print("320 bottom",t2-5.1+268)
renum(p,63.75,118.5+(t1-4.6-92),2);renum(p,63.75,329.75+(t2-5.1-280),3)
# ---- 327/328 Fosfor (sp3d)
DD=dict(bs=16.5,step=18.6,gg=8)
p=d[12];W(p,R(54,425,557,782))
qcard(p,57.4,460.1,1,"Fosforning qo‘zg‘algan holati","+15","P",3,"2, 8 va 5 (valent elektronlar)",3,
      [("s",["ud"]),("p",["u","u","u"]),("d",["","","","",""])],[("s",["u"]),("p",["u","u","u"]),("d",["u","","","",""])],**DD)
p=d[13];W(p,R(40,62,541,782))
fb=figcard(p,74.6,3,43.1)
t1=fb+10;move(p,328,R(40,70,541,465),t1-4.6)
print("328 bottom",t1-4.6+395)
dd=t1-4.6-70;renum(p,63.75,92.25+dd,2);renum(p,63.75,350.25+dd,3)
# ---- 329 Oltingugurt (sp3d2)
p=d[14];W(p,R(54,198,557,782))
b=qcard(p,57.4,204.4,1,"Oltingugurtning qo‘zg‘algan holati","+16","S",3,"2, 8 va 6 (valent elektronlar)",3,
      [("s",["ud"]),("p",["ud","u","u"]),("d",["","","","",""])],[("s",["u"]),("p",["u","u","u"]),("d",["u","u","","",""])],**DD)
print("329 bottom",figcard(p,b+10,4,57.4))
d.save("r4/h3/out12.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h3/out12.pdf")
from PIL import Image
ims=[]
for k in (319,320,327,328,329):
    o[k-315].get_pixmap(dpi=55).save("r4/h3/t.png");ims.append(Image.open("r4/h3/t.png").copy())
Sx=Image.new("RGB",(ims[0].width*3,ims[0].height*2),"white")
for j,im in enumerate(ims):Sx.paste(im,((j%3)*ims[0].width,(j//3)*ims[0].height))
Sx.save("r4/h3/B26.png")
