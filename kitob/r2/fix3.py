import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs
d=pymupdf.open("r2/s2.pdf")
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
# ---- p21: salt types summary ----
p=d[20]
e=table_card(p,57,552,556,"Tuz turlari — xulosa jadvali",None,["Tuz turi","Tarkibi","Misol","Nomlanishi"],[1.0,2.1,1.6,2.4],
 [("O‘rta","metall + kislota qoldig‘i","NaCl","metall nomi + qoldiq nomi (natriy xlorid)"),
  ("Nordon","metall + H + kislota qoldig‘i","NaHCO3","gidro-/digidro- (natriy gidrokarbonat)"),
  ("Asosli","metall + OH + kislota qoldig‘i","CuOHCl","gidrokso- (mis(II) gidroksoxlorid)"),
  ("Qo‘sh","ikki metall + bitta kislota qoldig‘i","KAl(SO4)2","ikkala metall nomi (kaliy-alyuminiy sulfat)"),
  ("Aralash","bitta metall + ikki kislota qoldig‘i","Ca(OCl)Cl","ikkala qoldiq nomi (kalsiy gipoxlorit-xlorid)")])
print("p21 ends",e)
# ---- p33: ammonium salts ----
p=d[32]
e=grid_card(p,42,538,386,"Ammoniy tuzlarining umumiy xossalari",14,
 [("Suvda eruvchanligi","Deyarli barchasi suvda yaxshi eriydi va kuchli elektrolit sifatida ajraladi: NH4Cl → NH4⁺ + Cl⁻."),
  ("Gidroliz","Kuchli kislotalar bilan hosil qilgan tuzlarning eritmasi kislotali (NH4⁺ + H2O ⇄ NH3·H2O + H⁺), lakmus qizaradi."),
  ("Ammoniy ionini aniqlash","Ishqor bilan qizdirilganda NH3 ajraladi: NH4Cl + NaOH → NaCl + NH3↑ + H2O. Hidi va nam lakmusning ko‘karishi bilan bilinadi."),
  ("Mineral o‘g‘itlar","NH4NO3 (ammiakli selitra), (NH4)2SO4, NH4H2PO4 (ammofos) va (NH4)2HPO4 (diammofos) azotli o‘g‘it sifatida ishlatiladi.")],
 intro="Ammoniy tuzlari tarkibida NH4⁺ kationi bo‘lib, ular metall tuzlariga o‘xshaydi. Qizdirilganda parchalanishi 5.7-§ da berilgan.")
YT=["Eslab qoling: NH4OH — ammiakning suvdagi eritmasi (ammiak suvi). U beqaror, qizdirilganda NH3 ajraladi:  NH4OH → NH3↑ + H2O.","Kislotalar bilan reaksiyada ammiak : kislota nisbati tuz turini belgilaydi — 1 : 1 da nordon tuz, 2 : 1 da o‘rta tuz hosil bo‘ladi."]
ls=[l for t in YT for l in wrap(t,10,X1w-24)] if False else None
X0w,X1w=42,538
lines=[wrap(t,10,X1w-X0w-40) for t in YT]; n=sum(len(l) for l in lines); H=n*12.4+(len(YT)-1)*4+16
rect(p,(X0w,e+10,X1w,e+10+H),fill=YEL,rad=0.06)
yy=e+10+14
for l in lines:
    sh=p.new_shape(); sh.draw_polyline([(X0w+10,yy-7.6),(X0w+10,yy-0.6),(X0w+16,yy-4.1)]); sh.finish(color=T2,fill=T2,width=0.3,closePath=True); sh.commit()
    for k,ln in enumerate(l): RT(p,X0w+22,yy+k*12.4,rs.runs_of(ln),10)
    yy+=len(l)*12.4+4
