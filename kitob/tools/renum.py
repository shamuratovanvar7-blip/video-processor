"""Bosh/oyoq bandlarni qayta chizish va bet raqamini PDF indeksiga tenglash.
python3 renum.py IN OUT [birinchi_bet=9]"""
import sys, math, fitz
wid={}
FD='/usr/local/lib/python3.13/dist-packages/matplotlib/mpl-data/fonts/ttf/'
import os
REG=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fonts','stix','STIXTwoText-latin.ttf')
FONT=fitz.Font(fontfile=REG)
FN='nn4'  # har qayta ishga tushirishda yangi nom: eski nomli qism-shrift qayta ishlatilsa harflar buziladi
W=594.96
TEAL=(0.0745,0.7333,0.6863); YEL=(1,1,0.4); CYAN=(0,0.8,1); WHITE=(1,1,1); BLACK=(0,0,0)
HY0,HY1=24.75,45.0; FY0,FY1=795.75,816.0

def X(x,odd): return x if odd else W-x
def tw(t,s): return FONT.text_length(t,fontsize=s)
def base(y0,y1,s):  # bbox -> baseline
    return y1+FONT.descender*s

def put(pg,x,y,t,s,c,k=1.0):
    s=s*k
    pg.insert_text((x,y),t,fontname=FN,fontfile=REG,fontsize=s,color=c)

def spaced(pg,x0,x1,y,t,s,c):
    """harflarni x0..x1 oralig'iga teng tarqatib yozish"""
    ch=list(t); ws=[tw(k,s) for k in ch]; free=(x1-x0)-sum(ws)
    gap=free/(len(ch)-1); x=x0
    for k,w in zip(ch,ws):
        if k!=' ': put(pg,x,y,k,s,c)
        x+=w+gap

def bar(pg,xa,xb,y0,y1,round_left):
    r=(y1-y0)/2; sh=pg.new_shape()
    if round_left:
        sh.draw_rect(fitz.Rect(xa+r,y0,xb,y1)); sh.draw_circle((xa+r,y0+r),r)
    else:
        sh.draw_rect(fitz.Rect(xa,y0,xb-r,y1)); sh.draw_circle((xb-r,y0+r),r)
    sh.finish(fill=TEAL,color=None,width=0); sh.commit()

def bands(pg,odd,y0,y1):
    if odd:
        bar(pg,-12,24,y0,y1,False); bar(pg,33.8,W+2,y0,y1,True)
    else:
        bar(pg,W-24,W+12,y0,y1,True); bar(pg,-2,W-33.8,y0,y1,False)

def atom(pg,cx,cy):
    pg.draw_circle((cx,cy),10.1,color=None,fill=WHITE,width=0)
    a,b=7.05,2.85
    for ang in (0,60,-60):
        t=math.radians(ang); pts=[]
        for k in range(49):
            u=2*math.pi*k/48; x=a*math.cos(u); y=b*math.sin(u)
            pts.append(fitz.Point(cx+x*math.cos(t)-y*math.sin(t),cy+x*math.sin(t)+y*math.cos(t)))
        pg.draw_polyline(pts,color=TEAL,width=0.92,closePath=True)
    pg.draw_circle((cx,cy),1.55,color=None,fill=CYAN,width=0)

def header(pg,odd,num,name,nwid=None):
    pg.draw_rect(fitz.Rect(-5,17,W+5,50.3),color=None,fill=WHITE,width=0)
    bands(pg,odd,HY0,HY1)
    atom(pg,X(79.9,odd),34.9)
    T='N E O K I M Y O'; g=(95.0-sum(tw(k,11.5) for k in T))/(len(T)-1)
    B='N A N O'; bw=sum(tw(k,11.5) for k in B)+g*(len(B)-1)
    if odd: spaced(pg,96.0,96.0+bw,base(29.1,40.6,11.5),B,11.5,WHITE)
    else:   spaced(pg,496.4-bw,496.4,base(29.1,40.6,11.5),B,11.5,WHITE)
    if not name: return
    s=12.5; nw=nwid or tw(name,s); L=31.5+nw+13.4
    if odd: px1=552.4; px0=px1-L
    else:   px0=43.1; px1=px0+L
    pg.draw_rect(fitz.Rect(px0,22.1,px1,47.6),color=CYAN,fill=YEL,width=0.75,radius=0.5,dashes='[2.25 1.8] 0')
    ccx=px0+15.0; pg.draw_circle((ccx,34.85),8.65,color=None,fill=TEAL,width=0)
    ns=11.0; put(pg,ccx-tw(num,ns)/2,base(29.9,40.9,ns),num,ns,WHITE,1)
    if len(name)>1 and nw>tw(name,s): spaced(pg,px0+31.5,px0+31.5+nw,base(29.0,41.5,s),name,s,BLACK)
    else: put(pg,px0+31.5,base(29.0,41.5,s),name,s,BLACK,nw/tw(name,s))

