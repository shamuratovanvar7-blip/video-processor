import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
import mlib
from q_lib import para,tw,box,dashed,NAVY,PUR,RED,ORG,BLK
from lsp import lpara,lwidth
F='/home/user/video-processor/kitob/Kimyo_4-qism_eritmalar_v1.pdf'
d=fitz.open(F);SRC=fitz.open(F)
def bgc(p,r):
    pix=p.get_pixmap(matrix=fitz.Matrix(2,2));return bg(pix,R(r))
def cover(p,r,c=None):
    c=c or bgc(p,r);sh=p.new_shape();sh.draw_rect(R(r));sh.finish(color=None,fill=c);sh.commit()
def swap(p,r,txt,yb,size=10.99,col=NAVY,center=True,x=None):
    r=R(r);cover(p,R(r.x0-0.5,r.y0+0.5,r.x1+0.5,r.y1-0.3))
    w=lwidth(txt,size);xx=(r.x0+r.x1)/2-w/2 if center else (x if x is not None else r.x0)
    lpara(p,xx,yb,600,txt,size,color=col)
B=lambda n:n-383
# ---- 1: 417 istisno
p=d[B(417)]
cover(p,R(313,357.5,542,402))
lpara(p,315.3,369.8,226,"Shart: {p:Me_{1}} faollik qatorida {p:Me_{2}} dan chapda (faolroq) turishi kerak. {r:**Istisno:**} Li, K, Ba, Ca, Na eritmada {p:suv bilan} reaksiyaga kirishadi (H_{2} ajraladi) — metall cho‘kmaydi.",9.9,lead=11.4,sp=0.55)
# ---- 2: 391
p=d[B(391)]
cover(p,R(72,240.5,298,256))
t="Li, Na, K, Rb, Cs, Ca, Sr, Ba oksidlari →";lpara(p,184-lwidth(t,10.99,0.55)/2,252,300,t,10.99,sp=0.55)
lpara(p,333,690,198,"{r:*} $(CH3CO)2O$ — oksid emas, {p:kislota angidridi}; suv bilan kislota hosil qilgani uchun shu yerda berilgan.",9.6,lead=11.6,sp=0.5,align='c')
# ---- 3: 402
p=d[B(402)]
cover(p,R(55,516.5,546,547.5))
lpara(p,57.4,528,488,"Suyultirilgan eritmalarda hajmlar {p:taxminan} qo‘shiladi: {p:V ≈ V_{1} + V_{2}} (aniq hisobda V = m / ρ); mol miqdorlari esa {p:aniq} qo‘shiladi: {p:n = n_{1} + n_{2}}.",10.5,lead=14,color=BLK,sp=0.6)
# ---- 4: 389
p=d[B(389)]
cover(p,R(313.7,190.7,470,209),(1,1,1))
t="Molyar konsentratsiya (16.8-§)";w=lwidth(t,10.99)
box(p,R(314.2,191.2,314.2+w+16,208.5),(0.8392,0.9529,0.9451),rad=0.5)
lpara(p,322.3,201.75,400,t,10.99)
# ---- 5: 407
n=rep(d[B(407)],"250 ml suvda eritildi.","eritildi, V = 250 ml.");print('407',n)
# ---- 6: 393
p=d[B(393)]
swap(p,(367.7,705.9,433.2,719.6),"foizi (394-bet)",716.2)
swap(p,(463.6,705.9,529.0,719.6),"foizi (395-bet)",716.2)
# ---- 7: 414
p=d[B(414)]
for b in p.get_text('rawdict')['blocks']:
    for l in b.get('lines',[]):
        for s in l['spans']:
            t=''.join(c['c'] for c in s['chars'])
            if '2,5' in t and 720<s['bbox'][1]<745 and s['bbox'][0]>440:
                k=t.index('2,5');c0=s['chars'][k];c2=s['chars'][k+2]
                cover(p,R(c0['bbox'][0]-0.3,c0['bbox'][1]+1,c2['bbox'][2]+0.3,c2['bbox'][3]-1))
                lpara(p,c2['bbox'][2]-lwidth("2,2",s['size'],0.9),c0['origin'][1],50,"2,2",s['size'],color=col(s['color']),sp=0.9)
                print('414 ok',t)
# ---- 8: 398
p=d[B(398)]
def abox(r,txt):
    cover(p,R(r[0]-1,r[1]-1,r[2]+1,r[3]+1),(1,1,1))
    box(p,R(r[0],r[1],r[2],r[1]+19),(1,1,1),PUR,rad=0.3,width=0.9)
    lpara(p,(r[0]+r[2])/2-lwidth(txt,10.99)/2,r[1]+13.6,300,txt,10.99)
abox((61.1,433.9,199.1,467.6),"w($NaHSO3$) = 18,4 %")
abox((221.6,484.9,359.6,518.6),"w($NaHCO3$) = 12,2 %")
# misol 4: javobni yechim ostiga
cover(p,R(52,624,281,757),(1,1,1))
p.show_pdf_page(R(57,628,272,707),SRC,B(398),clip=R(57,628,272,707))
sh=p.new_shape();sh.draw_rect(R(55,627,274,712),radius=0.06);sh.finish(color=ORG,width=0.9);sh.commit()
yb=727
box(p,R(285,yb,545,yb+20),(1,1,1),PUR,rad=0.3,width=0.9)
t="w(NaCl) = 4,2 %;  w($Na2SO4$) = 5,1 %"
lpara(p,415-lwidth(t,10.99)/2,yb+14,300,t,10.99)
# ---- 9: apostrof
n=0
for i in range(len(d)):
    for o,nw in (("o'","o‘"),("g'","g‘")): n+=rep(d[i],o,nw)
print('apostrof',n)
d.save('e1.pdf',garbage=4,deflate=True)
