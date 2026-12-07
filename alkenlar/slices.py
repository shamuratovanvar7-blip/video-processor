import numpy as np, glob, json
from PIL import Image
S='/tmp/claude-0/s/548348098423/scratchpad'
fs=sorted(glob.glob(S+'/r144/p-*.png'))
k=144/72
res={}
for i,f in enumerate(fs):
    a=np.array(Image.open(f).convert('L')).astype(int)
    x0,x1=int(40*k),int(555*k)
    y0,y1=int(55*k),int(785*k)
    nonw=(a[y0:y1,x0:x1]<235).any(axis=1)
    runs=[];start=None
    for j,v in enumerate(nonw):
        if v and start is None: start=j
        if not v and start is not None: runs.append([start,j]);start=None
    if start is not None: runs.append([start,len(nonw)])
    merged=[]
    for r in runs:
        if merged and r[0]-merged[-1][1] < 3*k: merged[-1][1]=r[1]
        else: merged.append(r)
    sl=[(round((r[0]+y0)/k,1),round((r[1]+y0)/k,1)) for r in merged if (r[1]-r[0])>2*k]
    res[52+i]=sl
    print(52+i,[ (a_,b_,round(b_-a_)) for a_,b_ in sl])
json.dump(res,open(S+'/slices.json','w'))
