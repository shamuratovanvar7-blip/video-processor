import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs
d=pymupdf.open("r2/q5_h3.pdf")
CY=(0,0.8,1); YEL=(1,1,0.4); MAR=(0.5,0,0.125); HD=(0.7098,0.9176,0.9020); T2=(0.0745,0.7333,0.6863); BLUE=(0,0,0.9)
def rect(p,r,fill=None,line=None,w=0.75,dash=False,rad=None):
    sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(*r),radius=rad)
    sh.finish(color=line,fill=fill,width=w,dashes="[2.25 1.8] 0" if dash else None,closePath=True); sh.commit()
def hline(p,x0,x1,y):
    sh=p.new_shape(); sh.draw_line((x0,y),(x1,y)); sh.finish(color=CY,width=0.6,dashes="[2.25 1.8] 0"); sh.commit()
def vline(p,x,y0,y1):
    sh=p.new_shape(); sh.draw_line((x,y0),(x,y1)); sh.finish(color=CY,width=0.6,dashes="[2.25 1.8] 0"); sh.commit()
def RT(p,x,y,runs,size,col=(0,0,0)):
    cv=rs.Canvas(p); e=cv.text(x,y,runs,size,col); cv.flush(); return e
def RW(runs,size): return rs.Canvas(None).width(runs,size)
def wrap(txt,size,maxw):
    words=txt.split(" "); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if RW(rs.runs_of(t),size)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
def header(p,X0,top,title,num):
    if num:
        sh=p.new_shape(); sh.draw_circle((X0+20.5,top+16),10.5); sh.finish(color=None,fill=MAR); sh.commit()
        w=RW([(str(num),"n")],12); RT(p,X0+20.5-w/2,top+20.2,[(str(num),"n")],12,(1,1,1)); px=X0+33
    else: px=X0+10
    hw=RW([(title,"n")],12.5)+24
    rect(p,(px,top+6,px+hw,top+26),fill=YEL,rad=0.5); RT(p,px+12,top+20.2,[(title,"n")],12.5)
def table_card(p,X0,X1,top,title,num,heads,colw,rows,fs=9.6,note=None):
    # row heights from wrapped text
    tot=sum(colw); sc=(X1-X0-20)/tot; cw=[c*sc for c in colw]
    xs=[X0+10]; 
    for c in cw: xs.append(xs[-1]+c)
    lines=[[wrap(c,fs,cw[j]-10) for j,c in enumerate(r)] for r in rows]
    rh=[max(len(l) for l in ls)*11.2+9 for ls in lines]
    nl=0
    if note: nl=len(wrap(note,fs,X1-X0-24))
    H=32+18+sum(rh)+8+(nl*11.2+6 if note else 0)+4
    rect(p,(X0,top,X1,top+H),line=CY,dash=True,rad=0.04)
    header(p,X0,top,title,num)
    y=top+32
    rect(p,(xs[0],y,xs[-1],y+18),fill=HD)
    for j,h in enumerate(heads):
        w=RW(rs.runs_of(h),fs+0.4); RT(p,(xs[j]+xs[j+1])/2-w/2,y+12.5,rs.runs_of(h),fs+0.4)
    y+=18
    for i,ls in enumerate(lines):
        hline(p,xs[0],xs[-1],y)
        for j,cl in enumerate(ls):
            for k,l in enumerate(cl):
                col=(0,0,0)
                if j==0: w=RW(rs.runs_of(l),fs); RT(p,(xs[j]+xs[j+1])/2-w/2,y+11+k*11.2,rs.runs_of(l),fs,(0.0784,0.1255,0.4157))
                else: RT(p,xs[j]+5,y+11+k*11.2,rs.runs_of(l),fs,col)
        y+=rh[i]
    for xv in xs[1:-1]: vline(p,xv,top+32+18,y)
    rect(p,(xs[0],top+32,xs[-1],y),line=CY,dash=True)
    if note:
        for k,l in enumerate(wrap(note,fs,X1-X0-24)): RT(p,X0+12,y+13+k*11.2,rs.runs_of(l),fs)
    return top+H
