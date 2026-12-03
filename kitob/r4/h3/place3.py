import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools");sys.path.insert(0,"/home/user/video-processor/kitob/r4")
import fitz,reaction_style as rs
from mini import runs_of
from PIL import Image
R=fitz.Rect;CAPC=(0.10,0.12,0.25)
d=fitz.open("Kimyo_4-qism_yakuniy_v13.pdf")
def put(kp,box,n,white=True,pad=3):
    p=d[kp-315]
    if white: p.draw_rect(box,color=None,fill=(1,1,1))
    f=f"r4/h3/m{n}.jpg";W,H=Image.open(f).size
    b=R(box.x0+pad,box.y0+pad,box.x1-pad,box.y1-pad);sc=min(b.width/W,b.height/H);w,h=W*sc,H*sc
    x=b.x0+(b.width-w)/2;y=b.y0+(b.height-h)/2;p.insert_image(R(x,y,x+w,y+h),filename=f);return R(x,y,x+w,y+h)
def cap(kp,t,cx,y,size=9.5):
    p=d[kp-315];cv=rs.Canvas(p);ru=runs_of(t);w=cv.width(ru,size);cv.text(cx-w/2,y,ru,size,CAPC);cv.flush()
put(318,R(53,355,527,538),6)
put(321,R(68,385,542,601),4)
put(324,R(50,104,277,230),2)
put(325,R(150,283,458,444),5)
put(325,R(150,464,458,602),7)
put(325,R(140,618,470,760),9)
# 326: NH4+ and H3O+ side by side
d[11].draw_rect(R(60,60,540,244),color=None,fill=(1,1,1))
put(326,R(62,62,298,222),8,False);put(326,R(302,62,538,222),10,False)
cap(326,"NH4⁺ ionida to‘rtta σ-bog‘ bor",180,236);cap(326,"H3O⁺ ionida uchta σ-bog‘ va 1 ta erkin juft bor",420,236)
# 326: ethane and propane side by side
d[11].draw_rect(R(60,410,540,575),color=None,fill=(1,1,1))
put(326,R(62,414,298,552),2,False);put(326,R(302,414,538,552),3,False)
cap(326,"Etan: 7 ta σ-bog‘ (6 C–H, 1 C–C)",180,568);cap(326,"Propan: 10 ta σ-bog‘ (8 C–H, 2 C–C)",420,568)
d.save("r4/h3/out3.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h3/out3.pdf")
for k in (318,321,324,325,326): o[k-315].get_pixmap(dpi=60).save(f"r4/h3/o{k}.png")
