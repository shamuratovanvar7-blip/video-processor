#!/usr/bin/env python3
"""Every dashed box (re / closed path >=14x9 pt) gets the frame style: stroke #00CCFF, width 0.75, dash [2.25 1.8]. Solid or non-box dashed lines (arrows, graphs) are untouched.
    frame_colors.py SRC.pdf DST.pdf"""
import sys, warnings; warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Array, Name, Operator
src,dst=sys.argv[1:3]
pdf=pikepdf.open(src); seen=set(); cnt=[0]
CY=(0.0,0.8,1.0)
def iscy(c): return c is not None and abs(c[0]-0)<0.05 and abs(c[1]-0.8)<0.06 and abs(c[2]-1)<0.06
def f(x): return float(x)
def fix(stream,s0=1.0,res=None):
    ins=list(pikepdf.parse_content_stream(stream)); out=[]; calls=[]
    st=[]; scale=s0; col=None; w=1.0; dash=None; pts=[]; closed=False; isre=False
    for ops,op in ins:
        o=str(op)
        if o=="q": st.append((scale,col,w,dash))
        elif o=="Q":
            if st: scale,col,w,dash=st.pop()
        elif o=="cm":
            try: scale*=abs(f(ops[0]))
            except Exception: pass
        elif o=="RG": col=tuple(f(x) for x in ops)
        elif o in ("G","K","SC","SCN","CS"): col=None
        elif o=="gs" and res is not None and "/ExtGState" in res:
            g=res.ExtGState.get(ops[0])
            if g is not None:
                if "/LW" in g: w=f(g.LW)
                if "/D" in g: dash=(g.D[0],g.D[1])
        elif o=="w": w=f(ops[0])
        elif o=="d": dash=(ops[0],ops[1])
        elif o in ("m","l"): pts.append((f(ops[0]),f(ops[1])))
        elif o in ("c","v","y"):
            v=[f(z) for z in ops]; pts+=[(v[i],v[i+1]) for i in range(0,len(v),2)]
        elif o=="re":
            x,y,ww,hh=(f(z) for z in ops); pts+=[(x,y),(x+ww,y+hh)]; isre=True; closed=True
        elif o=="h": closed=True
        elif o=="Do": calls.append((scale,ops[0]))
        if o in ("S","s","B","b","B*","b*"):
            if o in ("s","b","b*","B","B*"): closed=True
            if pts and dash is not None and len(dash[0])>0 and (closed or isre):
                xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
                bw=(max(xs)-min(xs))*scale; bh=(max(ys)-min(ys))*scale
                if bw>=14 and bh>=9 and (not iscy(col) or abs(w*scale-0.75)>0.03 or abs(f(dash[0][0])*scale-2.25)>0.06):
                    out.append(([0,0.8,1],Operator("RG"))); out.append(([0.75/scale],Operator("w"))); out.append(([Array([2.25/scale,1.8/scale]),0],Operator("d")))
                    out.append((ops,op))
                    if col is not None: out.append((list(col),Operator("RG")))
                    out.append(([w],Operator("w"))); out.append(([dash[0],dash[1]],Operator("d")))
                    cnt[0]+=1; pts=[]; closed=False; isre=False; continue
            pts=[]; closed=False; isre=False
        elif o in ("f","F","f*","n"): pts=[]; closed=False; isre=False
        out.append((ops,op))
    return out,calls
def walk(res,calls):
    pass_res=res
    if res is None or "/XObject" not in res: return
    for scale,name in calls:
        v=res.XObject.get(name)
        if v is None or v.get("/Subtype")!=Name.Form: continue
        m=v.get("/Matrix"); fs=1.0 if m is None else abs(float(m[0]))
        key=(v.objgen,round(scale*fs,3))
        if key in seen: continue
        seen.add(key)
        out,sub=fix(v,scale*fs,v.get('/Resources') if v.get('/Resources') is not None else res)
        v.write(pikepdf.unparse_content_stream(out))
        for kk in ("/Filter","/DecodeParms"):
            if kk in v: del v[kk]
        walk(v.get("/Resources"),sub)
for pg in pdf.pages:
    cs=pg.Contents if isinstance(pg.Contents,Array) else [pg.Contents]
    tmp=pdf.make_stream(b"\n".join(c.read_bytes() for c in cs))
    out,calls=fix(tmp,1.0,pg.get('/Resources'))
    pg.Contents=pdf.make_stream(pikepdf.unparse_content_stream(out))
    walk(pg.get("/Resources"),calls)
pdf.save(dst,compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate,recompress_flate=True)
print("boxes restyled",cnt[0])
