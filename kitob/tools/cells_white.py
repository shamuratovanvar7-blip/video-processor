#!/usr/bin/env python3
"""Orbital cells (small navy-outlined squares) must be white, like all the others: yellow-filled cells -> white.
Usage: cells_white.py SRC.pdf DST.pdf"""
import sys, warnings; warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Array, Name, Operator
src,dst=sys.argv[1:3]
def mul(m,n): return (m[0]*n[0]+m[1]*n[2],m[0]*n[1]+m[1]*n[3],m[2]*n[0]+m[3]*n[2],m[2]*n[1]+m[3]*n[3],m[4]*n[0]+m[5]*n[2]+n[4],m[4]*n[1]+m[5]*n[3]+n[5])
PAINT={"f","F","f*","B","B*","b","b*"}
pdf=pikepdf.open(src); seen={}; n=[0]
def process(stream,res,ctm):
    ins=list(pikepdf.parse_content_stream(stream)); out=[]; stack=[]; fill=None; pts=[]; changed=False
    for operands,op in ins:
        o=str(op)
        if o=="q": stack.append((ctm,fill))
        elif o=="Q":
            if stack: ctm,fill=stack.pop()
        elif o=="cm": ctm=mul(tuple(float(x) for x in operands),ctm)
        elif o=="rg": fill=tuple(int(round(float(x)*255)) for x in operands)
        elif o in ("sc","scn") and len(operands)==3 and all(isinstance(x,(int,float)) or hasattr(x,"__float__") for x in operands): fill=tuple(int(round(float(x)*255)) for x in operands)
        elif o in ("g","k","sc","scn","cs"): fill=None
        elif o in ("m","l"): pts.append((float(operands[0]),float(operands[1])))
        elif o in ("c","v","y"):
            v=[float(z) for z in operands]; pts+=[(v[i],v[i+1]) for i in range(0,len(v),2)]
        elif o=="re":
            x,y,w,h=(float(z) for z in operands); pts+=[(x,y),(x+w,y+h),(x+w,y),(x,y+h)]
        elif o=="Do" and operands and res is not None and "/XObject" in res:
            xo=res.XObject.get(operands[0])
            if xo is not None and xo.get("/Subtype")==Name.Form:
                m=xo.get("/Matrix"); fm=(1,0,0,1,0,0) if m is None else tuple(float(x) for x in m)
                fctm=mul(fm,ctm); tag=(xo.objgen,tuple(round(v,2) for v in fctm))
                if tag not in seen:
                    seen[tag]=True; sub,ch=process(xo,xo.get("/Resources"),fctm)
                    if ch:
                        xo.write(pikepdf.unparse_content_stream(sub))
                        for k in ("/Filter","/DecodeParms"):
                            if k in xo: del xo[k]
        elif o in PAINT and pts:
            if fill==(255,255,102):
                xs=[ctm[0]*x+ctm[2]*y+ctm[4] for x,y in pts]; ys=[ctm[1]*x+ctm[3]*y+ctm[5] for x,y in pts]
                w=max(xs)-min(xs); h=max(ys)-min(ys)
                if (10.5<w and 10.5<h<17) or (len(pts)==4 and 10<w<24 and 10<h<24):
                    out.append(([1,1,1],Operator("rg"))); out.append(([1,1,1],Operator("sc"))); out.append((operands,op)); out.append(([1,1,0.4],Operator("rg")))
                    n[0]+=1; changed=True; pts=[]; continue
            pts=[]
        elif o in ("S","s","n"): pts=[]
        out.append((operands,op))
    return out,changed
for pg in pdf.pages:
    cs=pg.Contents if isinstance(pg.Contents,Array) else [pg.Contents]
    tmp=pdf.make_stream(b"\n".join(c.read_bytes() for c in cs))
    new,ch=process(tmp,pg.get("/Resources"),(1,0,0,1,0,0))
    if ch: pg.Contents=pdf.make_stream(pikepdf.unparse_content_stream(new))
pdf.save(dst,compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate,recompress_flate=True)
print("cells recoloured:",n[0])
