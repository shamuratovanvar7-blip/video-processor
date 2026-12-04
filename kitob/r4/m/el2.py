import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from q_lib import YEL,BLK,dashed
from seg import segs
SRC=fitz.open('../el/v7fix.pdf');B0=421
W,H=SRC[0].rect.width,SRC[0].rect.height
odd=lambda n:n%2==1
xr=lambda n:(43.1,553.1)
sxr=lambda n:(43.1,553.1)
def number(p,bk):
    cx=546.0 if odd(bk) else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.85),17.9);sh.finish(color=(0,.8,1),fill=YEL,width=1.1);sh.commit()
    cv=rs.Canvas(p);s=str(bk);w=cv.width([(s,'n')],14);cv.text(cx-w/2,810.8,[(s,'n')],14,BLK);cv.flush()
def hf(p,m,tp=None):
    t=521 if odd(m) else 522
    p.show_pdf_page(R(0,0,W,66),SRC,t-B0,clip=R(0,0,W,66));p.show_pdf_page(R(0,782,W,H),SRC,t-B0,clip=R(0,782,W,H));number(p,m)
def src(pn): return (SRC,pn-B0)
def so(pn): return SRC[pn-B0]
out=fitz.open()
RUNB=7;EDG=60;MINSC=0.69;PAD=8;GAP=10;TOP=75;BOT=780
def cyan_frac(pg,y,x0,x1):
    pix=pg.get_pixmap(matrix=fitz.Matrix(2,2),clip=R(x0+15,y-1.5,x1-15,y+1.5));best=0
    for yy in range(pix.height):
        n=0
        for xx in range(pix.width):
            q=pix.pixel(xx,yy)
            if q[2]>200 and q[1]>150 and q[0]<150: n+=1
        best=max(best,n/pix.width)
    return best
def flow(BL,bk0,tpl,special={}):
    blocks=[]
    for e in BL:
        if e[0]=='PIC':
            _,pn,bb=e;c=R(bb[0]-1,bb[1]-1,bb[2]+1,bb[3]+1)
            blocks.append(dict(pn=pn,clip=c,h=c.height+2.4+12,k='F',kn=0,bands=[],off=6));continue
        if e[0]=='PAIR':
            _,A,B=e;wa=(510-30)/2;sc=wa/max(A[1][2]-A[1][0],B[1][2]-B[1][0])
            hh=max(A[1][3]-A[1][1],B[1][3]-B[1][1])*sc
            blocks.append(dict(pn=A[0],pair=(A,B,sc),clip=R(43.1,0,553.1,hh),h=hh+2.4+12,k='F',kn=0,bands=[]));continue
        pn,y0,y1,k,kn=e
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
                if run>=RUNB: bands.append(inner.y0+(k2-run/2)/2)
                run=0
        ct=inner.y0+f/2;cb=inner.y0+(l+1)/2
        top=max(inner.y0,ct-PAD+0.75);bot=min(inner.y1,cb+PAD-0.75)
        bd=special.get((pn,y0),[b for b in bands if b-top>EDG and bot-b>EDG-20])
        blocks.append(dict(pn=pn,clip=R(inner.x0,top,inner.x1,bot),h=bot-top+2.4,k=k,kn=kn,bands=bd));print('B',pn,y0,[round(v) for v in bd])
    pages=[[]];y=TOP;i=0
    while i<len(blocks):
        b=blocks[i];need=b['h']
        if b['kn'] and i+1<len(blocks): need+=GAP+(min(blocks[i+1]['h'],100) if blocks[i+1].get('bands') else blocks[i+1]['h'])
        gap=0 if not pages[-1] else (4 if b['k']=='C' else (3 if b['k']=='R' and pages[-1][-1][0]['k']=='R' and b['pn']>=498 and pages[-1][-1][0]['pn']>=498 else GAP))
        if y+gap+need>BOT and pages[-1]:
            room=BOT-y-gap
            sp=[v for v in b.get('bands',[]) if (v-b['clip'].y0)+8.4<=room]
            s1=1
            if not sp:
                sp=[v for v in b.get('bands',[]) if ((v-b['clip'].y0)+8.4)*0.84<=room]
                if sp: s1=room/((max(sp)-b['clip'].y0)+8.4+0.5)
            if sp and not b['kn']:
                v=max(sp);c=b['clip']
                b1=dict(b,clip=R(c.x0,c.y0,c.x1,v+0.4),h=(v+0.4-c.y0+2.4+6)*s1,bands=[]);b1['scale']=s1
                b2=dict(b,clip=R(c.x0,v-0.4,c.x1,c.y1),h=c.y1-v+0.4+2.4+6,off=6,k='C',kn=0,bands=[q for q in b['bands'] if q>v+60])
                blocks[i:i+1]=[b1,b2];continue
            if not b['kn'] and b['k']!='R' and room>=MINSC*b['h']:
                b=dict(b,scale=(room-0.5)/b['h']);b['h']=b['h']*b['scale'];blocks[i]=b
            else:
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
                if 'pair' in b:
                    (pa,ba),(pb_,bb_),sc0=b['pair'];sc0*=b.get('scale',1);wa=(510-30)/2*b.get('scale',1)
                    xa=(x0+x1)/2-5-wa;xb=(x0+x1)/2+5
                    for (pp,bx),xx in (((pa,ba),xa),((pb_,bb_),xb)):
                        cl=R(*bx);dst=R(xx,y+1.2+fe/2+6,xx+wa,y+1.2+fe/2+6+cl.height*sc0)
                        p.show_pdf_page(dst,*src(pp),clip=cl)
                    frames.append((fy0,y+b['h']+fe));y+=b['h']+fe;continue
                o=b.get('off',0);sc=b.get('scale',1);cx=(c.x0+c.x1)/2+dx;ww=c.width*sc
                dst=R(cx-ww/2,y+1.2*sc+fe/2+o,cx+ww/2,y+1.2*sc+fe/2+o+c.height*sc)
                frames.append((fy0,y+b['h']+fe))
                p.show_pdf_page(dst,*src(b['pn']),clip=c);y+=b['h']+fe
        for fy0,fy1 in frames: dashed(p,R(x0,fy0,x1,fy1),rad=0.04)
    return len(pages)

