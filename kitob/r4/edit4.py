import fitz,warnings;warnings.filterwarnings("ignore")
R=fitz.Rect
S=fitz.open("Kimyo_3-qism_yakuniy_v42.pdf");W=fitz.open("Kimyo_3-qism_yakuniy_v42.pdf")
def put(p,top,sp,clip,dx=0):
    c=R(clip);p.show_pdf_page(R(c.x0+dx,top,c.x1+dx,top+c.height),S,sp,clip=c)
p=W[89]
put(p,332.4,90,(30,72,565,107),dx=-14)
put(p,364.2,90,(30,110,565,312),dx=-14)
put(p,565.0,90,(30,314,565,532),dx=-14)
q=W[90]; q.draw_rect(R(30,66,565,790),color=None,fill=(1,1,1),width=0); put(q,74,90,(30,536,565,785))
W.save("r4/e4.pdf")
for n in (90,91): W[n-1].get_pixmap(dpi=55).save(f"r4/m{n}.png")
