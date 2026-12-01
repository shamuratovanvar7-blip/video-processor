# ---- oxide uses in the "acid uses" card style (p17 of part 2) ----
import reaction_style as rs
MAR=(0.5,0,0.125); NAVY2=(0.0784,0.1255,0.4157)
def RT(p,x,y,runs,size,col):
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
OXD=[
 ("Karbonat angidrid","CO2","Karbonat angidrid",["kislotali oksid","gaz"],[("Gazlangan ichimlik","Gazlangan ichimliklar ishlab chiqarishda."),("Yong‘in o‘chirgich","Yong‘in o‘chirgichlarda."),("Issiqxona","Issiqxonalarda o‘simliklarning fotosintezini kuchaytirishda."),("Quruq muz","Quruq muz (CO2) sifatida mahsulotlarni sovitish va saqlashda."),("Kimyo sanoati","Kimyo sanoatida turli moddalar olishda (karbonatlar, mochevina va b.).")]),
 ("Kalsiy oksid (ohak)","CaO","Kalsiy oksid (ohak)",["asosli oksid","qattiq"],[("Sement","Sement va qurilish materiallari ishlab chiqarishda."),("Ohak qorishmasi","Ohak qorishmasi tayyorlashda."),("Metallurgiya","Metallurgiyada flyus sifatida."),("Tuproqni ohaklash","Tuproqning ortiqcha kislotaliligini kamaytirishda (qishloq xo‘jaligida)."),("Suvni tozalash","Suvni tozalash jarayonlarida.")]),
 ("Kremniy(IV) oksid","SiO2","Kremniy(IV) oksid",["kislotali oksid","qattiq"],[("Shisha","Shisha ishlab chiqarishda."),("Sement va keramika","Sement va keramika ishlab chiqarishda."),("Chinni va sopol","Chinni va sopol buyumlar tayyorlashda."),("Kvars","Kvars va optik materiallar olishda."),("Kremniy olish","Kremniy (Si) olish uchun xomashyo sifatida.")]),
 ("Oltingugurt (VI) oksid","SO3","Oltingugurt (VI) oksid",["kislotali oksid","H2SO4 angidridi"],[("Sulfat kislota","H2SO4 (sulfat kislota) ishlab chiqarishda."),("Sulfatlar","Sulfatlar va boshqa kimyoviy moddalar olishda (mis sulfat)."),("Neft-kimyo","Neft-kimyo sanoatida sulfonatlash jarayonlarida."),("Yuvish vositalari","Ayrim yuvish vositalari va organik moddalar ishlab chiqarishda.")]),
 ("Azot(IV) oksid","NO2","Azot(IV) oksid",["zaharli gaz"],[("Nitrat kislota","HNO3 (nitrat kislota) ishlab chiqarishda."),("Nitratlar","Nitratlar (o‘g‘itlar) olishda."),("Kimyo sanoati","Kimyo sanoatida oksidlovchi va oraliq modda sifatida."),("Atmosfera","Atmosfera ifloslanishining muhim tarkibiy qismlaridan biri (zaharli gaz).")]),
]
def oxide_row(p,y,n,item):
    title,formula,name,chips,uses=item
    CW=167; BS=9.9; lines=[wrap(t,BS,CW-16) for _,t in uses]
    nrows=(len(uses)+1)//2
    rh=[]
    for r in range(nrows):
        ls=[lines[i] for i in (2*r,2*r+1) if i<len(lines)]
        rh.append(12.5+max(len(l) for l in ls)*11.8+9)
    H=30+sum(rh)+(nrows-1)*5+7
    frame(p,(43,y,538,y+H),fill=None,rad=0.04)
    sh=p.new_shape(); sh.draw_circle((63.5,y+16),10.5); sh.finish(color=None,fill=MAR); sh.commit()
    w=RW([(str(n),"n")],12); RT(p,63.5-w/2,y+20.2,[(str(n),"n")],12,(1,1,1))
    hw=RW([(title,"n")],12.5)+24
    sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(76,y+6,76+hw,y+26),radius=0.5); sh.finish(color=None,fill=YEL); sh.commit()
    RT(p,88,y+20.2,[(title,"n")],12.5,(0,0,0))
    bx0,bx1=53,181; by0,by1=y+31,y+H-7
    frame(p,(bx0,by0,bx1,by1),fill=None,w=0.75,rad=0.06)
    fw=RW(rs.runs_of(formula),15); RT(p,(bx0+bx1)/2-fw/2,by0+24,rs.runs_of(formula),15,NAVY2)
    nw=RW([(name,"n")],11); RT(p,(bx0+bx1)/2-nw/2,by0+41,[(name,"n")],11,NAVY2)
    cy=by0+50
    for c in chips:
        cwid=RW(rs.runs_of(c),10)+16
        sh=p.new_shape(); sh.draw_rect(pymupdf.Rect((bx0+bx1)/2-cwid/2,cy,(bx0+bx1)/2+cwid/2,cy+17),radius=0.5); sh.finish(color=T2,fill=(1,1,1),width=0.6,dashes="[2 1.6] 0"); sh.commit()
        RT(p,(bx0+bx1)/2-(cwid-16)/2,cy+12,rs.runs_of(c),10,(0,0,0)); cy+=21
    for i,((hd,_),ls) in enumerate(zip(uses,lines)):
        r=i//2; cx=188 if i%2==0 else 361
        cyy=y+30+sum(rh[:r])+r*5
        frame(p,(cx,cyy,cx+CW,cyy+rh[r]),fill=None,w=0.75,rad=0.08)
        RT(p,cx+8,cyy+13,[(hd,"n")],11,(0,0,0))
        for k,l in enumerate(ls): RT(p,cx+8,cyy+25.5+k*11.8,rs.runs_of(l),BS,(0,0,0))
    return y+H
# ---- page 78 ----
p=d[77]; erase(p,(84,318,320,337)); erase(p,(58,342,548,373))
text(p,87.5,334.0,"Ba’zi muhim oksidlarning ishlatilishi",14.5,NAVY)
RT(p,66,356,[("Oksidlar sanoat, kundalik hayot, tibbiyot va qishloq xo‘jaligida keng qo‘llaniladi.","n")],10.5,(0,0,0))
y=oxide_row(p,366,1,OXD[0]); y=oxide_row(p,y+8,2,OXD[1])
print("p78 ends",y)
# ---- page 79 ----
p=d[78]; rs.clear_body(p)
y=84
for k,it in enumerate(OXD[2:],3): y=oxide_row(p,y,k,it)+34
print("p79 ends",y)
