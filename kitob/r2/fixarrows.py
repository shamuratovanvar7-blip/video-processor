import warnings; warnings.filterwarnings("ignore")
import pymupdf
d=pymupdf.open("r2/t3_balls.pdf")
BLUE=(61/255,119/255,209/255)
def up(p,x,y0,y1,w=0.95):
    sh=p.new_shape(); sh.draw_line((x,y1),(x,y0+2.2)); sh.finish(color=BLUE,width=w,lineCap=1); sh.commit()
    sh=p.new_shape(); sh.draw_polyline([(x-2.6,y0+4.2),(x,y0),(x+2.6,y0+4.2)]); sh.finish(color=BLUE,width=w,closePath=False,lineCap=1,lineJoin=1); sh.commit()
# p36 Cr: 4s box (471.1..487, 694.2..710.3): single up arrow, centered
p=d[35]
p.draw_rect(pymupdf.Rect(472.3,695.4,485.8,709.2),color=None,fill=(1,1,1),overlay=True)
up(p,479.1,697.6,707.4)
# p27: wrong-writing 1s box: down arrow -> up arrow (same spin)
p=d[26]
p.draw_rect(pymupdf.Rect(450.4,314.6,457.6,328.2),color=None,fill=(1,1,1),overlay=True)
up(p,453.8,316.5,326.4)
d.save("r2/t3_arrows.pdf",garbage=4,deflate=True,clean=True)
d=pymupdf.open("r2/t3_arrows.pdf")
d[35].get_pixmap(dpi=250,clip=pymupdf.Rect(400,670,520,730)).save("/tmp/claude-0/a36.png")
d[26].get_pixmap(dpi=250,clip=pymupdf.Rect(400,290,500,340)).save("/tmp/claude-0/a27.png")
