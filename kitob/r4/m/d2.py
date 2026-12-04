import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from q_lib import dashed
SRC=fitz.open('d1v.pdf');EX=fitz.open('ex.pdf')
def so(pn): return (EX,0) if pn>1000 else (SRC,pn-421)
W,H=SRC[0].rect.width,SRC[0].rect.height
BOOK0=421
def odd(n): return n%2==1
# blocks: (page, y0, y1, kind, keepnext)  kind: F frame, C continuation frame, R raw
BL=[(423,75,351,'F',0),(423,362,534,'F',0),
(424,136,283,'F',0),(424,294,441,'F',0),(424,452,575,'F',0),(424,586,780,'F',0),
(425,75,189,'C',0),(425,379,455,'R',1),(425,466,593,'F',0),(1001,79.5,134.5,'R',0),(425,603,780,'F',0),
(426,75,219,'C',0),(426,238,556,'F',0),(426,576,780,'F',0),(1001,200,490,'F',0),
(427,575,692,'F',0),(427,702,780,'F',0),
(428,75,153,'C',0),(428,163,380,'F',0),(428,390,580,'F',0),(428,595,634,'R',1),(428,648,780,'F',0),
(429,75,303,'F',0),(429,340,777,'F',0),
(430,75.5,104.5,'R',1),(430,115,329,'F',0),(430,340,555,'F',0),(430,565,780,'F',0),
(431,75,323,'F',0),(431,341,380,'R',1),(431,399,780,'F',0),
(432,75,528,'F',0),(432,566,777,'F',0),
(433,74,151,'R',1),(433,189,390,'F',0),(425,200,368,'F',0),(433,428,777,'F',0),
(434,75,309,'F',0),(434,318,451,'F',0),(434,462,613,'F',0),(434,624,780,'F',0),
(435,75,137,'C',0),(435,144,291,'F',0),(435,306,458,'F',0)]
PAD=8;GAP=10;TOP=75;BOT=780
def xr(pn): return (43.1,538.1) if odd(pn) else (57.1,552.1)
blocks=[]
for pn,y0,y1,k,kn in BL:
    p=so(pn)[0][so(pn)[1]];x0,x1=xr(pn)
    if k=='R':
        blocks.append(dict(pn=pn,clip=R(x0-1.5,y0-0.5,x1+1.5,y1+0.5),h=y1-y0+1,k=k,kn=kn));continue
    inner=R(x0+1.2,y0+1.2,x1-1.2,y1-1.2)
    pix=p.get_pixmap(matrix=fitz.Matrix(2,2),clip=inner)
    rows=[]
    for yy in range(pix.height):
        dark=False
        for xx in range(40,pix.width-40,2):
            q=pix.pixel(xx,yy)
            if sum(q)<735: dark=True;break
        rows.append(dark)
    f=rows.index(True);l=len(rows)-1-rows[::-1].index(True)
    bands=[];run=0
    for k2 in range(f,l+1):
        if not rows[k2]: run+=1
        else:
            if run>=10: bands.append(inner.y0+(k2-run/2)/2)
            run=0
    ct=inner.y0+f/2;cb=inner.y0+(l+1)/2
    top=max(inner.y0,ct-PAD+0.75 if k=='F' else ct-PAD+0.75);bot=min(inner.y1,cb+PAD-0.75)
    blocks.append(dict(pn=pn,clip=R(inner.x0,top,inner.x1,bot),h=bot-top+2.4,k=k,kn=kn,bands=[b for b in bands if b-top>80 and bot-b>60]))
# pack
pages=[[]];y=TOP
i=0
while i<len(blocks):
    b=blocks[i]
    need=b['h']
    if b['kn'] and i+1<len(blocks): need+=GAP+blocks[i+1]['h']
    gap=0 if not pages[-1] else (4 if b['k']=='C' else GAP)
    if y+gap+need>BOT and pages[-1]:
        room=BOT-y-gap
        sp=[v for v in b.get('bands',[]) if (v-b['clip'].y0)+8.4<=room]
        if sp and not b['kn']:
            v=max(sp);c=b['clip']
            b1=dict(b,clip=R(c.x0,c.y0,c.x1,v),h=v-c.y0+2.4+6,bands=[])
            b2=dict(b,clip=R(c.x0,v,c.x1,c.y1),h=c.y1-v+2.4+6,off=6,k='C',kn=0,bands=[q for q in b['bands'] if q>v+60])
            blocks[i:i+1]=[b1,b2];continue
        pages.append([]);y=TOP;gap=0
    pages[-1].append((b,gap));y+=gap+b['h'];i+=1
print(len(pages),'pages after 422')
for n,pg in enumerate(pages):
    used=sum(b['h']+g for b,g in pg);print(423+n,[ (b['pn'],b['k'],round(b['h'])) for b,g in pg],'free',round(BOT-TOP-used))
out=fitz.open();out.insert_pdf(SRC,from_page=0,to_page=1)
for n,pg in enumerate(pages):
    bk=423+n;tpl=SRC[bk-BOOK0]
    p=out.new_page(width=W,height=H)
    p.show_pdf_page(R(0,0,W,66),SRC,bk-BOOK0,clip=R(0,0,W,66))
    p.show_pdf_page(R(0,782,W,H),SRC,bk-BOOK0,clip=R(0,782,W,H))
    used=sum(b['h']+g for b,g in pg);slack=BOT-TOP-used
    ng=sum(1 for b,g in pg if g==GAP)
    last=n==len(pages)-1
    extra=min(slack/ng,30) if ng and not last else 0
    nf=sum(1 for b,g in pg if b['k']!='R')
    fe=0 if last or not nf else min((slack-extra*ng)/nf,70)
    y=TOP;x0,x1=xr(bk);frames=[]
    for b,g in pg:
        if g==GAP: y+=g+extra
        else: y+=g
        dx=x0-xr(b['pn'])[0]
        if b['k']=='R':
            c=b['clip'];dst=R(c.x0+dx,y,c.x1+dx,y+c.height)
            p.show_pdf_page(dst,*so(b['pn']),clip=c);y+=c.height
        else:
            fy0=y;c=b['clip']
            if b['k']=='C' and frames and g==4:
                fy0=frames[-1][0];frames.pop()
            o=b.get('off',0);dst=R(c.x0+dx,y+1.2+fe/2+o,c.x1+dx,y+1.2+fe/2+o+c.height)
            frames.append((fy0,y+b['h']+fe))
            p.show_pdf_page(dst,*so(b['pn']),clip=c);y+=b['h']+fe
            if b['k']=='C' and g==4 and fy0!=y-b['h']:
                pass
        b['dy']=y
    for fy0,fy1 in frames:
        dashed(p,R(x0,fy0,x1,fy1),rad=0.04)
out.save('d2.pdf',garbage=3,deflate=True)
