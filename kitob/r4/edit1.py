import sys,fitz,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/r4"); sys.path.insert(0,"/home/user/video-processor/kitob/tools")
from h3o import H3O
R=fitz.Rect
SRC="Kimyo_3-qism_yakuniy_v39.pdf"
A=fitz.open(SRC)
# --- A: H3O+ redraw + caption fix on p86
H3O(A[85])
B=fitz.open(SRC); B.delete_page(-1) if False else None
# working doc W = copy of A
A.save("r4/_A.pdf"); S=fitz.open("r4/_A.pdf"); W=fitz.open("r4/_A.pdf")
def white(p,r): p.draw_rect(R(r),color=None,fill=(1,1,1),width=0)
def put(p,dest_top,sp,clip,dx=0):
    c=R(clip); p.show_pdf_page(R(c.x0+dx,dest_top,c.x1+dx,dest_top+c.height),S,sp,clip=c)
# --- p80: remove cards 4,5 ; pill+scheme+card7 to top
p=W[79]; white(p,(30,66,565,790)); put(p,79,79,(30,380,565,785))
# --- p85/86: definition text to p85, p86 content up
put(W[84],624,85,(35,74,560,114))
p=W[85]; white(p,(30,66,565,790)); put(p,70,85,(30,114,565,781))
# --- p87: K4 + Cu on one page
p=W[86]; white(p,(30,100,565,790))
put(p,108,86,(30,168,565,499))       # K4 card upto bullets 1-2
put(p,108+(499-168),86,(30,530,565,553))
y=108+(499-168)+23+10
put(p,y,87,(30,74,565,358),dx=14)
put(p,y+(358-74),87,(30,392,565,408),dx=14)
# --- p88: CO + complex up
p=W[87]; white(p,(30,66,565,790)); put(p,74,87,(30,412,565,785))
import reaction_style as rs
white(W[85],(30,733.8,600,739))
p=W[85]; white(p,(279,423,486,441))
tw=fitz.TextWriter(p.rect,color=(0.84,0.16,0.16)); tw.append((280.5,436),"Egri o‘q",font=rs.STIX,fontsize=11); x=280.5+rs.STIX.text_length("Egri o‘q",fontsize=11); tw.write_text(p)
tw=fitz.TextWriter(p.rect,color=(0,0,0)); tw.append((x,436)," donordan akseptorga yo‘naladi.",font=rs.STIX,fontsize=11); tw.write_text(p)
# --- p94/95: halogen card up
put(W[93],418,94,(30,66,565,336),dx=14)
p=W[94]; white(p,(30,66,565,790)); put(p,74,94,(30,340,565,582))
W.save("r4/e1.pdf")
for n in (80,85,86,87,88,94,95): W[n-1].get_pixmap(dpi=55).save(f"r4/e1_{n}.png")
