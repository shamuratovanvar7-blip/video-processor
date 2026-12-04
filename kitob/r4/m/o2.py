import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from lsp import lpara,lwidth
d=fitz.open('o1.pdf')
import mlib;mlib.REDACT[0]=True
def B(n): return d[n-477]
NAV=(0x14/255,0x20/255,0x6a/255)
# ---- straight apostrophes -> ‘
for n,o,nw in [(477,"bog' deb","bog‘ deb"),(479,"bog' va","bog‘ va"),(479,"akseptor bog'","akseptor bog‘"),
  (479,"ko'pchilik","ko‘pchilik"),(484,"oralig'i","oralig‘i"),(485,"o'zgarishi","o‘zgarishi"),
  (490,"yo'qotadi","yo‘qotadi"),(492,"ko'rinishida","ko‘rinishida"),(494,"o'tishlar","o‘tishlar"),(512,"cho'kma","cho‘kma")]:
    k=rep(B(n),o,nw,centered=n in (484,485,494) and False);print(n,o,k)
# ---- terms
print('teg',rep(B(477),'"tegishli"',"“tegishli”")+rep(B(477),'" tegishli"',"“tegishli”"))
print('pill',rep(B(479),"bog'","bog‘",centered=True,yr=(420,440)))
print(rep(B(491),"elektromanfiy","elektrmanfiy"))
p=B(497);FB=(0.8118,0.8941,0.9686)
p.add_redact_annot(R(139,567,386,573),fill=False);p.apply_redactions(images=0,graphics=0)
p.draw_rect(R(134,561.5,391,581.7),color=None,fill=FB)
o="OQ da ishtirok etgan mol soni";sp=0
for _ in range(30): sp+=(243.4-lwidth(o,16,sp))/max(len(o)-1,1)
t="OQR da ishtirok etgan mol soni";w=lwidth(t,16,sp)
lpara(p,262.4-w/2,576.8,600,t,16,color=(0x1b/255,0x25/255,0x60/255),sp=sp)
print(rep(B(494),"(OD)","(O.D.)",centered=True))
print(rep(B(494),"OD oshdi","O.D. oshdi",centered=True))
print(rep(B(494),"OD pasaydi","O.D. pasaydi",centered=True))
print(rep(B(496),'"Oksidlanish darajasi" konspektidagi','22.9-§ dagi'))
# ---- 513: alkaline tube -> K3[Cr(OH)6] green solution
p=B(513);GR=(0.38,0.72,0.42)
sh=p.new_shape();sh.draw_rect(R(176.2,322.6,192.3,334.5));sh.finish(color=None,fill=GR);sh.commit()
sh=p.new_shape();sh.draw_circle(P(184.25,334.5),8.05);sh.finish(color=None,fill=GR);sh.commit()
sh=p.new_shape();sh.draw_line(P(176.2,322.8),P(192.3,322.8));sh.finish(color=(0.25,0.58,0.30),width=0.9);sh.commit()
p.draw_rect(R(154,372.2,214,387),color=None,fill=(1,1,1))
p.draw_rect(R(99,391.5,215,407),color=None,fill=(1,1,1))
def ctr(cx,y,s,size=10.99):
    lpara(p,cx-lwidth(s,size,0)/2,y,200,s,size,color=NAV,sp=0)
ctr(184.25,381.0,"$K3$[$Cr(OH)6$]",10.2)
ctr(131.2,398.2,"kulrang-yashil");ctr(131.2,411.0,"cho‘kma")
ctr(184.25,398.2,"yashil");ctr(184.25,411.0,"eritma")

# ---- "redoks" -> OQR / oksidlanish-qaytarilish
from q_lib import box
print(rep(B(487),"(redoks)","(OQR)"))
print(rep(B(487),"Redoks emas","OQR emas",centered=True))
print(rep(B(488),"ham redoks","ham OQR",centered=True))
print(rep(B(488),"jarayon","jarayoni",centered=True,yr=(465,475)))
print(rep(B(495),"redoksda","OQR da"))
print(rep(B(495),"(redoks emas)","(OQR emas)"))
print(rep(B(497),"redoksda","OQR da"))
p=B(488);t="Oksidlanish-qaytarilish reaksiyalarining ahamiyati";w=lwidth(t,12.5)
p.add_redact_annot(R(111.8,343,330,347),fill=False);p.apply_redactions(images=0,graphics=0)
box(p,R(93.5,338.25,119.4+w,357.75),(1,1,0.4),rad=0.5)
sh=p.new_shape();sh.draw_circle(P(92,348),10.5);sh.finish(color=None,fill=(0.7098,0.9176,0.902));sh.commit()
sh=p.new_shape();sh.draw_circle(P(92,348),10.65);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
lpara(p,92-lwidth("3",10.99,0)/2,350.2,50,"3",10.99,color=(1,1,1),sp=0)
lpara(p,111.4,351.0,500,t,12.5,color=(0,0,0))
# ---- 23.7 heading -> Algebraik usul
p=B(511)
p.add_redact_annot(R(50,168,505,245),fill=False);p.apply_redactions(images=0,graphics=0)
sh=p.new_shape();sh.draw_rect(R(27,168,527,249));sh.finish(color=None,fill=(1,1,1));sh.commit()
t="23.7-§ Algebraik usul";w=lwidth(t,30,2.55);cx=276.6
sh=p.new_shape();sh.draw_rect(R(cx-w/2-22,170.25,cx+w/2+22,213.75),radius=16/43.5);sh.finish(color=None,fill=(0.7098,0.9176,0.902));sh.commit()
lpara(p,cx-w/2,199.5,600,t,30,color=(0,0,0),sp=2.55)
d.save('o2.pdf',garbage=3,deflate=True)
