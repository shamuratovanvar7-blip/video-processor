import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from q_lib import dashed,YEL,BLK
SRC=fitz.open('p1.pdf')
def so(pn): return SRC[pn-436]
W,H=SRC[0].rect.width,SRC[0].rect.height
def odd(n): return n%2==1
def xr(pn): return (43.1,538.1) if odd(pn) else (57.1,552.1)
def number(p,bk):
    cx=546.0 if odd(bk) else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.85),17.9);sh.finish(color=(0,.8,1),fill=YEL,width=1.1);sh.commit()
    cv=rs.Canvas(p);s=str(bk);w=cv.width([(s,'n')],14);cv.text(cx-w/2,810.8,[(s,'n')],14,BLK);cv.flush()
def frame_hf(p,tpl,bk):
    p.show_pdf_page(R(0,0,W,66),SRC,tpl-436,clip=R(0,0,W,66))
    p.show_pdf_page(R(0,782,W,H),SRC,tpl-436,clip=R(0,782,W,H))
    number(p,bk)
# ---- reflow 18.5-18.6 (old 443-445) ----
BL=[(438,74,175,'F',0),(438,389,433,'R',1),(438,443,620.5,'F',0),
(438,630,693.5,'F',0),(438,178.2,372,'C',0),(438,693.5,780,'C',0),
(439,74,537,'C',0),(439,554,780,'F',0),
(440,74,279,'F',0),(440,292.5,515.5,'F',0),(440,528.5,780,'F',0),
(441,74,250.5,'F',0),(441,260,434.5,'F',0),(441,444.5,648,'F',0),(441,657.5,780,'F',0),
(443,273,317,'R',1),(443,327,475,'F',0),(443,485,780,'F',0),
(444,75,376,'F',0),(444,392,436,'R',1),(444,452,780,'F',0),
(445,75,255,'F',0),(445,264,462,'F',0),(445,478,661,'F',0)]
PAD=8;GAP=10;TOP=75;BOT=780
OM=fitz.open('om.pdf')
def src(pn): return (OM,0) if pn>1000 else (SRC,pn-436)
def so(pn): d_,i_=src(pn);return d_[i_]
def flow(BL,bk0,tpl,special={}):
    blocks=[]
    for pn,y0,y1,k,kn in BL:
        p=so(pn);x0,x1=xr(pn)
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
        top=max(inner.y0,ct-PAD+0.75);bot=min(inner.y1,cb+PAD-0.75)
        bd=special.get((pn,y0),[b for b in bands if b-top>80 and bot-b>60])
        blocks.append(dict(pn=pn,clip=R(inner.x0,top,inner.x1,bot),h=bot-top+2.4,k=k,kn=kn,bands=bd))
    pages=[[]];y=TOP;i=0
    while i<len(blocks):
        b=blocks[i];need=b['h']
        if b['kn'] and i+1<len(blocks): need+=GAP+blocks[i+1]['h']
        gap=0 if not pages[-1] else (4 if b['k']=='C' else GAP)
        if y+gap+need>BOT and pages[-1]:
            room=BOT-y-gap
            sp=[v for v in b.get('bands',[]) if (v-b['clip'].y0)+8.4<=room]
            if sp and not b['kn']:
                v=max(sp);c=b['clip']
                b1=dict(b,clip=R(c.x0,c.y0,c.x1,v+0.4),h=v+0.4-c.y0+2.4+6,bands=[])
                b2=dict(b,clip=R(c.x0,v-0.4,c.x1,c.y1),h=c.y1-v+0.4+2.4+6,off=6,k='C',kn=0,bands=[q for q in b['bands'] if q>v+60])
                blocks[i:i+1]=[b1,b2];continue
            pages.append([]);y=TOP;gap=0
        pages[-1].append((b,gap));y+=gap+b['h'];i+=1
    for n,pg in enumerate(pages):
        bk=bk0+n
        used=sum(b['h']+g for b,g in pg);slack=BOT-TOP-used
        print(bk,[(b['pn'],b['k'],round(b['h'])) for b,g in pg],'free',round(slack))
        p=out.new_page(width=W,height=H);frame_hf(p,tpl[0] if odd(bk) else tpl[1],bk)
        ng=sum(1 for b,g in pg if g==GAP);last=n==len(pages)-1
        extra=min(slack/ng,30) if ng and not last else 0
        nf=sum(1 for b,g in pg if b['k']!='R')
        fe=0 if last or not nf else min((slack-extra*ng)/nf,70)
        if any(b['k']=='C' and g==4 for b,g in pg): fe=0;extra=min(slack/ng,45) if ng and not last else 0
        y=TOP;x0,x1=xr(bk);frames=[]
        for b,g in pg:
            y+=g+(extra if g==GAP else 0)
            dx=x0-xr(b['pn'])[0]
            if b['k']=='R':
                c=b['clip'];p.show_pdf_page(R(c.x0+dx,y,c.x1+dx,y+c.height),*src(b['pn']),clip=c);y+=c.height
            else:
                fy0=y;c=b['clip']
                if b['k']=='C' and frames and g==4: fy0=frames[-1][0];frames.pop()
                o=b.get('off',0);dst=R(c.x0+dx,y+1.2+fe/2+o,c.x1+dx,y+1.2+fe/2+o+c.height)
                frames.append((fy0,y+b['h']+fe))
                p.show_pdf_page(dst,*src(b['pn']),clip=c);y+=b['h']+fe
        for fy0,fy1 in frames: dashed(p,R(x0,fy0,x1,fy1),rad=0.04)
    return len(pages)
