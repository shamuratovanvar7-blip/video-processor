import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz
R=fitz.Rect;P=fitz.Point
d=fitz.open("r4/h5/out9.pdf");SRC=fitz.open("r4/h5/out9.pdf")
CY=(0,.8,1)
def W(p,x0,y0,x1,y1): p.draw_rect(R(x0,y0,x1,y1),color=None,fill=(1,1,1))
def mv(p,spi,y0,y1,ny,dx=0,x0=30,x1=565): p.show_pdf_page(R(x0+dx,ny,x1+dx,ny+(y1-y0)),SRC,spi,clip=R(x0,y0,x1,y1))
def frame(p,r):
    sh=p.new_shape();sh.draw_rect(r,radius=0.02);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0");sh.commit()
# 342
p=d[27];W(p,30,490,565,790)
mv(p,28,72,108,493.2,dx=-14.3,x0=50,x1=560)
mv(p,28,126.6,284.4,547.8,dx=-14.3,x0=50,x1=560)
# 343
p=d[28];W(p,30,62,565,790)
mv(p,28,292,722,70.6,x0=50,x1=560)        # heading + card8 (dy -221.4)
mv(p,29,73,337.6,506,dx=14.3,x0=36,x1=545) # card9
# 344
p=d[29];W(p,30,62,565,790)
mv(p,29,343.6,607.8,72.6,x0=36,x1=545)     # card10 -> 75..335.2
mv(p,29,611,644,342.6,x0=110,x1=470)       # Metall pill -> 344.8
mv(p,29,651.8,767,385,x0=43.9,x1=537.3)
mv(p,30,74,347,500.2,dx=-14.3,x0=58.2,x1=551.6)
frame(p,R(43.1,383.6,538.1,776.5))
# 345
p=d[30];W(p,30,62,565,790)
mv(p,30,359,735.2,73,x0=50,x1=560)
d.save("r4/h5/out10.pdf",garbage=4,clean=True,deflate=True)
