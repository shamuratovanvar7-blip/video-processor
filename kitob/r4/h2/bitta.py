import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools");sys.path.insert(0,"/home/user/video-processor/kitob/r4")
import fitz,reaction_style as rs
from mini import runs_of
R=fitz.Rect
B=fitz.open("r4/h2/bitta.pdf")
d=fitz.open("Kimyo_4-qism_yakuniy_v12.pdf")
YEL=(1,1,0.4);MAR=(0.5,0,0.125);K=(0,0,0)
def crop(col,row,top=157):
    x0=0 if col==0 else 1418;return R(x0+2,row*735+top,x0+1415,(row+1)*735-4)
def header(p,top,num,title):
    cv=rs.Canvas(p);y0=top+11.5;sh=p.new_shape()
    w=cv.width(runs_of(title),12.5)+26
    sh.draw_rect(R(79.5,y0+0.9,79.5+w,y0+20.3),radius=0.5);sh.finish(color=None,fill=YEL)
    sh.draw_circle((78,y0+10.65),10.7);sh.finish(color=None,fill=MAR);sh.commit()
    nw=cv.width(runs_of(str(num)),11,True)
    cv.text(78-nw/2,y0+14.5,runs_of(str(num)),11,(1,1,1),True)
    cv.text(97.4,y0+14.4,runs_of(title),12.5,K);cv.flush()
def card(kp,fr,num,title,clip):
    p=d[kp-315];fr=R(fr)
    p.draw_rect(R(fr.x0+1.5,fr.y0+1.5,fr.x1-1.5,fr.y1-1.5),color=None,fill=(1,1,1))
    header(p,fr.y0,num,title)
    box=R(fr.x0+8,fr.y0+40,fr.x1-8,fr.y1-6)
    sc=min(box.width/clip.width,box.height/clip.height);w,h=clip.width*sc,clip.height*sc
    x=box.x0+(box.width-w)/2;y=box.y0+(box.height-h)/2
    p.show_pdf_page(R(x,y,x+w,y+h),B,0,clip=clip);print(kp,round(sc,3),round(w),round(h))
card(317,(57.4,206.6,552.4,445.1),1,"Energetik holatlar",crop(0,0))
card(318,(43.1,74.6,538.1,294.4),3,"Gibridlanishda qatnashmagan p-orbitallar",R(1420,1597,2833,2201))
card(319,(57.4,490.9,552.4,764.6),1,"Energetik holatlar",crop(1,0))
card(323,(57.4,586.9,552.4,779.6),3,"Energetik holatlar",crop(0,1))
card(327,(57.4,460.1,552.4,779.6),1,"Energetik holatlar",crop(1,1))
card(329,(57.4,204.4,552.4,425.6),1,"Energetik holatlar",crop(0,2))
d[327-315].draw_rect(R(59,749,551,759),color=None,fill=(1,1,1))
d.save("r4/h2/out2.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h2/out2.pdf")
for k in (317,318,319,323,327,329): o[k-315].get_pixmap(dpi=55).save(f"r4/h2/q{k}.png")
