import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, textfix as tf
FONT=tf.FONT
d=pymupdf.open("Kimyo_5-qism_yakuniy_v4_tiniq.pdf")
for pg,txt in ((53,"21.3-§ Kation bo‘yicha"),(54,"21.4-§ Anion bo‘yicha gidroliz")):
    p=d[pg-1]; sp=[s for s in tf.page_spans(p) if s["size"]>=24 and s["bbox"].y0>440 and (pg==53) or (pg==54 and s["size"]>=24 and s["bbox"].y0>640)]
    sp=[s for s in sp if s["size"]>=24]
    line=[s for s in sp if s["text"].strip() not in ("gidroliz",)] if pg==53 else sp
    x0=min(s["bbox"].x0 for s in line); x1=max(s["bbox"].x1 for s in line); oy=line[0]["origin"][1]; size=line[0]["size"]; col=tuple((line[0]["color"]>>sh&255)/255 for sh in (16,8,0))
    y0=min(s["bbox"].y0 for s in line); y1=max(s["bbox"].y1 for s in line)
    p.add_redact_annot(pymupdf.Rect(x0-1,y0,x1+1,y1)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    nat=sum(FONT.text_length(c,fontsize=size) for c in txt); sp_=((x1-x0)-nat)/(len(txt)-1); w=pymupdf.TextWriter(p.rect,color=col); x=x0
    for ch in txt:
        w.append((x,oy),ch,font=FONT,fontsize=size); x+=FONT.text_length(ch,fontsize=size)+sp_
    w.write_text(p); print(pg,round(sp_,2))
d.save("r2/q5_h.pdf",garbage=4,deflate=True,clean=True)
d=pymupdf.open("r2/q5_h.pdf")
from PIL import Image
ims=[]
for pg,y0,y1 in ((53,440,530),(54,640,700)):
    pm=d[pg-1].get_pixmap(dpi=60,clip=pymupdf.Rect(30,y0,570,y1)); ims.append(Image.frombytes("RGB",(pm.width,pm.height),pm.samples))
s=Image.new("RGB",(ims[0].width,sum(i.height+3 for i in ims)),(170,170,170)); y=0
for i in ims: s.paste(i,(0,y)); y+=i.height+3
s.save("/tmp/claude-0/hd5b.png")