def footer(pg,odd,n):
    pg.draw_rect(fitz.Rect(-5,784,W+5,830),color=None,fill=WHITE,width=0)
    bands(pg,odd,FY0,FY1)
    yb=base(799.7,810.7,11.0)
    if odd:
        spaced(pg,200.7,366.1,yb,'SHAMURATOV ANVAR',11.0,WHITE); dx=378.0
        spaced(pg,388.5,511.6,yb,'UMUMIY KIMYO',11.0,WHITE); cx=546.0
    else:
        spaced(pg,82.0,247.4,yb,'SHAMURATOV ANVAR',11.0,WHITE); dx=259.1
        spaced(pg,269.8,392.9,yb,'UMUMIY KIMYO',11.0,WHITE); cx=49.2
    pg.draw_circle((dx,806.25),2.35,color=None,fill=YEL,width=0)
    pg.draw_circle((cx,805.8),18.2,color=TEAL,fill=YEL,width=1.1)
    t=str(n); s=14.0
    put(pg,cx-tw(t,s)/2,805.8+ (FONT.ascender+FONT.descender)*s/2*0.92,t,s,BLACK,1)

def chapter(pg):
    """sarlavhadagi bob nomi va raqami (ko'rinadigan qatlamdan)"""
    names=[];nums=[];global wid
    for b in pg.get_text('dict',clip=fitz.Rect(0,18,W,50))['blocks']:
        for l in b.get('lines',[]):
            for sp in l['spans']:
                t=sp['text'].strip()
                if not t: continue
                if sp['color']==0 and sp['size']>12: names.append(t); wid[t]=sp['bbox'][2]-sp['bbox'][0]
                elif sp['color']==0xffffff and t.isdigit(): nums.append(t)
    return names,nums

def roman(r):
    v={'I':1,'V':5,'X':10,'L':50};t=0
    for a,b in zip(r,r[1:]+' '):
        t+= -v[a] if b!=' ' and v[a]<v[b] else v[a]
    return t

if __name__=='__main__':
    # python3 renum.py IN OUT [birinchi_bet] [cfg.json]  -- cfg berilsa bob nomlari mundarijadan olinadi
    src,dst=sys.argv[1],sys.argv[2]; first=int(sys.argv[3]) if len(sys.argv)>3 else 9
    canon={}
    if len(sys.argv)>4:
        import json
        for e in json.load(open(sys.argv[4]))['toc']:
            if e[0]=='bob': canon[str(roman(e[1]))]=e[2]
    d=fitz.open(src); warn=[]
    for i in range(first-1,len(d)):
        pg=d[i]; n=i+1; odd=n%2==1
        names,nums=chapter(pg)
        num=max(set(nums),key=nums.count) if nums else ''
        if canon:
            name=canon.get(num,'') if names else ''
            if names and not name: warn.append((n,'bob raqami topilmadi',set(nums)))
            nw=(tw(name,12.5)+1.0*(len(name)-1)) if name else None
        else:
            name=max(names,key=len).replace("'",'‘') if names else ''
            nw=wid.get(name)
            if len(set(names))>1 or len(set(nums))>1: warn.append((n,set(names),set(nums)))
        header(pg,odd,num,name,nw); footer(pg,odd,n)
    d.save(dst,garbage=3,deflate=True)
    for w in warn: print('WARN',w)
    print('ok',len(d))
