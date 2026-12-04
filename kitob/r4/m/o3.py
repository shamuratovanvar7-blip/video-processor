import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from q_lib import YEL,BLK
from seg import segs
SRC=fitz.open('o2.pdf');B0=477
W,H=SRC[0].rect.width,SRC[0].rect.height
odd=lambda n:n%2==1
xr=lambda n:(43.1,538.1) if odd(n) else (57.1,552.1)
def number(p,bk):
    cx=546.0 if odd(bk) else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.85),17.9);sh.finish(color=(0,.8,1),fill=YEL,width=1.1);sh.commit()
    cv=rs.Canvas(p);s=str(bk);w=cv.width([(s,'n')],14);cv.text(cx-w/2,810.8,[(s,'n')],14,BLK);cv.flush()
from lsp import lpara as _lp,lwidth as _lw
for n_,cx_,cy_,yb_,dg in [(494,92,654,656.25,"1"),(495,49.75,97.5,99.75,"2"),(508,92,618.75,621,"12"),(509,49.75,225.75,228.75,"13"),(509,49.75,537,540,"14"),(510,92,92.25,95.25,"15"),(510,92,357,360,"16"),(510,92,621.75,624,"17"),(488,92,348,350.2,"4")]:
    pp=SRC[n_-B0];sh=pp.new_shape();sh.draw_circle(P(cx_,cy_),10.65);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
    _lp(pp,cx_-_lw(dg,10.99,0)/2,yb_,50,dg,10.99,color=(1,1,1),sp=0)
TPL=(491,492)
sxr=lambda n:(43.1,538.1) if n>1000 else ((29.1,524.1) if odd(n) else (71.1,566.1))
def hf(p,m,tp=None):
    tp=tp or TPL;t=tp[0] if odd(m) else tp[1]
    p.show_pdf_page(R(0,0,W,66),SRC,t-B0,clip=R(0,0,W,66));p.show_pdf_page(R(0,782,W,H),SRC,t-B0,clip=R(0,782,W,H));number(p,m)
def copy_page(o,m):
    p=out.new_page(width=W,height=H)
    hf(p,m,(481,482) if o<487 else TPL);dx=xr(m)[0]-sxr(o)[0]
    p.show_pdf_page(R(dx,66,W+dx,782),SRC,o-B0,clip=R(0,66,W,782))
