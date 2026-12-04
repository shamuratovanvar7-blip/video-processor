import sys,math,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
W,H=594.96,841.92
BLK=(0,0,0);PUR=(0x8b/255,0x1f/255,0xa9/255);NAVY=(0x1b/255,0x25/255,0x60/255)
TEAL=(0.0549,0.5294,0.4941);TEALB=(0.0745,0.7333,0.6863);PILL=(0.7098,0.9176,0.9020)
YEL=(1,1,0.4);CY=(0,.8,1);MAR=(0.5,0,0.125);ORG=(0xf2/255,0x8c/255,0x1e/255)
RED=(0.80,0.16,0.10);GRN=(0.05,0.55,0.20);GRAY=(0.45,0.47,0.50)
BLUE=(30/255,144/255,1.0);OR2=(253/255,60/255,6/255)
LT=(0.90,0.97,0.97);LY=(1,0.985,0.86);LR=(1,0.93,0.91);LG=(0.91,0.98,0.91)
HF=(210/255,1,206/255);HS=(33/255,252/255,13/255)
IF=(232/255,226/255,1);IS=(120/255,80/255,210/255)
X0,X1=50,545
COL={'p':PUR,'r':RED,'g':GRN,'n':NAVY,'t':TEAL,'k':BLK,'b':BLUE,'o':OR2}
SRC=fitz.open("/home/user/video-processor/kitob/r4/h5/out15.pdf")
doc=fitz.open()
BOOK0=363

def newpage():
    bk=BOOK0+len(doc)
    p=doc.new_page(width=W,height=H)
    tpl=38 if bk%2 else 37
    p.show_pdf_page(R(0,0,W,60),SRC,tpl,clip=R(0,0,W,60))
    p.show_pdf_page(R(0,783,W,H),SRC,tpl,clip=R(0,783,W,H))
    cx=546.0 if bk%2 else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.85),17.9);sh.finish(color=(0,.8,1),fill=YEL,width=1.1);sh.commit()
    cv=rs.Canvas(p);s=str(bk);w=cv.width([(s,'n')],14);cv.text(cx-w/2,810.8,[(s,'n')],14,BLK);cv.flush()
    return p

# ---------- rich text ----------
def parse(s,color=BLK,bold=False):
    out=[];i=0;cs=[color];b=bold;chem=False;buf=''
    def fl():
        nonlocal buf
        if buf:
            if chem:
                for t,st in rs.runs_of(buf): out.append((t,st,b,cs[-1]))
            else: out.append((buf,'n',b,cs[-1]))
        buf=''
    while i<len(s):
        if s.startswith('**',i): fl();b=not b;i+=2
        elif s[i]=='$': fl();chem=not chem;i+=1
        elif s[i] in '_^' and s[i+1:i+2]=='{':
            fl();j=s.index('}',i);out.append((s[i+2:j],'sub' if s[i]=='_' else 'sup',b,cs[-1]));i=j+1
        elif s[i]=='{' and s[i+2:i+3]==':' and s[i+1] in COL: fl();cs.append(COL[s[i+1]]);i+=3
        elif s[i]=='}' and len(cs)>1: fl();cs.pop();i+=1
        else: buf+=s[i];i+=1
    fl();return out

def segw(cv,seg,size): return cv.width([(seg[0],seg[1])],size,seg[2])

def wrap(cv,s,size,width,color=BLK,bold=False):
    segs=parse(s,color,bold)
    words=[[]];lines=[]
    for t,st,b,c in segs:
        for k,pp in enumerate(t.split(' ')):
            if k>0: words.append([])
            parts=pp.split('\n')
            for m,q in enumerate(parts):
                if m>0: words.append('BR');words.append([])
                if q: words[-1].append((q,st,b,c))
    sp=cv.width([(' ','n')],size)
    cur=[];cw=0
    for w in words:
        if w=='BR': lines.append(cur);cur=[];cw=0;continue
        if not w: continue
        ww=sum(segw(cv,g,size) for g in w)
        if cur and cw+sp+ww>width: lines.append(cur);cur=[];cw=0
        cur.append(w);cw+=(sp if len(cur)>1 else 0)+ww
    if cur: lines.append(cur)
    return lines,sp

def linew(cv,line,size,sp): return sum(sum(segw(cv,g,size) for g in w) for w in line)+sp*max(len(line)-1,0)

def para(p,x,y,w,s,size=10.5,lead=None,color=BLK,bold=False,align='l',bullet=False,cv=None):
    """y = baseline of first line; returns baseline of the line after"""
    lead=lead or size*1.33;own=cv is None;cv=cv or rs.Canvas(p)
    if bullet: tri(p,x,y);x+=11;w-=11
    lines,sp=wrap(cv,s,size,w,color,bold)
    for line in lines:
        lw=linew(cv,line,size,sp)
        xx=x if align=='l' else (x+(w-lw)/2 if align=='c' else x+w-lw)
        for k,wd in enumerate(line):
            if k: xx+=sp
            for g in wd: xx=cv.text(xx,y,[(g[0],g[1])],size,g[3],g[2])
        y+=lead
    if own: cv.flush()
    return y

def tw(s,size,bold=False):
    cv=rs.Canvas(None);return sum(segw(cv,g,size) for g in parse(s,BLK,bold))

def tri(p,x,yb,col=TEAL):
    sh=p.new_shape();sh.draw_polyline([P(x,yb-8),P(x,yb-0.7),P(x+6.8,yb-4.35)]);sh.finish(color=None,fill=col,closePath=True);sh.commit()

# ---------- frames ----------
def dashed(p,r,col=CY,rad=0.04,fill=None,width=0.75):
    sh=p.new_shape();sh.draw_rect(r,radius=rad or None);sh.finish(color=col,fill=fill,width=width,dashes="[2.25 1.8] 0");sh.commit()

