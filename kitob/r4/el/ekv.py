# Elektroliz: "Ko'p qatnashadigan moddalar ekvivalenti" jadvali ekv bo'yicha guruhlab qayta chiziladi
import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
import fitz
from lsp import _words,rs
R=fitz.Rect;BLK=(0,0,0)
def draw(p,y,mk,sz,center,col=BLK,ls=0):
    cv=rs.Canvas(p);words=_words(mk,col);sp=cv.width([(' ','n')],sz)+ls
    ws=[[(c,cv.width([(c[0],c[1])],sz,c[2])+ls) for c in w] for w in words];wl=[sum(a for _,a in w) for w in ws]
    tot=sum(wl)+sp*(len(ws)-1);x=center-tot/2
    for w,ww in zip(ws,wl):
        xx=x
        for c,a in w: cv.text(xx,y,[(c[0],c[1])],sz,c[3],c[2]);xx+=a
        x+=ww+sp
    cv.flush();return tot
src,dst=sys.argv[1],sys.argv[2]
d=fitz.open(src);p=d[16]
X=[54.8,207.0,350.0,398.0,541.5];T=313.8;HH=22.5;H=None;B=602.6
G=[(1,[('Ag, AgNO_{3}','Ag^{+}+ē^{−}→Ag'),('Na, NaCl, NaOH','Na^{+}+ē^{−}→Na'),('K, KCl, KOH','K^{+}+ē^{−}→K'),('HCl','H^{+}+ē^{−}→½H_{2}')]),
   (2,[('H_{2}','2H^{+}+2ē^{−}→H_{2}'),('Cl_{2}','2Cl^{−}−2ē^{−}→Cl_{2}'),('Cu, CuSO_{4}, Cu(NO_{3})_{2}, CuCl_{2}','Cu^{2+}+2ē^{−}→Cu'),
       ('Zn, ZnSO_{4}, ZnCl_{2}','Zn^{2+}+2ē^{−}→Zn'),('H_{2}O','H_{2}O → H_{2}↑ + ½O_{2}↑')]),
   (3,[('Fe, FeCl_{3}','Fe^{3+}+3ē^{−}→Fe'),('Al, AlCl_{3}','Al^{3+}+3ē^{−}→Al'),('Au, AuCl_{3}','Au^{3+}+3ē^{−}→Au')]),
   (4,[('O_{2}','2H_{2}O−4ē^{−}→O_{2}+4H^{+}')])]
N=sum(len(r) for _,r in G);assert sum(len(r) for _,r in G)==N
H=(602.6-T-HH)/N;BL=H/2+3.4
area=R(54.0,T-0.6,542.3,B+0.4)
p.add_redact_annot(area,fill=False);p.apply_redactions(images=0,graphics=1)
HD=(0.7098,0.9176,0.9020);TINT=(0.9294,0.9843,0.9804);LC=(0,0.8,1)
sh=p.new_shape();sh.draw_rect(area);sh.finish(color=None,fill=(1,1,1));sh.commit()
sh=p.new_shape();sh.draw_rect(R(X[0],T,X[-1],T+HH));sh.finish(color=None,fill=HD);sh.commit()
y=T+HH;spans=[]
for k,(e,rows) in enumerate(G):
    y0=y;y+=H*len(rows);spans.append((e,rows,y0))
    if k%2: sh=p.new_shape();sh.draw_rect(R(X[0],y0,X[-1],y));sh.finish(color=None,fill=TINT);sh.commit()
sh=p.new_shape();dash='[2.25 1.8] 0'
def L(a,b): sh.draw_line(a,b)
for x in X: L((x,T),(x,B))
L((X[0],T),(X[-1],T));L((X[0],T+HH),(X[-1],T+HH))
for e,rows,y0 in spans:
    for i in range(1,len(rows)): L((X[0],y0+H*i),(X[2],y0+H*i))
    L((X[0],y0+H*len(rows)),(X[-1],y0+H*len(rows)))
sh.finish(color=LC,width=0.75,dashes=dash);sh.commit()
c=[(X[i]+X[i+1])/2 for i in range(4)];SZ=9.8
for t,cx in zip(['Modda','Yarim reaksiya','n(ē^{−})','1 mol = ? ekv'],c): draw(p,T+14.3,t,SZ,cx,ls=0.6 if t!='n(ē^{−})' else 0)
for e,rows,y0 in spans:
    for i,(m,r) in enumerate(rows):
        draw(p,y0+H*i+BL,m,SZ,c[0]);draw(p,y0+H*i+BL,r,SZ,c[1])
    ym=y0+H*len(rows)/2+3.4
    draw(p,ym,str(e),SZ,c[2]);draw(p,ym,f'**1 mol = {e} ekv**',SZ,c[3],col=(0x0b/255,0x6e/255,0x68/255))
d.save(dst,garbage=3,deflate=True)