out=fitz.open();out.insert_pdf(SRC,from_page=0,to_page=437-436)
np18=flow(BL,438,(437,438),{(438,178.2):[],(444,75):[232.15]})
# ---- chapters XIX-XXI renumbered (XIX 452-458 reflowed, particles + gas summary removed) ----
from seg import segs
TPL={19:(447,448),20:(461,460),21:(473,472)}
def copy_page(o,m,ch):
    p=out.new_page(width=W,height=H)
    if odd(m)==odd(o):
        p.show_pdf_page(p.rect,SRC,o-436);number(p,m) if m!=o else None
    else:
        frame_hf(p,TPL[ch][0] if odd(m) else TPL[ch][1],m)
        dx=xr(m)[0]-xr(o)[0]
        p.show_pdf_page(R(dx,66,W+dx,782),SRC,o-436,clip=R(0,66,W,782))
m=438+np18
for o in range(446,452): copy_page(o,m,19);m+=1
DROP={(452,2),(452,3),(458,1)}
RB=[]
for o in [452,454,455,456,457,458]:
    for k,(a,b) in enumerate(segs(SRC[o-436])):
        if (o,k) in DROP: continue
        RB.append(dict(pn=o,y0=a-0.5,y1=b+0.5,kn=(o,k) in {(454,0),(457,0)}))
rp=[[]];y=TOP
for i,b in enumerate(RB):
    h=b['y1']-b['y0'];need=h+(GAP+RB[i+1]['y1']-RB[i+1]['y0'] if b['kn'] else 0)
    gap=GAP if rp[-1] else 0
    if y+gap+need>BOT+1 and rp[-1]: rp.append([]);y=TOP;gap=0
    rp[-1].append(b);y+=gap+h
for n,pg in enumerate(rp):
    p=out.new_page(width=W,height=H);frame_hf(p,TPL[19][0] if odd(m) else TPL[19][1],m)
    used=sum(b['y1']-b['y0'] for b in pg)+GAP*(len(pg)-1);slack=BOT-TOP-used
    last=n==len(rp)-1
    extra=min(slack/(len(pg)-1),30) if len(pg)>1 and not last else 0
    print('XIX',m,[(b['pn'],round(b['y1']-b['y0'])) for b in pg],'free',round(slack))
    y=TOP
    for b in pg:
        dx=xr(m)[0]-xr(b['pn'])[0];c=R(0,b['y0'],W,b['y1'])
        p.show_pdf_page(R(dx,y,W+dx,y+c.height),SRC,b['pn']-436,clip=c);y+=c.height+GAP+extra
    m+=1
for o in range(459,477):
    if o==465: continue
    copy_page(o,m,20 if o<471 else 21);m+=1
BL21=[(477,74,208.5,'F',0),(477,218,312,'R',1),(477,321.5,540,'F',0),(1001,75,359,'F',0),(477,549.5,703.5,'F',0),
(477,713,780,'F',0),(478,74,465,'C',0),(478,480,556.5,'R',1),(478,571.5,780,'F',0),
(479,74,244,'F',0),(479,250.5,376,'F',0),(479,391.5,556.5,'F',0)]
m+=flow(BL21,m,TPL[21],{(1001,75):[]})
print('pages',len(out),'last',435+len(out))
out.save('p2.pdf',garbage=3,deflate=True)
