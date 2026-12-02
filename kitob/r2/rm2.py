import sys, warnings; warnings.filterwarnings("ignore")
import pymupdf
d=pymupdf.open("Kimyo_3-qism_yakuniy_v17.pdf")
def remove_region(pg,y0,y1):
    p=d[pg-1]; src=pymupdf.open(); src.insert_pdf(d,from_page=pg-1,to_page=pg-1)
    p.add_redact_annot(pymupdf.Rect(30,y0,570,781)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    p.draw_rect(pymupdf.Rect(0,y0,596,781),color=None,fill=(1,1,1),overlay=True)
    if y1<780: p.show_pdf_page(pymupdf.Rect(30,y0,570,781-(y1-y0)),src,0,clip=pymupdf.Rect(30,y1,570,781))
print([ (b[1]) for b in d[106].get_text("blocks")][:20], len(d[106].get_text()))
remove_region(99,248,594); remove_region(101,358,496)
p=d[106]; txt=p.get_text("text",clip=pymupdf.Rect(0,255,595,770)).strip(); print("p107 other text:",repr(txt[:80]))
remove_region(107,75,780)
d.delete_page(106)
d.save("r2/t3_rm2.pdf",garbage=4,deflate=True,clean=True)
