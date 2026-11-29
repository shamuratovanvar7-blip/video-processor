import sys, json; sys.path.insert(0,"/home/user/video-processor/kitob/vec/w6")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, numpy as np, vectorize as vz, h2o, cat
K="/home/user/video-processor/kitob/"
base=K+"Kimyo_1-qism_yakuniy_v7.pdf"
doc=pymupdf.open(base)
# shared-xref check
for x in (1024,1999):
    print(x,[p.number+1 for p in doc if any(i[0]==x for i in p.get_images())])
vz.build=h2o.build
print(vz.replace(doc,14,(233.25,90,333,175.5),circles=[(682,408,307),(300,846,218.6),(1076,846,218.5)],hide_xrefs=[1024]))
vz.build=cat.build
C=[(160,122,71),(337,124,70),(713,123,72),(799,122,69),(163,395,72),(326,395,70),(728,395,72),(814,395,70)]
print(vz.replace(doc,64,(398.25,400.5,466.5,443.25),circles=C,hide_xrefs=[1999]))
doc.save(K+"vec/w6/full.pdf",garbage=3,deflate=True)
d=pymupdf.open(K+"vec/w6/full.pdf"); b=pymupdf.open(base)
ch=[]
for i in range(len(b)):
    a=np.frombuffer(b[i].get_pixmap(dpi=80).samples,np.uint8); c=np.frombuffer(d[i].get_pixmap(dpi=80).samples,np.uint8)
    if (a!=c).any(): ch.append(i+1)
print("changed pages",ch)
for n,r in ((14,(220,80,350,185)),(64,(390,395,475,450))):
    b[n-1].get_pixmap(dpi=300,clip=pymupdf.Rect(r)).save(K+f"render/w6_before_{n}.png")
    d[n-1].get_pixmap(dpi=300,clip=pymupdf.Rect(r)).save(K+f"render/w6_after_{n}.png")
d.select([13,63]); d.save(K+"parts_w/w6.pdf",garbage=3,deflate=True)
json.dump([14,64],open(K+"parts_w/w6_pages.json","w"))
