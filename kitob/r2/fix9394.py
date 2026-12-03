import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs
d=pymupdf.open("Kimyo_3-qism_yakuniy_v29.pdf")
CY=(0,0.8,1); YEL=(1,1,0.4); MAR=(0.5,0,0.125)
# ---- p93: missing bottom edge of card 2
p=d[92]
sh=p.new_shape(); sh.draw_line((64.5,558.6),(545.5,558.6)); sh.finish(color=CY,width=0.75,dashes="[2.25 1.8] 0"); sh.commit()
# ---- p94
src=pymupdf.open(); src.insert_pdf(d,from_page=93,to_page=93)
p=d[93]
p.add_redact_annot(pymupdf.Rect(30,52,570,781)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
p.draw_rect(pymupdf.Rect(0,56,596,781),color=None,fill=(1,1,1),overlay=True)
p.show_pdf_page(pymupdf.Rect(30,72,570,72+34),src,0,clip=pymupdf.Rect(30,390,570,424))
top=72+34+16
dia_h=775-540
H=40+dia_h+8
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(57.4,top,552.4,top+H),radius=0.04); sh.finish(color=CY,fill=(1,1,1),width=0.75,dashes="[2.25 1.8] 0",closePath=True); sh.commit()
cx=57.4+20.5; 
sh=p.new_shape(); sh.draw_circle((cx,top+16),10.5); sh.finish(color=None,fill=MAR); sh.commit()
cv=rs.Canvas(p); w=cv.width([("1","n")],12); cv.text(cx-w/2,top+20.2,[("1","n")],12,(1,1,1))
t="HF → HCl → HBr → HI"; tw=cv.width(rs.runs_of(t),12.5)+24
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(57.4+33,top+6,57.4+33+tw,top+26),radius=0.5); sh.finish(color=None,fill=YEL); sh.commit()
cv.text(57.4+45,top+20.2,rs.runs_of(t),12.5,(0,0,0)); cv.flush()
dy=top+36
p.show_pdf_page(pymupdf.Rect(33+29.2,dy+3,522+29.2,dy+3+(775-541)),src,0,clip=pymupdf.Rect(33,541,522,775))
d.save("r2/t3_p9394.pdf",garbage=4,deflate=True,clean=True)
d=pymupdf.open("r2/t3_p9394.pdf")
d[93].get_pixmap(dpi=70).save("/tmp/claude-0/n94.png"); d[92].get_pixmap(dpi=110,clip=pymupdf.Rect(30,500,570,580)).save("/tmp/claude-0/n93.png")
