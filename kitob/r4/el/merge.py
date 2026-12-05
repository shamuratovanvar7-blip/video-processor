# Qo'shimcha mavzularni asosiy elektroliz fayliga mavzusiga yaqin joylarga qo'shish (betlar qayta teriladi)
import sys,runpy,re
sys.path.insert(0,'/home/user/video-processor/kitob/r4/el')
import numpy as np
import qosh_lib as L
from qosh_lib import *

# ---- qosh.py dagi bloklarni yozib olish
OUTP=sys.argv[1]
REC=[]
class Rec:
    def __init__(self): pass
    def heading(self,text,need=0): REC.append(('h',text,None))
    def card(self,num,title,body,gap=14): REC.append(('c',title,body))
    def put(self,fn,gap=14): REC.append(('f',None,fn))
L.Flow=Rec
sys.argv=['qosh.py','/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/_rec.pdf']
try: runpy.run_path('/home/user/video-processor/kitob/r4/el/qosh.py',run_name='qosh')
except Exception as e: pass
def sec(name):
    out=[];on=False
    for k,t,b in REC:
        if k=='h': on=t.startswith(name);continue
        if on: out.append((t,b))
    return out
EL=sec('24.10');GAZ=sec('24.11');TOK=sec('24.12');MUH=sec('24.13');GAL=sec('24.14');GRF=sec('24.15')

SRC=L.SRC
W,H=SRC[0].rect.width,SRC[0].rect.height
TOPY,BOTY=72.5,780.0

# ---- eski betlarni bloklarga ajratish
def bands(i):
    Z=3;pix=SRC[i].get_pixmap(dpi=72*Z,clip=R(30,62,566,BOTY))
    a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    nonw=(a<245).any(2).any(1);out=[];y=0;n=len(nonw)
    while y<n:
        if nonw[y]:
            s=y
            while y<n and nonw[y]: y+=1
            out.append([62+s/Z,62+y/Z])
        else: y+=1
    m=[]
    for b in out:
        if m and b[0]-m[-1][1]<6: m[-1][1]=b[1]
        else: m.append(b)
    return m
CONT={4,5,6,7,8,10,12,13,14,17,18,19}   # bet boshi oldingi betdagi kartochkaning davomi
items=[]   # ('old',i,y0,y1,gap_before,brk_after) | ('new',fn)
for i in range(1,20):
    bs=bands(i)
    for k,(y0,y1) in enumerate(bs):
        g=(y0-bs[k-1][1]) if k else None
        hd=any(abs(sp['size']-27)<0.5 and y0-2<=sp['bbox'][1]<=y1 for b in SRC[i].get_text('dict')['blocks'] for l in b.get('lines',[]) for sp in l['spans'])
        items.append(['old',i,y0-1.5,y1+1.5,g,(k==len(bs)-1 and (i+1) in CONT),hd])

items=[it for it in items if not (it[1]==9 and 485<it[2]<495)]
ia=[n for n,it in enumerate(items) if it[1]==9][-1];ib=ia+1
A=items[ia];B=items[ib];assert B[1]==10
def glue(p,y,A=A,B=B):
    ca,cb=773.4,83.2;ha=ca-A[2];hb=B[3]-cb
    p.show_pdf_page(R(0,y,W,y+ha),SRC,9,clip=R(0,A[2],W,ca))
    if p.parent is not None and hasattr(p,'_isov'): pass
    apply_ov(p,9,A[2],ca,y-A[2])
    p.show_pdf_page(R(0,y+ha,W,y+ha+hb),SRC,10,clip=R(0,cb,W,B[3]))
    return y+ha+hb
items[ia:ib+1]=[['new',glue]]
# ---- yangi bloklar
def card_fn(num,title,body):
    def fn(p,y):
        y1=body(p,card_head(p,y,num,title))+4;frame(p,y,y1);return y1
    return fn
def head_fn(text):
    def fn(p,y): return heading(p,y,text)-17
    fn.is_head=True
    return fn
def ins_after(i,k,blocks):
    idx=[n for n,it in enumerate(items) if it[0]=='old' and it[1]==i][k]
    items[idx+1:idx+1]=[['new',b] for b in blocks]


