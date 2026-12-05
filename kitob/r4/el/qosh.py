# Elektroliz bobiga qo'shimcha paragraflar 24.10-24.15 (alohida fayl)
import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/el')
from qosh_lib import *
F=Flow()

# ======================= 24.10 =======================
F.heading('24.10-§ Elektrolizdan keyingi eritma')
def b1(p,y):
    y=bullet(p,y,'Eritma elektroliz qilinganda katodda ajralgan metall {c:cho‘kma} holida, elektrodlarda ajralgan {c:gazlar} esa havoga chiqib ketadi. Shuning uchun elektrolizdan keyin eritma massasi kamayadi:')
    y=boxes(p,y-4,[(None,[['m(eritma)',' = ','m_{0}',' − ','m(cho‘kma)',' − ','m(gazlar)']])],[LY])+10
    y=boxes(p,y,[('Eritmadan chiqib ketadi',['katodda ajralgan metall (Cu, Ag, Zn …)','H_{2}, O_{2}, Cl_{2} gazlari']),
                 ('Eritmada qoladi',['hosil bo‘lgan kislota yoki ishqor (H_{2}SO_{4}, HNO_{3}, NaOH, KOH)','sarflanmay qolgan tuz'])])+16
    y=bullet(p,y,'Qolgan eritmadagi moddaning massa ulushi yangi eritma massasiga nisbatan topiladi:')
    y=boxes(p,y-4,[(None,[['ω(X)',' = ',('m(X)','m(eritma)'),' · 100%']])],[LT])+14
    y=bullet(p,y,'{c:Eslatma:} eruvchan anodda anod moddasi eritmaga o‘tadi: m(eritma) = m_{0} + m(erigan anod) − m(katodda ajralgan). Masalan, CuSO_{4} eritmasi mis anod bilan elektroliz qilinsa, anoddan qancha mis erisa, katodda shuncha mis ajraladi va eritma massasi o‘zgarmaydi.')
    return y-6
F.card(1,'Asosiy formula',b1)

def steps(p,y,lines,x=TX+6):
    for k,l in enumerate(lines):
        if isinstance(l,list):
            y+=6;eq(p,y,[f'{k+1}) ']+l,x=x);y+=22
        elif eq_w([f'{k+1}) '+l])<IX1-x-14: eq(p,y,[f'{k+1}) '+l],x=x);y+=15
        else: y=para(p,y,f'{k+1}) '+l,x=x,lead=15)
    return y
def answer(p,y,s):
    w=Q.tw(s,SZ)+20;rbox(p,R(TX,y-2,TX+w,y+17),PILL,rad=8.5);para(p,y+11.6,s,x=TX+10);return y+17

def m1(p,y):
    y=bullet(p,y,'{c:Masala:} 200 g 16% li CuSO_{4} eritmasi inert elektrodlar bilan Cu^{2+} ionlari to‘liq ajralguncha elektroliz qilindi. Qolgan eritmadagi H_{2}SO_{4} ning massa ulushini toping.')+4
    y0=y;y+=16
    y=steps(p,y,['2CuSO_{4} + 2H_{2}O → 2Cu + O_{2}↑ + 2H_{2}SO_{4}  (katodda Cu, anodda O_{2})',
                 ['m(CuSO_{4}) = ',('200 · 16','100'),' = 32 g;   n(CuSO_{4}) = ',('32','160'),' = 0,2 mol'],
                 'n(Cu) = 0,2 mol → m(Cu) = 12,8 g;   n(O_{2}) = 0,1 mol → m(O_{2}) = 3,2 g',
                 'n(H_{2}SO_{4}) = 0,2 mol → m(H_{2}SO_{4}) = 0,2 · 98 = 19,6 g',
                 'm(eritma) = 200 − 12,8 − 3,2 = 184 g',
                 ['ω(H_{2}SO_{4}) = ',('19,6','184'),' · 100% = 10,65%']])
    rbox(p,R(IX0+4,y0,IX1-4,y-4),None,CY,rad=8,dash='[2.25 1.8] 0')
    return answer(p,y+4,'Javob: ω(H_{2}SO_{4}) = 10,65%')
F.card(2,'1-misol: tuz to‘liq sarflanganda',m1)

