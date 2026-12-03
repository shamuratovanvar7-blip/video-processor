import warnings,re,collections; warnings.filterwarnings("ignore")
import pymupdf
sys=__import__("sys"); sys.path.insert(0,"tools")
import reaction_style as rs
d=pymupdf.open("Kimyo_3-qism_yakuniy_v33.pdf")
YEL=(1,1,0.35)
NA=[(0.1059,0.1451,0.3765),(0.165,0.235,0.43)]
def close(a,b,t=0.03): return all(abs(x-y)<t for x,y in zip(a,b))
def isarrow(x): 
    c=x['color']; return x['fill'] is None and c and x['rect'].height<13 and ((c[2]>0.7 and c[0]<0.3) or (c[0]>0.8 and c[1]<0.35))
def replay(p,x):
    sh=p.new_shape()
    for it in x['items']:
        if it[0]=='l': sh.draw_line(it[1],it[2])
        elif it[0]=='c': sh.draw_bezier(it[1],it[2],it[3],it[4])
        elif it[0]=='re': sh.draw_rect(it[1])
    cap=x.get('lineCap',(0,)); cap=cap[0] if isinstance(cap,(tuple,list)) else cap
    sh.finish(color=x['color'],fill=None,width=x.get('width') or 0.75,lineCap=cap,closePath=False); sh.commit()
JOBS=[]
CELLS={}
def fillcell(p,r,arrows,paired=None,cell=None):
    JOBS.append((p,r,arrows,paired))
def flush():
    for p,r,arrows,paired in JOBS:
        cy=(r.y0+r.y1)/2; cx=(r.x0+r.x1)/2
        hw=r.width/2
        oth=[c for c in CELLS.get(p.number,[]) if abs((c.y0+c.y1)/2-cy)<3]
        ml=2.0 if not any(-2*hw-3<(c.x0+c.x1)/2-cx<-hw for c in oth) else 0.3
        mr=2.0 if not any(hw<(c.x0+c.x1)/2-cx<2*hw+3 for c in oth) else 0.3
        p.draw_rect(pymupdf.Rect(cx-hw-ml,cy-hw-2.8,cx+hw+mr,cy+hw+5.0),color=None,fill=(1,1,1),overlay=True)
    for p,r,arrows,paired in JOBS:
        cx,cy=(r.x0+r.x1)/2,(r.y0+r.y1)/2
        hw=r.width/2-0.3; sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(cx-hw,cy-hw,cx+hw,cy+hw),radius=0.22)
        sh.finish(color=(0.165,0.235,0.43),fill=YEL,width=0.85); sh.commit()
        drawarrows(p,r,arrows,paired)
        sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(cx-hw,cy-hw,cx+hw,cy+hw),radius=0.22); sh.finish(color=(0.165,0.235,0.43),fill=None,width=0.85); sh.commit()
    JOBS.clear()
def drawarrows(p,r,arrows,paired):
    cx,cy=(r.x0+r.x1)/2,(r.y0+r.y1)/2
    mine=[a for a in arrows if abs((a['rect'].y0+a['rect'].y1)/2-cy)<0.45 and r.x0<a['rect'].x0+a['rect'].width/2<r.x1]
    # heads: exact alignment with vertical lines
    lines=[a for a in mine if a['rect'].width<0.5 and a['rect'].height>7]
    if paired is not None:
        def okx(a):
            x=a['rect'].x0; up=a['color'][2]>0.7
            k=r.width/14
            if paired: return (cx-3.6*k<x<cx-1.2*k) if up else (cx+1.2*k<x<cx+3.6*k)
            return cx-1.3*k<x<cx+1.3*k
        lines=[a for a in lines if okx(a)]
    best={}
    for a in lines:
        k=a['color'][2]>0.7
        e=abs((a['rect'].y0+a['rect'].y1)/2-cy)
        if k not in best or e<best[k][0]: best[k]=(e,a)
    lines=[v[1] for v in best.values() if not (paired is False and v[1]['color'][0]>0.8)]
    pieces=list(lines) if lines else list(mine)
    mine=pieces[:]
    for l in lines:
        for a in arrows:
            if a in mine: continue
            R=a['rect']
            if 3.3<R.width<5.3 and 2.3<R.height<3.9 and abs(R.x0+R.width/2-l['rect'].x0)<0.4 and close(a['color'],l['color'],0.01) and (abs(R.y0-l['rect'].y0)<0.2 or abs(R.y1-l['rect'].y1)<0.2): pieces.append(a)
    done=set()
    for a in pieces:
        k=id(a)
        if k in done: continue
        done.add(k); replay(p,a)
    return len(pieces)
def config(Z):
    SUB=[("1s",2),("2s",2),("2p",6),("3s",2),("3p",6),("4s",2),("3d",10)]
    c={}; left=Z
    for n,mx in SUB: k=min(left,mx); c[n]=k; left-=k
    if Z==24: c["3d"]=5; c["4s"]=1
    if Z==29: c["3d"]=10; c["4s"]=1
    return c
def layout(n): return {5:["1s","2s"]+["2p"]*3, 9:["1s","2s"]+["2p"]*3+["3s"]+["3p"]*3, 15:["1s","2s"]+["2p"]*3+["3s"]+["3p"]*3+["3d"]*5+["4s"]}[n]
def black(p,rect_words):
    pass
