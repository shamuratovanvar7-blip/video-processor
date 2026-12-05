# Elektroliz bobi uchun qo'shimcha betlar: kitob uslubidagi yordamchi funksiyalar
import sys
sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
import fitz, q_lib as Q, reaction_style as rs
R=fitz.Rect;P=fitz.Point
Q.COL['c']=(0x13/255,0xbb/255,0xaf/255)
BLK=(0,0,0);MAR=(0.5,0,0.125);YEL=(1,1,0.4);PILL=(0.7098,0.9176,0.9020);CY=(0,.8,1)
LT=(0.8667,0.9608,0.9569);LY=(1,1,0.6);TC=(0x13/255,0xbb/255,0xaf/255);NAVY=Q.NAVY
RED=(0.80,0.16,0.10);GRN=(0.05,0.55,0.20);GRAY=(0.45,0.47,0.50)
FX0,FX1=43.1,553.1;IX0,IX1=54.8,541.5;TX=69.0;TW=IX1-TX
TOP,BOT=72.0,772.0
import os
SRC=fitz.open(os.environ.get('ELSRC','/home/user/video-processor/kitob/Kimyo_5-qism_elektroliz_v14g.pdf'))
FIRST=533
doc=fitz.open()
SZ=10.3;LEAD=14.0

def newpage():
    bk=FIRST+len(doc);p=doc.new_page(width=SRC[0].rect.width,height=SRC[0].rect.height)
    t=16 if bk%2 else 15;W,H=p.rect.width,p.rect.height
    p.show_pdf_page(R(0,0,W,62),SRC,t,clip=R(0,0,W,62))
    p.show_pdf_page(R(0,781,W,H),SRC,t,clip=R(0,781,W,H))
    cx=546.0 if bk%2 else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.9),18.3);sh.finish(color=None,fill=YEL);sh.commit()
    sh=p.new_shape();sh.draw_circle(P(cx,805.9),17.9);sh.finish(color=CY,fill=YEL,width=1.1);sh.commit()
    cv=rs.Canvas(p);s=str(bk);w=cv.width([(s,'n')],14);cv.text(cx-w/2,810.8,[(s,'n')],14,BLK);cv.flush()
    return p

def rbox(p,r,fill,col=None,rad=6,width=0.75,dash=None):
    sh=p.new_shape();sh.draw_rect(r,radius=(min(0.5,rad/max(1,min(r.width,r.height))) if rad else None))
    sh.finish(color=col,fill=fill,width=width,dashes=dash);sh.commit()

def spaced_w(s,size,sp):
    cv=rs.Canvas(None);return sum(cv.width([(c,'n')],size) for c in s)+sp*(len(s)-1)
def spaced(p,x,y,s,size,col=BLK,sp=0.6):
    cv=rs.Canvas(p)
    for c in s: x=cv.text(x,y,[(c,'n')],size,col)+sp
    cv.flush()

def heading(p,y,text):
    rbox(p,R(42.8,y,553.5,y+48.8),PILL,rad=12)
    w=spaced_w(text,27,0.8);spaced(p,(42.8+553.5)/2-w/2,y+35.3,text,27,sp=0.8)
    return y+48.8+17

def card_head(p,y0,num,title):
    w=spaced_w(title,11.3,0.55)
    rbox(p,R(69,y0+10.9,83.7+w+14,y0+32.6),YEL,rad=11)
    sh=p.new_shape();sh.draw_circle(P(65.65,y0+21.75),11.05);sh.finish(color=None,fill=MAR);sh.commit()
    cv=rs.Canvas(p);s=str(num);nw=cv.width([(s,'n')],9);cv.text(65.65-nw/2,y0+25.0,[(s,'n')],9,(1,1,1));cv.flush()
    spaced(p,83.7,y0+25.4,title,11.3,sp=0.55)
    return y0+48

def frame(p,y0,y1): rbox(p,R(FX0,y0,FX1,y1),None,CY,rad=9,dash='[2.25 1.8] 0')

def para(p,y,s,x=TX,w=None,size=SZ,lead=LEAD,align='l',color=BLK,bold=False):
    return Q.para(p,x,y,w or (IX1-x),s,size,lead=lead,align=align,color=color,bold=bold)
def bullet(p,y,s,size=SZ):
    Q.tri(p,IX0,y+0.3,TC);return para(p,y,s,size=size)
def nl(s,w,size=SZ): return Q.nlines(s,size,w)

# ---- formulalar: elementlar ro'yxati: matn (belgilash bilan) yoki ('f',surat,maxraj)
def _fw(it,size):
    if isinstance(it,tuple): return max(Q.tw(it[0],size*0.95),Q.tw(it[1],size*0.95))+6
    return Q.tw(it,size)
def etext(p,x,y,s,size,color=BLK):
    spw=Q.tw('a a',size)-Q.tw('aa',size)
    for k,tok in enumerate(s.split(' ')):
        if tok: Q.para(p,x,y,600,tok,size,color=color);x+=Q.tw(tok,size)
        x+=spw