def m2(p,y):
    y=bullet(p,y,'{c:Masala:} 234 g 10% li NaCl eritmasi inert elektrodlar bilan NaCl to‘liq sarflanguncha elektroliz qilindi. Hosil bo‘lgan eritmadagi NaOH ning massa ulushini toping.')+4
    y0=y;y+=16
    y=steps(p,y,['2NaCl + 2H_{2}O → 2NaOH + H_{2}↑ + Cl_{2}↑  (katodda H_{2}, anodda Cl_{2})',
                 ['m(NaCl) = ',('234 · 10','100'),' = 23,4 g;   n(NaCl) = ',('23,4','58,5'),' = 0,4 mol'],
                 'n(NaOH) = 0,4 mol → m(NaOH) = 16 g',
                 'n(H_{2}) = n(Cl_{2}) = 0,2 mol → m(H_{2}) = 0,4 g;   m(Cl_{2}) = 14,2 g',
                 'm(eritma) = 234 − 0,4 − 14,2 = 219,4 g  (ikkala gaz ham chiqib ketadi)',
                 ['ω(NaOH) = ',('16','219,4'),' · 100% = 7,29%']])
    rbox(p,R(IX0+4,y0,IX1-4,y-4),None,CY,rad=8,dash='[2.25 1.8] 0')
    return answer(p,y+4,'Javob: ω(NaOH) = 7,29%')
F.card(3,'2-misol: ishqor hosil bo‘lishi',m2)

def m3(p,y):
    y=bullet(p,y,'{c:Masala:} 340 g 10% li AgNO_{3} eritmasi inert elektrodlar bilan elektroliz qilinganda katodda 10,8 g kumush ajraldi. Qolgan eritmadagi moddalarning massa ulushlarini toping.')+4
    y0=y;y+=16
    y=steps(p,y,['4AgNO_{3} + 2H_{2}O → 4Ag + O_{2}↑ + 4HNO_{3}',
                 ['m(AgNO_{3}) = ',('340 · 10','100'),' = 34 g;   n(AgNO_{3}) = ',('34','170'),' = 0,2 mol'],
                 'n(Ag) = 10,8 : 108 = 0,1 mol → 0,1 mol AgNO_{3} sarflandi, 0,1 mol (17 g) qoldi',
                 'n(O_{2}) = 0,025 mol → m(O_{2}) = 0,8 g;   n(HNO_{3}) = 0,1 mol → m(HNO_{3}) = 6,3 g',
                 'm(eritma) = 340 − 10,8 − 0,8 = 328,4 g',
                 ['ω(AgNO_{3}) = ',('17','328,4'),' · 100% = 5,18%;    ω(HNO_{3}) = ',('6,3','328,4'),' · 100% = 1,92%']])
    rbox(p,R(IX0+4,y0,IX1-4,y-4),None,CY,rad=8,dash='[2.25 1.8] 0')
    return answer(p,y+4,'Javob: ω(AgNO_{3}) = 5,18%;  ω(HNO_{3}) = 1,92%')
F.card(4,'3-misol: tuz qisman sarflanganda',m3)

def m5(p,y):
    y=bullet(p,y,'Eritmadan chiqib ketgan moddalarni bitta {c:shartli birikma} deb olish qulay. Har 1 F (1 ekv) tok o‘tganda eritma massasi quyidagicha kamayadi:')+2
    rows=[['Eritma (inert elektrod)','Chiqib ketadi','Shartli birikma','1 F da kamayish'],
          ['CuSO_{4}, Cu(NO_{3})_{2}','Cu + O_{2}','CuO','40 g'],
          ['AgNO_{3}','Ag + O_{2}','Ag_{2}O','116 g'],
          ['NaCl, KCl','H_{2} + Cl_{2}','HCl','36,5 g'],
          ['CuCl_{2}','Cu + Cl_{2}','CuCl_{2}','67,5 g'],
          ['Na_{2}SO_{4}, KNO_{3}, NaOH','H_{2} + O_{2}','H_{2}O','9 g']]
    y=tbl(p,y-6,[160,110,100,116.7],rows)+16
    y=bullet(p,y,'{c:Tekshirish:} 1-misolda 0,4 F tok o‘tgan: 0,4 · 40 = 16 g kamayadi (12,8 + 3,2 = 16 g). Demak, m(eritma) = 200 − 16 = 184 g.')
    return y-6
F.card(5,'Tezkor usul: eritma massasining kamayishi',m5)

# ======================= 24.11 =======================
F.heading('24.11-§ Ajralgan gazlar hajmi',need=260)
def g1(p,y):
    y=bullet(p,y,'Elektrodda ajralgan gazning ekvivalent miqdori Faradey qonunidan topiladi, so‘ng mol miqdoriga, undan hajmga o‘tiladi (n.sh. da 1 mol gaz 22,4 l):')
    y=boxes(p,y-4,[('Gaz miqdori',[['n(gaz) = ',('n(ekv)','z'),' = ',('I · t','96500 · z')]]),
                   ('Gaz hajmi (n.sh.)',[['V = n(gaz) · 22,4 = ',('I · t','96500'),' · ',('22,4','z')]])])+14
    y=bullet(p,y,'z — 1 mol gaz hosil bo‘lishi uchun beriladigan yoki olinadigan elektronlar soni. 1 ekv gaz egallaydigan hajm {c:ekvivalent hajm} deyiladi:')
    y=boxes(p,y-4,[('H_{2}',['2H^{+} + 2ē^{−} → H_{2};  z = 2','**1 ekv = 11,2 l**']),
                   ('Cl_{2}',['2Cl^{−} − 2ē^{−} → Cl_{2};  z = 2','**1 ekv = 11,2 l**']),
                   ('O_{2}',['2H_{2}O − 4ē^{−} → O_{2} + 4H^{+};  z = 4','**1 ekv = 5,6 l**'])],[LT,LY,LT])
    return y+4
