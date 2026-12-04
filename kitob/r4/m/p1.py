import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
import mlib, q_lib as Q
from q_lib import box,dashed,tri,NAVY,PUR,PILL,MAR,BLK,YEL
from lsp import lpara,lwidth
F='/home/user/video-processor/kitob/Kimyo_5-qism_pH-gidroliz_v1.pdf'
d=fitz.open(F)
B=lambda n:d[n-436]
def bgc(p,r):
    pix=p.get_pixmap(matrix=fitz.Matrix(2,2));return bg(pix,R(r))
def cover(p,r,c=None):
    c=c or bgc(p,r);sh=p.new_shape();sh.draw_rect(R(r));sh.finish(color=None,fill=c);sh.commit()
def ctext(p,cx,yb,t,size=10.99,col=NAVY,sp=0.75):
    lpara(p,cx-lwidth(t,size,sp)/2,yb,700,t,size,color=col,sp=sp)
def lines_of(p):
    raw=p.get_text('rawdict')['blocks']
    aps=[(c['c'],c['origin'][0],c['origin'][1]) for b in raw for l in b.get('lines',[]) for s in l['spans'] for c in s['chars'] if c['c'] in '’‘' and len(s['chars'])==1]
    out=[]
    for b in raw:
        for l in b.get('lines',[]):
            t=''
            for s in l['spans']:
                for c in s['chars']:
                    cc=c['c']
                    if cc==' ':
                        for a,ax,ay in aps:
                            if abs(ay-c['origin'][1])<1 and c['bbox'][0]-1<=ax<=c['bbox'][2]+1: cc=a
                    t+=cc
            out.append(t)
    return out
def repall(p,old,new,**kw):
    n=0
    while True:
        k=rep(p,old,new,**kw)
        if not k: return n
        n+=k
log=[]
# ---------- 1. global passes: apostrophes, mol/L ----------
for p in d:
    pn=p.number+436
    toks=set()
    for t in lines_of(p):
        for w in t.split(' '):
            if "'" in w and any(ch.isalpha() for ch in w): toks.add(w.strip('.,;:()«»'))
    for w in sorted(toks,key=len,reverse=True):
        n=repall(p,w,w.replace("'","‘"),yr=(50,840))
        log.append((pn,w,n))
    n=repall(p,"mol/L","mol/l")
    if n: log.append((pn,'mol/L',n))
# header pill (chapter 18): cover both text layers, redraw the 12.5 layer
for pn in range(436,446):
    p=B(pn);xs=[];keep=None
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            for sp_ in l['spans']:
                t=''.join(c['c'] for c in sp_['chars'])
                if sp_['origin'][1]<45 and "ko'rsatkichi" in t:
                    k=t.index("ko'rsatkichi");cs=sp_['chars'][k:k+12]
                    xs+=[cs[0]['bbox'][0],cs[-1]['bbox'][2]]
                    if abs(sp_['size']-12.5)<0.01: keep=cs
    cover(p,R(min(xs)-0.3,29.0,max(xs)+0.8,42.6),YEL)
    for c in keep:
        g='‘' if c['c']=="'" else c['c']
        tw=fitz.TextWriter(p.rect,color=(0,0,0));tw.append(c['origin'],g,font=mlib._fnt(g,False),fontsize=12.5);tw.write_text(p)
