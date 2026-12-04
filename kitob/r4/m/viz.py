import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
import q_lib as Q
from q_lib import box,line,poly,arrow,NAVY,PUR,BLK,TEAL,ORG,GRN,GRAY
from lsp import lpara,lwidth
GLS=(0.42,0.58,0.70);LIQ=(0.87,0.95,1.0);LIQ2=(0.80,0.91,0.99)
CAT=((0.82,0.96,0.97),(0.05,0.55,0.55));AN=((0.84,0.95,0.72),(0.25,0.55,0.15));MOL=((1,1,1),PUR)
SGRN=(0.18,0.68,0.35)
def shp(p): return p.new_shape()
def ion(p,cx,cy,lab,kind):
    f,s=kind;w=max(lwidth(lab,7.6,0.15)+9,19)
    sh=shp(p);sh.draw_oval(R(cx-w/2,cy-7.2,cx+w/2,cy+7.2));sh.finish(color=s,fill=f,width=0.8);sh.commit()
    lpara(p,cx-lwidth(lab,7.6,0.15)/2,cy+2.7,200,lab,7.6,color=NAVY,sp=0.15)
def beaker(p,x,yt,w,h,lev=0.78):
    yb=yt+h;ly=yb-h*lev
    box(p,R(x+1,ly,x+w-1,yb-1),LIQ,rad=0.05)
    box(p,R(x+1,ly,x+w-1,ly+5),LIQ2,rad=0)
    line(p,(x+1,ly),(x+w-1,ly),(0.55,0.75,0.9),0.8)
    poly(p,[(x-4,yt),(x,yt+3),(x,yb-4),(x+4,yb),(x+w-4,yb),(x+w,yb-4),(x+w,yt+3),(x+w+4,yt)],GLS,1.5)
    for k in range(4): line(p,(x+w-10,ly+8+k*11),(x+w-1,ly+8+k*11),GLS,0.6)
    line(p,(x+6,yt+8),(x+6,yb-10),(1,1,1),2.2)   # glint
    return ly,yb
def gauge(p,x,yt,yb,a,col,lab):
    para=lambda xx,yy,t,s,c: lpara(p,xx,yy,100,t,s,color=c,sp=0.3)
    box(p,R(x,yt,x+11,yb),(0.95,0.96,0.97),(0.6,0.65,0.7),rad=0.5,width=0.7)
    hh=(yb-yt-2)*a
    if hh>3: box(p,R(x+1.5,yb-1.5-hh,x+9.5,yb-1.5),col,rad=0.45)
    else: box(p,R(x+1.5,yb-4.5,x+9.5,yb-1.5),col,rad=0.5)
    para(x+5.5-lwidth("α",10,0.3)/2,yt-4,"α",10,NAVY)
    para(x+5.5-lwidth(lab,8.4,0.3)/2,yb+10,lab,8.4,col)
def label(p,cx,y,f,tag,tcol):
    w=lwidth(f,11.5,0.5);tw_=lwidth(tag,8.6,0.4);W=w+tw_+30
    x=cx-W/2
    box(p,R(x,y,x+w+14,y+18),(1,1,1),PUR,rad=0.5,width=0.9)
    lpara(p,x+7,y+13.2,200,f,11.5,color=PUR,sp=0.5)
    box(p,R(x+w+18,y+2.5,x+w+18+tw_+12,y+15.5),tcol,rad=0.5)
    lpara(p,x+w+24,y+12.1,200,tag,8.6,color=(1,1,1),sp=0.4)
def caption(p,cx,y,lines,col=NAVY):
    for t in lines: lpara(p,cx-lwidth(t,9.6,0.4)/2,y,300,t,9.6,color=col,sp=0.4);y+=12.5
