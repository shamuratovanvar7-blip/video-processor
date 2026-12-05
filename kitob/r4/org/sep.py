# ortiqcha gorizontal ajratuvchi chiziqlarni (eski bo'linish izlari) oq bilan yopish
import fitz,numpy as np
from ana import Z
def find_lines(page):
    pm=page.get_pixmap(matrix=fitz.Matrix(Z,Z),clip=fitz.Rect(40,55,556,783))
    a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,pm.n)[:,:,:3].astype(int)
    nw=a.min(2)<235
    res=[]
    for y in range(pm.height):
        xs=np.where(nw[y])[0]
        if len(xs)>950 and 40+xs[0]/Z<51.8 and 40+xs[-1]/Z>543.2:
            # yupqa: ichki ustunlar (x 60..535) qo'shni qatorlarda bo'sh
            mid=slice(int((60-40)*Z),int((535-40)*Z))
            up=nw[max(0,y-2),mid].mean(); dn=nw[min(pm.height-1,y+2),mid].mean()
            if up<0.5 and dn<0.5: res.append(55+y/Z)
    return res
def clean(page):
    ys=find_lines(page)
    for y in ys:
        sh=page.new_shape();sh.draw_rect(fitz.Rect(51.45,y-0.7,543.85,y+1.0));sh.finish(fill=(1,1,1),color=None);sh.commit()
    return ys
