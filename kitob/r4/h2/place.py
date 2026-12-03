import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools");sys.path.insert(0,"/home/user/video-processor/kitob/r4")
import fitz,reaction_style as rs
from mini import runs_of
R=fitz.Rect
H=fitz.open("r4/h2/hammasi2.pdf")
d=fitz.open("Kimyo_4-qism_yakuniy_v9.pdf")
NAVY=(0.12,0.16,0.36)
L=lambda: R(0,0,1418,540)
M={1:R(1965,230,2295,305),2:R(1900,205,2328,365),"3a":R(1975,30,2160,195),"3b":R(1973,297,2163,468),
   "4a":R(1930,60,2176,232),"4b":R(1953,275,2183,535),"5a":R(1968,30,2169,226),"5b":R(1880,316,2196,505),
   6:R(1996,130,2264,376),7:R(1996,113,2308,391),"8a":R(1981,30,2169,215),"8b":R(1968,288,2201,485)}
SRC={k:(int(str(k)[0])-1) for k in M}
CAP={1:"Berilliy gidrid — BeH2",2:"Etin (atsetilen) — C2H2","3a":"Boran — BH3","3b":"Bor xlorid — BCl3","4a":"Etilen — C2H4","4b":"Benzol — C6H6",
     "5a":"Metan — CH4","5b":"Etan — C2H6",6:"Ammiak — NH3",7:"Ammoniy ioni — NH4⁺","8a":"Suv — H2O","8b":"Gidroksoniy ioni — H3O⁺"}
def place(kp,box,src,clip,cap=None,pad=4):
    p=d[kp-315];p.draw_rect(box,color=None,fill=(1,1,1))
    b=R(box.x0+pad,box.y0+pad,box.x1-pad,box.y1-pad-(15 if cap else 0))
    sc=min(b.width/clip.width,b.height/clip.height);w,h=clip.width*sc,clip.height*sc
    x=b.x0+(b.width-w)/2;y=b.y0+(b.height-h)/2
    p.show_pdf_page(R(x,y,x+w,y+h),H,src,clip=clip)
    if cap:
        cv=rs.Canvas(p);ru=runs_of(cap);tw=cv.width(ru,10)
        cv.text(box.x0+(box.width-tw)/2,y+h+12,ru,10,NAVY);cv.flush()
    return sc
# schemes
sc=place(317,R(60,511.5,550,776),0,L())
p317=d[2];bw=490-8;sh=540*sc;y0=511.5+4+(262-8-sh)/2
# move scheme up: redo with tighter box so molecule fits below
p317.draw_rect(R(60,511.5,550,776),color=None,fill=(1,1,1))
sc=bw/1418;x0=64;ys=548
p317.show_pdf_page(R(x0,ys,x0+bw*1410/1418,ys+540*sc),H,0,clip=R(0,0,1410,540))
mc=M[1];mw=136;mh=mw*mc.height/mc.width
cx=545-mw/2-4;my=ys+433*sc-mh/2
p317.show_pdf_page(R(cx-mw/2,my,cx+mw/2,my+mh),H,0,clip=mc)
print("317",ys+540*sc,my+mh)
print(place(318,R(53,119,527,270),1,L()))
print(place(320,R(53,134,527,364),2,L()))
print(place(323,R(68,378,542,564),4,L()))
print(place(328,R(53,344,527,626),9,L()))
print(place(329,R(68,459,541,758),10,L()))
print(place(326,R(125,243,455,392),11,R(860,195,1215,400)))
# molecules
for kp,box,k in [(318,R(53,355,527,538),2),(322,R(58,155,282,303),"3a"),(322,R(299,155,523,304),"3b"),
                 (321,R(68,385,542,601),"4a"),(322,R(53,557,527,751),"4b"),
                 (325,R(154,295,454,444),"5a"),(326,R(129,424,452,556),"5b"),(325,R(154,476,454,602),6),
                 (326,R(134,74,447,223),7),(325,R(140,634,470,760),"8a")]:
    print(kp,k,place(kp,R(box.x0,box.y0-(12 if kp in (325,326) else 0),box.x1,box.y1),SRC[k],M[k],None))
d[325-315].draw_rect(R(227,601.4,250.5,602.9),color=None,fill=(1,1,1))
d.save("r4/h2/out.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h2/out.pdf")
for k in (317,318,320,321,322,323,325,326,328,329): o[k-315].get_pixmap(dpi=55).save(f"r4/h2/o{k}.png")
