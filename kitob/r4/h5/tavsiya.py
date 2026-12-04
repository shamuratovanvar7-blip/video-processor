import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
NAVY=(0x1b/255,0x25/255,0x60/255);PUR=(0x8b/255,0x1f/255,0xa9/255);BLK=(0,0,0)
PILL=(0.7098,0.9176,0.9020);YEL=(1,1,0.4);CY=(0,.8,1);MAR=(0.5,0,0.125)
doc=fitz.open()
SECT=[
("Albatta kerak (nazariy asos)",[
("Faol to‘qnashuvlar nazariyasi","Reaksiya bo‘lishi uchun zarrachalar yetarli energiya bilan va to‘g‘ri yo‘nalishda to‘qnashishi kerak. Barcha 6 omil aynan shu orqali tushuntiriladi, lekin bobda bu alohida berilmagan.","Rasm: to‘g‘ri yo‘nalishdagi to‘qnashuv → reaksiya bor; noto‘g‘ri yo‘nalish → reaksiya yo‘q."),
("Maksvell–Bolsman taqsimot grafigi","T₁ va T₂ uchun ikki egri chiziq, Eₐ chizig‘i va undan o‘ngdagi bo‘yalgan yuza. Temperatura 10 °C ga oshganda tezlik nega 2–4 marta ortishini aynan shu grafik ko‘rsatadi; hozir faqat «zarrachalar tezroq harakatlanadi» deyilgan.","Diagramma: energiya taqsimoti, faol molekulalar ulushi."),
("Energiya diagrammalari","Ekzotermik va endotermik reaksiyalar yonma-yon: Eₐ, ΔH va teskari reaksiyaning aktivlanish energiyasi. Hozir faqat katalizator diagrammasi bor; keyingi bob (muvozanat) uchun ham kerak.","Diagramma: ikki energiya profili."),
("Konsentratsiya–vaqt grafiklari","Bitta grafikda: oddiy sharoit, temperatura oshgan va katalizatorli holat. Egri qanchalik tik bo‘lsa, tezlik shuncha katta. Oniy tezlik urinma orqali ko‘rsatiladi.","Grafik: C(t) egri chiziqlari va urinma."),
("Umumiy xulosa jadvali","Bob oxirida 6 omil bo‘yicha jadval: omil, qanday ta’sir qiladi, sababi (to‘qnashuvlar soni yoki faol to‘qnashuvlar ulushi), formula, misol.","Jadval: 6 qator × 5 ustun."),
]),
("Sifatni oshiradi",[
("«Ko‘p uchraydigan xatolar» qutisi","Qattiq modda tezlik ifodasiga yozilmaydi; bosim faqat gazlarga ta’sir qiladi; katalizator muvozanatni siljitmaydi; temperatura pasayganda Vant-Goff qoidasidagi daraja manfiy bo‘ladi; vaqt va tezlik teskari bog‘langan.",None),
("Vant-Goff qoidasining chegarasi","Qoida taxminiy, taxminan 0–100 °C oralig‘ida ishlaydi. Fermentlar 40–50 °C dan yuqorida buziladi — tezlik keskin tushadi.","Grafik: ferment faolligi va temperatura."),
("Tezlikni tajribada o‘lchash","Ajralgan gaz hajmini yoki massa kamayishini o‘lchash, rang o‘zgarishini kuzatish; natriy tiosulfat va kislota reaksiyasida eritma loyqalanib, «X belgisi ko‘rinmay qolishi».","Rasm: laboratoriya qurilmalari."),
("Kataliz turlari","Gomogen va geterogen kataliz, fermentlar, ingibitorlar. Ingibitorga hayotiy misollar: oziq-ovqat konservantlari, korroziyaga qarshi moddalar.",None),
("Turli moddalar bo‘yicha tezlik qoidasi","Alohida qutida: v(A)/a = v(B)/b = v(C)/c. Hozir bu faqat N₂ + 3H₂ misolida ko‘rinadi.",None),
]),
("Masalalar bo‘limiga",[
("Yetishmayotgan masala turlari","Temperatura va konsentratsiya bir vaqtda o‘zgaradigan aralash masalalar; bosim o‘zgarishi bilan massalar ta’sir qonuni birga qo‘llanadigan masalalar; konsentratsiyalar jadvalidan o‘rtacha tezlikni topish; qoldiq konsentratsiyani topish («10 s dan keyin A dan qancha qoladi?»).",None),
("Mustaqil ishlash uchun test savollari","Har paragraf oxirida 3–5 ta, bob oxirida javoblari bilan — imtihon testlari uslubida.",None),
]),
]
def newpage():
    p=doc.new_page(width=595.3,height=841.9)
    p.draw_rect(R(0,24.8,595.3,45),color=None,fill=(0.0745,0.7333,0.6863))
    cv=rs.Canvas(p);cv.text(52,39,[("XIV bob · Kimyoviy reaksiya tezligi",'n')],11,(1,1,1));cv.flush()
    p.draw_rect(R(0,795.8,595.3,816),color=None,fill=(0.0745,0.7333,0.6863))
    cv=rs.Canvas(p);cv.text(52,809.5,[("NEOKIMYO · konspektni to‘ldirish rejasi",'n')],10,(1,1,1));cv.flush()
    return p
