import fitz,numpy as np,warnings;warnings.filterwarnings("ignore")
R=fitz.Rect
S=fitz.open("Kimyo_3-qism_yakuniy_v40.pdf");W=fitz.open("Kimyo_3-qism_yakuniy_v40.pdf")
def cols(p,y0,y1):
    pm=p.get_pixmap(dpi=100,clip=R(0,y0,595,y1));a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3].astype(int)
    c=np.where(((a[:,:,0]<100)&(a[:,:,1]>160)&(a[:,:,2]>210)).sum(0)>pm.h*0.3)[0]; return c[0]*.72,c[-1]*.72
x89=cols(S[88],100,300)[0]; x88=cols(S[87],100,300)[0]; dx=x88-x89; print(x89,x88)
def put(p,top,sp,clip,dx=0):
    c=R(clip);p.show_pdf_page(R(c.x0+dx,top,c.x1+dx,top+c.height),S,sp,clip=c)
p=W[87]; put(p,453,88,(30,70,565,345),dx)
q=W[88]; q.draw_rect(R(30,66,565,790),color=None,fill=(1,1,1),width=0); put(q,74,88,(30,346,565,785))
W.save("r4/e2.pdf")
for n in (88,89): W[n-1].get_pixmap(dpi=55).save(f"r4/g{n}.png")
