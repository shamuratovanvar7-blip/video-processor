# Laboratoriya rasmlari uchun qo'shimcha vektor elementlar (raqamli manba, metall elektrodlar, eruvchan anod, ionlar)
import fitz,math,numpy as np
from draw import *
FB='/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin-bold.ttf'
FR='/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin.ttf'
METAL={'cu':[(0.55,0.27,0.13),(0.80,0.47,0.28),(0.96,0.70,0.52),(0.78,0.44,0.25),(0.50,0.24,0.11)],
       'ag':[(0.58,0.60,0.63),(0.80,0.82,0.85),(0.97,0.97,0.98),(0.78,0.80,0.83),(0.55,0.57,0.60)],
       'c':[(0.10,0.10,0.11),(0.22,0.22,0.24),(0.36,0.36,0.39),(0.20,0.20,0.22),(0.08,0.08,0.09)]}
def grad_h(pg,r,cols,n=24,fo=1):
    for k in range(n):
        t=(k+0.5)/n*(len(cols)-1);i=min(int(t),len(cols)-2);c=mix(cols[i],cols[i+1],t-i)
        xa=r.x0+r.width*k/n;s=sh(pg);s.draw_rect(R(xa,r.y0,xa+r.width/n+0.7,r.y1));s.finish(fill=c,color=None,fill_opacity=fo);s.commit()
def grad_v(pg,r,c0,c1,n=24,rad=0):
    for k in range(n):
        t=k/(n-1);c=mix(c0,c1,t);ya=r.y0+r.height*k/n
        s=sh(pg);s.draw_rect(R(r.x0,ya,r.x1,ya+r.height/n+0.7));s.finish(fill=c,color=None);s.commit()
def text(pg,x,y,t,size,color=(0,0,0),bold=True,anchor='c',font=None):
    ff=font or (FB if bold else FR);fn='stb' if bold else 'str'
    f=fitz.Font(fontfile=ff);w=f.text_length(t,fontsize=size)
    x0=x-w/2 if anchor=='c' else x if anchor=='l' else x-w
    pg.insert_text(P(x0,y),t,fontsize=size,fontname=fn,fontfile=ff,color=color)
    return x0+w
def chem(pg,x,y,parts,size,color=(0,0,0),bold=True,anchor='c'):
    # parts: [(matn,'n'|'sub'|'sup')]
    ff=FB if bold else FR;f=fitz.Font(fontfile=ff)
    W=sum(f.text_length(t,fontsize=size*(0.68 if k!='n' else 1)) for t,k in parts)
    cx=x-W/2 if anchor=='c' else x
    for t,k in parts:
        s=size*(0.68 if k!='n' else 1);dy={'n':0,'sub':size*0.22,'sup':-size*0.38}[k]
        pg.insert_text(P(cx,y+dy),t,fontsize=s,fontname='stb' if bold else 'str',fontfile=ff,color=color);cx+=f.text_length(t,fontsize=s)
