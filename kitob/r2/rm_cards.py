import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs
d=pymupdf.open("Kimyo_3-qism_yakuniy_v16.pdf")
def remove_region(pg,y0,y1):
    p=d[pg-1]; src=pymupdf.open(); src.insert_pdf(d,from_page=pg-1,to_page=pg-1)
    p.add_redact_annot(pymupdf.Rect(30,y0,570,781)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    p.draw_rect(pymupdf.Rect(0,y0,596,781),color=None,fill=(1,1,1),overlay=True)
    if y1<780: p.show_pdf_page(pymupdf.Rect(30,y0,570,781-(y1-y0)),src,0,clip=pymupdf.Rect(30,y1,570,781))
for pg,(a,b) in {85:(502,703),86:(124,408),90:(639,780),92:(75,491),95:(457,780),98:(420,780)}.items():
    remove_region(pg,a,b)
# p91 chart only
p=d[90]; p.add_redact_annot(pymupdf.Rect(66,612,292,768)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
# p94 blank -> remove
remove_region(94,75,780)
# p83 bigger heading
for dr in []: pass
p=d[82]
for dr in p.get_drawings():
    r=dr["rect"]
    if 70<r.y0<82 and 90<r.width<330 and r.height<28 and dr.get("fill"): print("pill",[round(v,1) for v in r],dr["fill"])
p=d[82]
p.add_redact_annot(pymupdf.Rect(175,74,434,106)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(57,70,552,112),radius=0.25); sh.finish(color=None,fill=(0.7098,0.9176,0.9020)); sh.commit()
cv=rs.Canvas(p); t="Qutbli kovalent bog‘lanish"; w=cv.width([(t,"n")],26); cv.text(304.5-w/2,101,[(t,"n")],26,(0,0,0)); cv.flush()
d.delete_page(93)
d.save("r2/t3_rm_a.pdf",garbage=4,deflate=True,clean=True)
