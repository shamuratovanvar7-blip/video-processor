import fitz,warnings;warnings.filterwarnings("ignore")
R=fitz.Rect
d=fitz.open("Kimyo_4-qism_yakuniy_v9.pdf");p=d[2]
p.draw_rect(R(60,511.5,550,776),color=None,fill=(1,1,1))
from PIL import Image;W,H=Image.open("r4/sp_uz_c.png").size;w=480;h=w*H/W;x=(57.4+552.4)/2-w/2;y=514+(262-h)/2
p.insert_image(R(x,y,x+w,y+h),filename="r4/sp_uz_c.png")
d.save("r4/q4_e2.pdf",garbage=4,clean=True,deflate=True)
fitz.open("r4/q4_e2.pdf")[2].get_pixmap(dpi=90).save("r4/q4_e2.png")