def psu(pg,r,plus,minus,ty,dc=False):
    rrect(pg,R(r.x0+5,r.y0+7,r.x1+5,r.y1+7),fill=(0.4,0.4,0.4),rad=0.08,fo=0.22)
    grad_v(pg,r,(0.96,0.96,0.97),(0.80,0.81,0.83))
    rrect(pg,r,color=(0.50,0.51,0.54),width=3,rad=0.08)
    line(pg,P(r.x0+8,r.y0+4),P(r.x1-8,r.y0+4),(1,1,1),2,so=0.8)
    w,h=r.width,r.height
    dr=R(r.x0+w*0.08,r.y0+h*0.10,r.x0+w*0.66,r.y0+h*0.58)
    rrect(pg,dr,fill=(0.10,0.08,0.09),color=(0.30,0.30,0.32),width=2,rad=0.08)
    fs=dr.height*0.36;red=(1.0,0.16,0.14)
    text(pg,dr.x0+dr.width*0.52,dr.y0+dr.height*0.44,'2.0 V',fs,red,anchor='c',font='/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin-bold.ttf')
    text(pg,dr.x0+dr.width*0.52,dr.y0+dr.height*0.88,'0.50 A',fs,red,anchor='c')
    kc=P(r.x0+w*0.83,r.y0+h*0.58);kr=min(w*0.075,h*0.10)
    oval(pg,R(kc.x-kr,kc.y-kr,kc.x+kr,kc.y+kr),fill=(0.18,0.18,0.20),color=(0.05,0.05,0.05),width=1.5)
    oval(pg,R(kc.x-kr*0.6,kc.y-kr*0.6,kc.x+kr*0.6,kc.y+kr*0.6),fill=(0.35,0.35,0.38))
    if dc: text(pg,r.x0+w*0.5,r.y1-h*0.12,'DC',h*0.14,(0.15,0.15,0.17))
    rr=h*0.085
    for x,pol in ((plus,'+'),(minus,'-')):
        c=(0.82,0.08,0.10) if pol=='+' else (0.09,0.09,0.10)
        oval(pg,R(x-rr*1.3,ty-rr*1.3,x+rr*1.3,ty+rr*1.3),fill=mix(c,(0,0,0),0.3))
        oval(pg,R(x-rr,ty-rr,x+rr,ty+rr),fill=c);oval(pg,R(x-rr*0.45,ty-rr*0.45,x+rr*0.45,ty+rr*0.45),fill=mix(c,(1,1,1),0.35))
        sx=x+rr*2.5 if pol=='+' else x-rr*2.5;L=rr*0.85
        line(pg,P(sx-L,ty),P(sx+L,ty),c if pol=='+' else (0.1,0.1,0.1),3.5,cap=0)
        if pol=='+': line(pg,P(sx,ty-L),P(sx,ty+L),c,3.5,cap=0)
def owire(pg,a,b,red,ymid=None):
    c=(0.80,0.08,0.10) if red else (0.10,0.10,0.11)
    ym=ymid if ymid is not None else (a.y+b.y)/2;rad=min(16,abs(b.x-a.x)/2+0.1,abs(ym-a.y)+0.1)
    sx=1 if b.x>a.x else -1
    pts=[a,P(a.x,ym-rad),P(a.x+sx*rad,ym),P(b.x-sx*rad,ym),P(b.x,ym+rad),b]
    for w,cc,o in ((10,mix(c,(0,0,0),0.35),1),(7,c,1),(2.2,(1,1,1),0.35)):
        s=sh(pg);s.draw_line(pts[0],pts[1]);s.draw_curve(pts[1],P(a.x,ym),pts[2]);s.draw_line(pts[2],pts[3]);s.draw_curve(pts[3],P(b.x,ym),pts[4]);s.draw_line(pts[4],pts[5])
        s.finish(color=cc,width=w,stroke_opacity=o,lineCap=1,lineJoin=1,closePath=False);s.commit()
def clip(pg,cx,top,w,red):
    c=(0.80,0.08,0.10) if red else (0.10,0.10,0.11)
    rrect(pg,R(cx-w*0.36,top-2,cx+w*0.36,top+26),fill=c,color=mix(c,(0,0,0),0.4),width=1.2,rad=0.25)
    line(pg,P(cx-w*0.22,top+3),P(cx-w*0.22,top+21),(1,1,1),2,so=0.35)
    grad_h(pg,R(cx-w*0.30,top+24,cx+w*0.30,top+46),METAL['ag'],n=10)
    rrect(pg,R(cx-w*0.30,top+24,cx+w*0.30,top+46),color=(0.35,0.36,0.39),width=1.2,rad=0.15)
def rod(pg,x0,y0,x1,y1,metal,profile=None):
    r=R(x0,y0,x1,y1)
    if profile is None:
        grad_h(pg,r,METAL[metal]);rrect(pg,r,color=mix(METAL[metal][0],(0,0,0),0.35),width=1.6,rad=0.04)
    else:
        # eriyotgan anod: o'yilgan qirralar (profile: [(y,chap_o'yiq,o'ng_o'yiq)])
        pts=[P(x0+a,y) for y,a,b in profile]+[P(x1-b,y) for y,a,b in profile[::-1]]
        s=sh(pg);s.draw_polyline(pts);s.finish(fill=METAL[metal][1],color=None,closePath=True);s.commit()
        n=14
        for k in range(n):
            t=(k+0.5)/n*4;i=min(int(t),3);c=mix(METAL[metal][i],METAL[metal][i+1],t-i)
            xa=x0+(x1-x0)*k/n;xb=xa+(x1-x0)/n+0.7
            seg=[]
            for y,a,b in profile:
                l=max(xa,x0+a);rr=min(xb,x1-b)
                seg.append((y,l,rr))
            left=[P(min(l,rr),y) for y,l,rr in seg];right=[P(max(l,rr),y) for y,l,rr in seg[::-1]]
            s=sh(pg);s.draw_polyline(left+right);s.finish(fill=c,color=None,closePath=True);s.commit()
        s=sh(pg);s.draw_polyline(pts);s.finish(color=mix(METAL[metal][0],(0,0,0),0.35),width=1.6,closePath=True,lineJoin=1);s.commit()
