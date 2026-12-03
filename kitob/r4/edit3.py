import fitz,numpy as np,warnings;warnings.filterwarnings("ignore")
R=fitz.Rect
S=fitz.open("Kimyo_3-qism_yakuniy_v41.pdf");W=fitz.open("Kimyo_3-qism_yakuniy_v41.pdf")
def x0(p,y0,y1):
    pm=p.get_pixmap(dpi=100,clip=R(0,y0,595,y1));a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3].astype(int)
    return np.where(((a[:,:,0]<100)&(a[:,:,1]>160)&(a[:,:,2]>210)).sum(0)>pm.h*0.3)[0][0]*.72
dx=x0(S[88],180,330)-x0(S[89],100,330); print(dx)
def put(p,top,sp,clip,dx=0):
    c=R(clip);p.show_pdf_page(R(c.x0+dx,top,c.x1+dx,top+c.height),S,sp,clip=c)
p=W[88]; p.draw_rect(R(30,66,565,790),color=None,fill=(1,1,1),width=0); put(p,70,88,(30,90,565,497)); put(p,484,89,(30,70,565,358),dx)
q=W[89]; q.draw_rect(R(30,66,565,790),color=None,fill=(1,1,1),width=0); put(q,74,89,(30,366,565,785))
W.save("r4/e3.pdf")
for n in (89,90): W[n-1].get_pixmap(dpi=55).save(f"r4/k{n}.png")
