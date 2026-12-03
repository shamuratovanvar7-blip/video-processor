import warnings; warnings.filterwarnings("ignore")
import fitz,numpy as np,sys
d=fitz.open(sys.argv[1]); S=100/72
def edges(i):
    p=d[i-1]; pm=p.get_pixmap(dpi=100); a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3].astype(int)
    cy=(a[:,:,0]<90)&(a[:,:,1]>160)&(a[:,:,2]>210)
    out=[]
    for y in range(int(60*S),int(790*S)):
        x0=int(43*S) if cy[y,int(43*S):int(60*S)].any() else int(57*S)
        row=cy[y,x0:x0+int(480*S)].sum()
        if row>0.30*480*S: out.append(round(y/S,1))
    m=[]
    for y in out:
        if m and y-m[-1][-1]<2.5: m[-1].append(y)
        else: m.append([y])
    return [round(sum(g)/len(g),1) for g in m]
for n in map(int,sys.argv[2:]): print(n,edges(n))
