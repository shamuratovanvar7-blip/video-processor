import sys, io, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, textfix as tf
from PIL import Image
SRC="Kimyo_1-qism_yakuniy_v33_rasm.pdf"
d=pymupdf.open(SRC)
# 1) images
def rep(xref,png,page):
    d[page-1].replace_image(xref, stream=open(png,"rb").read())
rep(1153,"/tmp/claude-0/n1153.png",28)
rep(1182,"/tmp/claude-0/n1182.png",30)
# 2) p38 arrows
p=d[37]
RR=[pymupdf.Rect(*r) for r in [(133.5,236,231.5,270),(221.5,236,269.5,270),(309.5,242,343.5,270),(338.5,236,455.5,270)]]
saved=[]
for dr in pymupdf.open(SRC)[37].get_drawings():
    if any(dr["rect"].intersects(r) for r in RR):
        big=dr["rect"].width>150 and dr["rect"].height>60
        if big and dr["rect"].width<560 and dr.get("color"): saved.append(dr)
for r in RR: p.add_redact_annot(r)
p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,text=pymupdf.PDF_REDACT_TEXT_NONE)
import math
COL=(0.055,0.529,0.494)
def arrow(a,b):
    sh=p.new_shape()
    ang=math.atan2(b[1]-a[1],b[0]-a[0]); L=7.0; W=3.0
    base=(b[0]-L*math.cos(ang),b[1]-L*math.sin(ang))
    sh.draw_line(a,base); sh.finish(color=COL,width=1.3,closePath=False)
    nx,ny=-math.sin(ang),math.cos(ang)
    sh.draw_polyline([b,(base[0]+W*nx,base[1]+W*ny),(base[0]-W*nx,base[1]-W*ny)]); sh.finish(color=COL,fill=COL,width=0.5,closePath=True)
    sh.commit()
arrow((133.3,271),(228,221))     # koeffitsiyent -> 2
arrow((221.4,271),(268,221))     # vodorod atomi -> H
arrow((343.4,271),(309,230))     # indeks -> subscript 2
arrow((455.2,271),(346,222))     # kislorod atomi -> O
for dr in saved:
    sh=p.new_shape()
    for it in dr["items"]:
        if it[0]=="l": sh.draw_line(it[1],it[2])
        elif it[0]=="c": sh.draw_bezier(it[1],it[2],it[3],it[4])
        elif it[0]=="re": sh.draw_rect(it[1])
        elif it[0]=="qu": sh.draw_quad(it[1])
    sh.finish(color=dr.get("color"),fill=None,width=dr.get("width") or 1,dashes=dr.get("dashes"),closePath=bool(dr.get("closePath")))
    sh.commit()
print("redrawn",len(saved))
# 3) p39 subtitle removal
p=d[38]; p.add_redact_annot(pymupdf.Rect(160,118,450,137)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
# 4) text edits
e=tf.Edits(d)
e.replace(11,"allotrop m","allotropik m",align="center",fit=True)
e.replace(11,"Fosforning allotrop","Fosforning allotropik",align="left",fit=True)
e.replace(49,"Atomning nisbiy","Nisbiy",align="center")
e.replace(49,"massasi","atom massa",align="center")
for r in e.apply(): print(r)
d.save("r1/s2.pdf",garbage=4,deflate=True,clean=True)
