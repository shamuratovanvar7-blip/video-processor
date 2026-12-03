import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
import numpy as np
YEL=(1,1,0.4)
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
    pm=p.get_pixmap(dpi=288);A=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[...,:3].astype(int);ops=[]
    def ext(bb,bg):
        bgv=np.array([int(v*255) for v in bg]);S=4
        near=lambda x,y: np.abs(A[int(y*S),int(x*S)]-bgv).sum()<40
        cy=(bb.y0+bb.y1)/2;x=bb.x0-0.8
        while near(x-0.25,cy): x-=0.25
        L=x;x=bb.x1+0.8
        while near(x+0.25,cy): x+=0.25
        Rr=x;cx=bb.x0-0.8;y=cy
        while near(cx,y-0.25): y-=0.25
        T=y;y=cy
        while near(cx,y+0.25): y+=0.25
        return R(L,T,Rr,y)
    for g in groups:
        g=[s for s in g if s["text"].strip()]
        bb=R(g[0]["bbox"])
        for s in g: bb|=R(s["bbox"])
        px=pm.pixel(max(0,int((bb.x0-1.2)*4)),int((bb.y0+bb.y1)*2))
        bg=tuple(v/255 for v in px[:3]);ops.append((bb,ext(bb,bg),g))
    for bb,pr,g in ops: p.draw_rect(pr,color=None,fill=YEL,radius=min(0.45,2.6/max(1,pr.height)))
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
