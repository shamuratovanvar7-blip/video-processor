import sys,json,numpy as np
from PIL import Image
NAVY=[0.122,0.165,0.361]
def build(xref,specs,thr=120,dark=True):
    im=np.array(Image.open(f"x{xref}.png").convert("RGB")).astype(int)
    out=[]
    for sp in specs:
        x0,y0,x1,y1,text=sp[:5]; opt=dict(sp[5]) if len(sp)>5 else {}
        sub=im[y0:y1,x0:x1]
        t=opt.pop("snap",thr)
        m=(sub.max(2)<t) if not opt.get("light") else (sub.min(2)>t)
        opt.pop("light",None)
        ys,xs=np.where(m)
        if len(xs)<10: print("EMPTY",text,sp[:4]); continue
        b=[int(xs.min()+x0),int(ys.min()+y0),int(xs.max()+1+x0),int(ys.max()+1+y0)]
        opt.setdefault("color",NAVY)
        e=opt.pop("exp",0)
        b=[b[0]-e,b[1],b[2]+e,b[3]+opt.pop("eyb",0)]
        out.append(dict(box=b,text=text,**opt))
    json.dump(out,open(f"items_{xref}.json","w"),ensure_ascii=False)
    print(xref,len(out),"items")
