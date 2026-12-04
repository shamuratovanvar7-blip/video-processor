from q_lib import *
p=newpage();y=66
y=heading(p,y,"Bob yakuni: umumiy xulosa")
y0=y;y=card_head(p,y0,1,"Reaksiya tezligiga ta’sir etuvchi omillar")
rows=[["Omil","Tezlik qachon ortadi?","Sababi","Formula / qoida","Misol"],
["{p:Modda tabiati}","faolroq modda olinsa","$E_{a}$ kichik, bog‘lar oson uziladi","—","HCl bilan: Mg > Zn > Fe"],
["{p:Konsentratsiya}","reagent konsentratsiyasi oshirilsa","to‘qnashuvlar soni ortadi","$v = k·[A]^{a}·[B]^{b}$","toza $O2$ da yonish havodagidan tez"],
["{p:Bosim} (gazlar)","bosim oshirilsa (hajm kamaytirilsa)","gaz konsentratsiyasi ortadi","$v_{2}/v_{1} = n^{a+b}$","$NH3$ sintezi yuqori bosimda"],
["{p:Temperatura}","temperatura oshirilsa","faol to‘qnashuvlar ulushi ortadi","$v_{2}/v_{1} = γ^{Δt/10}$","muzlatgichda ovqat sekin buziladi"],
["{p:Katalizator}","katalizator qo‘shilsa","$E_{a}$ kamayadi, faol ulush ortadi","ΔH o‘zgarmaydi","$2H2O2 → 2H2O + O2$ ($MnO2$)"],
["{p:Sirt yuzasi} (qattiq)","modda maydalansa","sirtda to‘qnashuvlar ko‘payadi","$v = Δn/(S·Δt)$","kukun bo‘lakdan tez reaksiyaga kirishadi"]]
y=table(p,X0+14,y,[78,98,104,100,X1-X0-28-380],rows,9.6,12.2,5)
dashed(p,R(X0+14,y0+42,X1-14,y),CY,0.01)
y=para(p,X0+14,y+16,470,"{t:Asosiy xulosa:} konsentratsiya, bosim va sirt yuzasi to‘qnashuvlar {p:sonini}, temperatura va katalizator esa faol to‘qnashuvlar {p:ulushini} oshiradi.",10.3)
card_frame(p,y0,y-4);y+=6

y0=y;y=card_head(p,y0,2,"Ko‘p uchraydigan xatolar")
ERR=[("$Fe + 2HCl → FeCl2 + H2↑$ uchun $v = k·[Fe]·[HCl]^{2}$","Qattiq Fe konsentratsiyasi o‘zgarmas — ifodaga yozilmaydi, faqat [HCl] qatnashadi."),
("Bosim har qanday reaksiya tezligiga ta’sir qiladi.","Bosim faqat {p:gazlar} ishtirokidagi reaksiyalarga ta’sir qiladi; eritmadagi $NaOH + HCl$ ga ta’sir qilmaydi."),
("Katalizator muvozanatni mahsulot tomonga siljitadi.","Katalizator to‘g‘ri va teskari reaksiyani {p:teng} tezlashtiradi — muvozanat siljimaydi, faqat tezroq qaror topadi."),
("50 °C dan 30 °C ga sovutilsa (γ = 2): $2^{2}$ = 4 marta ortadi.","Δt = −20 °C, daraja manfiy: $2^{−2}$ = 1/4 — tezlik {p:4 marta kamayadi}."),
("Tezlik 4 marta ortsa, reaksiya vaqti ham 4 marta ortadi.","Vaqt tezlikka {p:teskari} proporsional: $τ_{2} = τ_{1}/4$ — vaqt 4 marta qisqaradi."),
("Katalizator reaksiyada sarflanadi.","Katalizator reaksiya oxirida {p:o‘zgarmagan holda} qoladi."),
("$2NO + O2 → 2NO2$: bosim 2 marta oshsa, tezlik 2 marta ortadi.","Har bir gaz konsentratsiyasi 2 marta ortadi: $v = k·[NO]^{2}·[O2]$ → $2^{2}·2$ = {p:8 marta}."),
("Temperatura oshsa, faqat ekzotermik reaksiya tezlashadi.","Temperatura {p:har qanday} reaksiyani — ekzo- va endotermikni ham — tezlashtiradi.")]
cw=(X1-X0-28-8)/2
for a,b in ERR:
    h=max(nlines(a,9.8,cw-30),nlines(b,9.8,cw-30))*12.6+10
    if y+h>768:
        card_frame(p,y0,y+4);p=newpage();y=66
        y0=y;y=card_head(p,y0,1,"Ko‘p uchraydigan xatolar (davomi)")
    box(p,R(X0+14,y,X0+14+cw,y+h),LR,rad=0.12);box(p,R(X0+22+cw,y,X1-14,y+h),LG,rad=0.12)
    para(p,X0+20,y+15,20,"{r:✗}",11);para(p,X0+28+cw,y+15,20,"{g:✓}",11)
    para(p,X0+34,y+15,cw-30,a,9.8,lead=12.6);para(p,X0+42+cw,y+15,cw-30,b,9.8,lead=12.6)
    y+=h+4
card_frame(p,y0,y+4);y+=14;print('p8 end',y)

