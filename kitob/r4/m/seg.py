import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m')
from mlib import *
def segs(p,top=70,bot=782,mingap=6):
    Z=2;pix=p.get_pixmap(matrix=fitz.Matrix(Z,Z),clip=R(0,top,p.rect.width,bot))
    rows=[]
    for yy in range(pix.height):
        dark=False
        for xx in range(20,pix.width-20,2):
            q=pix.pixel(xx,yy)
            if sum(q)<735: dark=True;break
        rows.append(dark)
    out=[];start=None;run=0
    for k,dk in enumerate(rows+[False]*40):
        if dk:
            if start is None: start=k
            run=0;last=k
        elif start is not None:
            run+=1
            if run>=mingap*Z: out.append((top+start/Z,top+(last+1)/Z));start=None
    return out
if __name__=='__main__':
    d=fitz.open('p1.pdf')
    for pn in range(int(sys.argv[1]),int(sys.argv[2])+1):
        print(pn,[(round(a,1),round(b,1),round(b-a)) for a,b in segs(d[pn-436])])
