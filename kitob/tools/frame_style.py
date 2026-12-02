#!/usr/bin/env python3
"""Make every dashed frame the same: stroke width 0.75, dash [2.25 1.8] (frames drawn with 1.05 / [3 2.4] are normalised).
    frame_style.py SRC.pdf DST.pdf"""
import sys, warnings; warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Array, Name, Operator
src,dst=sys.argv[1:3]
pdf=pikepdf.open(src); seen=set(); cnt=[0]
def near(a,b): return abs(float(a)-b)<0.02
def fix(stream,s0=1.0,res=None):
    ins=list(pikepdf.parse_content_stream(stream)); out=[]; ch=False
    # scale per instruction (CTM x-scale), q/Q aware
    sc=[]; cur=s0; st=[]
    for ops,op in ins:
        o=str(op)
        if o=="q": st.append(cur)
        elif o=="Q" and st: cur=st.pop()
        elif o=="cm":
            try: cur=cur*abs(float(ops[0]))
            except Exception: pass
        sc.append(cur)
    starts=[]; blocks=[]
    for idx,(ops,op) in enumerate(ins):
        o=str(op)
        if o=="q": starts.append(idx)
        elif o=="Q" and starts: blocks.append((starts.pop(),idx))
    blocks.append((0,len(ins)))
    mod={}
    for a,b in blocks:
        dash=[i for i in range(a,b) if str(ins[i][1])=="d" and len(ins[i][0])==2 and len(ins[i][0][0])>=2 and near(ins[i][0][0][0],3.0) and near(ins[i][0][0][1],2.4)]
        if not dash: continue
        for i in dash:
            e=3.0*sc[i]
            if abs(e-2.25)>0.06: mod[i]=([Array([2.25/sc[i],1.8/sc[i]]),0],Operator("d"))
        for i in range(a,b):
            if str(ins[i][1])=="w" and len(ins[i][0])==1 and near(ins[i][0][0],1.05):
                e=1.05*sc[i]
                if abs(e-0.75)>0.03: mod[i]=([0.75/sc[i]],Operator("w"))
    for idx,item in enumerate(ins):
        if idx in mod: out.append(mod[idx]); ch=True; cnt[0]+=1
        else: out.append(item)
    # forms: handled by walk with the scale found at the Do call
    return out,ch,[(sc[i],ins[i][0][0]) for i in range(len(ins)) if str(ins[i][1])=="Do"]
def walk(res,calls):
    if res is None or "/XObject" not in res: return
    for scale,name in calls:
        v=res.XObject.get(name)
        if v is None or v.get("/Subtype")!=Name.Form: continue
        m=v.get("/Matrix"); fs=1.0 if m is None else abs(float(m[0]))
        key=(v.objgen,round(scale*fs,3))
        if key in seen: continue
        seen.add(key)
        out,ch,sub=fix(v,scale*fs)
        if ch:
            v.write(pikepdf.unparse_content_stream(out))
            for kk in ("/Filter","/DecodeParms"):
                if kk in v: del v[kk]
        walk(v.get("/Resources"),sub)
for pg in pdf.pages:
    cs=pg.Contents if isinstance(pg.Contents,Array) else [pg.Contents]
    tmp=pdf.make_stream(b"\n".join(c.read_bytes() for c in cs))
    out,ch,calls=fix(tmp,1.0)
    if ch: pg.Contents=pdf.make_stream(pikepdf.unparse_content_stream(out))
    walk(pg.get("/Resources"),calls)
pdf.save(dst,compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate,recompress_flate=True)
print("operators changed",cnt[0])
