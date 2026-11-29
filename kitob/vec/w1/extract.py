import pymupdf, re, json, sys
d=pymupdf.open("../../Kimyo_1-qism_yakuniy_v7.pdf")
def num(s): return [float(v) for v in s.split()]
def find(pn):
    p=d[pn-1]; H=p.rect.height
    res=[]
    xo=d.xref_get_key(p.xref,"Resources/XObject")[1]
    for m in re.finditer(r"/(\S+)\s+(\d+) 0 R",xo):
        x=int(m.group(2)); o=d.xref_object(x)
        mm=re.search(r"/Matrix\s*\[([^\]]*)\]",o); bb=re.search(r"/BBox\s*\[([^\]]*)\]",o)
        if not mm or not bb: continue
        # child fullpage
        ch=re.search(r"/XObject\s*<<\s*/\S+\s+(\d+) 0 R",o)
        if not ch: continue
        c=int(ch.group(1)); co=d.xref_object(c)
        if "/ShadingType" in co or "/Shading" not in co: continue
        st=d.xref_stream(c).decode("latin1")
        if " sh" not in st: continue
        M=num(mm.group(1)); B=num(bb.group(1))
        rect=(M[4],H-(M[5]+B[3]*M[3]),M[4]+B[2]*M[0],H-M[5])
        # circles
        circles=[]
        for q in re.finditer(r"q 1 0 0 -1 0 [\d.]+ cm ([^q]*?) h W n /(S\d+) sh Q",st):
            pts=num(re.sub(r"[mchWn]","",q.group(1)))
            xs=pts[0::2]; ys=pts[1::2]
            cx=(max(xs)+min(xs))/2; cy=(max(ys)+min(ys))/2; r=(max(xs)-min(xs))/2
            circles.append((q.group(2),round(cx,1),round(cy,1),round(r,1)))
        res.append(dict(form=x,rect=[round(v,2) for v in rect],size=[B[2],B[3]],circles=circles,n_draw=st.count(" sh Q")))
    return res
if __name__=="__main__":
    out={}
    for pn in [int(a) for a in sys.argv[1:]]:
        out[pn]=find(pn)
        for f in out[pn]: print(pn,f["form"],f["rect"],f["size"],len(f["circles"]),f["n_draw"])
    json.dump(out,open("fig_v7.json","w"))