def textpill(p,wbb):
    r=pymupdf.Rect(wbb)
    # replay chars on top of pill
    pill=pymupdf.Rect(r.x0-0.8,r.y0+1.2,r.x1+0.8,r.y1-0.3)
    p.draw_rect(pill,color=None,fill=YEL,radius=0.25,overlay=True)
    tw=pymupdf.TextWriter(p.rect)
    for b in p.get_text("rawdict",clip=r)["blocks"]:
        for l in b.get("lines",[]):
            for s in l["spans"]:
                for c in s["chars"]:
                    o=c["origin"]
                    if r.x0-0.3<=o[0]<=r.x1 and r.y0<=o[1]<=r.y1+0.5 :
                        tw.append(pymupdf.Point(o),c["c"],font=rs.STIX,fontsize=s["size"])
    tw.write_text(p,color=(0,0,0))
def words_valence(p,rows_period=None):
    pass
tot=0
for pn in (28,29):
    p=d[pn]; W=p.get_text("words"); dr=p.get_drawings()
    cand=[(x['rect'],x) for x in dr if x['color'] and any(close(x['color'],c) for c in NA) and 12.5<x['rect'].width<17.6 and abs(x['rect'].width-x['rect'].height)<0.4]
    arrows=[x for x in dr if isarrow(x)]
    CELLS[pn]=[r for r,x in cand]
    zrows=[w for w in W if w[4].isdigit() and 1<=int(w[4])<=30 and w[0]<100 and w[1]>60]
    seen=set()
    for w in zrows:
        Z=int(w[4]); yc=(w[1]+w[3])/2
        if Z in seen: continue
        near=[(r,x) for r,x in cand if abs((r.y0+r.y1)/2-yc)<4]
        cols={}
        for r,x in near:
            k=round((r.x0+r.x1)/2/4)
            if k not in cols or abs((r.y0+r.y1)/2-yc)<abs((cols[k][0].y0+cols[k][0].y1)/2-yc): cols[k]=(r,x)
        out=[]
        for k in sorted(cols):
            if out and abs((cols[k][0].x0+cols[k][0].x1)/2-(out[-1][0].x0+out[-1][0].x1)/2)<4: continue
            out.append(cols[k])
        n=len(out)
        if n not in (5,9,15): continue
        seen.add(Z)
        per=1 if Z<=2 else 2 if Z<=10 else 3 if Z<=18 else 4
        val={1:["1s"],2:["2s","2p"],3:["3s","3p"],4:["3d","4s"]}[per]
        cfg=config(Z); idx=collections.Counter()
        for name,(r,x) in zip(layout(n),out):
            i=idx[name]; idx[name]+=1
            m=1 if name[1]=='s' else 3 if name[1]=='p' else 5
            if name in val and i<cfg[name]: fillcell(p,r,arrows,paired=(cfg[name]>m+i),cell=x); tot+=1
        for t in W:
            if t[0]>380 and abs((t[1]+t[3])/2-yc)<6 and re.fullmatch(r"\d[spd]\d+",t[4]) and t[4][:2] in val: textpill(p,t[:4])
for pn,val in ((32,("2s","2p")),(33,("3d","4s"))):
    p=d[pn]; dr=p.get_drawings(); W=p.get_text("words")
    cells={}
    for x in dr:
        r=x['rect']
        if x['color'] and any(close(x['color'],c) for c in NA) and 12.5<r.width<17.6 and abs(r.width-r.height)<0.4: cells[(round((r.x0+r.x1)*10),round((r.y0+r.y1)*10))]=(r,x)
    arrows=[x for x in dr if isarrow(x)]
    CELLS[pn]=[r for r,x in cells.values()]
    labs=[w for w in W if w[4] in val and w[1]>60]
    done_k=set()
    for r,cx_ in cells.values():
        cx,cy=(r.x0+r.x1)/2,(r.y0+r.y1)/2
        kk=(round(cx/3),round(cy/3))
        cand=[l for l in labs if 3<cy-l[3]<40 and abs((l[0]+l[2])/2-cx)<70]
        if not cand: continue
        if not any(abs((a['rect'].y0+a['rect'].y1)/2-cy)<0.45 and r.x0<a['rect'].x0+a['rect'].width/2<r.x1 for a in arrows): continue
        if kk in done_k: continue
        done_k.add(kk)
        pr=any(abs((a['rect'].y0+a['rect'].y1)/2-cy)<0.45 and r.x0<a['rect'].x0<r.x1 and a['color'][0]>0.8 and a['rect'].width<0.5 and a['rect'].height>5 for a in arrows)
        fillcell(p,r,arrows,paired=pr,cell=cx_); tot+=1
    for t in W:
        if re.fullmatch(r"\d[spd]\d+",t[4]) and t[4][:2] in val and t[1]>60: textpill(p,t[:4])
flush()
print("cells",tot)
d.save("r3/t3_val4.pdf",garbage=3,deflate=True)
d=pymupdf.open("r3/t3_val4.pdf")
d[28].get_pixmap(dpi=100,clip=pymupdf.Rect(40,330,560,560)).save("r3p/x1.png")
d[33].get_pixmap(dpi=100,clip=pymupdf.Rect(40,200,560,420)).save("r3p/x2.png")