def grid_card(p,X0,X1,top,title,num,cards,BS=9.9,intro=None):
    CW=(X1-X0-20-6)/2; lines=[wrap(t,BS,CW-16) for _,t in cards]
    nrows=(len(cards)+1)//2; rh=[]
    for r in range(nrows):
        ls=[lines[i] for i in (2*r,2*r+1) if i<len(lines)]; rh.append(13+max(len(l) for l in ls)*11.8+9)
    il=wrap(intro,10,X1-X0-24) if intro else []
    H=32+len(il)*12+(4 if il else 0)+sum(rh)+(nrows-1)*5+8
    rect(p,(X0,top,X1,top+H),line=CY,dash=True,rad=0.04)
    header(p,X0,top,title,num)
    y0=top+32
    for k,l in enumerate(il): RT(p,X0+12,y0+9+k*12,rs.runs_of(l),10)
    y0+=len(il)*12+(4 if il else 0)
    for i,((hd,_),ls) in enumerate(zip(cards,lines)):
        r=i//2; cx=X0+10+(i%2)*(CW+6); cy=y0+sum(rh[:r])+r*5
        rect(p,(cx,cy,cx+CW,cy+rh[r]),line=CY,dash=True,rad=0.08)
        RT(p,cx+8,cy+13,[(hd,"n")],11)
        for k,l in enumerate(ls): RT(p,cx+8,cy+25.5+k*11.8,rs.runs_of(l),BS)
    return top+H

