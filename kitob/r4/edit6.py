import sys,fitz,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import assemble_reactions as ar
R=fitz.Rect
F="Kimyo_3-qism_yakuniy_v44.pdf"
S=fitz.open(F);W=fitz.open(F)
p=W[93]; p.draw_rect(R(30,66,565,790),color=None,fill=(1,1,1),width=0)
cur=74
for si,y0,y1,gap in ((93,74,304,0),(94,74,324,10),(95,74,274,10)):
    top=cur+gap; c=R(30,y0-2,565,y1+2)
    # x alignment with the first block
    p.show_pdf_page(R(c.x0,top-2,c.x1,top-2+c.height),S,si,clip=c); cur=top+(y1-y0)
print("end",cur)
W.delete_pages([94,95])
for i in range(94,len(W)): ar.renumber(W[i],i+1+203)
W.save("r4/e6.pdf")
for n in (94,95,105): W[n-1].get_pixmap(dpi=45).save(f"r4/s{n}.png")
print(len(W))