F.card(1,'Gaz hajmini topish',g1)

def g2(p,y):
    y=bullet(p,y,'Har bir eritma orqali {c:1 F} (96500 Kl) tok o‘tganda elektrodlarda 1 ekv dan modda ajraladi:')+2
    rows=[['Eritma (inert elektrod)','Katodda','Anodda','Jami gaz (n.sh.)'],
          ['NaCl, KCl','H_{2} — 11,2 l','Cl_{2} — 11,2 l','22,4 l'],
          ['Na_{2}SO_{4}, KNO_{3}, NaOH','H_{2} — 11,2 l','O_{2} — 5,6 l','16,8 l'],
          ['CuCl_{2}','Cu — 32 g','Cl_{2} — 11,2 l','11,2 l'],
          ['CuSO_{4}','Cu — 32 g','O_{2} — 5,6 l','5,6 l'],
          ['AgNO_{3}','Ag — 108 g','O_{2} — 5,6 l','5,6 l']]
    y=tbl(p,y-6,[150,112,112,112.7],rows)
    return y+4
F.card(2,'1 F tok o‘tganda ajraladigan gazlar',g2)

def g3(p,y):
    y=bullet(p,y,'{c:Masala:} Na_{2}SO_{4} eritmasi orqali 9,65 A tok 2 soat davomida o‘tkazildi. Elektrodlarda ajralgan gazlar hajmini (n.sh.) toping.')+4
    y0=y;y+=16
    y=steps(p,y,['Na_{2}SO_{4} eritmasida faqat suv parchalanadi: katodda H_{2}, anodda O_{2}',
                 ['n(ekv) = ',('I · t','96500'),' = ',('9,65 · 7200','96500'),' = 0,72 ekv   (yoki ',('9,65 · 2','26,8'),' = 0,72)'],
                 ['Katod: n(H_{2}) = ',('0,72','2'),' = 0,36 mol → V(H_{2}) = 0,36 · 22,4 = 8,064 l'],
                 ['Anod: n(O_{2}) = ',('0,72','4'),' = 0,18 mol → V(O_{2}) = 0,18 · 22,4 = 4,032 l']])
    rbox(p,R(IX0+4,y0,IX1-4,y-4),None,CY,rad=8,dash='[2.25 1.8] 0')
    y=answer(p,y+4,'Javob: V(H_{2}) = 8,064 l;  V(O_{2}) = 4,032 l  (jami 12,096 l)')+10
    y=para(p,y,'{c:E’tibor bering:} suv elektrolizida V(H_{2}) : V(O_{2}) = 2 : 1 bo‘ladi.',x=TX)
    return y-6
F.card(3,'Misol: gazlar hajmini hisoblash',g3)

# ======================= 24.12 =======================
F.heading('24.12-§ Tok unumi',need=300)
def t1(p,y):
    y=bullet(p,y,'Amalda elektroliz paytida tokning bir qismi qo‘shimcha jarayonlarga sarflanadi: metall bilan birga vodorod ajralishi, eritmaning qizishi, ikkilamchi reaksiyalar. Shuning uchun ajralgan modda massasi Faradey qonuni bo‘yicha hisoblangan massadan kam bo‘ladi.')
    y=bullet(p,y,'{c:Tok unumi} (η) — amalda ajralgan modda massasining nazariy (Faradey qonuni bo‘yicha) massaga nisbati:')
    y=boxes(p,y-4,[('Tok unumi',[['η = ',('m(amaliy)','m(nazariy)'),' · 100%']]),
                   ('Nazariy massa',[['m(nazariy) = ',('E · I · t','96500')]]),
                   ('Amaliy massa',[['m(amaliy) = ',('m(nazariy) · η','100%')]])],[LT,LY,LT])+14
    y=bullet(p,y,'Gaz uchun tok unumi hajmlar orqali topiladi: η = V(amaliy) : V(nazariy) · 100%.')
    return y-6
F.card(1,'Tok unumi nima?',t1)
def t2(p,y):
    y=bullet(p,y,'{c:Masala:} CuSO_{4} eritmasi orqali 5 A tok 32 min 10 s davomida o‘tkazilganda katodda 2,88 g mis ajraldi. Tok unumini toping.')+4
    y0=y;y+=16
    y=steps(p,y,['t = 32 · 60 + 10 = 1930 s',
                 ['n(ekv) = ',('5 · 1930','96500'),' = 0,1 ekv;   E(Cu) = ',('64','2'),' = 32'],
                 'm(nazariy) = 0,1 · 32 = 3,2 g',
                 ['η = ',('2,88','3,2'),' · 100% = 90%']])
    rbox(p,R(IX0+4,y0,IX1-4,y-4),None,CY,rad=8,dash='[2.25 1.8] 0')
    return answer(p,y+4,'Javob: η = 90%  (tokning 10% i qo‘shimcha jarayonlarga sarflangan)')
