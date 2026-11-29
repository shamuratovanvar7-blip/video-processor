import sys; sys.path.insert(0,'.')
import pymupdf, numpy as np, vectorize as vz, j41, j8, json
V7="../../Kimyo_1-qism_yakuniy_v7.pdf"; V5=j41.V5
doc=pymupdf.open(V7)
log={}
# --- 51
icons=[("H",107,314),("C",224,314),("N",341,314),("O",458,314),("Na",107,419),("Al",224,419),("Ca",341,419),("Fe",458,419)]
for t,x,y in icons:
    rect=(x,y,x+45,y+37)
    ref,_=vz.render_ref(V5,51,rect); s=ref.shape[1]/45
    cx,cy,r=22.5*s,19.1*s,15.1*s
    ex=[dict(rim=(112,112,132),rim_w=0.013,ignore=[(cx-0.6*r,cy-0.45*r,cx+0.6*r,cy+0.45*r)])]
    if t=='H': ex=[dict(rim=(165,165,180),rim_w=0.02,ignore=ex[0]['ignore'],spec_manual=dict(c=(cx-0.30*r,cy-0.37*r),rx=0.40*r/1.25,ry=0.40*r/1.25),spec_core=1,focal=(cx-0.25*r,cy-0.35*r))]
    if t in('O','Al'): ex=[dict(rim=(112,112,132),rim_w=0.013,ignore=[(cx-1.1*r,cy-1.1*r,cx+0.15*r,cy+0.1*r),(cx-0.55*r,cy-0.45*r,cx+0.6*r,cy+0.45*r)],focal=(cx+0.1*r,cy),blob=[dict(c=(cx-0.25*r,cy-0.3*r),r=1.05*r,color=(200,150,150),sig=0.6,a0=0.95),dict(c=(cx-0.3*r,cy-0.4*r),r=0.6*r,color=(150,228,178),sig=0.45)])]
    col=(26,35,126) if t=="H" else (255,255,255)
    lab=[dict(text=t,c=(cx,cy),size_px=9.77*s,color=col)]
    log[f"51{t}"]=vz.replace(doc,51,rect,[(cx,cy,r)],labels=lab,refine_span=10,extra=ex,ref_doc=V5,cover=(255,255,255))
# --- 8
j8.doc=doc
log["8"]=j8.go(check="nacl_chk.png")  # uses doc global (v7) for render? see below
# --- 41/42
log["41"]=j41.job(doc,41,0,[0,1,2,3],["N","H","P","O"],9.46,grey_idx=(1,)+tuple(range(7,19)),check="p41_chk.png")
log["42"]=j41.job(doc,42,0,[0,1,2],["Na","S","O"],9.28,check="p42_chk.png")
print(log)
doc.save("w1_full.pdf",garbage=3,deflate=True)

# --- (d) page 8 shadows (multiply)
import shadowfix as sf
doc2=pymupdf.open("w1_full.pdf")
for fi,f in enumerate(json.load(open("fig_v7.json"))["8"][:7]):
    rect=tuple(round(v) for v in f["rect"])
    r5,_=vz.render_ref(V5,8,rect); r7,_=vz.render_ref(doc2,8,rect)
    circ=[(c[1],c[2],c[3]+0.5) for c in f["circles"]]
    sh=sf.measure(r5,r7,circ)
    if sh is None: continue
    H,W=r5.shape[:2]
    pdf=sf.shadow_pdf(W,H,sh,circ)
    doc2[7].show_pdf_page(pymupdf.Rect(rect),pymupdf.open("pdf",pdf),0)
# --- (d) page 34: stray hidden text "suv → suv" (was hidden under the raster in v5)
pg=doc2[33]
pg.add_redact_annot(pymupdf.Rect(154,174,207,189))
pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
doc2.save("w1_full2.pdf",garbage=3,deflate=True)
