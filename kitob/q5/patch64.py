import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, textfix as tf
FONT=tf.FONT
d=pymupdf.open("q5/s6.pdf"); p=d[63]; sp=tf.page_spans(p)
def col(s): return tuple((s["color"]>>sh&255)/255 for sh in (16,8,0))
lab4=[s for s in sp if s["text"]=="+4" and s["bbox"].y0<400 and s["bbox"].x0<200][0]
lab0=[s for s in sp if s["text"]=="0" and s["bbox"].y0>440][0]
l1=[s for s in sp if s["lid"]==(19,1)]; l2=[s for s in sp if s["lid"]==(19,2)]
for s in [lab4,lab0]+l1+l2: p.add_redact_annot(pymupdf.Rect(s["bbox"].x0-0.3,s["bbox"].y0,s["bbox"].x1+0.3,s["bbox"].y1))
p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
def put(s,txt,x=None,center=None):
    tw=pymupdf.TextWriter(p.rect,color=col(s)); w=FONT.text_length(txt,fontsize=s["size"])
    x0=center-w/2 if center else (x if x is not None else s["bbox"].x0)
    tw.append((x0,s["origin"][1]),txt,font=FONT,fontsize=s["size"]); tw.write_text(p)
put(lab4,"+6",center=(lab4["bbox"].x0+lab4["bbox"].x1)/2); put(lab0,"−2",center=(lab0["bbox"].x0+lab0["bbox"].x1)/2)
put(l1[0],"topamiz: oltingugurt atomlaridan biri +6,",x=l1[0]["bbox"].x0)
put(l2[0],"ikkinchisi −2 O.D.ga ega (o‘rtachasi (+6 − 2)",x=l2[0]["bbox"].x0)
d.save("q5/s7.pdf",garbage=4,deflate=True,clean=True)
