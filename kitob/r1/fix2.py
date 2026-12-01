import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, textfix as tf
FONT=tf.FONT
d=pymupdf.open("r1/s3_in_fixed.pdf") if False else pymupdf.open("r1/s3_merged.pdf")
p=d[48]
sp=[s for s in tf.page_spans(p) if 305<s["bbox"].y0<340 and s["bbox"].x0>125]
print([s["text"] for s in sp])
p.add_redact_annot(pymupdf.Rect(126,307,292,340)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
tw=pymupdf.TextWriter(p.rect,color=(0,0,0))
def width(t,size): return sum(FONT.text_length(c,fontsize=size) for c in t)
def put(x,y,t,size):
    for ch in t:
        tw.append((x,y),ch,font=FONT,fontsize=size); x+=FONT.text_length(ch,fontsize=size)
    return x
S=[s for s in sp]
# numerators / denominators centred on their bars
bars=[(127.5,194.3),(212.3,288.0)]
num=[s for s in S if s["text"]=="m(atom E)"]
for s,(bx0,bx1) in zip(num,bars):
    w=width(s["text"],s["size"]); put((bx0+bx1)/2-w/2,317.2,s["text"],s["size"])
put((127.5+194.3)/2-width("1 m.a.b",11)/2,335.0,"1 m.a.b",11)
parts=[("1/12 · m(",11,0),("12",8.2,-4.1),("C)",11,0)]
tot=sum(width(t,sz) for t,sz,_ in parts); x=(212.3+288.0)/2-tot/2
for t,sz,dy in parts: x=put(x,335.0+dy,t,sz)
eq=[s for s in S if s["text"]==" = "][0]; put(203.3-width("=",11)/2,eq["origin"][1],"=",11)
tw.write_text(p)
d.save("r1/s3_fixed.pdf",garbage=4,deflate=True,clean=True)
p.get_pixmap(dpi=300,clip=pymupdf.Rect(70,300,420,345)).save("/tmp/claude-0/f49b.png")
