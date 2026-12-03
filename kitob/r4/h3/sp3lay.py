import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools");sys.path.insert(0,"/home/user/video-processor/kitob/r4")
import fitz,reaction_style as rs
from mini import runs_of
R=fitz.Rect;YEL=(1,1,0.4);MAR=(0.5,0,0.125)
d=fitz.open("Kimyo_4-qism_yakuniy_v18.pdf");p=d[8]
p.draw_rect(R(55,340,555,781),color=None,fill=(1,1,1))
fr=R(57.4,341.6,552.4,779.6)
sh=p.new_shape();sh.draw_rect(fr,radius=0.02);sh.finish(color=(0,.8,1),width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1));sh.commit()
cv=rs.Canvas(p);y0=fr.y0+11.5;title="sp³-gibridlanish";w=cv.width(runs_of(title),12.5)+26
sh=p.new_shape();sh.draw_rect(R(79.5,y0+0.9,79.5+w,y0+20.3),radius=0.5);sh.finish(color=None,fill=YEL)
sh.draw_circle((78,y0+10.65),10.7);sh.finish(color=None,fill=MAR);sh.commit()
cv.text(78-cv.width(runs_of("2"),11,True)/2,y0+14.5,runs_of("2"),11,(1,1,1),True)
cv.text(97.4,y0+14.4,runs_of(title),12.5,(0,0,0));cv.flush()
W,H=1098,1052;box=R(66,fr.y0+38,544,fr.y1-6);sc=min(box.width/W,box.height/H);w,h=W*sc,H*sc
x=box.x0+(box.width-w)/2;y=box.y0+(box.height-h)/2
p.insert_image(R(x,y,x+w,y+h),filename="r4/h3/sp3lay.png");print(w,h)
d.save("r4/h3/out6.pdf",garbage=4,clean=True,deflate=True)
fitz.open("r4/h3/out6.pdf")[8].get_pixmap(dpi=80).save("r4/h3/p323.png")
