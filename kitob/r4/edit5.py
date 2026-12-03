import fitz,numpy as np,warnings;warnings.filterwarnings("ignore")
R=fitz.Rect
F="Kimyo_3-qism_yakuniy_v43.pdf"
S=fitz.open(F);W=fitz.open(F)
def left(p,y0,y1):
    pm=p.get_pixmap(dpi=100,clip=R(0,y0,595,y1));a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3].astype(int)
    c=np.where((((a[:,:,0]<160)&(a[:,:,1]>150)&(a[:,:,2]>200)&(a[:,:,2]-a[:,:,0]>60))).sum(0)>pm.h*0.12)[0]; return c[0]*.72
def blank(p,y0): p.draw_rect(R(30,y0,565,790),color=None,fill=(1,1,1),width=0)
def stack(di,blocks,cursor,target,gap0=0):
    """blocks: (src_idx,y0,y1,gap,ref_band) ; target: left x for cards"""
    p=W[di]
    for si,y0,y1,gap,ref in blocks:
        dx=target-left(S[si],*ref)
        top=cursor+gap
        c=R(30,y0-2,565,y1+2)
        p.show_pdf_page(R(c.x0+dx,top-2,c.x1+dx,top-2+c.height),S,si,clip=c)
        cursor=top+(y1-y0)
    return cursor
# p91
t91=left(S[90],150,300)
blank(W[90],312)
c=stack(90,[(91,74.2,363.6,8,(120,350)),(91,435.6,599.0,8,(450,590))],308.9,t91); print("p91 ends",c)
# p92
blank(W[91],66)
tA=left(S[92],100,290)
c=stack(91,[(91,616.3,643.7,0,(450,590)),(92,75.6,302.4,4,(100,290)),(92,316.8,558.7,10,(330,550))],74,tA); print("p92",c)
# p93 <- p94
blank(W[92],66); t=left(S[93],150,400)
c=stack(92,[(93,75.6,103.7,0,(150,400)),(93,121.0,404.6,10,(150,400)),(93,425.5,685.4,10,(440,680))],74,t); print("p93",c)
# p94 <- p95
blank(W[93],66); t=left(S[94],100,300)
c=stack(93,[(94,81.4,311.8,0,(100,300))],74,t); print("p94",c)
# p95 <- p96 heading+card1
blank(W[94],66); t=left(S[95],150,320)
c=stack(94,[(95,75.6,119.5,0,(150,320)),(95,131.0,327.6,10,(150,320))],74,t); print("p95",c)
# p96 <- card 2
blank(W[95],66); t=left(S[95],350,530)
c=stack(95,[(95,339.1,539.3,0,(350,530))],74,t); print("p96",c)
W.save("r4/e5.pdf")
from PIL import Image
ims=[]
for n in (91,92,93,94,95,96):
    W[n-1].get_pixmap(dpi=40).save(f"r4/n{n}.png");ims.append(Image.open(f"r4/n{n}.png"))
m=Image.new("RGB",(sum(i.width for i in ims),ims[0].height),"white");x=0
for i in ims:m.paste(i,(x,0));x+=i.width
m.save("r4/n.png")