# ---------- 2. heading renumber ----------
log.append(('443h',rep(B(443),"18.5-§","18.4-§",centered=True)))
log.append(('444h',rep(B(444),"18.6-§","18.5-§",centered=True)))
# 444 fenolftalein
log.append(('444f',rep(B(444),"pushti","malina (pushti)",centered=True,yr=(680,692))))
# 450
log.append(('450',rep(B(450),"Karbonat kuchli kislota bilan","Karbonat kislota bilan")))
# 461 Cr(OH)3
log.append(('461',rep(B(461),"ko‘kimtir-yashil","kulrang-yashil",centered=True)))
# 462 Fe(OH)2, FeCO3
log.append(('462a',rep(B(462),"kulrang-yashil","oq-yashil",centered=True,yr=(85,100))))
log.append(('462b',rep(B(462),"yashil cho‘kma","oq-yashil cho‘kma",yr=(118,130))))
# 463 CO2 row
log.append(('463',rep(B(463),"lakmus, metiloranj","lakmus",centered=True,yr=(740,750))))
# 467
log.append(('467a',rep(B(467),"barcha birikmalari va rux birikmalari","va ruxning ko‘pchilik birikmalari")))
log.append(('467b',rep(B(467),"kulrang-yashil","oq-yashil")))
# 469
log.append(('469',rep(B(469),"elementlash","chiqarish",centered=True)))
# 472 diagram bottom
log.append(('472',rep(B(472),"pH = 7","pH ≈ 7",centered=True,yr=(735,750))))
# 473
log.append(('473a',rep(B(473),", K2Cr2O7.",".")))
log.append(('473b',rep(B(473),"tadan ortiq)","va undan ko‘p)")))
# 475
log.append(('475',rep(B(475),"2 tadan ortiq)","2 va undan ko‘p)")))
# 477
p=B(477)
log.append(('477a',rep(p,"u tezlashadi","u kuchayadi")))
log.append(('477b',rep(p,"sekinlashadi.","susayadi.")))
log.append(('477c',rep(p,"Gidrolizni tezlashtiradi","Gidrolizni kuchaytiradi",centered=True)))
log.append(('477d',rep(p,"Gidrolizni sekinlashtiradi","Gidrolizni susaytiradi",centered=True)))
for x in log:
    if (len(x)==3 and x[2]!=1) or (len(x)==2 and x[1]!=1): print('CHECK',x)
# ---------- 3. cover + redraw ----------
# 441 NH4OH
p=B(441)
cover(p,R(148.5,328.6,432,348),(1,1,1))
box(p,R(150.4,330.4,430.1,346.1),(0.8118,0.8941,0.9686),PUR,rad=0.5,width=0.75)
ctext(p,290.35,340.6,"Misol: $NH4OH$, C = 0,1 mol/l, K_{b} = 1 · 10^{−5}")
cover(p,R(160,586.5,217,603.5))
ctext(p,188.25,597.8,"$NH4OH$")
# 464 H2S row: only lakmus
p=B(464)
cover(p,R(165,293,227,321))
ctext(p,195.7,310.2,"lakmus",col=BLK,sp=0.23)
# 467 white list + PbBr2 removal
p=B(467)
lpara(p,332.4,191.3,200,", $PbBr2$",10.99,color=NAVY,sp=0.75)
tmp=fitz.open();tmp.insert_pdf(d,from_page=467-436,to_page=467-436)
cover(p,R(362,286.5,472,319),(1,1,1))
p.show_pdf_page(R(363.7,286.5,418.7,309),tmp,0,clip=R(415.8,286.5,470.8,309))
t="oq-yashil";cover(p,R(484,720.5,520,736.5))
lpara(p,517.8-lwidth(t,10.99,0.6),732.0,100,t,10.99,color=Q.TEALB,sp=0.6)
# 476
p=B(476)
cover(p,R(170,517.2,440,531),None)
ctext(p,304.6,527.9,"masalan, $CH3COONH4$ da pH ≈ 7, $(NH4)2CO3$ da pH > 7.",10.99,col=BLK,sp=0.23)
# 475 chips
p=B(475)
cover(p,R(78,82,503,125),(1,1,1))
def chips(y,items):
    ws=[lwidth(t)+15 for t in items];tot=sum(ws)+7.5*(len(ws)-1);x=290.6-tot/2
    for t,w in zip(items,ws):
        box(p,R(x,y,x+w,y+15.8),(1,1,1),PUR,rad=0.45,width=0.75)
        lpara(p,x+7.5,y+10.15,300,t,10.99,color=NAVY,sp=0.75);x+=w+7.5
chips(85.1,["$Na2CO3$","$K2S$","$Li2SO3$","$K2SiO3$","$CH3COONa$","$KCN$"])
chips(106.9,["$K3PO4$","$NaNO2$","$HCOOK$"])
# 477 card head + cells
p=B(477);X0=43.1
cover(p,R(64.5,333,436,354.5),(1,1,1))
t="Gidrolizni kuchaytiruvchi va susaytiruvchi omillar";w=lwidth(t,12.5)
box(p,R(X0+22,333.8,X0+44+w,353.2),YEL,rad=0.5)
sh=p.new_shape();sh.draw_circle(P(63.75,343.45),10.65);sh.finish(color=None,fill=MAR);sh.commit()
lpara(p,63.75-lwidth("1",10.99,0)/2,346.45,50,"1",10.99,color=(1,1,1),sp=0)
lpara(p,X0+36,348.0,500,t,12.5,color=BLK)
cover(p,R(195,504.5,330,518.6))
ctext(p,263.4,515.35,"$AlCl3$ eritmasiga ishqor)",10.99,col=BLK,sp=0.23)
cover(p,R(376,491,512,518.6))
ctext(p,443.8,501.85,"qo‘shish (masalan, $AlCl3$",10.99,col=BLK,sp=0.23)
ctext(p,443.8,515.35,"eritmasiga kislota)",10.99,col=BLK,sp=0.23)
# ---------- 4. 459: heading + new card 3 ----------
p=B(459)
cover(p,R(50,147,531,219),PILL)
def hw(t,sp): return lwidth(t,30,sp)
sp=0;t0="20.1-§ Alanga rangi va"
for k in range(60):
    if hw(t0,k*0.05)>339.6: break
