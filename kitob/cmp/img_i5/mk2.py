import json
NAVY=[0.122,0.161,0.361]; PINK=[0.863,0.32,0.482]; BLUE=[0.424,0.42,0.922]; RED=[0.839,0.157,0.224]
def dump(xref,items):
    json.dump(items,open(f"items_{xref}.json","w"),ensure_ascii=False); print(xref,len(items),"items")
def I(box,text,color=NAVY,**k):
    d=dict(box=list(box),text=text,color=color); d.update(k); return d
import numpy as np
from PIL import Image
_c={}
def snap(xref,box,cls="dark"):
    if xref not in _c: _c[xref]=np.array(Image.open(f"x{xref}.png").convert("RGB")).astype(int)
    im=_c[xref]; x0,y0,x1,y1=box; sub=im[y0:y1,x0:x1]
    m=sub.max(2)<120 if cls=="dark" else sub.min(2)<150
    ys,xs=np.where(m)
    return [int(xs.min()+x0),int(ys.min()+y0),int(xs.max()+1+x0),int(ys.max()+1+y0)]
def name(xref,box,text,scale,f=0.96,color=NAVY,desc=None,**k):
    b=snap(xref,box); h=b[3]-b[1]
    desc=any(c in text for c in "gjpqy,;()") if desc is None else desc
    size=h*scale*(0.8 if desc else 1.0)/0.68*f
    return I(box,text,color,size=round(size,2),**k)
def line_item(xref,region,text,scale,cap_px,baseline_px,bold=True,color=NAVY,align="left",**k):
    b=snap(xref,region)
    size=cap_px*scale/0.662
    plain=text.replace("^{","").replace("}","")
    d=any(c in plain for c in "gjpqy,;")
    pad=(baseline_px-b[3])*scale+(0.21*size if d else 0.0)
    return I(region,text,color,size=round(size,2),baseline_pad=round(pad,3),bold=bold,align=align,**k)
TEAL=[0.18,0.55,0.55]
def ib(x0,y0,x1,y1,text="IB"): return I((x0,y0,x1,y1),text,TEAL,bold=True)
def qs(x0,y0,x1,y1,text="QSKB"): return I((x0,y0,x1,y1),text,PINK,bold=True)
