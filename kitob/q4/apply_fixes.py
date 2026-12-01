import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, textfix as tf
K="/home/user/video-processor/kitob/"
def run(n, edits):
    d=pymupdf.open(f"{K}q{n}/s4.pdf"); e=tf.Edits(d)
    for a in edits: e.replace(*a[:3], **(a[3] if len(a)>3 else {}))
    for r in e.apply():
        if "ok" not in r[3]: print("!!",n,r)
    d.save(f"{K}q{n}/tmp_f1.pdf",garbage=4,deflate=True,clean=True)
    d2=pymupdf.open(f"{K}q{n}/tmp_f1.pdf"); e2=tf.Edits(d2); c=e2.apostrophes(); e2.apply(); print(n,"apostrophes",c)
    d2.save(f"{K}q{n}/s5.pdf",garbage=4,deflate=True,clean=True)
E4=[(8,"olti sigma bog'","o'n ikkita sigma bog'",dict(fit=True)),
 (53,"dastlabki moddalar","reagentlar",dict(fit=True)),
 (63,"Konsentratsiyani","Konsentratsiyaning",dict(fit=True)),
 (63,"Haroratni","Haroratning",dict(fit=True)),
 (63,"Bosimni","Bosimning",dict(fit=True)),
 (45,"Vant-Goff","Van't-Hoff",dict(fit=True))]
for p in (46,47,48,49): E4.append((p,"Van't-Goff","Van't-Hoff",dict(count_all=True,fit=True)))
for p in (81,82,83): E4.append((p,"ristallgidrat","ristallogidrat",dict(count_all=True,fit=True)))
E5=[(118,"(farad)","(faradey)",dict(fit=True))]
run(4,E4); run(5,E5)
