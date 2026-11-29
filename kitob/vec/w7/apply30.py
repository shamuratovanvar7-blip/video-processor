import pymupdf
d=pymupdf.open('../../Kimyo_1-qism_yakuniy_v7.pdf')
p=d[29]
p.replace_image(1272,filename='x1272_fix.png')
d.select([29]); d.save('w7_p30.pdf',garbage=3,deflate=True)
d2=pymupdf.open('w7_p30.pdf')
d2[0].get_pixmap(dpi=250,clip=pymupdf.Rect(40,40,300,240)).save('after_a.png')
d2[0].get_pixmap(dpi=250,clip=pymupdf.Rect(40,150,300,300)).save('after_b.png')