e=e+10+H
print("p33 ends",e)
# ---- p39: crystallohydrate naming ----
p=d[38]
e=table_card(p,57,552,542,"Kristallogidratlarning nomlanishi",3,["Formula","Nomi","Trivial nomi"],[1.3,3.0,1.1],
 [("CuSO4·5H2O","mis(II) sulfat pentagidrat","mis kuporosi"),
  ("CaSO4·2H2O","kalsiy sulfat digidrat","gips"),
  ("Na2SO4·10H2O","natriy sulfat dekagidrat","Glauber tuzi"),
  ("MgSO4·7H2O","magniy sulfat geptagidrat","achchiq tuz")],
 note="Qoida: tuz nomi + yunoncha son (mono-1, di-2, tri-3, tetra-4, penta-5, geksa-6, gepta-7, okta-8, nona-9, deka-10) + «gidrat». M(kristallogidrat) = M(tuz) + n · 18.")
print("p39 ends",e)
# ---- p43: thermal decomposition summary (banner of 5.8 moves down) ----
src=pymupdf.open("r2/s2.pdf")
p=d[42]
BR=pymupdf.Rect(50,415,560,504)
p.add_redact_annot(BR); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
e=table_card(p,57,552,368,"Termik parchalanish — xulosa jadvali",11,["Modda","Qizdirilganda hosil bo‘ladi","Misol"],[1.5,2.0,2.4],
 [("Erimaydigan gidroksid","oksid + H2O","Mg(OH)2 → MgO + H2O"),
  ("Karbonat (Na, K, Rb, Cs dan tashqari)","oksid + CO2","CaCO3 → CaO + CO2"),
  ("Gidrokarbonat","karbonat + CO2 + H2O","2NaHCO3 → Na2CO3 + CO2 + H2O"),
  ("Nitrat","faollikka qarab: nitrit + O2, oksid + NO2 + O2 yoki metall + NO2 + O2","2NaNO3 → 2NaNO2 + O2"),
  ("Xlorat","xlorid + O2 (katalizator bilan)","2KClO3 → 2KCl + 3O2"),
  ("Kristallogidrat","suvsiz tuz + H2O","CuSO4·5H2O → CuSO4 + 5H2O"),
  ("Ammoniy tuzi","NH3 + kislota yoki N2 / N2O","NH4Cl → NH3 + HCl")])
by=e+14
p.show_pdf_page(pymupdf.Rect(50,by,560,by+89),src,42,clip=BR)
print("p43 ends",by+89)
# ---- p26: note ----
p=d[25]
YT=["Eslab qoling: Na, K, Ca kabi eng faol metallar tuz eritmasidan metallni siqib chiqarmaydi — ular avval suv bilan reaksiyaga kirishadi: 2Na + 2H2O → 2NaOH + H2↑.","Siqib chiqarish reaksiyasi tuzning suvdagi eritmasida boradi: Fe + CuSO4 → FeSO4 + Cu. Reaksiya uchun tuz suvda eruvchan bo‘lishi kerak."]
X0w,X1w=42,538
lines=[wrap(t,10,X1w-X0w-40) for t in YT]; n=sum(len(l) for l in lines); H=n*12.4+(len(YT)-1)*4+16
y=654
rect(p,(X0w,y,X1w,y+H),fill=YEL,rad=0.06)
yy=y+14
for l in lines:
    sh=p.new_shape(); sh.draw_polyline([(X0w+10,yy-7.6),(X0w+10,yy-0.6),(X0w+16,yy-4.1)]); sh.finish(color=T2,fill=T2,width=0.3,closePath=True); sh.commit()
    for k,ln in enumerate(l): RT(p,X0w+22,yy+k*12.4,rs.runs_of(ln),10)
    yy+=len(l)*12.4+4
print("p26 ends",y+H)
d.save("r2/s3.pdf",garbage=4,deflate=True,clean=True)
for q in (21,26,33,39,43): d[q-1].get_pixmap(dpi=70).save(f"/tmp/claude-0/r2f_{q}.png")