F.card(2,'Misol: tok unumini topish',t2)

# ======================= 24.13 =======================
F.heading('24.13-§ Elektrodlar atrofida muhit',need=320)
def ph1(p,y):
    y=bullet(p,y,'Suv qaytarilganda katod atrofida OH^{−} ionlari to‘planadi, suv oksidlanganda esa anod atrofida H^{+} ionlari to‘planadi. Shuning uchun eritmaga indikator tomizilsa, elektrodlar atrofida rang o‘zgaradi.')
    y=boxes(p,y-4,[('Katod (−) atrofi — ishqoriy muhit',['2H_{2}O + 2ē^{−} → H_{2}↑ + 2OH^{−}','pH > 7']),
                   ('Anod (+) atrofi — kislotali muhit',['2H_{2}O − 4ē^{−} → O_{2}↑ + 4H^{+}','pH < 7'])])
    return y+4
F.card(1,'Nega muhit o‘zgaradi?',ph1)

def mix(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def beaker(p,cx,y,cL,cM,cR,title,lc,rc):
    w=200;h=118;x0=cx-w/2;top=y+64
    # tok manbai
    rbox(p,R(cx-46,y,cx+46,y+26),(0.86,0.87,0.88),(0.55,0.57,0.6),rad=4)
    para(p,y+17.5,'**−   DC   +**',x=cx-46,w=92,size=10,align='c')
    ex=[cx-52,cx+52]
    for k,xe in enumerate(ex):
        col=(0.1,0.1,0.1) if k==0 else (0.85,0.1,0.1)
        Q.poly(p,[(cx-30+60*k,y+26),(cx-30+60*k,y+38),(xe,y+38),(xe,top-12)],col,1.6)
    # suyuqlik (gradient)
    ly=top+16;n=60
    for i in range(n):
        t=i/(n-1);c=mix(cL,cM,t*2) if t<0.5 else mix(cM,cR,(t-0.5)*2)
        sh=p.new_shape();sh.draw_rect(R(x0+3+i*(w-6)/n,ly,x0+3+(i+1)*(w-6)/n+0.4,top+h-3));sh.finish(color=None,fill=c);sh.commit()
    Q.poly(p,[(x0-4,top),(x0,top+4),(x0,top+h),(x0+w,top+h),(x0+w,top+4),(x0+w+4,top)],(0.45,0.55,0.6),1.4)
    for k,xe in enumerate(ex):
        rbox(p,R(xe-5,top-12,xe+5,top+h-22),(0.25,0.25,0.27),rad=2)
        import random;random.seed(k+int(cx))
        nb=14 if k==0 else 7
        for j in range(nb):
            bx=xe+random.choice([-1,1])*random.uniform(7,12);by=random.uniform(ly+6,top+h-28)
            sh=p.new_shape();sh.draw_circle(P(bx,by),random.uniform(1.3,2.4));sh.finish(color=(0.4,0.45,0.5),fill=(1,1,1),width=0.5);sh.commit()
    para(p,top+h+14,'**Katod (−)**',x=ex[0]-40,w=80,size=9.5,align='c')
    para(p,top+h+14,'**Anod (+)**',x=ex[1]-40,w=80,size=9.5,align='c')
    para(p,top+h+27,lc,x=ex[0]-50,w=100,size=9,align='c')
    para(p,top+h+27,rc,x=ex[1]-50,w=100,size=9,align='c')
    para(p,ly+22,'OH^{−}',x=ex[0]+12,w=40,size=9.5)
    para(p,ly+22,'H^{+}',x=ex[1]-34,w=40,size=9.5)
    para(p,top-3,'H_{2}↑',x=ex[0]-34,w=40,size=9)
    para(p,top-3,'O_{2}↑',x=ex[1]+10,w=40,size=9)
    w2=Q.tw(title,10.3)+20;rbox(p,R(cx-w2/2,top+h+36,cx+w2/2,top+h+54),LY,rad=9)
    para(p,top+h+49,title,x=cx-w2/2,w=w2,align='c')
    return top+h+54
def ph2(p,y):
    y=bullet(p,y,'Na_{2}SO_{4} eritmasiga indikator qo‘shib, inert elektrodlar bilan elektroliz qilinganda:')+2
    e1=beaker(p,(IX0+IX1)/2-125,y,(0.30,0.45,0.95),(0.62,0.45,0.80),(0.95,0.30,0.35),'Lakmus','ko‘k rang','qizil rang')
    e2=beaker(p,(IX0+IX1)/2+125,y,(0.86,0.10,0.45),(0.97,0.95,0.97),(0.97,0.97,0.98),'Fenolftalein','malina rang','rangsiz')
    return max(e1,e2)+4
F.card(2,'Indikator bilan tajriba',ph2)

def ph3(p,y):
    rows=[['Indikator','Neytral eritma','Katod atrofi (ishqoriy)','Anod atrofi (kislotali)'],
          ['Lakmus','binafsha','{b:ko‘k}','{r:qizil}'],
          ['Fenolftalein','rangsiz','{p:malina (to‘q pushti)}','rangsiz'],
          ['Metilzarg‘aldoq','zarg‘aldoq','sariq','{r:pushti-qizil}']]
    y=tbl(p,y-8,[120,110,128,128.7],rows,bold_first=True)+14
    y=bullet(p,y,'Elektrolizdan keyin eritmaning {c:umumiy} muhiti hosil bo‘lgan moddaga bog‘liq:')+2
    rows=[['Eritma turi','Elektrolizda hosil bo‘ladi','Umumiy muhit'],
          ['CuSO_{4}, AgNO_{3}, Cu(NO_{3})_{2}  (metall + O_{2})','kislota (H_{2}SO_{4}, HNO_{3})','kislotali, pH kamayadi'],
          ['NaCl, KCl, KBr  (H_{2} + galogen)','ishqor (NaOH, KOH)','ishqoriy, pH ortadi'],
          ['CuCl_{2}, ZnBr_{2}  (metall + galogen)','tuzning o‘zi parchalanadi','deyarli o‘zgarmaydi'],
          ['Na_{2}SO_{4}, KNO_{3}  (faqat suv)','faqat H_{2} va O_{2}','neytral, pH = 7 qoladi']]
    y=tbl(p,y-6,[190,150,146.7],rows)
    return y+4
F.card(3,'Indikatorlar rangi va umumiy muhit',ph3)

# ======================= 24.14 =======================
F.heading('24.14-§ Elektroliz va galvanik element',need=300)
def ge1(p,y):
    y=bullet(p,y,'Elektroliz va galvanik elementda ham oksidlanish-qaytarilish reaksiyalari boradi, lekin energiyaning yo‘nalishi va elektrodlarning ishorasi qarama-qarshi:')+2
    rows=[['Belgisi','Elektroliz','Galvanik element'],
          ['Energiya o‘zgarishi','elektr energiyasi → kimyoviy energiya','kimyoviy energiya → elektr energiyasi'],
          ['Jarayon o‘z-o‘zidan boradimi?','{r:yo‘q} — tashqi tok manbai kerak','{g:ha} — o‘z-o‘zidan boradi'],
          ['Katod ishorasi','manfiy (−)','musbat (+)'],
          ['Anod ishorasi','musbat (+)','manfiy (−)'],
          ['Katodda','qaytarilish','qaytarilish'],
          ['Anodda','oksidlanish','oksidlanish'],
          ['Elektronlar harakati','tok manbaidan katodga, anoddan tok manbaiga','tashqi zanjir orqali anoddan katodga'],
          ['Misol','CuCl_{2} → Cu + Cl_{2}  (eritma elektrolizi)','Zn + CuSO_{4} → ZnSO_{4} + Cu  (Daniel–Yakobi elementi)'],
          ['Qo‘llanilishi','metall olish, tozalash, qoplash','batareyalar, akkumulyatorlar']]
    fl=[None]+[(1,1,1) if k%2 else LT for k in range(1,len(rows))]
    y=tbl(p,y-6,[130,178,178.7],rows,bold_first=True,fills=fl)
    return y+4

def cellL(p,cx,y):
    top=y+58;w=170;h=96;x0=cx-w/2
    rbox(p,R(cx-42,y,cx+42,y+24),(0.86,0.87,0.88),(0.55,0.57,0.6),rad=4)
    para(p,y+16.5,'**−   DC   +**',x=cx-42,w=84,size=10,align='c')
    ex=[cx-58,cx+58];BL=(0.1,0.35,0.85)
    Q.poly(p,[(cx-26,y+24),(cx-26,y+36),(ex[0],y+36),(ex[0],top-10)],(0.1,0.1,0.1),1.5)
    Q.poly(p,[(cx+26,y+24),(cx+26,y+36),(ex[1],y+36),(ex[1],top-10)],(0.85,0.1,0.1),1.5)
    Q.arrow(p,(cx-30,y+44),(ex[0]+6,y+44),BL,1.2,4.5);para(p,y+55,'ē',x=(cx-26+ex[0])/2-4,w=20,size=10,color=BL)
    Q.arrow(p,(ex[1]-6,y+44),(cx+30,y+44),BL,1.2,4.5);para(p,y+55,'ē',x=(cx+26+ex[1])/2-4,w=20,size=10,color=BL)
    rbox(p,R(x0+2,top+14,x0+w-2,top+h-2),(0.80,0.93,0.95),rad=0)
    Q.poly(p,[(x0-4,top),(x0,top+4),(x0,top+h),(x0+w,top+h),(x0+w,top+4),(x0+w+4,top)],(0.45,0.55,0.6),1.4)
    rbox(p,R(ex[0]-5,top-10,ex[0]+5,top+h-20),(0.25,0.25,0.27),rad=2);rbox(p,R(ex[1]-5,top-10,ex[1]+5,top+h-20),(0.25,0.25,0.27),rad=2)
    rbox(p,R(ex[0]-6.5,top+40,ex[0]+6.5,top+h-18),(0.80,0.45,0.15),rad=2)
    para(p,top+h-34,'CuCl_{2}',x=cx-25,w=50,size=9.5,align='c')
    para(p,top+h+14,'**Katod (−)**',x=ex[0]-45,w=90,size=9.5,align='c');para(p,top+h+26,'Cu^{2+} + 2ē^{−} → Cu',x=ex[0]-55,w=110,size=9,align='c')
    para(p,top+h+14,'**Anod (+)**',x=ex[1]-45,w=90,size=9.5,align='c');para(p,top+h+26,'2Cl^{−} − 2ē^{−} → Cl_{2}',x=ex[1]-55,w=110,size=9,align='c')
    return top+h+30
def cellR(p,cx,y):
    top=y+58;bw=72;h=96;xa=cx-50;xb=cx+50
    Q.poly(p,[(xa,y+38),(xa,y+20),(cx-11,y+20)],(0.2,0.2,0.2),1.5);Q.poly(p,[(cx+11,y+20),(xb,y+20),(xb,y+38)],(0.2,0.2,0.2),1.5)
    sh=p.new_shape();sh.draw_circle(P(cx,y+20),11);sh.finish(color=(0.45,0.4,0.1),fill=(1,0.95,0.5),width=1.2);sh.commit()
    Q.line(p,(cx-6,y+14),(cx+6,y+26),(0.45,0.4,0.1),0.9);Q.line(p,(cx-6,y+26),(cx+6,y+14),(0.45,0.4,0.1),0.9)
    for xc,fill,el,elc in ((xa,(0.92,0.92,0.95),'Zn',(0.62,0.64,0.68)),(xb,(0.75,0.88,0.98),'Cu',(0.80,0.45,0.15))):
        x0=xc-bw/2
        rbox(p,R(x0+2,top+14,x0+bw-2,top+h-2),fill,rad=0)
        Q.poly(p,[(x0-3,top),(x0,top+3),(x0,top+h),(x0+bw,top+h),(x0+bw,top+3),(x0+bw+3,top)],(0.45,0.55,0.6),1.4)
        rbox(p,R(xc-6,y+38,xc+6,top+h-18),elc,rad=2);para(p,y+52,'**'+el+'**',x=xc-20,w=40,size=8.5,align='c',color=(1,1,1))
    Q.poly(p,[(xa+20,top+40),(xa+20,top-2),(xb-20,top-2),(xb-20,top+40)],(0.85,0.82,0.75),7)
    para(p,top-14,'tuz ko‘prigi',x=cx-35,w=70,size=8,align='c',color=GRAY)
    para(p,top+h-8,'ZnSO_{4}',x=xa-30,w=60,size=9,align='c');para(p,top+h-8,'CuSO_{4}',x=xb-30,w=60,size=9,align='c')
    Q.arrow(p,(xa+4,y+10),(cx-16,y+10),(0.1,0.35,0.85),1.3,5);Q.arrow(p,(cx+16,y+10),(xb-4,y+10),(0.1,0.35,0.85),1.3,5)
    para(p,y+7,'ē',x=xa+10,w=20,size=10,color=(0.1,0.35,0.85));para(p,y+7,'ē',x=xb-22,w=20,size=10,color=(0.1,0.35,0.85))
    para(p,top+h+14,'**Anod (−)**',x=xa-45,w=90,size=9.5,align='c');para(p,top+h+26,'Zn − 2ē^{−} → Zn^{2+}',x=xa-55,w=110,size=9,align='c')
    para(p,top+h+14,'**Katod (+)**',x=xb-45,w=90,size=9.5,align='c');para(p,top+h+26,'Cu^{2+} + 2ē^{−} → Cu',x=xb-55,w=110,size=9,align='c')
    return top+h+30
def ge2(p,y):
    c1=(IX0+IX1)/2-124;c2=(IX0+IX1)/2+124
    for cx,t in ((c1,'Elektroliz'),(c2,'Galvanik element')):
        w2=Q.tw(t,10.3)+24;rbox(p,R(cx-w2/2,y-8,cx+w2/2,y+10),LY,rad=9);para(p,y+5,t,x=cx-w2/2,w=w2,align='c')
    e=max(cellL(p,c1,y+16),cellR(p,c2,y+16))
    Q.line(p,((IX0+IX1)/2,y-6),((IX0+IX1)/2,e),CY,0.75,'[2.25 1.8] 0')
    y=para(p,e+18,'Ikkala sxemada ham elektronlar tashqi zanjirda {c:anoddan katodga} tomon harakatlanadi; elektrolizda bu harakatni tok manbai majburlaydi, galvanik elementda esa reaksiya o‘z-o‘zidan boradi. {c:Eslab qoling:} ikkala holatda ham **katod — qaytarilish**, **anod — oksidlanish**; faqat elektrodlarning ishoralari almashadi.',x=IX0+8,w=IX1-IX0-16)
    return y-6
F.card(1,'Sxemalarda taqqoslash',ge2)
F.card(2,'Taqqoslash jadvali',ge1)

# ======================= 24.15 =======================
F.heading('24.15-§ Grafikli masalalar',need=230)
def axes(p,gx0,gy0,gx1,gy1,xl,yl):
    Q.arrow(p,(gx0,gy1),(gx1+10,gy1),BLK,0.9,5);Q.arrow(p,(gx0,gy1),(gx0,gy0-10),BLK,0.9,5)
    para(p,gy1-5,xl,x=gx1-4,w=60,size=9.5);para(p,gy0-12,yl,x=gx0+6,w=80,size=9.5)
def gr1(p,y):
    y=bullet(p,y,'Tok kuchi o‘zgarmas bo‘lsa, katodda ajralgan metall massasi vaqtga to‘g‘ri proporsional: m = E·I·t/96500. Grafik koordinata boshidan chiquvchi to‘g‘ri chiziq bo‘ladi, uning qiyaligi k = E·I/96500 metallning ekvivalentiga bog‘liq.')+4
    gx0,gy0,gx1,gy1=IX0+40,y+18,IX0+250,y+112
    axes(p,gx0,gy0,gx1,gy1,'t, s','m, g')
    Q.line(p,(gx0,gy1),(gx0+190,gy1-90),(0.55,0.55,0.6),2.2);Q.line(p,(gx0,gy1),(gx0+190,gy1-27),(0.80,0.45,0.15),2.2)
    para(p,gy1-92,'Ag (E = 108)',x=gx0+120,w=100,size=9.5);para(p,gy1-33,'Cu (E = 32)',x=gx0+150,w=100,size=9.5)
    para(p,gy1+14,'bir xil tok kuchida',x=gx0,w=190,size=9,align='c',color=GRAY)
    yy=boxes(p,y+14,[('Grafikdan',['qiyalik katta → ekvivalent katta','**E = k · 96500 / I**','m(Ag) : m(Cu) = 108 : 32'])],[LT],x0=IX0+275,x1=IX1)
    return max(gy1+20,yy)+4
F.card(1,'Katod massasi — vaqt grafigi',gr1)

def gr2(p,y):
    y=bullet(p,y,'Eritmada bir nechta metall kationi bo‘lsa, ular passivlik tartibida birin-ketin ajraladi. Har bir metall tugaganda grafik qiyaligi o‘zgaradi — {c:sinish nuqtasi} hosil bo‘ladi. Barcha metallar tugagach katodda faqat H_{2} ajraladi va massa o‘zgarmaydi (gorizontal chiziq).')+2
    y=para(p,y,'{c:Masala:} AgNO_{3} va Cu(NO_{3})_{2} aralashmasi 9,65 A tok bilan elektroliz qilindi. Grafikdan foydalanib, eritmadagi tuzlar miqdorini toping.',x=TX)+2
    gx0,gy0,gx1,gy1=IX0+46,y+20,IX0+300,y+168
    axes(p,gx0,gy0,gx1,gy1,'t, s','m(katod), g')
    sx=lambda t:gx0+t/4000*235;sy=lambda m:gy1-m/20*135
    for t in (1000,2000,3000,4000):
        Q.line(p,(sx(t),gy1-2),(sx(t),gy1+2),BLK,0.8);para(p,gy1+12,str(t),x=sx(t)-20,w=40,size=8.5,align='c')
    for m in (5,10,15,20):
        Q.line(p,(gx0-2,sy(m)),(gx0+2,sy(m)),BLK,0.8);para(p,sy(m)+3,str(m),x=gx0-28,w=22,size=8.5,align='r')
    A=(sx(1000),sy(10.8));B=(sx(3000),sy(17.2))
    for pt,lab,tt in ((A,'10,8',1000),(B,'17,2',3000)):
        Q.line(p,(gx0,pt[1]),pt,GRAY,0.6,'[2 2] 0');Q.line(p,pt,(pt[0],gy1),GRAY,0.6,'[2 2] 0')
    Q.line(p,(gx0,gy1),A,(0.55,0.55,0.6),2.4);Q.line(p,A,B,(0.80,0.45,0.15),2.4);Q.line(p,B,(sx(4000),B[1]),(0.2,0.45,0.85),2.4)
    for pt in (A,B):
        sh=p.new_shape();sh.draw_circle(P(pt),3);sh.finish(color=MAR,fill=YEL,width=1);sh.commit()
    para(p,A[1]+14,'A (1000; 10,8)',x=A[0]+5,w=80,size=8.5)
    para(p,B[1]-8,'B (3000; 17,2)',x=B[0]-40,w=80,size=8.5)
    para(p,sy(4.5),'Ag',x=sx(520),w=30,size=9.5,bold=True)
    para(p,sy(13.2)+14,'Cu',x=sx(2100),w=30,size=9.5,bold=True)
    para(p,B[1]+13,'faqat H_{2}',x=sx(3150),w=70,size=9)
    yy=boxes(p,y+14,[('Grafikni o‘qish',['**0 → A:** Ag ajraladi','**A → B:** Cu ajraladi','**B dan keyin:** faqat H_{2}','sinish nuqtalari — metall tugagan payt'])],[LT],x0=IX0+330,x1=IX1)
    return max(gy1+18,yy)+4
F.card(2,'Aralashma eritma: sinish nuqtalari',gr2)

def gr3(p,y):
    y0=y;y+=12
    y=steps(p,y,[['0 → A (0–1000 s): n(ekv) = ',('9,65 · 1000','96500'),' = 0,1 ekv;   E = ',('10,8','0,1'),' = 108 → Ag;   n(AgNO_{3}) = 0,1 mol'],
                 ['A → B (1000–3000 s): n(ekv) = ',('9,65 · 2000','96500'),' = 0,2 ekv;   E = ',('17,2 − 10,8','0,2'),' = 32 → Cu'],
                 'n(Cu) = 0,2 : 2 = 0,1 mol → n(Cu(NO_{3})_{2}) = 0,1 mol',
                 'B dan keyin katod massasi o‘zgarmaydi — eritmada mis va kumush tugagan, faqat H_{2} ajralmoqda',
                 'Qiyaliklar nisbati: (10,8 : 1000) : (6,4 : 2000) = 108 : 32 = E(Ag) : E(Cu)'],x=TX)
    rbox(p,R(IX0+4,y0-4,IX1-4,y-4),None,CY,rad=8,dash='[2.25 1.8] 0')
    return answer(p,y+4,'Javob: n(AgNO_{3}) = 0,1 mol;  n(Cu(NO_{3})_{2}) = 0,1 mol')
F.card(3,'Grafik bo‘yicha yechish',gr3)

def mus(p,y):
    L=['300 g 20% li CuSO_{4} eritmasi Cu^{2+} ionlari to‘liq ajralguncha elektroliz qilindi. Hosil bo‘lgan eritmadagi H_{2}SO_{4} ning massa ulushini toping.',
       'KCl eritmasi orqali 4 A tok 1 soat 20 min 25 s davomida o‘tkazildi. Anodda ajralgan xlor hajmini (n.sh.) toping.',
       'AgNO_{3} eritmasi orqali 5 A tok 965 s o‘tkazilganda katodda 4,86 g kumush ajraldi. Tok unumini toping.',
       'Qaysi eritma elektrolizida katod atrofi ishqoriy, anod atrofi kislotali bo‘ladi?  a) CuCl_{2};  b) Na_{2}SO_{4};  c) AgNO_{3};  d) KBr',
       '0,2 mol AgNO_{3} va 0,1 mol CuSO_{4} saqlagan eritma 19,3 A tok bilan elektroliz qilindi. Grafikdagi sinish nuqtalari qaysi vaqtlarga to‘g‘ri keladi va 2-nuqtada katod massasi necha grammga ortgan bo‘ladi?',
       'NaCl eritmasi orqali 1 F tok o‘tganda eritma massasi necha grammga kamayadi?']
    for k,s in enumerate(L):
        sh=p.new_shape();sh.draw_circle(P(IX0+7,y-3.6),7);sh.finish(color=None,fill=MAR);sh.commit()
        cv=rs.Canvas(p);t=str(k+1);cv.text(IX0+7-cv.width([(t,'n')],8.5)/2,y-0.6,[(t,'n')],8.5,(1,1,1));cv.flush()
        y=para(p,y,s)+3
    y+=4
    y=boxes(p,y,[('Javoblar',['1) 13,61%;  2) 2,24 l;  3) 90%;  4) b;  5) 1000 s va 2000 s; 28 g;  6) 36,5 g'])],[LT])
    return y+4
F.card(4,'Mustaqil yechish uchun masalalar',mus)

Q.doc=doc
doc.save(sys.argv[1],garbage=4,deflate=True);print(len(doc),'bet')
