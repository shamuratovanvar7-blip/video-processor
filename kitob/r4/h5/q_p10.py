from q_lib import *
import q_p8
p=q_p8.p;y=q_p8.y+4
Q=[("Reaksiya tezligining birligi:",["mol/l","mol/(l·s)","l/(mol·s)","mol·s/l"]),
("Qaysi omil faol to‘qnashuvlar ulushini oshiradi?",["konsentratsiya","bosim","temperatura","sirt yuzasi"]),
("Katalizator nimani o‘zgartiradi?","ΔH ni|$E_{a}$ ni|muvozanat holatini|mahsulot miqdorini".split('|')),
("$C(q) + O2 → CO2$ uchun tezlik ifodasi:",["v = k[C][$O2$]","v = k[$O2$]","v = k[C]","v = k[$CO2$]"]),
("$2A + B → C$ (elementar): [A] 3 marta oshirilsa, tezlik necha marta ortadi?",["3","6","9","27"]),
("γ = 2. Temperatura 40 °C ga oshirilsa, tezlik necha marta ortadi?",["8","16","32","80"]),
("γ = 3. Sistema 30 °C ga sovutilsa:",["9 marta sekinlashadi","27 marta sekinlashadi","27 marta tezlashadi","90 marta sekinlashadi"]),
("$2SO2 + O2 → 2SO3$: hajm 2 marta kamaytirilsa, tezlik necha marta ortadi?",["2","4","6","8"]),
("Qaysi reaksiya tezligiga bosim ta’sir qilmaydi?",["$N2 + 3H2$","$NaOH + HCl$ (eritmada)","$2NO + O2$","$H2 + Cl2$"]),
("γ = 3. Tezlik 27 marta ortishi uchun temperaturani necha gradusga oshirish kerak?",["10","20","30","270"]),
("Temir kukuni temir mixga nisbatan HCl bilan:",["tezroq","sekinroq","bir xil tezlikda","kirishmaydi"]),
("$4NH3 + 5O2 → 4NO + 6H2O$; v($O2$) = 0,5 mol/(l·s). v($H2O$) = ?",["0,4","0,5","0,6","0,75"]),
("$E_{a}$ = 40 kJ/mol, ΔH = −100 kJ/mol. $E_{a}$(teskari) = ?",["60","100","140","40"]),
("Ingibitor — bu:",["tezlatuvchi modda","sekinlashtiruvchi modda","reaksiya mahsuloti","erituvchi"]),
("20 °C da reaksiya 16 min davom etadi (γ = 2). 60 °C da qancha davom etadi?",["1 min","2 min","4 min","8 min"])]
KEY="1B 2C 3B 4B 5C 6B 7B 8D 9B 10C 11A 12C 13C 14B 15A"
qw=(X1-X0-14)/2
def qh(q,o): 
    ow=(qw-28)/2
    return nlines(q,9.8,qw-20)*12.4+max(nlines("A) "+o[0],9.5,ow-4),nlines("B) "+o[1],9.5,ow-4))*12+max(nlines("C) "+o[2],9.5,ow-4),nlines("D) "+o[3],9.5,ow-4))*12+8
def drawq(p,x,y,n,q,o):
    para(p,x,y,20,"{r:**"+str(n)+".**}",9.8)
    y=para(p,x+18,y,qw-20,q,9.8,lead=12.4)
    ow=(qw-28)/2
    for r in range(2):
        ys=[]
        for c in range(2):
            k=r*2+c;ys.append(para(p,x+22+c*ow,y,ow-4,"{n:"+"ABCD"[k]+")} "+o[k],9.5,lead=12))
        y=max(ys)
    return y+8
def test_head(p,y):
    return heading(p,y,"Mustaqil ishlash uchun test",size=22)
if y+60+qh(*Q[0])>770: p=newpage();y=66
y=test_head(p,y)
i=0
while i<len(Q):
    h=max(qh(*Q[j]) for j in range(i,min(i+2,len(Q))))
    if y+h>770: p=newpage();y=66
    for k in range(2):
        if i+k<len(Q): drawq(p,X0+4+k*(qw+14),y+10,i+k+1,*Q[i+k])
    if i: line(p,(X0+4,y-2),(X1-4,y-2),(0.80,0.90,0.92),0.5)
    y+=h;i+=2
if y+60>775: p=newpage();y=66
y+=8
box(p,R(X0,y,X1,y+44),LY,(0.89,0.72,0.0),rad=0.2,width=0.8)
para(p,X0+14,y+17,200,"{n:**Javoblar:**}",11)
ks=KEY.split();cw_=(X1-X0-110)/8
for k,t in enumerate(ks):
    para(p,X0+100+(k%8)*cw_,y+17+(k//8)*16,cw_,"{r:"+t[:-1]+"}"+t[-1],10.5,bold=True)
print('test end',y+44,len(q_lib_doc:=doc))