START=int(sys.argv[1]) if len(sys.argv)>1 else 513
BL=[]
for o in range(520,545):
    pg=SRC[o-B0];x0,x1=sxr(o)
    for k,(a_,b_) in enumerate(segs(pg)):
        top=cyan_frac(pg,a_+0.3,x0,x1)>0.25;bot=cyan_frac(pg,b_-0.3,x0,x1)>0.25
        kd='F' if top else ('C' if bot else 'R')
        aa=a_+(2.5 if kd=='C' else (1.5 if kd=='F' else -0.5));bbv=b_+(-1.5 if kd!='R' else 0.5)
        ims=sorted([tuple(i['bbox']) for i in pg.get_image_info() if 300<i['bbox'][2]-i['bbox'][0]<340 and aa<=i['bbox'][1] and i['bbox'][3]<=bbv+1],key=lambda t:t[1])
        if not ims:
            BL.append((o,aa,bbv,kd,1 if kd=='R' else 0));continue
        cur=aa
        for im in ims:
            if im[1]-cur>14 and pg.get_text('text',clip=R(x0,cur,x1,im[1]-2)).strip(): BL.append((o,cur,im[1]-3,'F',0))
            BL.append(('PIC',o,im));cur=im[3]+3
        if bbv-cur>14 and pg.get_text('text',clip=R(x0,cur,x1,bbv)).strip(): BL.append((o,cur,bbv,'F',0))
# pair consecutive pics
NB=[];i=0
while i<len(BL):
    if BL[i][0]=='PIC' and i+1<len(BL) and BL[i+1][0]=='PIC' and BL[i][2][2]-BL[i][2][0]<340 and BL[i+1][2][2]-BL[i+1][2][0]<340:
        NB.append(('PAIR',(BL[i][1],BL[i][2]),(BL[i+1][1],BL[i+1][2])));i+=2
    else: NB.append(BL[i]);i+=1
BL=NB
print([b[:4] for b in BL])
SPECIAL={(535,319.5):[661,685],(536,72.0):[383]}
m=START+flow(BL,START,None,SPECIAL)
print('pages',len(out),'last',m-1)
out.save('el2.pdf',garbage=3,deflate=True)