out=fitz.open()
for o in range(477,488): copy_page(o,o)
DROP={(494,1),(494,2),(488,1),(488,2),(488,3),(489,0),(489,1),(490,0),(490,1),(496,2),(496,3),(497,0),(497,1)}
PAD=8;GAP=10;TOP=75;BOT=780
XY=fitz.open('xy.pdf')
def src(pn): return (XY,0) if pn>1000 else (SRC,pn-B0)
def so(pn): d_,i_=src(pn);return d_[i_]
def flow(BL,bk0,tpl,special={}):
    blocks=[]
    for pn,y0,y1,k,kn in BL:
        p=so(pn);x0,x1=sxr(pn)
        if k=='R':
            blocks.append(dict(pn=pn,clip=R(x0-1.5,y0-0.5,x1+1.5,y1+0.5),h=y1-y0+1,k=k,kn=kn));continue
        inner=R(x0+1.2,y0+1.2,x1-1.2,y1-1.2)
        pix=p.get_pixmap(matrix=fitz.Matrix(2,2),clip=inner)
        rows=[];trows=[]
        for yy in range(pix.height):
            dark=False;td=False
            for xx in range(40,pix.width-40,2):
                px_=pix.pixel(xx,yy);q=sum(px_)
                if q<735: dark=True
                if q<(560 if 503<pn<1000 else 690) and not (px_[2]>200 and px_[1]>150 and px_[0]<120): td=True;break
            rows.append(dark);trows.append(td)
        f=rows.index(True);l=len(rows)-1-rows[::-1].index(True)
        bands=[];run=0
        for k2 in range(f,l+1):
            if not trows[k2]: run+=1
            else:
                if run>=12: bands.append(inner.y0+(k2-run/2)/2)
                run=0
        ct=inner.y0+f/2;cb=inner.y0+(l+1)/2
        top=max(inner.y0,ct-PAD+0.75);bot=min(inner.y1,cb+PAD-0.75)
        bd=special.get((pn,y0),[b for b in bands if b-top>80 and bot-b>60])
        blocks.append(dict(pn=pn,clip=R(inner.x0,top,inner.x1,bot),h=bot-top+2.4,k=k,kn=kn,bands=bd));print('B',pn,y0,[round(v) for v in bd])
    pages=[[]];y=TOP;i=0
    while i<len(blocks):
        b=blocks[i];need=b['h']
        if b['kn'] and i+1<len(blocks): need+=GAP+(min(blocks[i+1]['h'],100) if blocks[i+1].get('bands') else blocks[i+1]['h'])
        gap=0 if not pages[-1] else (4 if b['k']=='C' else (3 if b['k']=='R' and pages[-1][-1][0]['k']=='R' and b['pn']>=498 and pages[-1][-1][0]['pn']>=498 else GAP))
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
        p=out.new_page(width=W,height=H);hf(p,bk)
        ng=sum(1 for b,g in pg if g in (GAP,3));last=n==len(pages)-1
        extra=min(slack/ng,30) if ng and not last else 0
        nf=sum(1 for b,g in pg if b['k']!='R')
        fe=0 if last or not nf else min((slack-extra*ng)/nf,70)
        if any(b['k']=='C' and g==4 for b,g in pg): fe=0;extra=min(slack/ng,45) if ng and not last else 0
        y=TOP;x0,x1=xr(bk);frames=[]
        for b,g in pg:
            y+=g+(extra if g in (GAP,3) else 0)
            dx=x0-sxr(b['pn'])[0]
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
from q_lib import dashed
BL=[]
for o in range(488,504):
    for k,(a_,b_) in enumerate(segs(SRC[o-B0])):
        if (o,k) in DROP: continue
        if o>=498:
            if (o,k)==(498,3): continue
            kd={(498,0):'C',(498,1):'F'}.get((o,k),'R');BL.append((o,a_+(2.5 if kd=='C' else -0.5),b_+0.5,kd,1 if (o,k)==(498,2) else 0));continue
        if (o,k) in {(491,0),(493,0),(496,0)}: BL.append((o,a_+2.5,b_+0.5,'C',0));continue
        if (o,k)==(494,0): BL.append((o,a_+1.5,b_-1.5,'R',1));continue
        BL.append((o,a_-0.5,b_+0.5,'R' if b_-a_<100 else 'F',1 if b_-a_<100 else 0))
def cyan_frac(pg,y,x0,x1):
    pix=pg.get_pixmap(matrix=fitz.Matrix(2,2),clip=R(x0+15,y-1.5,x1-15,y+1.5));best=0
    for yy in range(pix.height):
        n=0
        for xx in range(pix.width):
            q=pix.pixel(xx,yy)
            if q[2]>200 and q[1]>150 and q[0]<150: n+=1
        best=max(best,n/pix.width)
    return best
SKIP={(511,2),(511,3),(511,4),(512,0)}
for o in range(504,517):
    pg=SRC[o-B0];x0,x1=sxr(o)
    for k,(a_,b_) in enumerate(segs(pg)):
        if (o,k) in SKIP: continue
        top=cyan_frac(pg,a_+0.3,x0,x1)>0.25;bot=cyan_frac(pg,b_-0.3,x0,x1)>0.25
        kd='F' if top else ('C' if bot else 'R')
        if (o,k) in {(506,0),(508,0),(509,0),(511,0),(514,0),(515,0),(516,0)}: kd='C'
        BL.append((o,a_+(2.5 if kd=='C' else (1.5 if kd=='F' else -0.5)),b_+(-1.5 if kd!='R' else 0.5),kd,1 if kd=='R' else 0))
        if (o,k)==(511,1): BL.append((1001,76.5,361.3,"F",0))
#BL.append((488,319.5,501.0,'F',0))
print([(b[0],round(b[1]),b[3]) for b in BL if b[0]>=504 or b[0]>1000])
m=488+flow(BL,488,TPL,{(1001,76.5):[176.4,279.4],(512,434.0):[],(504,323.5):[],(489,568.5):[731.5],(491,76.5):[160,193],(491,281.5):[379,420,444,468],(491,555.0):[655,691,716],(492,130.5):[223,244,269,293,317,341,366],(492,451.0):[550,575,599,624,662,701],(493,76.5):[174,199,237,276,300,324,349,387],(493,469.5):[563,585,609,633,658,682,707]})
print('pages',len(out),'last',m-1)
out.save('o3.pdf',garbage=3,deflate=True)
