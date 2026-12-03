import warnings; warnings.filterwarnings("ignore")
import pymupdf, collections
d=pymupdf.open("Kimyo_3-qism_yakuniy_v33.pdf")
NA=[(0.1059,0.1451,0.3765),(0.165,0.235,0.43)]
def close(a,b): return all(abs(x-y)<0.03 for x,y in zip(a,b))
SUB=[("1s",1,2),("2s",1,2),("2p",3,6),("3s",1,2),("3p",3,6),("4s",1,2),("3d",5,10)]
def config(Z):
    c={}; left=Z
    for n,m,mx in SUB:
        k=min(left,mx); c[n]=k; left-=k
    if Z==24: c["3d"]=5; c["4s"]=1
    if Z==29: c["3d"]=10; c["4s"]=1
    return c
def layout(n): return {5:["1s","2s"]+["2p"]*3, 9:["1s","2s"]+["2p"]*3+["3s"]+["3p"]*3, 15:["1s","2s"]+["2p"]*3+["3s"]+["3p"]*3+["3d"]*5+["4s"]}[n]
tot=0
for pn in (28,29):
    p=d[pn]; words=p.get_text("words")
    cand=[]
    for x in p.get_drawings():
        r=x['rect']
        if x['color'] and any(close(x['color'],c) for c in NA) and 12.5<r.width<17.6 and abs(r.width-r.height)<0.4:
            cand.append(((r.x0+r.x1)/2,(r.y0+r.y1)/2,r.width))
    zrows=[w for w in words if w[4].isdigit() and 1<=int(w[4])<=30 and w[0]<100 and w[1]>60]
    seen=set()
    for w in zrows:
        Z=int(w[4]); yc=(w[1]+w[3])/2
        if Z in seen: continue
        near=[c for c in cand if abs(c[1]-yc)<4]
        # best per x-column
        cols={}
        for c in near:
            k=round(c[0]/4)
            if k not in cols or abs(c[1]-yc)<abs(cols[k][1]-yc): cols[k]=c
        cs=sorted(cols.values())
        # merge adjacent clusters (hidden size variants)
        out=[]
        for c in cs:
            if out and abs(c[0]-out[-1][0])<4: continue
            out.append(c)
        n=len(out)
        if n not in (5,9,15): print("skip",pn+1,Z,n); continue
        seen.add(Z)
        per=1 if Z<=2 else 2 if Z<=10 else 3 if Z<=18 else 4
        val={1:["1s"],2:["2s","2p"],3:["3s","3p"],4:["3d","4s"]}[per]
        cfg=config(Z); idx=collections.Counter()
        for name,(cx,cy,wd) in zip(layout(n),out):
            i=idx[name]; idx[name]+=1
            if name in val and i<cfg[name]:
                h=wd/2-1.0
                p.draw_rect(pymupdf.Rect(cx-h,cy-h,cx+h,cy+h),color=None,fill=(1,0.93,0.25),fill_opacity=0.6,overlay=True); tot+=1
print("filled",tot)
d.save("r3/t3_val.pdf",garbage=3,deflate=True)
d=pymupdf.open("r3/t3_val.pdf")
d[28].get_pixmap(dpi=90,clip=pymupdf.Rect(40,300,560,800)).save("r3p/v29.png")
d[29].get_pixmap(dpi=90,clip=pymupdf.Rect(40,60,560,800)).save("r3p/v30.png")
