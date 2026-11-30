import sys,pymupdf
sys.path.insert(0,"/home/user/video-processor/kitob/tools"); sys.path.insert(0,"/home/user/video-processor/kitob/cmp/img_i4")
import imglabel as il
files={1:"Kimyo_1-qism_yakuniy_v30_yakuniy.pdf",2:"Kimyo_2-qism_yakuniy_v10_yakuniy.pdf",3:"Kimyo_3-qism_yakuniy_v7_yakuniy.pdf"}
import importlib
if sys.argv[1].endswith('.json'):
    import json; E=json.load(open(sys.argv[1])); args=sys.argv[2:]
else:
    mod=importlib.import_module(sys.argv[1]); E=getattr(mod,sys.argv[2]); args=sys.argv[3:]
only=set(int(x) for x in args)
for e in E:
    if only and e['xref'] not in only: continue
    d=pymupdf.open(files[e['file']])
    il.relabel(d,e['pages'],e['xref'],e['items'])
    import numpy as np,cv2
    rgb,_=il.load_rgba(pymupdf.open(files[e['file']]),e['xref'])
    best=None
    for p in e['pages']:
        pg=d[p-1]
        for r in pg.get_image_rects(e['xref']):
            if r.width<4: continue
            pm=pg.get_pixmap(dpi=36,clip=r,alpha=False)
            a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(float)
            b=cv2.resize(rgb,(pm.width,pm.height),interpolation=cv2.INTER_AREA).astype(float)
            err=np.abs(a-b).mean()
            if best is None or err<best[0]: best=(err,p,r)
    err,p,r=best; pg=d[p-1]; print(e['xref'],'page',p,'err',round(err,1))
    pg.get_pixmap(dpi=250,clip=r+(-4,-4,4,4)).save(f"cmp/img_i4/t_{e['xref']}.png")
    print("ok",e['xref'])
