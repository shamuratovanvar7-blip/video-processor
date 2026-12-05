# Har bir rasmni vektor uslubda qayta chizish va kitob PDF dagi rasm o'rniga Form XObject qilib qo'yish
import fitz,json,io,os,sys,math,numpy as np
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
from draw import *
from pal import *
SPEC=json.load(open(os.path.join(D,'..','shaffof','specs.json')))
OVL=json.load(open(os.path.join(D,'ovl.json')))
# eritma rangi va elektrod jarayonlari: har bir idish uchun (eritma, anod, katod)
FIG={'194':[('rangsiz','o2','h2')],'195':[('rangsiz','cl2','h2')],'209':[('rangsiz','br2','h2')],
 '210':[('rangsiz','i2','h2')],'228':[('pushti','o2','mn')],'231':[('pushti','cl2','mn')],
 '233':[('kok2','o2','cu')],'234':[('kok','o2','cu')],'235':[('rangsiz','o2','ag')],
 '236':[('yashilkok','cl2','cu')],'237':[('rangsiz','cl2','hg')],'239':[('sariq','cl2','au')],
 '240':[('rangsiz','cl2','h2'),('rangsiz','o2','h2')],'242':[('kok','o2','cu'),('rangsiz','o2','cuh2')],
 '243':[('kok2','o2','cu'),('rangsiz','o2','cuh2')],'245':[('rangsiz','o2','ag'),('rangsiz','o2','agh2')]}
def hue_border(c):
    r,g,b=c
    if r>0.9 and g<0.8: return (0.82,0.30,0.40)
    if b>0.9 and r<0.8: return (0.30,0.55,0.85)
    if g>r and g>b: return (0.40,0.66,0.40)
    if r>0.9 and g>0.8 and b<0.75: return (0.78,0.62,0.22)
    return (0.52,0.53,0.56)
