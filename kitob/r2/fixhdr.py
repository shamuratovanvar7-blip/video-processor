import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import numpy as np, pymupdf, textfix as tf
FONT=tf.FONT
d=pymupdf.open("Kimyo_3-qism_yakuniy_v12.pdf"); n=0
for pg in range(82,112):
    p=d[pg-1]
    pm=p.get_pixmap(dpi=72,alpha=False); A=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    sp=[s for s in tf.page_spans(p) if s["bbox"][3]<62]
    stray=[s for s in sp if s["text"].strip() in ("‘","’")]
    lab=[s for s in sp if s["text"].startswith("Kimyoviy") or s["text"].strip() in ("lanish",)]
    # label groups by line id
    groups={}
    for s in sp:
        if s["lid"] in {x["lid"] for x in lab}: groups.setdefault(s["lid"],[]).append(s)
    vis=None
    for lid,g in groups.items():
        g.sort(key=lambda s:s["bbox"].x0); x0=g[0]["bbox"].x0; y=int((g[0]["bbox"].y0+g[0]["bbox"].y1)/2)
        px=A[y,max(0,int(x0)-3)]
        if px[0]>240 and px[1]>240 and px[2]<140: vis=g
    for s in stray: p.add_redact_annot(pymupdf.Rect(s["bbox"].x0-0.3,s["bbox"].y0,s["bbox"].x1+0.3,s["bbox"].y1))
    if vis:
        g=vis; r=pymupdf.Rect(min(s["bbox"].x0 for s in g)-0.3,min(s["bbox"].y0 for s in g),max(s["bbox"].x1 for s in g)+0.3,max(s["bbox"].y1 for s in g)); p.add_redact_annot(r)
        col=tuple((g[0]["color"]>>sh&255)/255 for sh in (16,8,0)); size=g[0]["size"]; oy=g[0]["origin"][1]; x=g[0]["bbox"].x0
        total=r.width-0.6; txt="Kimyoviy bog‘lanish"
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    if vis:
        nat=sum(FONT.text_length(c,fontsize=size) for c in txt); sp_=(total-nat)/(len(txt)-1)
        sp_=max(-0.2,min(0.6,sp_)); w=pymupdf.TextWriter(p.rect,color=col)
        for ch in txt:
            w.append((x,oy),ch,font=FONT,fontsize=size); x+=FONT.text_length(ch,fontsize=size)+sp_
        w.write_text(p); n+=1
print("fixed",n)
d.save("r2/t3_hdr.pdf",garbage=4,deflate=True,clean=True)
d=pymupdf.open("r2/t3_hdr.pdf")
d[81].get_pixmap(dpi=120,clip=pymupdf.Rect(0,0,595,62)).save("/tmp/claude-0/h82b.png"); d[82].get_pixmap(dpi=120,clip=pymupdf.Rect(0,0,595,62)).save("/tmp/claude-0/h83b.png")