def akk(p,y):
    y=bullet(p,y,'Elektroliz va galvanik element bitta qurilmada ham uchraydi. {c:Qo‘rg‘oshinli akkumulyator} tok berayotganda (razryadlanish) galvanik element kabi ishlaydi, zaryadlanayotganda esa unda elektroliz boradi.')
    y=boxes(p,y-4,[('Razryadlanish — galvanik element',['Anod (−):  Pb + SO_{4}^{2−} − 2ē^{−} → PbSO_{4}','Katod (+):  PbO_{2} + 4H^{+} + SO_{4}^{2−} + 2ē^{−} → PbSO_{4} + 2H_{2}O','kimyoviy energiya → elektr energiyasi']),
                   ('Zaryadlanish — elektroliz',['Katod (−):  PbSO_{4} + 2ē^{−} → Pb + SO_{4}^{2−}','Anod (+):  PbSO_{4} + 2H_{2}O − 2ē^{−} → PbO_{2} + 4H^{+} + SO_{4}^{2−}','elektr energiyasi → kimyoviy energiya'])],size=8.9)+12
    y=boxes(p,y,[(None,[['Pb + PbO_{2} + 2H_{2}SO_{4}   ⇄   2PbSO_{4} + 2H_{2}O']]),],[LT])+12
    y=bullet(p,y,'Razryadlanishda sulfat kislota sarflanadi va elektrolit zichligi kamayadi; zaryadlanishda H_{2}SO_{4} qayta hosil bo‘ladi va zichlik ortadi. Shuning uchun akkumulyatorning zaryadlanganlik darajasi elektrolit zichligi bilan tekshiriladi.')
    return y-6
GT={'Sxemalarda taqqoslash':'Sxemalarda taqqoslash','Taqqoslash jadvali':'Taqqoslash jadvali'}
gal=[head_fn('24.2-§ Elektroliz va galvanik element')]+[card_fn(n+1,t,b) for n,(t,b) in enumerate(GAL)]+[card_fn(3,'Akkumulyator: ikkalasi bitta qurilmada',akk)]
gt=[('Ajralgan gazlar hajmi',GAZ[0][1]),(GAZ[1][0],GAZ[1][1]),(GAZ[2][0],GAZ[2][1]),('Tok unumi',TOK[0][1]),(TOK[1][0],TOK[1][1])]
gas=[card_fn(5+n,t,b) for n,(t,b) in enumerate(gt)]
eri=[head_fn('24.8-§ Elektrolizdan keyingi eritma')]+[card_fn(n+1,t,b) for n,(t,b) in enumerate(EL)]
# 24.12 (muhit) va 24.13 (grafikli masalalar) bo'limlari olib tashlandi
items=[it for it in items if not (it[0]=='old' and it[1]==18 and it[2]<190<it[3] and it[3]<320)]   # 'Taqqoslash' kartochkasi
ins_after(17,0,eri)
ins_after(16,0,gas)
ins_after(1,0,gal)

# ---- qayta raqamlash (overlay)
RENUM={'24.2':'24.3','24.3':'24.4','24.4':'24.5','24.5':'24.6','24.6':'24.7','24.7':'24.9','24.8':'24.10','24.9':'24.11'}
def overlays(i):
    out=[]
    for b in SRC[i].get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                cs=s['chars'];t=''.join(c['c'] for c in cs)
                m=re.match(r'(\(?)(24\.\d)-§',t)
                if m and m.group(2) in RENUM:
                    out.append(('sec',s,t.replace(m.group(2),RENUM[m.group(2)],1)))
    if i==9:
        for b in SRC[i].get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                for s in l['spans']:
                    if s['text'].strip()=='3' and abs(s['size']-9)<0.3 and s['bbox'][0]<70 and s['bbox'][1]>600:
                        out.append(('num',s,'2'))
    if i==16:
        for b in SRC[i].get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                for s in l['spans']:
                    if s['text'].strip() in ('5','6') and abs(s['size']-9)<0.3 and s['bbox'][0]<70:
                        out.append(('num',s,str(int(s['text'])+5)))
    return out