def box(p,r,fill,col=None,rad=0.08,width=0.8):
    sh=p.new_shape();sh.draw_rect(r,radius=rad or None);sh.finish(color=col,fill=fill,width=width);sh.commit()

def card_head(p,y0,num,title,x0=X0):
    w=tw(title,12.5)
    box(p,R(x0+22,y0+8,x0+44+w,y0+27.5),YEL,rad=0.5)
    sh=p.new_shape();sh.draw_circle(P(x0+21,y0+17.75),10);sh.finish(color=None,fill=MAR);sh.commit()
    para(p,x0+21-tw(str(num),11,True)/2,y0+21.6,100,str(num),11,color=(1,1,1),bold=True)
    para(p,x0+36,y0+22.3,500,title,12.5)
    return y0+42

def card_frame(p,y0,y1,x0=X0,x1=X1): dashed(p,R(x0,y0,x1,y1))

def heading(p,y,text,sub=None,size=24):
    cv=rs.Canvas(p);sp=1.6
    chars=list(text);w=sum(cv.width([(c,'n')],size) for c in chars)+sp*(len(chars)-1)
    h=size*1.75
    box(p,R(X0,y,X1,y+h),PILL,rad=0.22)
    x=(X0+X1)/2-w/2;yb=y+h/2+size*0.33
    for c in chars: x=cv.text(x,yb,[(c,'n')],size,BLK)+sp
    cv.flush();y+=h+10
    if sub:
        w=tw(sub,15);bw=w+50
        box(p,R(297.5-bw/2,y,297.5+bw/2,y+26),PILL,rad=0.5)
        para(p,297.5-w/2,y+18,600,sub,15);y+=36
    return y

def subpill(p,x,y,text,fill=YEL,size=11,col=None,dash=False):
    w=tw(text,size)
    if dash: dashed(p,R(x,y,x+w+16,y+size+7),col or CY,0.3,fill)
    else: box(p,R(x,y,x+w+16,y+size+7),fill,col,rad=0.4)
    para(p,x+8,y+size+1.6,600,text,size);return x+w+16

# ---------- drawing helpers ----------
def arrow(p,a,b,col=ORG,width=2,head=6,both=False,dash=None):
    a=P(a);b=P(b);d=b-a;L=abs(d)
    if L==0: return
    u=d/L;nrm=P(-u.y,u.x)
    def hd(tip,u):
        sh=p.new_shape();sh.draw_polyline([tip,tip-u*head+nrm*head*0.5,tip-u*head-nrm*head*0.5]);sh.finish(color=None,fill=col,closePath=True);sh.commit()
    s=a+u*(head*0.8 if both else 0);e=b-u*head*0.8
    sh=p.new_shape();sh.draw_line(s,e);sh.finish(color=col,width=width,dashes=dash,closePath=False);sh.commit()
    hd(b,u)
    if both: hd(a,-u)

def line(p,a,b,col=BLK,width=0.8,dash=None):
    sh=p.new_shape();sh.draw_line(P(a),P(b));sh.finish(color=col,width=width,dashes=dash,closePath=False);sh.commit()

def poly(p,pts,col=BLK,width=1,fill=None,close=False,dash=None):
    sh=p.new_shape();sh.draw_polyline([P(q) for q in pts]);sh.finish(color=col,fill=fill,width=width,closePath=close,dashes=dash);sh.commit()

def atom(p,x,y,r,f,s,lab,size=None):
    sh=p.new_shape();sh.draw_circle(P(x,y),r);sh.finish(color=s,fill=f,width=1.1);sh.commit()
    size=size or r*1.05
    para(p,x-tw(lab,size)/2,y+size*0.34,100,lab,size)

def mol(p,pts):
    """pts: [(x,y,kind)] bonded in sequence; kind 'H' or 'I'"""
    for a,b in zip(pts,pts[1:]): line(p,(a[0],a[1]),(b[0],b[1]),GRAY,2.2)
    for x,y,k in pts:
        if k=='H': atom(p,x,y,7,HF,HS,'H',8)
        else: atom(p,x,y,10,IF,IS,'I',10)

def axes(p,gx0,gy0,gx1,gy1,xl,yl,size=9):
    arrow(p,(gx0,gy1),(gx1+8,gy1),BLK,0.9,5)
    arrow(p,(gx0,gy1),(gx0,gy0-8),BLK,0.9,5)
    para(p,gx1-tw(xl,size)+6,gy1+13,300,xl,size,color=NAVY)
    para(p,gx0+6,gy0-2,300,yl,size,color=NAVY)

def save(name):
    doc.save(name,garbage=4,deflate=True)

def nlines(s,size,w,bold=False):
    cv=rs.Canvas(None);return len(wrap(cv,s,size,w,BLK,bold)[0])

def table(p,x,y,cws,rows,size=9.6,lead=12,pad=5,head_fill=PILL,zebra=LT,aligns=None):
    """rows[0] = header. returns bottom y"""
    x1=x+sum(cws)
    for k,r in enumerate(rows):
        h=max(nlines(t,size,cws[j]-2*pad,k==0) for j,t in enumerate(r))*lead+2*pad
        box(p,R(x,y,x1,y+h),head_fill if k==0 else (zebra if k%2 else (1,1,1)),rad=0)
        for j,t in enumerate(r):
            xx=x+sum(cws[:j])
            if j: line(p,(xx,y),(xx,y+h),(0.75,0.88,0.90),0.5)
            al=(aligns[j] if aligns else 'l')
            para(p,xx+pad,y+pad+size*0.85,cws[j]-2*pad,t,size,lead=lead,bold=(k==0),color=NAVY if k==0 else BLK,align=al)
        y+=h
    return y
