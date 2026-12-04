import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from q_lib import box,NAVY,PUR,PILL,MAR,BLK
from lsp import lpara,lwidth
F='/home/user/video-processor/kitob/Kimyo_5-qism_dissotsiatsiya_v1.pdf'
d=fitz.open(F)
def bgc(p,r):
    pix=p.get_pixmap(matrix=fitz.Matrix(2,2));return bg(pix,R(r))
def cover(p,r,c=None):
    c=c or bgc(p,r);sh=p.new_shape();sh.draw_rect(R(r));sh.finish(color=None,fill=c);sh.commit()
def ctext(p,cx,yb,t,size=10.99,col=NAVY,sp=0.75):
    lpara(p,cx-lwidth(t,size,sp)/2,yb,700,t,size,color=col,sp=sp)
def renum(p,old,new):
    circ=[g['rect'] for g in p.get_drawings() if g.get('fill') and g['fill'][0]>0.4 and g['fill'][1]<0.1 and g['rect'].width<30]
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                if s['text'].strip()==str(old):
                    c=[r for r in circ if r.contains(P((s['bbox'][0]+s['bbox'][2])/2,(s['bbox'][1]+s['bbox'][3])/2))]
                    if not c: continue
                    r=c[0];cx=(r.x0+r.x1)/2;cy=(r.y0+r.y1)/2
                    sh=p.new_shape();sh.draw_circle(P(cx,cy),10.65);sh.finish(color=None,fill=MAR);sh.commit()
                    lpara(p,cx-lwidth(str(new),10.99,0)/2,cy+3,50,str(new),10.99,color=(1,1,1),sp=0)
                    return
    print('renum miss',p.number,old)
B=lambda n:n-421
# 422
p=d[B(422)]
cover(p,R(218,706,548,739))
lpara(p,219.7,718.5,325,"{p:Kuchsiz} elektrolitlarda dissotsilanish {p:qaytar}: ionlar qayta birikadi ({p:assotsilanish}), muvozanat o‘rnatiladi. Kuchli elektrolitlar amalda qaytmas ajraladi.",10.99,lead=15,color=BLK,sp=0.23)
print('422',rep(p,"Dissotsiyatsiya","Dissotsilanish",centered=True),rep(p,"Assotsiyatsiya","Assotsilanish",centered=True))
# 423 cell
p=d[B(423)]
cover(p,R(56,294.5,284,315.5))
ctext(p,169.5,307.5,"Na^{+}, Ca^{2+}, Al^{3+} (metall); H^{+}, $NH4$^{+}, $H3O$^{+}")
# 424
p=d[B(424)]
cover(p,R(462,243.5,518.5,261))
ctext(p,490.1,255,"$NH4OH$")
cover(p,R(360,331,490,350),(1,1,1))
t="O‘rta kuchli va kuchsiz kislotalar";w=lwidth(t)
box(p,R(424.5-w/2-8,332.25,424.5+w/2+8,348.75),PILL,rad=0.5)
ctext(p,424.5,343.5,t)
for o,n in [(2,4),(3,5),(4,6),(5,7)]: renum(p,o,n)
# 425
p=d[B(425)];renum(p,6,2)
print('425',rep(p,"17.4","17.3"))
# 426
p=d[B(426)]
print('426',rep(p,"(o‘rta kuchsiz)","(o‘rta kuchli)",centered=True))
cover(p,R(189.6,479.6,199.9,491.6));ctext(p,194.9,489.0,"→",sp=0)
# 427 asos ta'rifi
p=d[B(427)]
cover(p,R(276,626,548,659))
lpara(p,277,639,268,"$OH$^{−} (gidroksid ioni), kation sifatida esa metall (yoki $NH4$^{+}) ionini hosil qiladigan moddalar.",10.99,lead=15,color=BLK,sp=0.23)
# 429 jadval: cho'kmalar
p=d[B(429)]
for (ya,yb),t in [((579,602),"$MgSO4$ → Mg^{2+} + $SO4$^{2−}")]:
    cover(p,R(312.5,ya+1.2,525.3,yb-1.2))
    ctext(p,418.85,(ya+yb)/2+3.6,t,10.99,col=BLK,sp=0.23)
# 429: cho'kma qatorlarini olib tashlash
tmp=fitz.open('pdf',d.tobytes())
sh=p.new_shape();sh.draw_rect(R(50,602.6,530,740));sh.finish(color=None,fill=(1,1,1));sh.commit()
p.show_pdf_page(R(50,602.6,530,669.6),tmp,B(429),clip=R(50,648.6,530,715.6))
sh=p.new_shape();sh.draw_rect(R(50,669.6,530,740));sh.finish(color=None,fill=(1,1,1));sh.commit()
# 433-435
p=d[B(433)];print("433h",rep(p,"17.5","17.4"));print("433",rep(p,"mol/L","mol/l"))
renum(p,4,3)
p=d[B(434)]
for o,n in [(1,4),(2,5),(3,6),(4,7)]: renum(p,o,n)
p=d[B(435)];print('435',rep(p,"mol/L","mol/l",centered=True));renum(p,5,8)
d.save('d1.pdf',garbage=3,deflate=True)
