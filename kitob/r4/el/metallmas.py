# "nometall" -> "metallmas" (elektroliz v3, oksidlanish v15)
import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
import fitz
from lsp import _words,rs
import q_lib as Q
R=fitz.Rect
Q.COL['c']=(0x13/255,0xbb/255,0xaf/255)
BLK=(0,0,0)
def W(p,mk,sz,col=BLK):
    cv=rs.Canvas(p);words=_words(mk,col);sp=cv.width([(' ','n')],sz)
    return [ [ (c,cv.width([(c[0],c[1])],sz,c[2])) for c in w] for w in words],sp
def spc(p,old,oldw,sz):
    ws,sp=W(p,old,sz);n=sum(len(w) for w in ws)+len(ws)-1
    return max(0,(oldw-sum(a for w in ws for _,a in w)-sp*(len(ws)-1))/n)
def draw(p,x,y,mk,sz,col=BLK,width=None,center=None,ls=0):
    cv=rs.Canvas(p);ws,sp=W(p,mk,sz,col);ws=[[(c,a+ls) for c,a in w] for w in ws];sp+=ls;wl=[sum(a for _,a in w) for w in ws]
    if width: sp=(width-sum(wl))/(len(ws)-1)
    tot=sum(wl)+sp*(len(ws)-1)
    if center is not None: x=center-tot/2
    for w,ww in zip(ws,wl):
        xx=x
        for c,a in w: cv.text(xx,y,[(c[0],c[1])],sz,c[3],c[2]);xx+=a
        x+=ww+sp
    cv.flush();return tot
def red(p,r):
    p.add_redact_annot(r,fill=False);p.apply_redactions(images=0,graphics=0)
# ---- elektroliz
e=fitz.open('../../Kimyo_5-qism_elektroliz_v3.pdf')
p=e[3];red(p,R(100,226.5,166,238.5));l=spc(p,'(nometall)',157.7-108.5,9.4);print('ls',l);draw(p,0,235.0,'(metallmas)',9.4,center=133.1,ls=l)
p=e[20];l=spc(p,' — Kislorodsiz anion — nometall (S^{2−} → S); kislorodli anion va F^{−} — O_{2} (suv oksidlanadi).',524.9-108.7,10.3);print('ls',l);red(p,R(108.6,204.6,526,219.5))
tail=' — Kislorodsiz anion — metallmas (S^{2−} → S); kislorodli anion va F^{−} — O_{2} (suv oksidlanadi).'
w=draw(p,108.7+3.4+l,214.15,tail,10.3,ls=l);print('e20 end',108.7+w)
e.save('../../Kimyo_5-qism_elektroliz_v4.pdf',garbage=3,deflate=True)
# ---- oksidlanish
o=fitz.open('../../Kimyo_5-qism_oksidlanish_v15.pdf')
p=o[0];red(p,R(135,497,205,511))
l=spc(p,'Nometallar',62.0,11);print('ls',l);ws,sp=W(p,'Metallmaslar',11);tw=sum(a+l for w in ws for _,a in w);cx=169.875;hw=tw/2+9.5
sh=p.new_shape();sh.draw_rect(R(129,495.7,211,512.3));sh.finish(color=None,fill=(1,1,1));sh.commit()
sh=p.new_shape();sh.draw_rect(R(cx-hw,496.125,cx+hw,511.875),radius=0.5);sh.finish(color=(0.5451,0.1216,0.6627),fill=(0.902,0.8353,0.949),width=0.75);sh.commit()
draw(p,0,506.25,'Metallmaslar',11,col=(0x1b/255,0x25/255,0x60/255),center=cx,ls=l)
p=o[13];red(p,R(80,597.3,501.5,610))
draw(p,80.2,607.4,'metall + tuz (o‘rin olish), metall + metallmas (bevosita birikish) va murakkab moddalar',11,width=501.1-80.2)
o.save('../../Kimyo_5-qism_oksidlanish_v16.pdf',garbage=3,deflate=True)
