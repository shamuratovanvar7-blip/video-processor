import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m')
from mlib import *
d=fitz.open('Kimyo_4-qism_muvozanat_v1.pdf')
n=0
for i in (6,9,13,14,15,16,17,18):
    p=d[i];bk=i+362
    cen = bk in (375,380)
    R4=(("Harorati pasaytirilgan","Sovutilgan"),("Harorati oshirilgan","Isitilgan"),("Haroratning","Temperaturaning"),("Harorat","t°" if bk==380 else "Temperatura"),("harorat,","temperatura,"),("harorat","t°" if bk==375 else "temperatura"))
    for o,nw in R4:
        n+=rep(p,o,nw,centered=(bk==375 and o!="harorat,"))
    for o,nw in (("mol/L","mol/l"),("⇌","⇄"),("Tizim atrof-muhitdan","Sistema atrofdan"),("Tizim atrof-muhitga","Sistema atrofga"),("o'z","o‘z")):
        n+=rep(p,o,nw)
    if bk==375:
        n+=rep(p,"Muvozanatni siljishi","Muvozanatning siljishi",centered=True)
print(n)
d.save('r4/m/s1.pdf',garbage=4,deflate=True)