def scatter(p,x0,x1,y0,y1,items,seed=1):
    import random;random.seed(seed)
    if not items: return
    ws=[max(lwidth(l,7.6,0.15)+9,19) for l,k in items]
    W=x1-x0;rows=[[]];cw=0
    for i,w in enumerate(ws):
        if rows[-1] and cw+w+(len(rows[-1]))*8>W*0.92: rows.append([]);cw=0
        rows[-1].append(i);cw+=w
    # balance: at most 3 rows; if fewer rows than 3 and many items, split evenly
    n=len(items)
    if len(rows)<3 and n>=7:
        per=-(-n//3);rows=[list(range(i,min(i+per,n))) for i in range(0,n,per)]
    nr=len(rows)
    for r,row in enumerate(rows):
        tot=sum(ws[i] for i in row);gap=(W-tot)/(len(row)+1)
        x=x0+gap+(random.uniform(-4,4) if len(row)>1 else 0)
        cy=y0+(y1-y0)*(r+0.5)/nr
        for i in row:
            ion(p,x+ws[i]/2,cy+random.uniform(-2.2,2.2),*items[i]);x+=ws[i]+gap
def precip(p,x,w,yb,lab):
    import random;random.seed(7)
    pts=[(x+2,yb-2)]
    for k in range(9): pts.append((x+2+k*(w-4)/8,yb-12-4*((k%3)==1)))
    pts.append((x+w-2,yb-2))
    poly(p,pts,(0.62,0.62,0.66),0.6,(0.93,0.93,0.95),True)
    for k in range(40):
        xx=x+6+random.random()*(w-12);yy=yb-4-random.random()*7
        sh=shp(p);sh.draw_circle(P(xx,yy),0.9);sh.finish(color=None,fill=(0.62,0.62,0.68));sh.commit()
    lpara(p,x+w/2-lwidth(lab,8.4,0.3)/2,yb+11,100,lab,8.4,color=GRAY,sp=0.3)
def column(p,cx,y0,f,tag,tcol,items,a,acol,alab,cap,ppt=None,seed=1,gaugeon=True):
    label(p,cx,y0,f,tag,tcol)
    bw=150;bx=cx-bw/2-(12 if gaugeon else 0);yt=y0+26;h=92
    ly,yb=beaker(p,bx,yt,bw,h)
    bot=yb-(16 if ppt else 6)
    scatter(p,bx+4,bx+bw-12,ly+9,bot,items,seed)
    if ppt: precip(p,bx,bw,yb,ppt)
    if gaugeon: gauge(p,bx+bw+16,yt+12,yb,a,acol,alab)
    caption(p,cx,yb+(26 if ppt else (27 if gaugeon else 15)),cap)
H,S,M=CAT,AN,MOL
CARDS=[ # (y0 frame top, [left,right])
 (115,[("$H2SO4$","kuchli",SGRN,[("H^{+}",H),("$SO4$^{2−}",S),("H^{+}",H),("H^{+}",H),("$SO4$^{2−}",S),("H^{+}",H),("H^{+}",H),("$SO4$^{2−}",S),("H^{+}",H)],1.0,SGRN,"≈ 100 %",["Deyarli hamma molekula ionlarga ajraladi:","6 H^{+} + 3 $SO4$^{2−}"],None),
       ("$H2S$","kuchsiz",ORG,[("$H2S$",M),("$H2S$",M),("$H2S$",M),("$H2S$",M),("H^{+}",H),("$H2S$",M),("$H2S$",M),("HS^{−}",S),("$H2S$",M)],0.06,ORG,"≈ 0,1 %",["Asosan molekulalar; ionlar juda kam —","ular hisobga olinmaydi"],None)]),
 (340,[("NaOH","kuchli",SGRN,[("Na^{+}",H),("OH^{−}",S),("Na^{+}",H),("OH^{−}",S),("OH^{−}",S),("Na^{+}",H),("OH^{−}",S),("Na^{+}",H)],1.0,SGRN,"≈ 100 %",["Ishqor to‘liq ionlanadi:","4 Na^{+} + 4 OH^{−}"],None),
       ("$NH4OH$","kuchsiz",ORG,[("$NH4OH$",M),("$NH4OH$",M),("$NH4OH$",M),("$NH4$^{+}",H),("$NH4OH$",M),("$NH4OH$",M),("OH^{−}",S),("$NH4OH$",M)],0.06,ORG,"≈ 1 %",["Asosan $NH4OH$ molekulalari;","$NH4$^{+} va OH^{−} ionlari juda kam"],None)]),
 (565,[("$Na2SO4$","eriydi",SGRN,[("Na^{+}",H),("$SO4$^{2−}",S),("Na^{+}",H),("Na^{+}",H),("$SO4$^{2−}",S),("Na^{+}",H),("Na^{+}",H),("$SO4$^{2−}",S),("Na^{+}",H)],1.0,SGRN,"≈ 100 %",["Eriydi va to‘liq ionlanadi:","6 Na^{+} + 3 $SO4$^{2−}"],None),
       ("$BaSO4$","cho‘kma",GRAY,[],0.0,GRAY,"",["Suvda erimaydi — tubda cho‘kma;","eritmada ionlar deyarli yo‘q"],"$BaSO4$↓ cho‘kma")]),
]
def draw_cards(p,X0,X1,cards):
    for y0,cols in cards:
        box(p,R(X0+1.6,y0+33,X1-1.6,y0+211),(1,1,1),rad=0)
        for k,c in enumerate(cols):
            f,tag,tc,items,a,ac,al,cap,ppt=c
            cx=X0+(X1-X0)*(0.27 if k==0 else 0.75)
            column(p,cx,y0+38,f,tag,tc,items,a,ac,al,cap,ppt,seed=y0+k,gaugeon=bool(al))
if __name__=='__main__':
    d=fitz.open('d1.pdf')
    draw_cards(d[9],57.1,552.1,CARDS)
    # card 4 on 431 (odd)
    C4=[(75,[("$NaHSO4$","1 + 2 bosqich",SGRN,[("Na^{+}",H),("H^{+}",H),("$SO4$^{2−}",S),("Na^{+}",H),("H^{+}",H),("$SO4$^{2−}",S),("Na^{+}",H),("H^{+}",H),("$SO4$^{2−}",S)],0,0,"",["Ikkala bosqich ham amalga oshadi:","Na^{+} + H^{+} + $SO4$^{2−}"],None),
            ("$NaHSO3$","1 bosqich",ORG,[("Na^{+}",H),("$HSO3$^{−}",S),("Na^{+}",H),("$HSO3$^{−}",S),("Na^{+}",H),("$HSO3$^{−}",S)],0,0,"",["«Kislotali» anion $HSO3$^{−} kuchsiz;","faqat 1-bosqich: Na^{+} + $HSO3$^{−}"],None)])]
    p=d[10]
    for y0,cols in C4:
        box(p,R(43.1+1.6,y0+44,538.1-1.6,y0+246),(1,1,1),rad=0)
        for k,c in enumerate(cols):
            f,tag,tc,items,a,ac,al,cap,ppt=c
            column(p,43.1+495*(0.25 if k==0 else 0.75),y0+52,f,tag,tc,items,a,ac,al,cap,ppt,seed=9+k,gaugeon=False)
    d.save('d1v.pdf')