OV={i:overlays(i) for i in range(1,20)}
CV=rs.Canvas(None)
def apply_ov(p,i,y0,y1,dy):
    for kind,s,new in OV[i]:
        bb=R(s['bbox'])
        if not (y0<=bb.y0 and bb.y1<=y1): continue
        bb.y0+=dy;bb.y1+=dy;sz=s['size'];oy=s['origin'][1]+dy
        if kind=='num':
            c=P((bb.x0+bb.x1)/2,(bb.y0+bb.y1)/2+0.2)
            cx=65.65;sh=p.new_shape();sh.draw_circle(P(cx,c.y),10.6);sh.finish(color=None,fill=MAR);sh.commit()
            cv=rs.Canvas(p);nw=cv.width([(new,'n')],9);cv.text(cx-nw/2,oy,[(new,'n')],9,(1,1,1));cv.flush()
        elif sz>20:
            old=''.join(c['c'] for c in s['chars'])
            nat=sum(CV.width([(c,'n')],sz) for c in old);sp=(bb.width-nat)/(len(old)-1)
            sh=p.new_shape();sh.draw_rect(R(bb.x0-30,bb.y0+2,bb.x1+30,bb.y1-1));sh.finish(color=None,fill=PILL);sh.commit()
            w=spaced_w(new,sz,sp);spaced(p,(42.8+553.5)/2-w/2,oy,new,sz,sp=sp)
        else:
            ch=s['chars'];dig=[c for c in ch if c['c'].isdigit()][-1]
            r=R(dig['bbox']);r.y0+=dy+1;r.y1+=dy-1
            sh=p.new_shape();sh.draw_rect(r);sh.finish(color=None,fill=(1,1,1));sh.commit()
            nd=re.search(r'24\.(\d+)',new).group(1)[-1];cv=rs.Canvas(p);cv.text(r.x0,oy,[(nd,'n')],sz,BLK);cv.flush()

# ---- terish
out=fitz.open();out.insert_pdf(SRC,from_page=0,to_page=0)
def newpg():
    bk=513+len(out);p=out.new_page(width=W,height=H)
    t=16 if bk%2 else 15
    p.show_pdf_page(R(0,0,W,62),SRC,t,clip=R(0,0,W,62))
    p.show_pdf_page(R(0,781,W,H),SRC,t,clip=R(0,781,W,H))
    cx=546.0 if bk%2 else 49.15
    sh=p.new_shape();sh.draw_circle(P(cx,805.9),18.3);sh.finish(color=None,fill=YEL);sh.commit()
    sh=p.new_shape();sh.draw_circle(P(cx,805.9),17.9);sh.finish(color=CY,fill=YEL,width=1.1);sh.commit()
    cv=rs.Canvas(p);s=str(bk);w=cv.width([(s,'n')],14);cv.text(cx-w/2,810.8,[(s,'n')],14,BLK);cv.flush()
    return p
def hgt(it): return it[3]-it[2] if it[0]=='old' else measure(it[1])
def ishead(it): return it[6] if it[0]=='old' else getattr(it[1],'is_head',False)
FR_C=(0.0,0.8,1.0);FX0,FX1,FRAD=43.1,553.1,7.0
def blank_rows(i,y0,y1):
    Z=3;pix=SRC[i].get_pixmap(dpi=72*Z,clip=R(50,y0,546,y1))
    a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    return y0+np.where(~(a<245).any(2).any(1))[0]/Z
def cap(p,y,bottom):
    # ramkani yopuvchi (pastki) yoki ochuvchi (yuqori) yumaloq qism
    sh=p.new_shape()
    if bottom:
        sh.draw_line(P(FX0,y-FRAD),P(FX0,y-FRAD+0.01));sh.draw_curve(P(FX0,y-FRAD),P(FX0,y),P(FX0+FRAD,y))
        sh.draw_line(P(FX0+FRAD,y),P(FX1-FRAD,y));sh.draw_curve(P(FX1-FRAD,y),P(FX1,y),P(FX1,y-FRAD))
    else:
        sh.draw_curve(P(FX0,y+FRAD),P(FX0,y),P(FX0+FRAD,y))
        sh.draw_line(P(FX0+FRAD,y),P(FX1-FRAD,y));sh.draw_curve(P(FX1-FRAD,y),P(FX1,y),P(FX1,y+FRAD))
    sh.finish(color=FR_C,width=0.75,dashes='[2.25 1.8] 0',closePath=False);sh.commit()
def vlines(p,ya,yb):
    for x in (FX0,FX1):
        sh=p.new_shape();sh.draw_line(P(x,ya),P(x,yb));sh.finish(color=FR_C,width=0.75,dashes='[2.25 1.8] 0');sh.commit()