sp=k*0.05
for t,yb in [("20.1-§ Sifat reaksiya va",175.0),("alanga rangi",208.0)]:
    lpara(p,290.4-hw(t,sp)/2,yb,700,t,30,color=BLK,sp=sp)
cover(p,R(40,643,541,782),(1,1,1))
X0,X1=43.1,538.1;y0=646
dashed(p,R(X0,y0,X1,780))
tl="Alanga sinovini o‘tkazish";w=lwidth(tl,12.5)
box(p,R(X0+22,y0+8,X0+44+w,y0+27.5),YEL,rad=0.5)
sh=p.new_shape();sh.draw_circle(P(X0+20.75,y0+17.75),10.65);sh.finish(color=None,fill=MAR);sh.commit()
lpara(p,X0+20.75-lwidth("3",10.99,0)/2,y0+20.75,50,"3",10.99,color=(1,1,1),sp=0)
lpara(p,X0+36,y0+22.3,500,tl,12.5,color=BLK)
y=y0+44
for s in ["Platina (yoki nixrom) sim konsentrlangan $HCl$ ga botirilib, alanga rangsiz bo‘lguncha qizdiriladi — sim tozalanadi.",
          "Toza sim tuz eritmasiga tekkizilib, gorelkaning rangsiz alangasiga kiritiladi; alanga rangi 2-kartadagi jadval bilan solishtiriladi.",
          "{r:**Muhim:**} Na^{+} ning kuchli sariq rangi K^{+} ning binafsha rangini to‘sib qo‘yadi — shuning uchun K^{+} {p:ko‘k kobalt shishasi} orqali kuzatiladi."]:
    tri(p,X0+12,y)
    y=lpara(p,X0+24,y,X1-X0-34,s,10.99,lead=14,color=BLK,sp=0.23)+1.5
print('459 card text ends',y)
# ---------- 5. 472: H3PO4, H2SO3 -> o'rta kuchli ----------
p=B(472)
def chiprow(y,items,cx=425.3):
    ws=[lwidth(t)+15 for t,c in items];tot=sum(ws)+7.5*(len(ws)-1);x=cx-tot/2
    for (t,c),w in zip(items,ws):
        box(p,R(x,y,x+w,y+15.7),(1,1,1),c,rad=0.45,width=0.75 if c==PUR else 1.0)
        lpara(p,x+7.5,y+10.1,300,t,10.99,color=NAVY,sp=0.75);x+=w+7.5
cover(p,R(312,124,539,193.5),(1,1,1))
t="Kuchli va {o:o‘rta kuchli} kislotalar";w=lwidth(t)
box(p,R(425.3-w/2-9,129,425.3+w/2+9,144),(0.8392,0.9529,0.9451),rad=0.35)
lpara(p,425.3-w/2,138.75,300,t,10.99,color=NAVY,sp=0.75)
chiprow(147.4,[("$HNO3$",PUR),("$H2SO4$",PUR),("$HCl$",PUR),("$HBr$",PUR)])
chiprow(169.1,[("$HI$",PUR),("$HClO4$",PUR),("$H3PO4$",Q.OR2),("$H2SO3$",Q.OR2)])
cover(p,R(312,228,539,269),(1,1,1))
chiprow(229.9,[("$HNO2$",PUR),("$HF$",PUR),("$H2CO3$",PUR),("$H2S$",PUR)])
chiprow(251.6,[("$HClO$",PUR),("$HClO2$",PUR)])
# 451 note, 475 text
p=B(451)
cover(p,R(76,720.8,532,749.5),YEL)
lpara(p,77.4,732.4,452,"$H3PO4$ (o‘rta kuchli) va $CH3COOH$ (kuchsiz) kislotalar ham ionlarga ajratilmasdan, molekula holida yoziladi.",10.99,lead=14.3,color=BLK,sp=0.23)
print('475k',rep(B(475),"uch asosli kuchsiz kislota","uch asosli o‘rta kuchli kislota"))
cover(B(438),R(537.4,178,541.8,335.5),(1,1,1));cover(B(438),R(66,176.5,542,180.6),(1,1,1))
print('468',rep(B(468),"chirigan tuxum","palag‘da tuxum",centered=True))
p=B(471);Q.COL['c']=(0x2b/255,0x72/255,0xc8/255)
cover(p,R(64,431,530,462),(1,1,1))
yy=lpara(p,66,442.5,462,"{p:Tuzlar gidrolizi} — tuzlarning dissotsilanishidan hosil bo‘lgan ionlarning suv molekulalari bilan ta’sirlashib, {c:kuchsiz elektrolit} hosil bo‘lishiga aytiladi.",10.99,lead=15,color=BLK,sp=0.23)
print('471 end',yy)
# ---------- 472 diagram: arrows + labels ----------
p=B(472);ORGt=(0xf2/255,0x8c/255,0x1e/255);REDt=(0xd6/255,0x28/255,0x28/255)
def spfit(t,size,width):
    k=0
    while lwidth(t,size,k*0.05)<width and k<80: k+=1
    return k*0.05
