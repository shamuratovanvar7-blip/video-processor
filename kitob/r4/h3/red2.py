import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;RED=(0.816,0.188,0.188);TEAL=0x0e877e
d=fitz.open("Kimyo_4-qism_yakuniy_v14.pdf")
for i in range(17,21):
    p=d[i];groups=[]
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            cur=[]
            for s in l["spans"]:
                if s["color"]==TEAL and s["text"].strip(): cur.append(s)
                elif s["color"]==TEAL: cur.append(s)
                else:
                    if any(x["text"].strip() for x in cur): groups.append(cur)
                    cur=[]
            if any(x["text"].strip() for x in cur): groups.append(cur)
    pm=p.get_pixmap(dpi=144);ops=[]
    for g in groups:
        g=[s for s in g if s["text"].strip()]
        bb=R(g[0]["bbox"])
        for s in g: bb|=R(s["bbox"])
        px=pm.pixel(max(0,int((bb.x0-1.2)*2)),int((bb.y0+bb.y1)))
        ops.append((bb,tuple(v/255 for v in px[:3]),g))
    for bb,bg,g in ops: p.draw_rect(R(bb.x0-0.3,bb.y0+0.5,bb.x1+0.4,bb.y1-0.3),color=None,fill=bg)
    cv=rs.Canvas(p)
    for bb,bg,g in ops:
        x=None
        for s in g:
            t=s["text"].strip()
            x=s["origin"][0] if x is None else x+0.2
            x=cv.text(x,s["origin"][1],[(t,'n')],s["size"],RED)
    cv.flush();print(i+315,len(ops))
d.save("r4/h3/out5.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h3/out5.pdf")
for k in (332,333,334,335): o[k-315].get_pixmap(dpi=60).save(f"r4/h3/s{k}.png")
o[19].get_pixmap(dpi=130,clip=R(40,150,560,380)).save("r4/h3/z334.png")