def eq_w(items,size=SZ): return sum(_fw(i,size) for i in items)
def eq(p,y,items,size=SZ,cx=None,x=None,color=BLK):
    w=eq_w(items,size);x=x if x is not None else cx-w/2
    for it in items:
        iw=_fw(it,size)
        if isinstance(it,tuple):
            fs=size*0.95;ly=y-size*0.32
            Q.line(p,(x+1.5,ly),(x+iw-1.5,ly),color,0.6)
            Q.para(p,x+(iw-Q.tw(it[0],fs))/2,ly-2.6,400,it[0],fs,color=color)
            Q.para(p,x+(iw-Q.tw(it[1],fs))/2,ly+fs*0.92+0.6,400,it[1],fs,color=color)
        else: etext(p,x,y,it,size,color)
        x+=iw
    return w
def has_frac(items): return any(isinstance(i,tuple) for i in items)

# ---- ichki qutilar: [(sarlavha, [qatorlar])], qatorlar: matn yoki formula ro'yxati
def boxes(p,y,specs,fills=None,x0=IX0,x1=IX1,gap=8,minh=0,size=SZ):
    n=len(specs);bw=(x1-x0-gap*(n-1))/n;fills=fills or [LT,LY,LT,LY][:n]
    def lh(l):
        if isinstance(l,list): return 26 if has_frac(l) else 14
        return nl(l,bw-16,size)*13.4
    hs=[16+(15 if t else 0)+sum(lh(l) for l in ls)+2 for t,ls in specs];h=max(max(hs),minh)
    for k,((t,ls),f) in enumerate(zip(specs,fills)):
        bx=x0+k*(bw+gap);rbox(p,R(bx,y,bx+bw,y+h),f,rad=7);yy=y+(h-hs[k])/2+19
        if t and ('_{' in t or '^{' in t): eq(p,yy,[t],10.3,cx=bx+bw/2);yy+=15
        elif t: spaced(p,bx+bw/2-spaced_w(t,10.3,0.5)/2,yy,t,10.3,sp=0.5);yy+=15
        for l in ls:
            if isinstance(l,list):
                if has_frac(l): yy+=6
                eq(p,yy,l,size,cx=bx+bw/2);yy+=lh(l)-(6 if has_frac(l) else 0)
            else: yy=para(p,yy,l,x=bx+8,w=bw-16,size=size,lead=13.4,align='c')
    return y+h

def tbl(p,y,cws,rows,size=9.8,lead=12.6,pad=5,aligns=None,x0=IX0,bold_first=False,fills=None):
    x1=x0+sum(cws);top=y;hs=[]
    for k,r in enumerate(rows):
        hs.append(max(nl(t,cws[j]-2*pad,size) for j,t in enumerate(r))*lead+2*pad+2)
    yy=y
    for k,r in enumerate(rows):
        h=hs[k];f=PILL if k==0 else (fills[k] if fills else (1,1,1))
        if f: rbox(p,R(x0,yy,x1,yy+h),f,rad=0)
        for j,t in enumerate(r):
            xx=x0+sum(cws[:j]);al=aligns[j] if aligns else 'c'
            nlin=nl(t,cws[j]-2*pad,size);ty=yy+(h-nlin*lead)/2+size*0.86
            para(p,ty,('**'+t+'**') if (bold_first and j==0 and k>0) else t,x=xx+pad,w=cws[j]-2*pad,size=size,lead=lead,align=al)
        yy+=h
    sh=p.new_shape()
    xs=[x0];[xs.append(xs[-1]+c) for c in cws]
    for x in xs: sh.draw_line(P(x,top),P(x,yy))
    yl=top
    sh.draw_line(P(x0,top),P(x1,top))
    for h in hs: yl+=h;sh.draw_line(P(x0,yl),P(x1,yl))
    sh.finish(color=CY,width=0.75,dashes='[2.25 1.8] 0');sh.commit()
    return yy

# ---- oqim: har bir blok (funksiya(p,y)->y) avval o'lchanadi
_scratch=fitz.open()
def measure(fn):
    sp=_scratch.new_page(width=595,height=5000);e=fn(sp,0);_scratch.delete_page(-1);return e
class Flow:
    def __init__(self): self.p=newpage();self.y=TOP
    def put(self,fn,gap=14):
        h=measure(fn);import os
        if os.environ.get('DBG'): print(len(doc),round(self.y),round(h))
        if self.y+h>BOT: self.p=newpage();self.y=TOP
        self.y=fn(self.p,self.y)+gap
    def card(self,num,title,body,gap=14):
        def fn(p,y):
            y1=body(p,card_head(p,y,num,title))+4;frame(p,y,y1);return y1
        self.put(fn,gap)
    def heading(self,text,need=200):
        if self.y+48.8+need>BOT: self.p=newpage();self.y=TOP
        self.y=heading(self.p,self.y,text)