def lines(cv,text,size,width):
    out=[];cur=''
    for w in text.split(' '):
        t=(cur+' '+w).strip()
        if cv.width([(t,'n')],size)>width and cur: out.append(cur);cur=w
        else: cur=t
    if cur: out.append(cur)
    return out
p=newpage();y=70
cv=rs.Canvas(p)
t="Reaksiya tezligi bobini to‘ldirish rejasi";w=cv.width([(t,'n')],20)
p.draw_rect(R(297.6-w/2-22,y,297.6+w/2+22,y+34),color=None,fill=PILL,radius=(0.04,0.4))
cv.text(297.6-w/2,y+23.5,[(t,'n')],20,BLK)
t="Bobda nima yetishmayapti: ma’lumotlar, rasmlar, diagrammalar";w=cv.width([(t,'n')],11)
cv.text(297.6-w/2,y+50,[(t,'n')],11,(0.33,0.33,0.33));cv.flush();y+=68
n=0
for title,items in SECT:
    cv=rs.Canvas(p)
    if y>700: p=newpage();y=70;cv=rs.Canvas(p)
    w=cv.width([(title,'n')],13)
    p.draw_rect(R(52,y,52+w+24,y+21),color=None,fill=YEL,radius=(0.1,0.5));cv.text(64,y+15,[(title,'n')],13,BLK);cv.flush();y+=30
    for name,body,pic in items:
        n+=1;cv=rs.Canvas(p)
        bl=lines(cv,body,10.5,438);pl=lines(cv,pic,10,420) if pic else []
        h=22+len(bl)*14+(len(pl)*13+6 if pl else 0)+8
        if y+h>780: p=newpage();y=70;cv=rs.Canvas(p)
        sh=p.new_shape();sh.draw_rect(R(52,y,543,y+h),radius=0.03);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0");sh.commit()
        sh=p.new_shape();sh.draw_circle(P(70,y+13),9);sh.finish(color=None,fill=MAR);sh.commit()
        s=str(n);ww=cv.width([(s,'n')],10,True);cv.text(70-ww/2,y+16.6,[(s,'n')],10,(1,1,1),True)
        cv.text(86,y+17,[(name,'n')],11.5,PUR,True);yy=y+33
        for l in bl: cv.text(86,yy,[(l,'n')],10.5,BLK);yy+=14
        if pl:
            yy+=2
            for k,l in enumerate(pl): cv.text(98 if k else 86,yy,[(("▸ " if k==0 else "")+l,'n')],10,NAVY);yy+=13
        cv.flush();y+=h+8
    y+=6
cv=rs.Canvas(p)
if y>740: p=newpage();y=70;cv=rs.Canvas(p)
sh=p.new_shape();sh.draw_rect(R(52,y,543,y+40),radius=0.08);sh.finish(color=None,fill=(0.90,0.97,0.97));sh.commit()
for k,l in enumerate(lines(cv,"Tavsiya: avval 1–5-bandlar — ular bobning nazariy asosini to‘ldiradi. Barcha diagrammalar kitob uslubida, vektor ko‘rinishida chiziladi.",10.5,470)):
    cv.text(62,y+16+k*14,[(l,'n')],10.5,NAVY)
cv.flush()
doc.save("Kimyo_reaksiya_tezligi_toldirish_rejasi.pdf",garbage=4,deflate=True);print(len(doc))