def find_split(i,y0,y1,room):
    br=blank_rows(i,y0+40,y1-40)
    if len(br)==0: return None
    # bo'sh qatorlar oraliqlari
    runs=[];s=br[0];pv=br[0]
    for v in br[1:]:
        if v-pv>0.5: runs.append((s,pv));s=v
        pv=v
    runs.append((s,pv))
    ok=[(a,b) for a,b in runs if b-a>=2.5 and (a+1-y0)+9<=room and a-y0>=50 and y1-b>=40]
    return ok[-1] if ok else None
# yangi bloklarni vaqtinchalik betga chizib, eski bloklar kabi qirqib joylash
TMP=fitz.open()
def to_band(it):
    if it[0]=='old': return dict(doc=SRC,i=it[1],y0=it[2],y1=it[3],g=it[4],brk=it[5],hd=it[6],ov=True,new=False)
    fn=it[1];tp=TMP.new_page(width=W,height=2600);y1=fn(tp,100)
    return dict(doc=TMP,i=len(TMP)-1,y0=98.5,y1=y1+1.5,g=None,brk=False,hd=getattr(fn,'is_head',False),ov=False,new=True)
BANDS=[to_band(it) for it in items]
def blank_rows2(bd,y0,y1):
    Z=3;pix=bd['doc'][bd['i']].get_pixmap(dpi=72*Z,clip=R(50,y0,546,y1))
    a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3]
    return y0+np.where(~(a<245).any(2).any(1))[0]/Z
def find_split2(bd,y0,y1,room):
    br=blank_rows2(bd,y0+40,y1-40)
    if len(br)==0: return None
    runs=[];s=br[0];pv=br[0]
    for v in br[1:]:
        if v-pv>0.5: runs.append((s,pv));s=v
        pv=v
    runs.append((s,pv))
    ok=[(a,b) for a,b in runs if b-a>=2.5 and (a+1-y0)+9<=room and a-y0>=50 and y1-b>=40]
    return ok[-1] if ok else None
def show(p,bd,ny,y0,y1):
    p.show_pdf_page(R(0,ny,W,ny+(y1-y0)),bd['doc'],bd['i'],clip=R(0,y0,W,y1))
    if bd['ov']: apply_ov(p,bd['i'],y0,y1,ny-y0)
p=newpg();y=None;prev=None;LOG=[];pend_brk=False
for n,bd in enumerate(BANDS):
    y0,y1=bd['y0'],bd['y1'];h=y1-y0
    nb=BANDS[n+1] if n+1<len(BANDS) else None
    nxt=((nb["y1"]-nb["y0"] if n+1==len(BANDS)-1 else min(nb["y1"]-nb["y0"],100))+12) if (bd['hd'] and nb) else 0
    if prev is not None and not prev['new'] and not bd['new'] and prev['doc'] is bd['doc'] and prev['i']==bd['i'] and bd['g'] is not None: gap=bd['g']-3
    else: gap=11.5
    ny=TOPY if y is None else y+gap
    if pend_brk:
        pend_brk=False
        if ny+h>BOTY+1.5: p=newpg();ny=TOPY
    elif ny+h+nxt>BOTY+1.5:
        sp=None if (bd['hd'] or BOTY-ny<80 or n==len(BANDS)-1) else find_split2(bd,y0,y1,BOTY-ny)
        if sp:
            a,b=sp;h1=a+1-y0
            show(p,bd,ny,y0,a+1);vlines(p,ny+h1-1,ny+h1+3);cap(p,ny+h1+8,True)
            LOG.append((len(out),'split1',bd['i'],round(ny),round(h1)))
            p=newpg();cap(p,TOPY,False);vlines(p,TOPY+FRAD,TOPY+12)
            y0=b-1;h=y1-y0;ny=TOPY+11
        else: p=newpg();ny=TOPY
    show(p,bd,ny,y0,y1)
    y=ny+h;LOG.append((len(out),'new' if bd['new'] else 'old',bd['i'],round(ny),round(h)))
    if bd['brk']: pend_brk=True
    prev=bd
if len(out[-1].get_text('text').strip())<5 and False: pass
for l in LOG: print(l)
out.save(OUTP,garbage=4,deflate=True)
print(len(out),'bet')
