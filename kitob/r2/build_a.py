import json, io, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
from PIL import Image
src,dst=sys.argv[1:3]
d=pymupdf.open(src); S=4
# --- stray Dalton balls (3-qism pages 7,9,13,15,17)
log=json.load(open("/tmp/claude-0/dal.pdf.json"))
boxes=[b for b in log if b[0] in (7,9,13,15,17)]
for pg in sorted({b[0] for b in boxes}):
    p=d[pg-1]; pm=p.get_pixmap(dpi=72*S,alpha=False); A=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    r,g,b=A[...,0],A[...,1],A[...,2]; cy=(b>200)&(g>175)&(r<150)&(b-r>60)
    rowc=cy[:,int(40*S):int(560*S)].sum(1); colc=cy[int(64*S):int(780*S)].sum(0)
    words=p.get_text("words")
    for _,x0,y0,x1,y1,_ in [t for t in boxes if t[0]==pg]:
        ya,yb=y0-6,y1+6
        for w in words:
            if x0-8<w[0]<x1+8:
                if w[3]>ya and w[3]<y0: ya=w[3]+1
                if w[1]<yb and w[1]>y1: yb=w[1]-1
        R=pymupdf.Rect(x0-4,ya,x1+4,yb)
        p.draw_rect(R,color=None,fill=(1,1,1),overlay=True)
        X0,X1,Y0,Y1=int(R.x0*S),int(R.x1*S),int(R.y0*S),int(R.y1*S)
        m=cy[Y0:Y1,X0:X1].copy(); keep=np.zeros(m.shape,bool)
        for yy in range(m.shape[0]):
            if rowc[Y0+yy]>=60*S*0.8: keep[yy,:]=True
        for xx in range(m.shape[1]):
            if colc[X0+xx]>=40*S: keep[:,xx]=True
        m&=keep
        if m.any():
            rgba=np.zeros(m.shape+(4,),np.uint8); rgba[...,:3]=A[Y0:Y1,X0:X1]; rgba[...,3]=m*255
            bio=io.BytesIO(); Image.fromarray(rgba,"RGBA").save(bio,"PNG"); p.insert_image(R,stream=bio.getvalue(),overlay=True)
# --- p3: centre the figure and the Rutherford box
p=d[2]; srcd=pymupdf.open(); srcd.insert_pdf(d,from_page=2,to_page=2)
FIG=pymupdf.Rect(50,197,280,289); BOX=pymupdf.Rect(425,197,548,289)
for R in (FIG,BOX): p.add_redact_annot(R)
p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
p.draw_rect(pymupdf.Rect(50,197,550,289),color=None,fill=(1,1,1),overlay=True)
p.show_pdf_page(pymupdf.Rect(FIG.x0+62,FIG.y0,FIG.x1+62,FIG.y1),srcd,0,clip=FIG)
p.show_pdf_page(pymupdf.Rect(BOX.x0-62,BOX.y0,BOX.x1-62,BOX.y1),srcd,0,clip=BOX)
d.save(dst,garbage=4,deflate=True,clean=True)
