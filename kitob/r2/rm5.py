import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import numpy as np, pymupdf, textfix as tf
d=pymupdf.open("Kimyo_3-qism_yakuniy_v14.pdf")
def rows(p):
    pm=p.get_pixmap(dpi=72,alpha=False); A=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    return (np.abs(A[:,30:570]-255).max(2)>12).any(1)
def remove_band(pg,a,b,extra_keep_top=None):
    """erase y in [a,b) of body and move everything below b up to a"""
    p=d[pg-1]; src=pymupdf.open(); src.insert_pdf(d,from_page=pg-1,to_page=pg-1)
    p.add_redact_annot(pymupdf.Rect(30,a,570,780)); 
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    h=b-a
    p.show_pdf_page(pymupdf.Rect(30,a,570,780-h),src,0,clip=pymupdf.Rect(30,b,570,780))
def band_after(pg,card_bottom):
    r=rows(d[pg-1]); y=int(card_bottom)+3
    while y<778 and not r[y]: y+=1
    return y
# p13 card 1 (tarqalishi), p14 card 2, p18 card 2
for pg,(a,cb) in {13:(71,182),14:(71,201),18:(256,386)}.items():
    b=band_after(pg,cb); print(pg,"cut",a,b); remove_band(pg,a,b-0.0)
# p3: just the teal text box (white behind)
p=d[2]
for dr in p.get_drawings():
    r=dr["rect"]
    if 280<r.x0<340 and 215<r.y0<260 and 70<r.width<140 and dr.get("fill") and dr["fill"][0]>0.8 and dr["fill"][2]>0.9:
        print("p3 box",[round(v,1) for v in r]); p.draw_rect(r+(-1,-1,1,1),color=None,fill=(1,1,1),overlay=True)
d.save("r2/t3_rm.pdf",garbage=4,deflate=True,clean=True)
d=pymupdf.open("r2/t3_rm.pdf")
from PIL import Image
ims=[]
for pg in (3,13,14,18):
    pm=d[pg-1].get_pixmap(dpi=50); ims.append(Image.frombytes("RGB",(pm.width,pm.height),pm.samples))
s=Image.new("RGB",(sum(i.width for i in ims),ims[0].height),"white"); x=0
for i in ims: s.paste(i,(x,0)); x+=i.width
s.save("/tmp/claude-0/rm4b.png")
