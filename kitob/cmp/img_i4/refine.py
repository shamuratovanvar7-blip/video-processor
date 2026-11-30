import sys,pymupdf,numpy as np,cv2,json
sys.path.insert(0,"/home/user/video-processor/kitob/tools"); sys.path.insert(0,"/home/user/video-processor/kitob/cmp/img_i4")
import imglabel as il
files={1:"Kimyo_1-qism_yakuniy_v30_yakuniy.pdf",2:"Kimyo_2-qism_yakuniy_v10_yakuniy.pdf",3:"Kimyo_3-qism_yakuniy_v7_yakuniy.pdf"}
def refine(gray,box,thr=60):
    x0,y0,x1,y1=[int(v) for v in box]
    H,W=gray.shape
    reg=gray[y0:y1,x0:x1].astype(float)
    bg,pol=il._bg_pol(reg)
    raw=(pol*(bg-reg)>thr)
    rows=raw.any(1)
    # row runs
    runs=[];s=None
    for i,v in enumerate(rows):
        if v and s is None:s=i
        if not v and s is not None: runs.append((s,i));s=None
    if s is not None: runs.append((s,len(rows)))
    # merge runs separated by <=2
    m=[]
    for r in runs:
        if m and r[0]-m[-1][1]<=2: m[-1]=(m[-1][0],r[1])
        else: m.append(r)
    if not m: return box
    best=max(m,key=lambda r:r[1]-r[0])
    cols=raw[best[0]:best[1]].any(0); xs=np.where(cols)[0]
    nb=(x0+int(xs.min()),y0+best[0],x0+int(xs.max())+1,y0+best[1])
    return nb
if __name__=="__main__":
    import importlib
    mod=importlib.import_module(sys.argv[1]); E=getattr(mod,sys.argv[2])
    docs={}
    for e in E:
        d=docs.setdefault(e['file'],pymupdf.open(files[e['file']]))
        rgb,_=il.load_rgba(d,e['xref']); g=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
        for it in e['items']:
            if it.get('norefine'): continue
            nb=refine(g,it['box'],it.get('thr',60))
            if tuple(nb)!=tuple(it['box']): print(e['xref'],it['text'],it['box'],'->',nb)
            it['box']=[int(v) for v in nb]
    json.dump(E,open(sys.argv[3],"w"),ensure_ascii=False)
