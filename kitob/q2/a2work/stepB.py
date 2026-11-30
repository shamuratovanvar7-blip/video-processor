import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2/a2work')
import pymupdf, numpy as np, io
from PIL import Image, ImageDraw
from b_fix import load, png, fade_cut, round_cut, SRC
def apply(doc):
    log={}
    # 40/41 fades
    for x in (1459,1463,1467,1469,1473,1486):
        im=load(doc,x); n,l=(fade_cut(im) if x==1459 else round_cut(im)); log[x]=l
        pg=[p for p in doc if any(i[0]==x for i in p.get_images())][0]
        pg.replace_image(x,stream=png(n))
    # page 32 (index 31): erase arrow stub, vector circle
    x=1449; im=load(doc,x); a=np.array(im).astype(float)
    cx,cy,R=527.12,2094.0,64.5
    yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
    d=np.hypot(xx-cx,yy-cy)
    box=(xx>=385)&(xx<=505)&(yy>=2098)&(d>R+6.5)
    a[box]=255
    tl=(xx>=385)&(xx<=520)&(yy>=2098)&(a[:,:,1]-a[:,:,0]>35)&(a[:,:,1]>=a[:,:,2]-12)
    a[tl]=255
    im2=Image.fromarray(a.astype('uint8'))
    pg=doc[31]; pg.replace_image(x,stream=png(im2))
    r=pg.get_image_info(xrefs=True)[0]['bbox']
    sx=(r[2]-r[0])/2336; sy=(r[3]-r[1])/2160
    sh=pg.new_shape()
    sh.draw_circle(pymupdf.Point(r[0]+cx*sx,r[1]+cy*sy),R*sx)
    sh.finish(color=(30/255,42/255,92/255),fill=None,width=8.0*sx)
    sh.commit()
    # page 34 (index 33)
    x=1450; im=load(doc,x); a=np.array(im).astype(np.uint8)
    # 1) vertical line gap
    a[1103:1201,666:682]=a[1005:1103,666:682][:98]
    # 2) box 3 bottom: flipped top
    B=1806; h=75
    for j in range(h+1):
        a[B-j,2500:3700]=a[1570+j,2500:3700]
    a[B+1:,2500:3700]=255
    # 3) brace bottom: flipped top end
    hb=85
    for j in range(hb+1):
        a[B-j,3690:3800]=a[1238+j,3690:3800]
    a[B+1:,3690:3800]=255
    pg=doc[33]; pg.replace_image(x,stream=png(Image.fromarray(a)))
    r=pg.get_image_info(xrefs=True)[0]['bbox']
    sx=(r[2]-r[0])/3800; sy=(r[3]-r[1])/1816
    # brace tip triangle beyond right edge
    sh=pg.new_shape()
    P=lambda px,py: pymupdf.Point(r[0]+px*sx,r[1]+py*sy)
    sh.draw_polyline([P(3798.5,1522.6),P(3816,1529),P(3798.5,1535.4)])
    sh.finish(color=None,fill=tuple(c/255 for c in a[1529,3780]) if False else (31/255,42/255,92/255),closePath=True)
    sh.commit()
    return log
if __name__=='__main__':
    d=pymupdf.open(SRC); print(apply(d)); d.save('/tmp/a2/stepB.pdf')