cover(p,R(243.6,595,364.6,602.7),(1,1,1))
cover(p,R(60,602.6,546,674.6),(1,1,1));cover(p,R(235,601.6,243.7,602.8),(1,1,1))
cover(p,R(150,674.5,172,678.6),(1,1,1));Q.line(p,(149,675.6),(173,675.6),(0.8784,0.5412,0.0),1.94)
cover(p,R(433,674.5,455,678.6),(1,1,1));Q.line(p,(432,675.6),(456,675.6),(0.1059,0.1451,0.3765),1.94)
for x0 in (223,364):
    pass
sp1=spfit("kation bo‘yicha",14.83,113.5)
for t,yb,col,cx in [("kation bo‘yicha",624,REDt,128.0),("gidroliz",639,REDt,128.0),("(pH < 7)",655,REDt,128.0),
                    ("anion bo‘yicha",624,NAVY,483.2),("gidroliz",639,NAVY,483.2),("(pH > 7)",655,NAVY,483.2)]:
    lpara(p,cx-lwidth(t,14.83,sp1)/2,yb,300,t,14.83,color=col,sp=sp1)
Q.arrow(p,(236,606),(372,671),col=NAVY,width=2.2,head=13,both=True)
Q.arrow(p,(372,606),(236,671),col=REDt,width=2.2,head=13,both=True)
cover(p,R(150,723.4,460,765),(1,1,1))
t="pH ≈ 7";lpara(p,304.6-lwidth(t,22.9,spfit("pH = 7",22.9,86.4))/2,741.4,400,t,22.9,color=ORGt,sp=spfit("pH = 7",22.9,86.4))
t="kation va anion bo‘yicha gidroliz";s2=spfit(t,14.83,243.1)
lpara(p,304.6-lwidth(t,14.83,s2)/2,758.0,400,t,14.83,color=ORGt,sp=s2)
def renum(p,old,new,yr=(0,900)):
    circ=[g['rect'] for g in p.get_drawings() if g.get('fill') and g['fill'][0]>0.4 and g['fill'][1]<0.1 and g['rect'].width<30]
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            for s_ in l['spans']:
                if s_['text'].strip()==str(old):
                    c=[r for r in circ if r.contains(P((s_['bbox'][0]+s_['bbox'][2])/2,(s_['bbox'][1]+s_['bbox'][3])/2))]
                    if not c or not (yr[0]<=s_['bbox'][1]<=yr[1]): continue
                    r=c[0];cx=(r.x0+r.x1)/2;cy=(r.y0+r.y1)/2
                    sh=p.new_shape();sh.draw_circle(P(cx,cy),10.65);sh.finish(color=None,fill=MAR);sh.commit()
                    lpara(p,cx-lwidth(str(new),10.99,0)/2,cy+3,50,str(new),10.99,color=(1,1,1),sp=0)
                    return
    print('renum miss',p.number,old)
print('477sub',rep(B(477),"omillar, birgalikdagi gidroliz","omillar",centered=True,yr=(250,320)));renum(B(477),3,2,(700,780));renum(B(477),2,1,(540,600))
renum(B(479),3,5,(255,275));renum(B(479),2,4,(78,98));renum(B(478),1,3,(576,600))
d.save('p1.pdf',garbage=3,deflate=True)