# ================= MASALALAR =================
def masala(p,x,y,w,num,tag,cond,steps,ans):
    xx=subpill(p,x+8,y+8,f"{num}-masala",YEL,10.5)
    para(p,xx+6,y+20,w-(xx-x)-10,"{t:"+tag+"}",9.2)
    yy=para(p,x+10,y+40,w-20,cond,10,lead=12.8)+1
    yy=para(p,x+10,yy,w-20,"{n:**Yechish:**}",10,lead=12.8)
    for s_ in steps: yy=para(p,x+18,yy,w-28,s_,9.8,lead=12.6)
    yy=para(p,x+10,yy+1,w-20,"{r:**Javob:**} "+ans,10,lead=12.8)
    return yy-6
MAS=[
("konsentratsiya + temperatura","$A + B → C$ (elementar) reaksiyada A ning konsentratsiyasi 2 marta oshirildi va temperatura 20 °C ga ko‘tarildi (γ = 3). Tezlik necha marta ortadi?",
 ["konsentratsiya hisobiga: 2 marta;","temperatura hisobiga: $3^{20/10} = 3^{2}$ = 9 marta;","umumiy: 2 · 9 = 18."],"**18 marta** ortadi."),
("hajm va massalar ta’sir qonuni","$2NO + O2 → 2NO2$ sistemaning hajmi 3 marta kamaytirildi. Tezlik necha marta ortadi?",
 ["hajm 3 marta kamaysa, har bir gaz konsentratsiyasi 3 marta ortadi;","$v = k·[NO]^{2}·[O2]$ → $3^{2}·3$ = 27."],"**27 marta** ortadi."),
("bosim kamayishi","$N2 + 3H2 → 2NH3$ sistemada bosim 2 marta kamaytirildi. To‘g‘ri reaksiya tezligi qanday o‘zgaradi?",
 ["n = 1/2;  a + b = 1 + 3 = 4;","$v_{2}/v_{1} = (1/2)^{4}$ = 1/16."],"**16 marta kamayadi**."),
("jadvaldan o‘rtacha tezlik","Reagent konsentratsiyasi: t = 0; 10; 20; 30 s da C = 1,20; 0,90; 0,70; 0,56 mol/l. Har oraliqdagi va umumiy o‘rtacha tezlikni toping.",
 ["0–10 s: (1,20 − 0,90)/10 = 0,030;","10–20 s: (0,90 − 0,70)/10 = 0,020;","20–30 s: (0,70 − 0,56)/10 = 0,014;","0–30 s: (1,20 − 0,56)/30 ≈ 0,021."],"0,030; 0,020; 0,014; **0,021 mol/(l·s)** — tezlik kamayib boradi."),
("qoldiq konsentratsiya","$2A + B → C$ reaksiyada $[A]_{0}$ = 0,8 mol/l, $[B]_{0}$ = 0,5 mol/l, v(A) = 0,02 mol/(l·s). 10 s dan keyin moddalar konsentratsiyasi qancha bo‘ladi?",
 ["Δ[A] = 0,02 · 10 = 0,2 → [A] = 0,8 − 0,2 = 0,6;","Δ[B] = 0,2/2 = 0,1 → [B] = 0,5 − 0,1 = 0,4;","[C] = 0,2/2 = 0,1."],"[A] = 0,6; [B] = 0,4; **[C] = 0,1 mol/l**."),
("reaksiya vaqti","30 °C da reaksiya 180 s davom etadi (γ = 2). 60 °C da va 10 °C da qancha vaqt davom etadi?",
 ["60 °C: tezlik $2^{3}$ = 8 marta ortadi → 180/8 = 22,5 s;","10 °C: tezlik $2^{−2}$ = 1/4 → 180 · 4 = 720 s = 12 min."],"**22,5 s** va **12 min**."),
("sirt yuzasi","Qirrasi 2 cm bo‘lgan kub qirrasi 1 cm bo‘lgan kublarga bo‘lindi. Sirt yuzasi va reaksiya tezligi necha marta ortadi?",
 ["$S_{1}$ = 6 · $2^{2}$ = 24 $cm^{2}$;","8 ta kub: $S_{2}$ = 8 · 6 · $1^{2}$ = 48 $cm^{2}$;","48/24 = 2."],"sirt va tezlik **2 marta** ortadi."),
("energiya diagrammasi","Reaksiya uchun $E_{a}$ = 80 kJ/mol, ΔH = +30 kJ/mol. Teskari reaksiyaning aktivlanish energiyasini toping. Reaksiya ekzo- yoki endotermikmi?",
 ["$E_{a}$(teskari) = $E_{a}$ − ΔH = 80 − 30 = 50;","ΔH > 0 — reaksiya endotermik."],"**50 kJ/mol**, endotermik.")]
mw=(X1-X0-10)/2
if y>600: p=newpage();y=66
y=heading(p,y,"Yechimli masalalar",size=22)
i=0
while i<len(MAS):
    # measure both
    hs=[]
    for k in range(2):
        if i+k<len(MAS):
            t,c,st,a=MAS[i+k]
            n=nlines(c,10,mw-20)+1+sum(nlines(s_,9.8,mw-28) for s_ in st)+nlines("Javob: "+a,10,mw-20)
            hs.append(40+n*12.8+6)
    h=max(hs)
    if y+h>775: p=newpage();y=66
    for k in range(len(hs)):
        x=X0+k*(mw+10);t,c,st,a=MAS[i+k]
        masala(p,x,y,mw,i+k+1,t,c,st,a);dashed(p,R(x,y,x+mw,y+h),CY,0.04)
    y+=h+8;i+=2
print('mas end',y)