def pitted(rng,x0,x1,y0,y1,ys,depth):
    # ys dan pastda qirralar notekis
    prof=[];y=y0
    while y<y1:
        if y<ys: a=b=0
        else:
            k=(y-ys)/(y1-ys+1);a=rng.uniform(0,depth*(0.3+0.7*k));b=rng.uniform(0,depth*(0.3+0.7*k))
        prof.append((y,a,b));y+=rng.uniform(6,14)
    prof.append((y1,prof[-1][1],prof[-1][2]))
    return prof
def crumbs(pg,rng,metal,cx,rw,y0,y1,n,side=1):
    cols=METAL[metal][1:4]
    for k in range(n):
        t=rng.uniform(0,1)**0.7;y=y0+(y1-y0)*t
        x=cx+side*(rw/2+abs(rng.normal(0,14+40*t)))
        r=rng.uniform(1.5,4.5);c=cols[rng.integers(3)]
        pts=[P(x+r*math.cos(a)*rng.uniform(0.6,1.2),y+r*math.sin(a)*rng.uniform(0.6,1.2)) for a in np.linspace(0,2*math.pi,6)[:-1]]
        poly(pg,pts,fill=c,color=mix(c,(0,0,0),0.4),width=0.6)
def sparkle(pg,rng,cx,rw,y0,y1,n,side=1):
    for k in range(n):
        t=rng.uniform(0,1);y=y0+(y1-y0)*t;x=cx+side*(rw/2+abs(rng.normal(0,12+30*t)));r=rng.uniform(1.2,3.2)
        oval(pg,R(x-r,y-r,x+r,y+r),fill=(1,1,1),color=(0.55,0.60,0.68),width=0.6,fo=0.9)
def blue_arrow(pg,a,b,col=(0.10,0.18,0.72),w=5,hl=30,hw=24):
    c=P(b.x-hl,b.y);line(pg,a,c,col,w,cap=0);poly(pg,[b,P(c.x,c.y-hw/2),P(c.x,c.y+hw/2)],fill=col)
def tri(pg,r):
    poly(pg,[P(r.x0,r.y0),P(r.x1,(r.y0+r.y1)/2),P(r.x0,r.y1)],fill=(0.35,0.60,0.96),color=(0.16,0.40,0.82),width=2.5)
    poly(pg,[P(r.x0+6,r.y0+12),P(r.x0+r.width*0.55,(r.y0+r.y1)/2-4),P(r.x0+6,(r.y0+r.y1)/2)],fill=(1,1,1),fo=0.35)
def grads(pg,xt,ys,vals):
    for y,v in zip(ys,vals):
        line(pg,P(xt,y),P(xt+22,y),(0.45,0.52,0.60),2.4,cap=0)
        line(pg,P(xt+6,y+(ys[1]-ys[0])/2 if len(ys)>1 else y),P(xt+16,y+(ys[1]-ys[0])/2 if len(ys)>1 else y),(0.55,0.60,0.68),1.6,cap=0)
        text(pg,xt+28,y+9,str(v),26,(0.42,0.48,0.56),bold=False,anchor='l')
def sphere(pg,x,y,r,c):
    for k in range(8):
        t=k/7;rr=r*(1-0.55*t);ox=-r*0.25*t;oy=-r*0.28*t
        oval(pg,R(x+ox-rr,y+oy-rr,x+ox+rr,y+oy+rr),fill=mix(c,(1,1,1),0.6*t))
    oval(pg,R(x-r,y-r,x+r,y+r),color=mix(c,(0,0,0),0.35),width=1.5)
    oval(pg,R(x-r*0.55,y-r*0.62,x-r*0.12,y-r*0.30),fill=(1,1,1),fo=0.85)
