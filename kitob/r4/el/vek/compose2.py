# Qolgan 6 ta laboratoriya rasmi (eruvchan/inert elektrodlar, CuCl2 vannasi) - vektor uslubda
import fitz,json,io,os,sys,math,numpy as np,cv2
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
from draw import *
from lab import *
from pal import *
OVL=json.load(open(os.path.join(D,'ovl2.json')))
FREE={'Ag','Ag+','Cu2+','Cl−','DC'}
def P2(L,R2): return dict(L=L,R=R2)
# panel: beaker (x0,x1,rim,bottom,liq,colour), psu (x0,y0,x1,y1,plus,minus,ty), electrodes [(x0,x1,y0,y1,metal,pol,state)], arrow (x0,x1,y)
SPEC={
'302':dict(div=800,tri=None,grad=None,panels=[
  dict(bk=(103,728,300,862,408,'kok'),psu=(327,97,530,238,370,493,213),dc=False,
       el=[(217,280,287,820,'c','+','o2'),(575,625,287,817,'c','-','cu')],arrow=None),
  dict(bk=(863,1503,300,862,408,'kok'),psu=(1103,97,1305,238,1147,1267,213),dc=False,
       el=[(972,1028,287,817,'cu','+','dis'),(1338,1405,287,815,'cu','-','cuthick')],arrow=(1067,1308,538))]),
'328':dict(div=800,tri=(775,530,833,597),grad=None,extra=[(892,682,'m ↓',30),(1522,672,'m ↑',30)],panels=[
  dict(bk=(83,733,395,862,488,'kok'),psu=(313,187,497,330,353,450,290),dc=False,
       el=[(180,230,375,800,'cu','+','none'),(583,633,375,800,'cu','-','none')],arrow=(275,550,633),atext='Cu'),
  dict(bk=(870,1525,395,862,488,'kok'),psu=(1117,187,1292,330,1150,1247,290),dc=False,
       el=[(983,1030,375,800,'cu','+','dis'),(1363,1433,375,800,'cu','-','cuthick')],arrow=(1075,1325,633),atext='Cu')]),
'348':dict(div=800,tri=(772,550,837,613),grad=([538,597,658,722,780],[250,200,150,100,50]),panels=[
  dict(bk=(80,725,392,868,483,'kok'),psu=(313,178,495,328,350,452,303),dc=False,gx=642,
       el=[(175,233,370,812,'ag','+','none'),(558,620,370,812,'ag','-','none')],arrow=(275,520,617)),
  dict(bk=(878,1520,392,868,483,'kok'),psu=(1117,178,1295,328,1150,1247,303),dc=False,gx=1440,
       el=[(978,1037,370,812,'ag','+','disag'),(1358,1420,370,812,'ag','-','cuthick')],arrow=(1075,1322,617))]),
'352':dict(div=800,tri=(772,550,828,608),grad=([542,595,650,705,760],[250,200,150,100,50]),extra=[(1028,465,'Ag',34)],panels=[
  dict(bk=(92,720,383,865,488,'rangsiz'),psu=(313,175,503,317,353,450,283),dc=False,gx=642,
       el=[(203,258,358,813,'ag','+','none'),(550,608,358,813,'ag','-','none')],arrow=(297,517,612)),
  dict(bk=(888,1517,383,865,488,'rangsiz'),psu=(1113,175,1305,317,1147,1247,283),dc=False,gx=1440,
       el=[(1000,1055,358,813,'ag','+','disag'),(1345,1417,358,817,'ag','-','agthick')],arrow=(1100,1322,612))]),
'353':dict(div=800,tri=(778,533,833,595),grad=([530,583,637,688,745],[250,200,150,100,50]),panels=[
  dict(bk=(92,720,380,865,467,'rangsiz'),psu=(313,167,503,308,353,453,275),dc=False,gx=642,
       el=[(200,253,358,813,'cu','+','none'),(555,613,358,813,'cu','-','none')],arrow=(292,520,613)),
  dict(bk=(887,1517,380,865,467,'rangsiz'),psu=(1113,167,1303,308,1147,1247,275),dc=False,gx=1438,
       el=[(987,1042,358,813,'cu','+','dis'),(1345,1413,358,817,'cu','-','agthick')],arrow=(1083,1305,613))]),
}
def find_labels(A,lines):
    H,W=A.shape[:2];B=cv2.medianBlur(cv2.GaussianBlur(A,(3,3),0),15);boxes=[]
    todo=[l for l in lines if l[4] not in FREE]
    def inside(l):
        return any(b['r'].contains(fitz.Rect(l[:4])) for b in boxes)
    for l in todo:
        if inside(l): continue
        cx=(l[0]+l[2])//2;cy=(l[1]+l[3])//2
        for sx,sy in [(l[0]-6,cy),(cx,cy),(l[2]+6,cy),(cx,l[1]-4)]:
            if not(0<=sx<W and 0<=sy<H): continue
            m=np.zeros((H+2,W+2),np.uint8)
            cv2.floodFill(B.copy(),m,(int(sx),int(sy)),(0,0,0),(24,24,24),(24,24,24),4|cv2.FLOODFILL_MASK_ONLY|(255<<8)|cv2.FLOODFILL_FIXED_RANGE)
            ys,xs=np.where(m[1:-1,1:-1]>0)
            if len(xs)<500: continue
            r=fitz.Rect(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
            if r.get_area()<0.09*W*H and r.height<r.width*1.7 and len(xs)/r.get_area()>0.72 and r.contains(fitz.Rect(l[:4])+(-2,-2,2,2)):
                boxes.append(dict(r=r+(-2,-2,2,2),fill=tuple(np.median(A[ys,xs],0)/255)));break
    # topilmaganlar: matn guruhi atrofida quti
    rest=[]
    for l in todo:
        if inside(l): continue
        lr=fitz.Rect(l[:4]);hit=[b for b in boxes if b['r'].intersects(lr+(-6,-6,6,6))]
        if hit: hit[0]['r']|=lr+(-14,-8,14,8);print('  kengaytirildi:',l[4])
        else: rest.append(lr)
    groups=[]
    for r in rest:
        for g in groups:
            if r.x0<g.x1+10 and r.x1>g.x0-10 and r.y0<g.y1+24 and r.y1>g.y0-24: g|=r;break
        else: groups.append(fitz.Rect(r))
    Bf=B.astype(float)
    for g in groups:
        S=A[int(g.y0):int(g.y1),int(g.x0):int(g.x1)].reshape(-1,3);fc=np.median(S,0)
        x0,y0,x1,y1=[int(v) for v in g]
        def ok(sl): return (np.abs(sl.reshape(-1,3)-fc).max(1)<30).mean()>0.85
        for it in range(400):
            ch=False
            if x0>2 and ok(Bf[y0:y1,x0-2:x0]): x0-=2;ch=True
            if x1<W-2 and ok(Bf[y0:y1,x1:x1+2]): x1+=2;ch=True
            if y0>2 and ok(Bf[y0-2:y0,x0:x1]): y0-=2;ch=True
            if y1<H-2 and ok(Bf[y1:y1+2,x0:x1]): y1+=2;ch=True
            if not ch: break
        rr=fitz.Rect(min(x0,g.x0-20),min(y0,g.y0-12),max(x1,g.x1+20),max(y1,g.y1+12))
        boxes.append(dict(r=rr,fill=tuple(np.median(S,0)/255)));print('  matndan quti:',[round(v) for v in rr])
    return boxes
def hue_border(c):
    r,g,b=c
    if r>0.9 and g>0.8 and b<0.75: return (0.78,0.62,0.22)
    if g>r+0.03 and g>=b: return (0.42,0.66,0.42)
    if b>r+0.03: return (0.38,0.58,0.85)
    return (0.55,0.56,0.60)
def build(x,A,out):
    sp=SPEC[x];H,W=A.shape[:2];ov=OVL[x]['lines'];rng=np.random.default_rng(int(x))
    doc=fitz.open();pg=doc.new_page(width=W,height=H)
    labs=find_labels(A,ov)
    bks=[]
    for p in sp['panels']:
        x0,x1,rim,bot,liq,col=p['bk'];bk=Beaker(x0,x1,rim,bot,b=30,bb=24,liq=col,liqy=liq);bks.append(bk);bk.back(pg)
    if sp.get('div'): line(pg,P(sp['div'],40),P(sp['div'],H-10),(0.45,0.46,0.5),2.5)
    for k,p in enumerate(sp['panels']):
        bk=bks[k];x0,y0,x1,y1,pl,mi,ty=p['psu']
        for (ex0,ex1,ey0,ey1,metal,pol,state) in p['el']:
            cx=(ex0+ex1)/2;term=pl if pol=='+' else mi
            owire(pg,P(term,ty+8),P(cx,ey0+2),pol=='+',ymid=(y1+ey0)/2+4)
        psu(pg,R(x0,y0,x1,y1),pl,mi,ty,dc=p.get('dc',False))
        for (ex0,ex1,ey0,ey1,metal,pol,state) in p['el']:
            cx=(ex0+ex1)/2;rw=ex1-ex0;ly=bk.ly
            if state in ('dis','disag'):
                rod(pg,ex0,ey0,ex1,ey1,metal,pitted(rng,ex0,ex1,ey0,ey1,ly+60,rw*0.32))
                if state=='dis': crumbs(pg,rng,metal,cx,rw,ly+80,ey1+20,260,1 if cx<bk.cx else -1)
                else:
                    crumbs(pg,rng,'ag',cx,rw,ly+80,ey1+20,120,1 if cx<bk.cx else -1);sparkle(pg,rng,cx,rw,ly+80,ey1,110,1 if cx<bk.cx else -1)
            else: rod(pg,ex0,ey0,ex1,ey1,metal)
            clip(pg,cx,ey0,max(rw,50),pol=='+')
            if state=='o2': bubbles(pg,rng,cx,rw,ly+20,ey1-10,170,'clear',spread=70,rmax=12)
            if state=='cu': deposit(pg,rng,'cu',cx,rw+4,ly+175,ey1)
            if state=='cuthick': deposit(pg,rng,'cu',cx,rw+12,ly+(30 if x!='302' else 10),ey1);deposit(pg,rng,'cu',cx,rw+16,ly+40,ey1)
            if state=='agthick': deposit(pg,rng,'ag',cx,rw+6,ly+40,ey1)
        if p.get('arrow'):
            a0,a1,ay=p['arrow'];blue_arrow(pg,P(a0,ay),P(a1,ay))
            if p.get('atext'): chem(pg,(a0+a1)/2+10,ay-24,[('Cu','n'),('2+','sup')],46,(0.10,0.18,0.62))
        if sp.get('grad'):
            ys,vals=sp['grad'];grads(pg,p['gx'],ys,vals)
    for bk in bks: bk.front(pg)
    if sp.get('tri'): tri(pg,R(*sp['tri']))
    # yorliqlar va ko'rsatkich strelkalar
    els=[(k,e) for k,p in enumerate(sp['panels']) for e in p['el']]
    for lb in labs:
        r=lb['r'];cy=(r.y0+r.y1)/2;cx=(r.x0+r.x1)/2
        k=0 if cx<sp.get('div',W) else 1;bk=bks[min(k,len(bks)-1)]
        ecx=[(e[0]+e[1])/2 for kk,e in els if kk==k]
        if bk.ly+30<cy<bk.by-50 and (cx<min(ecx) or cx>max(ecx)):
            e=min([e for kk,e in els if kk==k],key=lambda e:abs((e[0]+e[1])/2-cx));ec=(e[0]+e[1])/2;rw=e[1]-e[0]
            side=1 if cx<ec else -1
            a=P(r.x1+2 if side>0 else r.x0-2,cy);b=P(ec-side*(rw/2+22),cy+18)
            black_arrow(pg,a,b)
    for lb in labs:
        r=lb['r'];ins=[l for l in ov if r.contains(fitz.Point((l[0]+l[2])/2,(l[1]+l[3])/2))]
        t=' '.join(l[4] for l in sorted(ins,key=lambda l:l[1]))
        head=None;split=None
        if 'Anod (' in t or 'Katod (' in t:
            hl=[l for l in ins if 'Anod (' in l[4] or 'Katod (' in l[4]]
            an='Anod (' in t;head=ANOD_H if an else KAT_H;fill=OQ;bd=ANOD_B if an else KAT_B;split=max(l[3] for l in hl)+7
        elif t[:2] in ('1.',) : fill,bd=TOQ,TOQ_B
        elif t[:2] in ('2.',) or (len(t)>2 and t[1]==')') or t[:3]=='3) ' : fill,bd=YASH,YASH_B
        elif r.y0>H*0.86: fill,bd=YASH,YASH_B
        elif 'ko‘k' in t or 'rangsiz' in t: fill,bd=ERI,ERI_B
        else: fill,bd=SAR,SAR_B
        label(pg,r,fill,bd,head,split,rad=12,bw=2.6)
    for (tx,ty,t,s) in sp.get('extra',[]):
        if t.startswith('m '):
            e=text(pg,tx-12,ty,'m',s,(0.1,0.1,0.12),anchor='r');ax=tx+8;up=t.endswith('↑')
            y0,y1=(ty-s*0.72,ty) if True else 0
            line(pg,P(ax,y0+(6 if up else 0)),P(ax,y1-(0 if up else 6)),(0.1,0.1,0.12),3,cap=0)
            tip=y0 if up else y1;d=1 if up else -1
            poly(pg,[P(ax,tip),P(ax-7,tip+d*12),P(ax+7,tip+d*12)],fill=(0.1,0.1,0.12))
        else: text(pg,tx,ty,t,s,(0.1,0.1,0.12))
    doc.save(out);return out
def build84(A,out):
    H,W=A.shape[:2];rng=np.random.default_rng(84)
    doc=fitz.open();pg=doc.new_page(width=W,height=H)
    bk=Beaker(36,2127,208,598,b=34,bb=26,liq='yashilkok',liqy=268);bk.back(pg)
    els=[(437,537,'-'),(1625,1722,'+')]
    pr=R(855,8,1280,142)
    for ex0,ex1,pol in els:
        cx=(ex0+ex1)/2;sx=pr.x0 if pol=='-' else pr.x1
        owire(pg,P(sx,62),P(cx,150),pol=='+',ymid=62) if False else None
        c=(0.80,0.08,0.10) if pol=='+' else (0.10,0.10,0.11)
        pts=[P(sx,62),P(cx+(26 if pol=='-' else -26),62),P(cx,88),P(cx,150)]
        for w,cc,o in ((11,mix(c,(0,0,0),0.35),1),(8,c,1),(2.5,(1,1,1),0.35)):
            s=sh(pg);s.draw_line(pts[0],pts[1]);s.draw_curve(pts[1],P(cx,62),pts[2]);s.draw_line(pts[2],pts[3]);s.finish(color=cc,width=w,stroke_opacity=o,lineCap=1,closePath=False);s.commit()
    # gorizontal manba
    rrect(pg,R(pr.x0+5,pr.y0+7,pr.x1+5,pr.y1+7),fill=(0.4,0.4,0.4),rad=0.12,fo=0.22)
    grad_v(pg,pr,(0.96,0.96,0.97),(0.78,0.79,0.82));rrect(pg,pr,color=(0.48,0.49,0.52),width=3,rad=0.14)
    dr=R(1005,32,1135,112);rrect(pg,dr,fill=(0.10,0.08,0.09),color=(0.3,0.3,0.32),width=2,rad=0.1)
    text(pg,dr.x0+dr.width/2,dr.y0+dr.height*0.68,'DC',40,(1,0.16,0.14))
    for x,pol in ((945,'-'),(1215,'+')):
        c=(0.82,0.08,0.10) if pol=='+' else (0.09,0.09,0.10);rr=19
        oval(pg,R(x-rr*1.3,95-rr*1.3,x+rr*1.3,95+rr*1.3),fill=mix(c,(0,0,0),0.3));oval(pg,R(x-rr,95-rr,x+rr,95+rr),fill=c)
        oval(pg,R(x-rr*0.45,95-rr*0.45,x+rr*0.45,95+rr*0.45),fill=mix(c,(1,1,1),0.35))
        line(pg,P(x-14,40),P(x+14,40),c,5,cap=0)
        if pol=='+': line(pg,P(x,26),P(x,54),c,5,cap=0)
    for ex0,ex1,pol in els:
        cx=(ex0+ex1)/2
        grad_h(pg,R(ex0,190,ex1,560),METAL['c']);rrect(pg,R(ex0,190,ex1,560),color=(0.05,0.05,0.06),width=1.6,rad=0.04)
        grad_h(pg,R(ex0-4,150,ex1+4,196),METAL['ag'],n=12);rrect(pg,R(ex0-4,150,ex1+4,196),color=(0.35,0.36,0.39),width=1.6,rad=0.08)
        for f in (0.35,0.7): line(pg,P(ex0-3,150+46*f),P(ex1+3,150+46*f),(0.35,0.36,0.39),2)
    # ionlar
    sh_=-75
    for l in OVL['84']['lines']:
        x=(l[0]+l[2])/2;y=(l[1]+l[3])/2+sh_;w=l[2]-l[0]
        c=(0.95,0.45,0.78) if l[4]=='Cu2+' else (0.62,0.88,0.30)
        sphere(pg,x+2,y,max(w*0.55,34),c)
    for x,y,r in ((350,350,12),(600,410,10),(1010,420,11),(1790,445,13),(2010,380,9),(300,470,8)):
        sphere(pg,x,y,r,(0.55,0.75,0.95))
    blue_arrow(pg,P(775,422),P(612,422),col=(0.10,0.15,0.62)) if False else None
    c=(0.10,0.15,0.62);line(pg,P(775,422),P(645,422),c,7,cap=0);poly(pg,[P(612,422),P(648,405),P(648,439)],fill=c)
    c=(0.95,0.58,0.10);line(pg,P(1417,420),P(1545,420),c,7,cap=0);poly(pg,[P(1580,420),P(1544,403),P(1544,437)],fill=c)
    text(pg,745,358,'kation',44,(0.10,0.15,0.62))
    text(pg,1495,492,'anion',44,(0.78,0.10,0.12))
    bk.front(pg)
    chem(pg,1075,582,[('CuCl','n'),('2','sub'),(' eritmasi','n')],42,(0.08,0.08,0.10),bold=False)
    text(pg,468,690,'Katod (−)',54,(0.10,0.15,0.45))
    text(pg,1085,690,'Tok manbai',42,(0.08,0.08,0.10),bold=False)
    text(pg,1693,690,'Anod (+)',54,(0.78,0.10,0.12))
    doc.save(out);return out
if __name__=='__main__':
    from compose import embed
    src,dst,tmp=sys.argv[1:4];ids=sys.argv[4:] or ['84']+list(SPEC)
    d=fitz.open(src);os.makedirs(tmp,exist_ok=True)
    raw=fitz.open(os.path.join(D,'..','..','..','Kimyo_5-qism_elektroliz_v14g.pdf'))
    for x in ids:
        A=np.asarray(Image.open(io.BytesIO(raw.extract_image(int(x))['image'])).convert('RGB'))
        print(x)
        f=build84(A,os.path.join(tmp,f'f{x}.pdf')) if x=='84' else build(x,A,os.path.join(tmp,f'f{x}.pdf'))
        fitz.open(f)[0].get_pixmap(dpi=40).save(os.path.join(tmp,f'f{x}.png'))
        embed(d,x,f)

    d.save(dst,deflate=True)
