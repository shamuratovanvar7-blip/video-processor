#!/usr/bin/env python3
"""The frames' stroke is cut in half at the right/bottom (and top) because the page content is clipped to a rectangle that is exactly as large as the frame.
Every clipping rectangle (re W n) that is a content panel (device width 300..585 pt) is enlarged by G pt on every side.
    clip_grow.py SRC.pdf DST.pdf [G]"""
import sys, math, warnings; warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Array, Name, Operator
src,dst=sys.argv[1:3]; G=float(sys.argv[3]) if len(sys.argv)>3 else 1.2
pdf=pikepdf.open(src); cnt=[0]; seen=set()
def f(x): return float(x)
def mul(m,n): return (m[0]*n[0]+m[1]*n[2],m[0]*n[1]+m[1]*n[3],m[2]*n[0]+m[3]*n[2],m[2]*n[1]+m[3]*n[3],m[4]*n[0]+m[5]*n[2]+n[4],m[4]*n[1]+m[5]*n[3]+n[5])
def fix(stream,ctm0):
    ins=list(pikepdf.parse_content_stream(stream)); out=list(ins); ctm=ctm0; st=[]; ch=False; calls=[]
    for i,(ops,op) in enumerate(ins):
        o=str(op)
        if o=="q": st.append(ctm)
        elif o=="Q":
            if st: ctm=st.pop()
        elif o=="cm": ctm=mul(tuple(f(x) for x in ops),ctm)
        elif o=="Do": calls.append((ctm,ops[0]))
        elif o=="re" and i+1<len(ins) and str(ins[i+1][1]) in ("W","W*"):
            x,y,w,h=(f(z) for z in ops)
            s=math.sqrt(abs(ctm[0]*ctm[3]-ctm[1]*ctm[2]))
            if s<=0: continue
            dw=w*s; dh=h*s
            if 300<=dw<=585 and dh>=40:
                g=G/s
                out[i]=([x-g,y-g,w+2*g,h+2*g],op); ch=True; cnt[0]+=1
    return out,ch,calls
def walk(res,calls):
    if res is None or "/XObject" not in res: return
    for ctm,name in calls:
        v=res.XObject.get(name)
        if v is None or v.get("/Subtype")!=Name.Form: continue
        m=v.get("/Matrix"); fm=(1,0,0,1,0,0) if m is None else tuple(f(x) for x in m)
        c2=mul(fm,ctm); key=(v.objgen,tuple(round(x,3) for x in c2))
        if key in seen: continue
        seen.add(key)
        out,ch,sub=fix(v,c2)
        try:
            bb=[f(x) for x in v.BBox]; sc=math.sqrt(abs(c2[0]*c2[3]-c2[1]*c2[2]))
            if sc>0 and 300<=(bb[2]-bb[0])*sc<=585 and (bb[3]-bb[1])*sc>=40:
                g=G/sc; v.BBox=Array([bb[0]-g,bb[1]-g,bb[2]+g,bb[3]+g]); cnt[0]+=1
        except Exception: pass
        if ch:
            v.write(pikepdf.unparse_content_stream(out))
            for kk in ("/Filter","/DecodeParms"):
                if kk in v: del v[kk]
        walk(v.get("/Resources"),sub)
for pg in pdf.pages:
    cs=pg.Contents if isinstance(pg.Contents,Array) else [pg.Contents]
    tmp=pdf.make_stream(b"\n".join(c.read_bytes() for c in cs))
    out,ch,calls=fix(tmp,(1,0,0,1,0,0))
    if ch: pg.Contents=pdf.make_stream(pikepdf.unparse_content_stream(out))
    walk(pg.get("/Resources"),calls)
pdf.save(dst,compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate,recompress_flate=True)
print("clip rects enlarged",cnt[0])