import re as _re
SUP=str.maketrans("0123456789+−","⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
_old_runs=rs.runs_of
def _fmt(t):
    t=t.replace("(2−)","²⁻").replace("(2+)","²⁺").replace("(3+)","³⁺")
    t=_re.sub(r"\b(Al|Cr|Fe)3\+",lambda m:m.group(1)+"³⁺",t)
    t=_re.sub(r"10−(\d)",lambda m:"10⁻"+m.group(1).translate(SUP),t)
    t=t.replace("10−pH","10^(−pH)")
    t=_re.sub(r"(?<=[A-Za-z0-9\]])\+(?=[\s,)]|$)","⁺",t)
    t=_re.sub(r"(?<=[A-Za-z0-9])−(?=[\s,)\]]|$)","⁻",t)
    return t
def _runs(s):
    s=_fmt(s); out=[]; prev=""
    for ch in s:
        sub=("0"<=ch<="9") and (prev.isalpha() or prev==")" or (out and out[-1][1]=="sub" and prev.isdigit() and "0"<=prev<="9"))
        st="sub" if sub else "n"
        if out and out[-1][1]==st: out[-1]=(out[-1][0]+ch,st)
        else: out.append((ch,st))
        prev=ch
    return out
rs.runs_of=_runs

def note(p,X0,X1,y,YT):
    lines=[wrap(t,10,X1-X0-40) for t in YT]; n=sum(len(l) for l in lines); H=n*12.4+(len(YT)-1)*4+16
    rect(p,(X0,y,X1,y+H),fill=YEL,rad=0.06); yy=y+14
    for l in lines:
        sh=p.new_shape(); sh.draw_polyline([(X0+10,yy-7.6),(X0+10,yy-0.6),(X0+16,yy-4.1)]); sh.finish(color=T2,fill=T2,width=0.3,closePath=True); sh.commit()
        for k,ln in enumerate(l): RT(p,X0+22,yy+k*12.4,rs.runs_of(ln),10)
        yy+=len(l)*12.4+4
    return y+H
# ---- p15: Ostvald ----
p=d[14]
e=grid_card(p,42,538,306,"Ostvald qonuni — xulosa",None,
 [("Formula","K = α²C / (1 − α). Kuchsiz elektrolitda α juda kichik, shuning uchun 1 − α ≈ 1 va K ≈ α²C."),
  ("Dissotsilanish darajasi","α = √(K / C): eritma qancha suyultirilsa, α shuncha ortadi."),
  ("Doimiy kattalik","K faqat elektrolit tabiati va haroratga bog‘liq; konsentratsiyaga bog‘liq emas."),
  ("Qo‘llanilishi","Kuchsiz kislota va asoslarda [H⁺] = √(K · C) topiladi, so‘ng pH hisoblanadi.")],
 intro="Ostvaldning suyultirish qonuni faqat kuchsiz elektrolitlar eritmalari uchun o‘rinli.")
print("p15",e)
# ---- p25: pH formulas ----
p=d[24]
e=table_card(p,42,538,478,"pH hisoblash — xulosa jadvali",None,["Kattalik","Formula","Misol"],[1.3,2.0,2.5],
 [("pH","pH = −lg[H+]","[H+] = 10−3 mol/L → pH = 3"),
  ("pOH","pOH = −lg[OH−]","[OH−] = 10−2 mol/L → pOH = 2"),
  ("Bog‘lanish","pH + pOH = 14 (25 °C)","pH = 3 → pOH = 11"),
  ("Konsentratsiya","[H+] = 10−pH","pH = 5 → [H+] = 10−5 mol/L"),
  ("Kuchli kislota","[H+] = C(kislota) · n(H+)","0,01 M HCl → pH = 2"),
  ("Kuchli asos","[OH−] = C(asos) · n(OH−)","0,001 M NaOH → pOH = 3, pH = 11")])
print("p25",e)
# ---- p38: gas evolution ----
p=d[37]
e=table_card(p,42,538,260,"Gaz hosil bo‘ladigan reaksiyalar — xulosa",None,["Gaz","Qaysi ionlar ta’sirlashadi","Qisqa ionli tenglama"],[0.9,2.0,2.4],
 [("CO2","CO3(2−) + H+ (karbonatlar + kislota)","CO3(2−) + 2H+ → H2O + CO2↑"),
  ("H2S","S(2−) + H+ (sulfidlar + kislota)","S(2−) + 2H+ → H2S↑"),
  ("SO2","SO3(2−) + H+ (sulfitlar + kislota)","SO3(2−) + 2H+ → H2O + SO2↑"),
  ("NH3","NH4+ + OH− (ammoniy tuzlari + ishqor, qizdirilganda)","NH4+ + OH− → NH3↑ + H2O"),
  ("H2","faol metall + kislota (ion almashinish emas, OQR)","Zn + 2H+ → Zn(2+) + H2↑")],note="Eslatma: H2CO3 va H2SO3 beqaror, shuning uchun ular suv va gazga ajraladi: H2CO3 → H2O + CO2↑.")
print("p38",e)
# ---- p59: gidroliz xulosa ----
p=d[58]
e=grid_card(p,42,538,392,"To‘liq gidroliz — xulosa",None,
 [("Qachon sodir bo‘ladi","Kuchsiz asos kationi (Al3+, Cr3+, Fe3+) kuchsiz kislota anioni (CO3(2−), S(2−), SO3(2−)) bilan uchrashganda."),
  ("Mahsulotlar","Asos cho‘kmasi (Al(OH)3↓, Cr(OH)3↓, Fe(OH)3↓) va kislota gazi (CO2↑, H2S↑, SO2↑)."),
  ("Shuning uchun","Al2S3, Cr2S3, Al2(CO3)3 suvli eritmada mavjud emas — ular suv bilan darhol parchalanadi."),
  ("Misol","Al2S3 + 6H2O → 2Al(OH)3↓ + 3H2S↑")],
 intro="Qaytmas (to‘liq) gidrolizda ikkala ion ham gidrolizga uchraydi, reaksiya oxirigacha boradi.")
print("p59",e)
d.save("r2/q5_c.pdf",garbage=4,deflate=True,clean=True)
for q in (15,25,38,59): d[q-1].get_pixmap(dpi=70).save(f"/tmp/claude-0/q5c_{q}.png")
