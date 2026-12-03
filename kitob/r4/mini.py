import sys,math,fitz
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import reaction_style as rs
R=fitz.Rect
NAVY=(0.12,0.16,0.36);ORG=(0.95,0.58,0.10);PUR=(0.53,0.10,0.60);TQ=(0.71,0.92,0.90);YL=(1,1,0.0);BL=(0.80,0.90,0.98);BLB=(0.55,0.75,0.90)
def runs_of(t):
    out=[];prev=""
    for ch in t.replace('⁺','\x01+').replace('⁻','\x01−'):
        pass
    t2=t.replace('⁺','\x01+').replace('⁻','\x01−');sup=False
    for ch in t2:
        if ch=='\x01': sup=True; continue
        if sup:
            out.append((ch,'sup'));sup=False;prev=ch;continue
        sub=ch.isdecimal() and (prev.isalpha() or prev==")" or (out and out[-1][1]=="sub" and prev.isdecimal()))
        st="sub" if sub else "n"
        if out and out[-1][1]==st: out[-1]=(out[-1][0]+ch,st)
        else: out.append((ch,st))
        prev=ch
    return out
class Mini:
    def __init__(s,page,x,y,w=228,h=124):
        s.p=page;s.x=x;s.y=y;s.w=w;s.h=h;s.sh=page.new_shape();s.cv=rs.Canvas(page);s.late=[]
        s.sh.draw_rect(R(x,y,x+w,y+h),radius=0.05);s.sh.finish(color=(0,0.8,1),width=0.75,dashes="[2.25 1.8] 0",fill=(1,1,1))
    def tw(s,runs,size,bold=True): return s.cv.width(runs,size,bold)
    def text(s,t,cx,cy,size=12,color=NAVY,bold=True,left=False):
        runs=runs_of(t);w=s.tw(runs,size,bold);x=s.x+cx-(0 if left else w/2)
        s.cv.text(x,s.y+cy+size*0.34,runs,size,color,bold)
    def pill(s,t,cx,cy,kind="t",size=7.2,left=False,h=None):
        runs=runs_of(t);w=s.tw(runs,size)+12;h=h or size+5.5
        x0=s.x+cx-(0 if left else w/2);r=R(x0,s.y+cy-h/2,x0+w,s.y+cy+h/2)
        fill={"t":TQ,"y":YL,"b":BL}[kind];col=BLB if kind=="b" else PUR
        s.sh.draw_rect(r,radius=0.3);s.sh.finish(color=col,width=1.0,fill=fill)
        s.cv.text(x0+6,s.y+cy+size*0.34,runs,size,NAVY,True); return r
    def title(s,t):
        runs=runs_of(t);w=s.tw(runs,9.5)+14;r=R(s.x+5,s.y+5,s.x+5+w,s.y+21)
        s.sh.draw_rect(r,radius=0.3);s.sh.finish(color=BLB,width=1.0,fill=BL);s.cv.text(s.x+12,s.y+16.3,runs,9.5,NAVY,True)
    def bond(s,a,b,n=1,dash=False,w=1.5,gap=2.4,sh=7,sh2=None):
        (x1,y1),(x2,y2)=a,b;dx,dy=x2-x1,y2-y1;L=math.hypot(dx,dy);ux,uy=dx/L,dy/L;nx,ny=-uy,ux
        sh2=sh if sh2 is None else sh2;x1+=ux*sh;y1+=uy*sh;x2-=ux*sh2;y2-=uy*sh2
        for i in range(n):
            o=(i-(n-1)/2)*gap
            s.sh.draw_line((s.x+x1+nx*o,s.y+y1+ny*o),(s.x+x2+nx*o,s.y+y2+ny*o))
            s.sh.finish(color=NAVY,width=w,dashes="[0.9 2.3] 0" if dash else None)
    def arrow(s,a,b):
        (x1,y1),(x2,y2)=a,b;s.sh.draw_line((s.x+x1,s.y+y1),(s.x+x2,s.y+y2));s.sh.finish(color=ORG,width=1.0)
        an=math.atan2(y2-y1,x2-x1);L=4.5;P=lambda k:(s.x+x2-L*math.cos(an+k),s.y+y2-L*math.sin(an+k))
        s.sh.draw_polyline([(s.x+x2,s.y+y2),P(0.45),P(-0.45),(s.x+x2,s.y+y2)]);s.sh.finish(color=ORG,fill=ORG,width=0.3)
    def ion(s,t,cx,cy,r=11):
        s.sh.draw_circle((s.x+cx,s.y+cy),r);s.sh.finish(color=PUR,width=1.0,fill=TQ);s.text(t,cx,cy,8.5)
    def tags(s,items):
        y=s.h-13;x=5
        for t,k in items:
            r=s.pill(t,x,y,k,size=8,left=True,h=13);x=r.x1-s.x+2
    def done(s):
        s.sh.commit();s.cv.flush()
