import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
import fitz
from lsp import _words,rs
import q_lib as Q
R=fitz.Rect
Q.COL['c']=(0x13/255,0xbb/255,0xaf/255);Q.COL['h']=(0x55/255,)*3
BLK=(0,0,0);GRY=(0x55/255,)*3
d=fitz.open('v7img.pdf')
OPS={}
def lines(p):
    out=[]
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            if not l['spans']: continue
            out.append((fitz.Rect(l['bbox']),''.join(s['text'] for s in l['spans']),l['spans']))
    return out
def find(p,key):
    m=[x for x in lines(p) if key in x[1]]
    assert m,('notfound',key);return m[0]
def base(spans):
    s=max(spans,key=lambda s:s['size']);return s['origin'][1],s['size'],s['origin'][0]
def drawtext(p,x,y,markup,size,color=BLK,width=None,just=False,center=None,sp=0):
    cv=rs.Canvas(p);words=_words(markup,color)
    cw=lambda c:cv.width([(c[0],c[1])],size,c[2])
    wl=[sum(cw(c) for c in w)+sp*(len(w)-1) for w in words];space=cv.width([(' ','n')],size)+2*sp
    if just and width and len(words)>1: space=(width-sum(wl))/(len(words)-1)
    tot=sum(wl)+space*(len(words)-1)
    if center is not None: x=center-tot/2
    for w,ww in zip(words,wl):
        xx=x
        for c in w: cv.text(xx,y,[(c[0],c[1])],size,c[3],c[2]);xx+=cw(c)+sp
        x+=ww+space
    cv.flush();return tot
def oldmk(sp,by,sz):
    o=''
    for s in sp:
        if s['size']<sz*0.8: o+=('^{' if s['origin'][1]<by-0.5 else '_{')+s['text']+'}'
        else: o+=s['text']
    return o
def textw(p,markup,size,spc=0):
    cv=rs.Canvas(p);words=_words(markup,BLK);sp=cv.width([(' ','n')],size)
    return sum(sum(cv.width([(c[0],c[1])],size,c[2]) for c in w)+spc*(len(w)-1) for w in words)+(sp+2*spc)*(len(words)-1),words
def op(n,rect,fn): OPS.setdefault(n,[]).append((rect,fn))
def line(n,key,markup,mode='left',color=BLK,just_w=None,size=None):
    p=d[n-421];bb,t,sp=find(p,key);y,sz,x=base(sp);sz=size or sz
    rect=R(bb.x0-0.3,y-sz*0.85,bb.x1+0.5,y+sz*0.32)
    c=(bb.x0+bb.x1)/2
    om=oldmk(sp,y,sz);nw,ws=textw(p,om,sz);nch=sum(len(w) for w in ws)+len(ws)-1
    spc=(bb.width-nw)/max(nch,1)
    spc=spc if spc>0.35 else 0
    def fn(p):
        if mode=='center': drawtext(p,0,y,markup,sz,color,center=c,sp=spc);print('  sp',round(spc,2))
        elif mode=='just': drawtext(p,bb.x0,y,markup,sz,color,width=just_w or bb.width,just=True,sp=spc)
        else: drawtext(p,bb.x0,y,markup,sz,color,sp=spc)
        w,_=textw(p,markup,sz);print(n,key[:20],'old',round(bb.width),'new',round(w))
    op(n,rect,fn)
def para(n,rect,x0,x1,y0,lead,markup,size=10.3):
    def fn(p):
        cv=rs.Canvas(p);words=_words(markup,BLK);sp=cv.width([(' ','n')],size)
        cw=lambda c:cv.width([(c[0],c[1])],size,c[2])
        ls=[];cur=[];curw=0
        for w in words:
            a=sum(cw(c) for c in w)
            if cur and curw+sp+a>x1-x0: ls.append(cur);cur=[];curw=0
            curw+=(sp if cur else 0)+a;cur.append(w)
        ls.append(cur);y=y0
        for i,l in enumerate(ls):
            wl=[sum(cw(c) for c in w) for w in l]
            s=(x1-x0-sum(wl))/(len(l)-1) if i<len(ls)-1 and len(l)>1 else sp
            x=x0
            for w,ww in zip(l,wl):
                xx=x
                for c in w: cv.text(xx,y,[(c[0],c[1])],size,c[3],c[2]);xx+=cw(c)
                x+=ww+s
            y+=lead
        cv.flush();print(n,'para lines',len(ls))
    op(n,rect,fn)
def kill(n,key,ch):
    p=d[n-421];bb,t,sp=find(p,key)
    s=[s for s in sp if s['text']==ch][-1];op(n,R(s['bbox']),lambda p:None)
