import fitz
R=fitz.Rect
d=fitz.open("Kimyo_4-qism_yakuniy_v34.pdf")
def put(p,box,f,wipe):
    p.draw_rect(wipe,color=None,fill=(1,1,1))
    pm=fitz.Pixmap(f);sc=min(box.width/pm.width,box.height/pm.height);w,h=pm.width*sc,pm.height*sc
    x=box.x0+(box.width-w)/2;y=box.y0+(box.height-h)/2;p.insert_image(R(x,y,x+w,y+h),filename=f)
put(d[6],R(67.5,386,541.5,600),"r4/h4/etilen.jpg",R(64,382,545,602))
put(d[7],R(53.2,557.2,527.2,750.8),"r4/h4/benzol.jpg",R(50,554,530,752))
d.save("r4/h4/out1.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h4/out1.pdf")
from PIL import Image
o[6].get_pixmap(dpi=80).save("r4/h4/a.png");o[7].get_pixmap(dpi=80).save("r4/h4/b.png")
a=Image.open("r4/h4/a.png");b=Image.open("r4/h4/b.png")
S=Image.new("RGB",(a.width*2+20,a.height),"white");S.paste(a,(0,0));S.paste(b,(a.width+20,0));S.save("Kimyo_4-qism_etilen_benzol_oldindan.png")
