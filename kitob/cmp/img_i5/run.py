import sys, json
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, imglabel as il
xref=int(sys.argv[1]); dpi=int(sys.argv[2]) if len(sys.argv)>2 else 300
inp={e["xref"]:e for e in json.load(open("../imgedits/i5_input.json"))}
e=inp[xref]
items=json.load(open(f"items_{xref}.json"))
import numpy as np
from PIL import Image
_im=np.array(Image.open(f"x{xref}.png").convert("RGB")).astype(int)
for it in items:
    if "color" not in it:
        x0,y0,x1,y1=[int(v) for v in it["box"]]
        r=_im[y0:y1,x0:x1].reshape(-1,3); s=r.sum(1)
        # darkest pixels (dark text) -- for light text use brightest
        Y0,Y1,X0,X1=max(0,y0-8),y1+8,max(0,x0-8),x1+8; bg=np.median(np.concatenate([_im[Y0,X0:X1],_im[Y1-1,X0:X1],_im[Y0:Y1,X0],_im[Y0:Y1,X1-1]]),axis=0).sum()
        k=max(5,len(s)//40)
        idx=np.argsort(s)[:k] if bg>330 else np.argsort(-s)[:k]
        it["color"]=[round(float(c),3) for c in np.median(r[idx],axis=0)/255]
json.dump(items,open(f"final_{xref}.json","w"),ensure_ascii=False)
files={1:"Kimyo_1-qism_yakuniy_v30_yakuniy.pdf",2:"Kimyo_2-qism_yakuniy_v10_yakuniy.pdf",3:"Kimyo_3-qism_yakuniy_v7_yakuniy.pdf"}
d=pymupdf.open("../../"+files[e["file"]])
out=il.relabel(d,e["pages"],xref,items)
print(len(out),"drawn")
pg=d[e["pages"][0]-1]
b=pymupdf.Rect(e["bbox"])
pix=pg.get_pixmap(dpi=dpi,clip=b+(-3,-3,3,3)); pix.save(f"t{xref}.png")
# original for comparison
d0=pymupdf.open("../../"+files[e["file"]])
d0[e["pages"][0]-1].get_pixmap(dpi=dpi,clip=b+(-3,-3,3,3)).save(f"t{xref}_orig.png")
