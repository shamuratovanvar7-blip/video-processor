#!/usr/bin/env python3
"""Hidden duplicate dashed frames (same box drawn 2-4 times) look thicker/darker than single ones. For every dashed stroked path that is drawn again later
(same geometry in page space, same colour/width/dash) the EARLIER copies lose their stroke (B -> f, S -> n); fills keep the z-order.
    dedupe_strokes.py SRC.pdf DST.pdf"""
import sys, warnings; warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Array, Name, Operator
src,dst=sys.argv[1:3]
pdf=pikepdf.open(src); cnt=[0]
def f(x): return float(x)
def mul(m,n): return (m[0]*n[0]+m[1]*n[2],m[0]*n[1]+m[1]*n[3],m[2]*n[0]+m[3]*n[2],m[2]*n[1]+m[3]*n[3],m[4]*n[0]+m[5]*n[2]+n[4],m[4]*n[1]+m[5]*n[3]+n[5])
def collect(stream,res,ctm,gs,out,tag):
    """returns list of paint records; also recurses into forms. records: (key, container, index)"""
    ins=list(pikepdf.parse_content_stream(stream)); st=[]; pts=[]; col=None; w=1.0; dash=None
    recs=[]
    for idx,(ops,op) in enumerate(ins):
        o=str(op)
        if o=="q": st.append((ctm,col,w,dash))
        elif o=="Q":
            if st: ctm,col,w,dash=st.pop()
        elif o=="cm": ctm=mul(tuple(f(x) for x in ops),ctm)
        elif o=="RG": col=tuple(round(f(x),2) for x in ops)
        elif o in ("G","K","SC","SCN","CS"): col=None
        elif o=="w": w=f(ops[0])
        elif o=="d": dash=(tuple(round(f(x),2) for x in ops[0]),)
        elif o=="gs" and res is not None and "/ExtGState" in res:
            g=res.ExtGState.get(ops[0])
            if g is not None:
                if "/LW" in g: w=f(g.LW)
                if "/D" in g: dash=(tuple(round(f(x),2) for x in g.D[0]),)
        elif o in ("m","l"): pts.append((f(ops[0]),f(ops[1])))
        elif o in ("c","v","y"):
            v=[f(z) for z in ops]; pts+=[(v[i],v[i+1]) for i in range(0,len(v),2)]
        elif o=="re":
            x,y,ww,hh=(f(z) for z in ops); pts+=[(x,y),(x+ww,y+hh)]
        elif o=="Do" and ops and res is not None and "/XObject" in res:
            xo=res.XObject.get(ops[0])
            if xo is not None and xo.get("/Subtype")==Name.Form:
                m=xo.get("/Matrix"); fm=(1,0,0,1,0,0) if m is None else tuple(f(x) for x in m)
                recs+=collect(xo,xo.get("/Resources") or res,mul(fm,ctm),gs,out,(tag,idx))
        if o in ("S","s","B","b","B*","b*"):
            if pts and dash and len(dash[0])>0:
                xs=[ctm[0]*x+ctm[2]*y+ctm[4] for x,y in pts]; ys=[ctm[1]*x+ctm[3]*y+ctm[5] for x,y in pts]
                key=(round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1),len(pts),col,round(w*abs(ctm[0]),2),dash)
                if max(xs)-min(xs)>14 and max(ys)-min(ys)>9: recs.append((key,xo_ref(stream),idx,o))
            pts=[]
        elif o in ("f","F","f*","n"): pts=[]
    return recs
_refs={}
def xo_ref(s): return id(s)
all_streams={}
def run():
    for pg in pdf.pages:
        cs=pg.Contents if isinstance(pg.Contents,Array) else [pg.Contents]
        tmp=pdf.make_stream(b"\n".join(c.read_bytes() for c in cs))
        # gather per-page: flatten forms by processing each stream separately but with page-wide key counts
        pages_recs=[]
        streams=[]   # (stream_obj, ins list, is_page)
        def gather(stream,res,ctm,is_page):
            ins=list(pikepdf.parse_content_stream(stream)); sid=len(streams); streams.append([stream,ins,is_page,False])
            st=[]; pts=[]; col=None; w=1.0; dash=None
            for idx,(ops,op) in enumerate(ins):
                o=str(op)
                if o=="q": st.append((ctm,col,w,dash))
                elif o=="Q":
                    if st: ctm,col,w,dash=st.pop()
                elif o=="cm": ctm=mul(tuple(f(x) for x in ops),ctm)
                elif o=="RG": col=tuple(round(f(x),2) for x in ops)
                elif o in ("G","K","SC","SCN","CS"): col=None
                elif o=="w": w=f(ops[0])
                elif o=="d": dash=tuple(round(f(x),2) for x in ops[0])
                elif o=="gs" and res is not None and "/ExtGState" in res:
                    g=res.ExtGState.get(ops[0])
                    if g is not None:
                        if "/LW" in g: w=f(g.LW)
                        if "/D" in g: dash=tuple(round(f(x),2) for x in g.D[0])
                elif o in ("m","l"): pts.append((f(ops[0]),f(ops[1])))
                elif o in ("c","v","y"):
                    v=[f(z) for z in ops]; pts+=[(v[i],v[i+1]) for i in range(0,len(v),2)]
                elif o=="re":
                    x,y,ww,hh=(f(z) for z in ops); pts+=[(x,y),(x+ww,y+hh)]
                elif o=="Do" and ops and res is not None and "/XObject" in res:
                    xo=res.XObject.get(ops[0])
                    if xo is not None and xo.get("/Subtype")==Name.Form:
                        m=xo.get("/Matrix"); fm=(1,0,0,1,0,0) if m is None else tuple(f(x) for x in m)
                        gather(xo,xo.get("/Resources") or res,mul(fm,ctm),False)
                if o in ("S","s","B","b","B*","b*"):
                    if pts and dash:
                        xs=[ctm[0]*x+ctm[2]*y+ctm[4] for x,y in pts]; ys=[ctm[1]*x+ctm[3]*y+ctm[5] for x,y in pts]
                        if max(xs)-min(xs)>14 and max(ys)-min(ys)>9:
                            key=(round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1),len(pts),col,round(w*abs(ctm[0]),2),dash)
                            pages_recs.append((key,sid,idx,o))
                    pts=[]
                elif o in ("f","F","f*","n"): pts=[]
        gather(tmp,pg.get("/Resources"),(1,0,0,1,0,0),True)
        last={}
        for n,(key,sid,idx,o) in enumerate(pages_recs): last[key]=n
        for n,(key,sid,idx,o) in enumerate(pages_recs):
            if last[key]!=n:
                ops,op=streams[sid][1][idx]
                streams[sid][1][idx]=(ops,Operator("f" if str(op) in ("B","b") else ("f*" if str(op) in ("B*","b*") else "n")))
                streams[sid][3]=True; cnt[0]+=1
        for stream,ins,is_page,changed in streams:
            if not changed: continue
            if is_page: pg.Contents=pdf.make_stream(pikepdf.unparse_content_stream(ins))
            else:
                stream.write(pikepdf.unparse_content_stream(ins))
                for kk in ("/Filter","/DecodeParms"):
                    if kk in stream: del stream[kk]
run()
pdf.save(dst,compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate,recompress_flate=True)
print("duplicate strokes removed",cnt[0])
