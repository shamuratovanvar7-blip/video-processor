import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;RED=(0.816,0.188,0.188)
d=fitz.open("Kimyo_4-qism_yakuniy_v14.pdf")
n=0
for i in range(17,22):
    p=d[i];hits=[]
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            sp=l["spans"]
            for j,s in enumerate(sp[:-1]):
                if s["text"].strip()=="s–sp" and sp[j+1]["text"].strip() in ("2","3") and s["color"]!=0: hits.append((s,sp[j+1]))
    if not hits: continue
    pm=p.get_pixmap(dpi=144)
    for s,t in hits:
        bb=R(s["bbox"])|R(t["bbox"])
        px=pm.pixel(int((bb.x0-1.2)*2),int((bb.y0+bb.y1)*1.0))
        bg=tuple(v/255 for v in px[:3])
        p.draw_rect(R(bb.x0-0.3,bb.y0+0.5,bb.x1+0.4,bb.y1-0.3),color=None,fill=bg)
        cv=rs.Canvas(p)
        xe=cv.text(s["origin"][0],s["origin"][1],[(s["text"].rstrip(),'n')],s["size"],RED)
        cv.text(xe+0.2,t["origin"][1],[(t["text"].strip(),'n')],t["size"],RED)
        cv.flush();n+=1
    print(i+315,len(hits))
d.save("r4/h3/out4.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h3/out4.pdf");o[20].get_pixmap(dpi=150,clip=R(40,150,300,300)).save("r4/h3/r335.png")
o[19].get_pixmap(dpi=110,clip=R(40,480,300,680)).save("r4/h3/r334.png")
