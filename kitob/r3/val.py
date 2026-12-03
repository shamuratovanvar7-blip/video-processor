import warnings; warnings.filterwarnings("ignore")
import pymupdf, collections
d=pymupdf.open("Kimyo_3-qism_yakuniy_v33.pdf")
NAVY=(0.1059,0.1451,0.3765)
def close(a,b): return all(abs(x-y)<0.02 for x,y in zip(a,b))
HEAD={1:[1,1,3],2:[1,1,3,1,3],3:[1,1,3,1,3,1],4:[1,1,3,1,3,5,1]}  # unused
tot=0
for pn in (28,29):
    p=d[pn]; dr=p.get_drawings()
    cells={}
    for x in dr:
        r=x['rect']
        if x['color'] and (close(x['color'],NAVY) or close(x['color'],(0.165,0.235,0.43))) and 15.5<r.width<17.5 and 15.5<r.height<17.5:
            cx,cy=(r.x0+r.x1)/2,(r.y0+r.y1)/2
            cells[(round(cx/3),round(cy/3))]=pymupdf.Rect(cx-8.5,cy-8.5,cx+8.5,cy+8.5)
    arrows=[x['rect'] for x in dr if x['fill'] is None and x['color'] and (x['color'][2]>0.7 and x['color'][0]<0.3 or x['color'][0]>0.8 and x['color'][1]<0.35) and x['rect'].height<13]
    rows=collections.defaultdict(list)
    for k,r in cells.items(): rows[round(r.y0)].append(r)
    words=p.get_text("words")
    best={}
    for y,rs_ in sorted(rows.items()):
        yc=y+8.5
        zs=[w for w in words if w[4].isdigit() and w[0]<100 and abs((w[1]+w[3])/2-yc)<6]
        if not zs: continue
        z=int(zs[0][4]); e=abs((zs[0][1]+zs[0][3])/2-yc)
        if z not in best or e<best[z][0]: best[z]=(e,y)
    keep={v[1] for v in best.values()}
    for y,rs_ in sorted(rows.items()):
        if y not in keep: continue
        rs_.sort(key=lambda r:r.x0)
        if len(set(round(r.x0/3) for r in rs_))!=len(rs_): print('dup',y)
        if len(rs_)<5: continue
        yc=y+8.5
        zs=[w for w in words if w[4].isdigit() and w[0]<100 and abs((w[1]+w[3])/2-yc)<5]
        if not zs: continue
        Z=int(zs[0][4]); per=1 if Z<=2 else 2 if Z<=10 else 3 if Z<=18 else 4
        n=len(rs_)
        if n==5: cols=["1s","2s"]+["2p"]*3
        elif n==9: cols=["1s","2s"]+["2p"]*3+["3s"]+["3p"]*3
        elif n==15: cols=["1s","2s"]+["2p"]*3+["3s"]+["3p"]*3+["3d"]*5+["4s"]
        elif n==10: cols=["1s","2s"]+["2p"]*3+["3s"]+["3p"]*3  # guard
        else: print("odd",pn,y,n); continue
        # 4-period table column order: 1s 2s 2p 3s 3p 3d 4s (per rendering)
        if n==15: cols=["1s","2s"]+["2p"]*3+["3s"]+["3p"]*3+["3d"]*5+["4s"]
        val={1:["1s"],2:["2s","2p"],3:["3s","3p"],4:["3d","4s"]}[per]
        for c,r in zip(cols,rs_):
            if c in val and any(r.contains(a) or (r+(-1,-1,1,1)).contains(a) for a in arrows):
                p.draw_rect(pymupdf.Rect(r.x0+0.8,r.y0+0.8,r.x1-0.8,r.y1-0.8),color=None,fill=(1,0.93,0.25),fill_opacity=0.6,overlay=True); tot+=1
        print(pn+1,Z,per,n)
print("filled",tot)
d.save("r3/t3_val.pdf",garbage=3,deflate=True)
d=pymupdf.open("r3/t3_val.pdf")
d[28].get_pixmap(dpi=90,clip=pymupdf.Rect(40,300,560,800)).save("r3p/v29.png")
d[29].get_pixmap(dpi=90,clip=pymupdf.Rect(40,60,560,520)).save("r3p/v30.png")
