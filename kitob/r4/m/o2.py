import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from lsp import lpara,lwidth
d=fitz.open('o1.pdf')
def B(n): return d[n-477]
NAV=(0x14/255,0x20/255,0x6a/255)
# ---- straight apostrophes -> ‘
for n,o,nw in [(477,"bog' deb","bog‘ deb"),(479,"bog' va","bog‘ va"),(479,"akseptor bog'","akseptor bog‘"),
  (479,"ko'pchilik","ko‘pchilik"),(484,"oralig'i","oralig‘i"),(485,"o'zgarishi","o‘zgarishi"),
  (490,"yo'qotadi","yo‘qotadi"),(492,"ko'rinishida","ko‘rinishida"),(494,"o'tishlar","o‘tishlar"),(512,"cho'kma","cho‘kma")]:
    k=rep(B(n),o,nw,centered=n in (484,485,494) and False);print(n,o,k)
# ---- terms
print(rep(B(477),'"tegishli"',"“tegishli”"))
print(rep(B(491),"elektromanfiy","elektrmanfiy"))
print(rep(B(497),"OQ da","OQR da",centered=True))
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
d.save('o2.pdf',garbage=3,deflate=True)