# ---------------- edits ----------------
line(520,"faqat kamayadi","qilinganda eritma (yoki suyuqlanma) massasi {c:kamayadi} (inert elektrodlarda).")
line(521,"(ko‘pincha O","Natijada katodda — metall atomi, anodda — metallmas molekulasi ($Cl2$ yoki $O2$) hosil",'just')
line(523,"faollik kamayadi","faollik kamayadi (metall qancha chapda bo‘lsa, shuncha faol va elektron berishga moyil) →",'center',GRY)
line(523,"olinadi: kislorodli","olinadi: kislorodli kislotalar — $H2SO4$, $H3PO4$, $HNO3$, HClO...; kislorodsiz kislotalar — HCl, HBr, HI,",'just')
kill(523,"2Hal","↑")
line(523,"sulfid-ioni","S^{2−} anion (sulfid-ion)",'center')
line(525,"Iodid","**Yodid ionlari oksidlanadi:**",'center',(0x13/255,)*3)
line(532,"tuz (konsentratsiyasi","— (tuz konsentratsiyasi ortadi)",'center')
line(532,"ishqor (MeOH)","ishqor — Me(OH)_{n}",'center')
line(532,"asos — Me(OH)","Me(OH)_{n}↓ (cho‘kma)",'center')
line(533,"Grafit arzon","Grafit arzon va keng tarqalgan (Al olishda grafit anod ajralgan $O2$ bilan asta-sekin yonib sarflanadi),",'just',just_w=538-69)
line(533,"metallni boshqa elektrodga","metall ionlarini to‘ldirib turish, anod metalini katodga ko‘chirish yoki buyumni qoplash uchun ishlatiladi.")
line(533,"chapdagi va o‘ngdagi","reaksiyasi sodir bo‘lishi mumkin (keyingi betdagi rasmlarni solishtiring).")
line(534,"2Cu + O","**$2CuSO4$ + $2H2O$ → 2Cu + $O2$↑ + $2H2SO4$**",'center',(0x0a/255,0x16/255,0x0b/255))
line(535,"kimyoviy cho‘kish","Cu eriydi, Ag ajraladi; Cu sirtida",'center')
line(535,"ham mumkin.","o‘rin olish reaksiyasi ham boradi.",'center',size=9.8)
line(538,"Faradey soni","{c:miqdorlariga} teng bo‘ladi (har birida 1 g-ekv). 96500 Kl/mol — {c:Faradey doimiysi} deyiladi va F bilan")
line(539,"t — minutda","t — daqiqada",'center')
line(539,"Kulondan Faradeyga","Kulondan faradeyga",'center')
line(540,"2H2O → 2H2","$H2O$ → $H2$↑ + ½$O2$↑",'center')
# 24.8: AgNO3 -> Hg(NO3)2
line(542,"II bosqich — faqat AgNO","II bosqich — faqat $Hg(NO3)2$",'center')
line(542,"Ag++ē−→Ag","Hg^{2+}+2ē^{−}→Hg",'center')
line(542,"AgNO3, CuSO4 hali","$Hg(NO3)2$, $CuSO4$ hali ishtirok",'center',GRY)
line(542,"AgNO3 tugamaguncha","$Hg(NO3)2$ tugamaguncha",'center')
line(542,"AgNO3 tugagach","$Hg(NO3)2$ tugagach boshlanadi",'center',GRY)
para(542,R(66,363,539,448.6),69.0,525.2,373.5,14.4,
 "$AuCl3$, $Hg(NO3)2$ va $CuSO4$ bitta eritmada bo‘lsa, eritmada Au^{3+}, Hg^{2+} va Cu^{2+} kationlari birga mavjud bo‘ladi. Ular BIR VAQTDA emas — {c:$AuCl3$ butunlay elektrolizga uchrab bo‘lmaguncha $Hg(NO3)2$ ham, $CuSO4$ ham umuman ishtirok etmaydi; $AuCl3$ tugagandan keyingina $Hg(NO3)2$ navbatga kiradi, u ham to‘liq tugamaguncha $CuSO4$ ishtirok etmaydi} — bu tartib Beketov qatorida eng passiv metalldan boshlanadi, chunki eng passiv metall kationi elektronni eng oson qabul qiladi:")
para(542,R(66,668,539,712),69.0,529.9,679.0,14.9,
 "Eritmada Cl^{−} ($AuCl3$ dan), $NO3$^{−} ($Hg(NO3)2$ dan) va $SO4$^{2−} ($CuSO4$ dan) anionlari bor. Cl^{−} — {c:kislorodsiz anion} bo‘lgani uchun birinchi bo‘lib u oksidlanadi; $NO3$^{−} va $SO4$^{2−} esa kislorodli anionlar bo‘lgani uchun umuman oksidlanmaydi:")
para(543,R(64,270.5,530,311.5),64.7,525.0,279.8,14.2,
 "Umumiy qoida: aralashmada nechta metall kationi bo‘lsa, ular Beketov qatoriga teskari tartibda (eng passivdan eng faolgacha) birma-bir ajraladi; anionlardan esa avval kislorodsiz anionlar, so‘ng suv oksidlanadi (kislorodli anionlar oksidlanmaydi).")
line(543,"faol anod yordamida","{c:Metallarni tozalash (rafinatsiya)} — eruvchan anod yordamida (24.5-§ dagi mis misoli).")
line(544,"Faol anodda","{c:Elektrod} — Inertmi yoki eruvchanmi? Eruvchan anodda elektrodning o‘zi eriydi.")
line(544,"aktiv — H","{c:Katod} — Metall faolligi: faol — $H2$; o‘rtacha faol — Me + $H2$; passiv — Me.")
line(544,"tenglamasini","KCl eritmasi va suyuqlanmasi elektrolizi reaksiya tenglamalarini yozing va tenglashtiring.")
line(544,"Ca(NO","$CaCl2$, KBr, NaOH, BaO, LiCl.")
for n,ops in OPS.items():
    p=d[n-421]
    for r,fn in ops: p.add_redact_annot(r,fill=False)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE)
    for r,fn in ops: fn(p)
d.save('v7fix.pdf',garbage=3,deflate=True)
