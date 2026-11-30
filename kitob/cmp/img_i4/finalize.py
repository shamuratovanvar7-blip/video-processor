import sys,json,pymupdf,numpy as np,cv2
sys.path.insert(0,"/home/user/video-processor/kitob/tools"); sys.path.insert(0,"/home/user/video-processor/kitob/cmp/img_i4")
import imglabel as il, refine as rf
from edits_a import E_A; from edits_b import E_B
E=E_A+E_B
docs={}
for e in E:
    d=docs.setdefault(e['file'],pymupdf.open(f"/home/user/video-processor/kitob/{rf.files[e['file']]}"))
    rgb,_=il.load_rgba(d,e['xref']); g=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
    for it in e['items']:
        if not it.pop('norefine',False):
            it['box']=[int(v) for v in rf.refine(g,it['box'],60)]
        if 'color' not in it:
            x0,y0,x1,y1=it['box']; reg=g[y0:y1,x0:x1].astype(float)
            bg,pol=il._bg_pol(np.pad(reg,1,mode='edge'))
            sc=pol*(bg-reg); idx=np.argsort(-sc.ravel())[:max(8,int(0.15*(sc>60).sum()))]
            cr=rgb[y0:y1,x0:x1].reshape(-1,3)[idx]
            it['color']=[round(float(v)/255,3) for v in np.median(cr,axis=0)]
        it['box']=[int(v) for v in it['box']]
        if 'color' in it: it['color']=list(it['color'])
json.dump(E,open("/home/user/video-processor/kitob/cmp/imgedits/i4_edits.json","w"),ensure_ascii=False,indent=1)
print(len(E),sum(len(e['items']) for e in E))