def analyse_label(A,r):
    x0,y0,x1,y1=r;h=y1-y0
    inner=A[y0+4:y1-4,x0+6:x1-6].astype(float)
    top=np.median(inner[:max(3,h//5)].reshape(-1,3),0);bot=np.median(inner[-max(3,h//5):].reshape(-1,3),0)
    if np.abs(top-bot).max()>35:
        col=np.median(inner,1)
        dt=np.abs(col-top).sum(1);db=np.abs(col-bot).sum(1)
        split=y0+4+int(np.argmax(db<dt))
        return tuple(bot/255),tuple(top/255),split
    return tuple(np.median(inner.reshape(-1,3),0)/255),None,None
def blob(A,r,kind):
    x0,y0,x1,y1=[int(v) for v in r];S=A[max(0,y0):y1,x0:x1].astype(int)
    m=((S[...,0]>140)&(S[...,0]-S[...,1]>70)) if kind=='red' else (S.mean(2)<55)
    ys,xs=np.where(m)
    if len(xs)<20: return None
    return (x0+np.median(xs),max(0,y0)+np.median(ys))
def build(x,A,out):
    sp=SPEC[x];H,W=A.shape[:2];ov=OVL[x]['lines'];rng=np.random.default_rng(int(x))
    doc=fitz.open();pg=doc.new_page(width=W,height=H)
    beaks=[]
    for k,b in enumerate(sp['beakers']):
        bk=Beaker(b['x0'],b['x1'],b['ty'],b['by'],liq=FIG[x][k][0]);bk.spec=b;beaks.append(bk)
    # yorliqlar va ularning turi
    labs=[]
    for r in sp['labels']:
        rr=fitz.Rect(r);txt=[l for l in ov if fitz.Rect(l[:4]).intersects(rr+(-4,-4,4,4)) and rr.contains(fitz.Point((l[0]+l[2])/2,(l[1]+l[3])/2))]
        t=' '.join(l[4] for l in txt)
        for l in txt: rr|=fitz.Rect(l[0]-8,l[1]-4,l[2]+8,l[3]+4)
        typ='sarlavha' if t[:2] in ('1.','2.') else 'anod' if 'Anod' in t else 'katod' if 'Katod' in t else 'umumiy' if 'Umumiy' in t else 'eritma' if 'eritmasi' in t else 'modda'
        sub=[l for l in txt if 'lish)' in l[4] or 'lanish)' in l[4]]
        hl=[l for l in txt if 'Anod' in l[4] or 'Katod' in l[4]]
        labs.append(dict(r=rr,t=t,typ=typ,sub=max(l[3] for l in sub) if sub else (max(l[3] for l in hl)-4 if hl else None)))
    elec=[fitz.Rect(e) for e in sp['rects']]
    def panel_of(px): return 0 if len(beaks)==1 or px<W/2 else 1
    # elektrod qutbi: anod yorlig'iga yaqin elektrod
    info=[]
    for e in elec:
        p=panel_of(e.x0);ec=(e.x0+e.x1)/2
        an=[l for l in labs if l['typ']=='anod' and panel_of(l['r'].x0+1)==p]
        ka=[l for l in labs if l['typ']=='katod' and panel_of(l['r'].x0+1)==p]
        da=min(abs((l['r'].x0+l['r'].x1)/2-ec) for l in an);dk=min(abs((l['r'].x0+l['r'].x1)/2-ec) for l in ka)
        info.append(dict(e=e,p=p,anode=da<dk))
    # 1) idishlar orqa qismi
    for bk in beaks: bk.back(pg)
    # 2) DC quti va simlar
    for k,bx in enumerate(sp['boxes']):
        br=fitz.Rect(bx);br.y0=max(br.y0,6)
        red=blob(A,(bx[0],bx[1],bx[2],bx[3]),'red');blk=blob(A,(bx[0],bx[1]+20,bx[2],bx[3]),'dark')
        if red is None or blk is None: print('terminal?',x,k,red,blk);red=red or (br.x0+br.width*0.2,br.y0+br.height*0.62);blk=blk or (br.x1-br.width*0.2,br.y0+br.height*0.62)
        ty=(red[1]+blk[1])/2
        tl,tr=((red[0],ty),(blk[0],ty)) if red[0]<blk[0] else ((blk[0],ty),(red[0],ty))
        p=panel_of(br.x0+1)
        for it in info:
            if it['p']!=p: continue
            e=it['e'];term=red if it['anode'] else blk
            wire(pg,fitz.Point(term[0],ty+6),fitz.Point((e.x0+e.x1)/2,e.y0+4),it['anode'])
        dcbox(pg,br,red[0]<blk[0],tl,tr)
    # 3) elektrodlar va cho'kmalar
    for it in info:
        e=it['e'];bk=beaks[it['p']];el=Electrode(e.x0,e.y0,e.x1,e.y1,it['anode']);it['el']=el
        el.draw(pg)
        liq,an,ka=FIG[x][it['p']];kind=an if it['anode'] else ka
        y0=bk.ly+12;y1=e.y1-6;cx=el.cx;rw=el.rw
        if kind=='br2':
            cloud(pg,cx,y0+40,bk.by+bk.bb*0.6,rw*1.6,(0.60,0.25,0.05),0.9)
            oval(pg,fitz.Rect(bk.x0+30,bk.by-14,bk.x1-30,bk.by+bk.bb*0.8),fill=(0.62,0.26,0.06),fo=0.35)
        if kind=='i2': cloud(pg,cx,y0+10,bk.by,rw*1.4,(0.85,0.65,0.20),0.8)
        if kind in ('cu','ag','au','mn','cuh2','agh2'):
            deposit(pg,rng,kind[:2],cx,rw,y0+8,y1)
        if kind=='mn': bubbles(pg,rng,cx,rw,y0,y1,60,'clear',spread=44,rmax=9)
        if kind in ('h2','cuh2','agh2'): bubbles(pg,rng,cx,rw,y0,y1,170,'clear')
        if kind=='o2': bubbles(pg,rng,cx,rw,y0,y1,130,'clear')
        if kind=='cl2': bubbles(pg,rng,cx,rw,y0,y1,120,'cl2')
        if kind=='br2': deposit(pg,rng,'br2',cx,rw,y0,y1)
        if kind=='i2': deposit(pg,rng,'i2',cx,rw,y0,y1,bot=bk.by+bk.bb*0.3)
        if kind=='hg': deposit(pg,rng,'hg',cx,rw,y0,y1,bot=bk.by+bk.bb*0.4)
    # 4) idishlar old qismi
    for bk in beaks: bk.front(pg)
    # 5) panel elementlari
    for r in sp.get('keepsat',[]):
        r=fitz.Rect(r);m=r.y0+r.height/2;hl=r.width*0.30;sw=r.height*0.32
        pts=[fitz.Point(r.x0,m-sw),fitz.Point(r.x1-hl,m-sw),fitz.Point(r.x1-hl,r.y0),fitz.Point(r.x1,m),fitz.Point(r.x1-hl,r.y1),fitz.Point(r.x1-hl,m+sw),fitz.Point(r.x0,m+sw)]
        poly(pg,pts,fill=ARR,color=ARR_B,width=3)
    for r in sp.get('keep',[]):
        line(pg,fitz.Point(r[0]+0.5,6),fitz.Point(r[0]+0.5,H-6),(0.45,0.46,0.5),2.5)
    # 6) yorliqlar va strelkalar
    for l in labs:
        fill,head,split=analyse_label(A,[int(v) for v in sp['labels'][labs.index(l)]])
        if l['typ'] in ('anod','katod') and head is None: split=l['r'].y0+l['r'].height*0.45
        if l['typ'] in ('anod','katod') and l['sub']: split=l['sub']+12
        T=l['typ']
        if T=='anod': head,fill,border=ANOD_H,OQ,ANOD_B
        elif T=='katod': head,fill,border=KAT_H,OQ,KAT_B
        elif T=='umumiy': head,fill,border=None,YASH,YASH_B
        elif T=='eritma': head,fill,border=None,ERI,ERI_B
        elif T=='sarlavha': head,fill,border=(None,TOQ,TOQ_B) if l['t'].startswith('1.') else (None,YASH,YASH_B)
        else: head,fill,border=None,SAR,SAR_B
        l.update(fill=fill,head=head,split=split,border=border)
    for l in labs:
        if l['typ'] in ('umumiy','sarlavha','eritma'): continue
        p=panel_of((l['r'].x0+l['r'].x1)/2);lc=(l['r'].x0+l['r'].x1)/2
        cand=[it for it in info if it['p']==p]
        if l['typ']=='anod': it=[c for c in cand if c['anode']][0]
        elif l['typ']=='katod': it=[c for c in cand if not c['anode']][0]
        else: it=min(cand,key=lambda c:abs((c['e'].x0+c['e'].x1)/2-lc))
        el=it['el'];bk=beaks[it['p']];side=1 if lc<el.cx else -1
        if l['typ'] in ('anod','katod'):
            sx=min(max(el.cx-side*(el.rw/2+70),l['r'].x0+30),l['r'].x1-30)
            a=fitz.Point(sx,l['r'].y1-2);b=fitz.Point(el.cx-side*(el.rw/2+16),bk.ly+75)
            hollow_arrow(pg,a,b,l['border'])
        else:
            ly=(l['r'].y0+l['r'].y1)/2
            a=fitz.Point(l['r'].x1+2 if side>0 else l['r'].x0-2,ly)
            ty=min(max(ly+8,bk.ly+30),bk.by-50)
            b=fitz.Point(el.cx-side*(el.rw/2+26),ty)
            black_arrow(pg,a,b)
    for l in labs:
        label(pg,l['r'],l['fill'],l['border'],l['head'],l['split'])
    doc.save(out)
    return out
def embed(d,x,figpath):
    W,H=fitz.open(figpath)[0].rect.br
    n0=len(d);d.insert_pdf(fitz.open(figpath));pg=d[n0]
    cont=b''.join(d.xref_stream(c) for c in pg.get_contents())
    res=d.xref_get_key(pg.xref,'Resources')
    resv=res[1] if res[0]=='dict' else f'{res[1]}'
    d.update_object(int(x),f'<< /Type /XObject /Subtype /Form /BBox [0 0 {W} {H}] /Matrix [{1/W:.8f} 0 0 {1/H:.8f} 0 0] /Resources {resv} >>')
    d.update_stream(int(x),cont)
    d.delete_page(n0)
if __name__=='__main__':
    src,dst,tmp=sys.argv[1:4];ids=sys.argv[4:] or list(FIG)
    d=fitz.open(src);os.makedirs(tmp,exist_ok=True)
    for x in ids:
        raw=fitz.open(os.path.join(D,'..','..','..','Kimyo_5-qism_elektroliz_v14g.pdf'))
        A=np.asarray(Image.open(io.BytesIO(raw.extract_image(int(x))['image'])).convert('RGB'))
        f=build(x,A,os.path.join(tmp,f'f{x}.pdf'))
        fitz.open(f)[0].get_pixmap(dpi=54).save(os.path.join(tmp,f'f{x}.png'))
        embed(d,x,f)
    d.save(dst,garbage=3,deflate=True)
