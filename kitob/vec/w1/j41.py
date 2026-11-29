import sys, json; sys.path.insert(0,'.')
import pymupdf, numpy as np, vectorize as vz
V5=pymupdf.open("../../Kimyo_1-qism_yakuniy_v5.pdf")
F=json.load(open("fig_v7.json"))
def job(doc, pn, fi, labels_idx, texts, size_pt, grey_idx=(), cap=0.88, rimw=0.08, rim=(55,55,62), check=None, apply=True, extra_each=None, spec_scale=1.0, lab_col=(17,17,17), cover=None, prof_mode=True):
    f=F[str(pn)][fi]; rect=tuple(round(v) for v in f["rect"])
    ref,_=vz.render_ref(V5,pn,rect)
    s=ref.shape[1]/(rect[2]-rect[0])
    circ=[]; ex=[]
    for i,(n,cx,cy,r) in enumerate(f["circles"]):
        rr=r+(3.6 if r>100 else 2.0)
        circ.append((cx,cy,rr))
        e=dict(rim=rim,rim_w=(0.06 if rr>100 else 0.11),prof_cap=cap,focal=(cx-0.25*rr,cy-0.25*rr) if rr>100 else (cx-0.2*rr,cy-0.2*rr))
        if i in grey_idx: e["spec_auto"]=True
        if i in labels_idx: e["ignore"]=[(cx-0.62*rr,cy-0.5*rr,cx+0.62*rr,cy+0.5*rr)]
        if extra_each and i in extra_each: e.update(extra_each[i])
        if prof_mode:
            import numpy as _np
            fx_,fy_=(cx-0.3*rr,cy-0.3*rr) if rr>100 else (cx-0.25*rr,cy-0.25*rr)
            Hh,Ww=ref.shape[:2]
            cols=[]
            for q in range(12):
                t=q/11*0.9; vals=[]
                for a_ in _np.deg2rad(_np.linspace(10,80,31)):
                    ux,uy=_np.cos(a_),_np.sin(a_)
                    bx,by=fx_-cx,fy_-cy; b=bx*ux+by*uy; c=bx*bx+by*by-rr*rr
                    se=-b+_np.sqrt(b*b-c)
                    x=int(round(fx_+ux*se*t)); y=int(round(fy_+uy*se*t))
                    vals.append(ref[min(y,Hh-1),min(x,Ww-1)])
                vals=_np.array(vals); lum=vals@_np.array([.3,.59,.11])
                keep=vals[lum>=_np.percentile(lum,60)]
                cols.append(_np.median(keep,axis=0))
            L=[float(c@_np.array([.3,.59,.11])) for c in cols]
            for q in range(1,len(cols)-1):
                if L[q] < min(L[q-1],L[q+1])-20: cols[q]=(cols[q-1]+cols[q+1])/2; L[q]=float(cols[q]@_np.array([.3,.59,.11]))
            e['prof_manual']=cols+[cols[-1]]; e['focal']=(fx_,fy_); e.pop('prof_cap',None)
            if rr>100: e['spec_off']=True
            if i in grey_idx and rr<100: e.pop('spec_auto',None); e['spec_manual']=dict(c=(cx-0.33*rr,cy-0.36*rr),rx=0.2*rr/1.25,ry=0.17*rr/1.25,angle=-30); e['spec_core']=1
        ex.append(e)
    labs=[dict(text=t,c=(circ[i][0],circ[i][1]),size_px=size_pt*s,color=lab_col) for i,t in zip(labels_idx,texts)]
    return vz.replace(doc,pn,rect,circ,labels=labs,check_png=check,refine_span=6,extra=ex,ref_doc=V5,cover=cover,apply=apply,spec_scale=spec_scale)
if __name__=="__main__":
    d=pymupdf.open("../../Kimyo_1-qism_yakuniy_v7.pdf")
    print(job(d,41,0,[0,1,2,3],["N","H","P","O"],9.46,grey_idx=(1,)+tuple(range(7,19)),check="p41_chk.png",apply=True))
    print(job(d,42,0,[0,1,2],["Na","S","O"],9.28,check="p42_chk.png"))
    d.select([40,41]); d.save("p4142.pdf")
    for n,pg,r in ((41,0,(226,538,370,700)),(42,1,(212,109,358,211))):
        pymupdf.open("p4142.pdf")[pg].get_pixmap(dpi=300,clip=pymupdf.Rect(r)).save(f"p{n}_new.png")
