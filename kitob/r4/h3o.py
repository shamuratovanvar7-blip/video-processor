import sys,fitz,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import reaction_style as rs
OR=(0.96,0.62,0.18); DK=(0.28,0.21,0.34); GRN=(0.72,0.85,0.62)
def H3O(page,y0=392):
    page.draw_rect(fitz.Rect(130,314,452,464),color=None,fill=(1,1,1))
    sh=page.new_shape()
    T=[]
    def txt(s,cx,cy,size,font=rs.FALLB,color=(0,0,0)):
        T.append((s,cx,cy,size,font,color))
    def dot(x,y,c): sh.draw_circle((x,y),1.9); sh.finish(color=None,fill=c)
    def oval(cx,cy,c1,c2):
        sh.draw_oval(fitz.Rect(cx-8.5,cy-6,cx+8.5,cy+6)); sh.finish(color=GRN,fill=None,width=1.1)
        dot(cx-3.4,cy,c1); dot(cx+3.4,cy,c2)
    def pair(cx,cy,c1,c2): dot(cx-3.4,cy,c1); dot(cx+3.4,cy,c2)
    def arrow(p0,p1,w=1.4,col=DK,head=6):
        sh.draw_line(p0,p1); sh.finish(color=col,width=w)
        import math
        a=math.atan2(p1[1]-p0[1],p1[0]-p0[0]); L=head
        pts=[p1,(p1[0]-L*math.cos(a-0.45),p1[1]-L*math.sin(a-0.45)),(p1[0]-L*math.cos(a+0.45),p1[1]-L*math.sin(a+0.45))]
        sh.draw_polyline(pts+[pts[0]]); sh.finish(color=col,fill=col,width=0.5)
    # left: H2O
    cx=160
    txt("O",cx,y0,19); txt("H",cx-37,y0,19); txt("H",cx+36,y0,19)
    oval(cx-17.5,y0,DK,OR); oval(cx+17,y0,OR,DK)
    pair(cx,y0-13,OR,OR); pair(cx,y0+13,DK,DK)
    # donor label
    r=fitz.Rect(126,y0-46,170,y0-30); sh.draw_rect(r); sh.finish(color=None,fill=(1,1,0))
    txt("donor",148,y0-38,12.5,rs.STIXB)
    # curved arrow from H+ to donor pair
    sh.draw_bezier((268,y0-12),(262,y0-48),(200,y0-50),(174,y0-27)); sh.finish(color=DK,width=1.4,fill=None,closePath=False)
    arrow((184,y0-35),(172,y0-26),w=0.1,head=7)
    # acceptor H+
    sh.draw_rect(fitz.Rect(264,y0+3,277,y0+16)); sh.finish(color=DK,width=1.5)
    txt("H",290,y0+9,19); txt("+1",303,y0+2,10.5)
    r=fitz.Rect(262,y0+24,320,y0+39); sh.draw_rect(r); sh.finish(color=None,fill=(1,1,0))
    txt("akseptor",291,y0+31.5,12.5,rs.STIXB)
    # reaction arrow
    arrow((326,y0+8),(362,y0+8),w=2.4,col=(0,0,0),head=8)
    # right: [H3O]+
    cx=417
    txt("O",cx,y0,19); txt("H",cx-37,y0,19); txt("H",cx+37,y0,19); txt("H",cx,y0-30,19)
    oval(cx-17.5,y0,DK,OR); oval(cx+17.5,y0,OR,DK)
    sh.draw_rect(fitz.Rect(cx-10,y0-20,cx+10,y0-12)); sh.finish(color=DK,width=1.4)
    pair(cx,y0-16,OR,OR); pair(cx,y0+13,DK,DK)
    # brackets
    bt,bb=y0-46,y0+34
    for x,s in ((372,1),(463,-1)):
        sh.draw_polyline([(x+s*8,bt),(x,bt),(x,bb),(x+s*8,bb)]); sh.finish(color=(0.35,0.35,0.35),width=1.1,fill=None,closePath=False)
    txt("1+",476,bt+2,11,rs.FALLB)
    sh.commit()
    for s,cx,cy,size,font,color in T:
        w=font.text_length(s,fontsize=size)
        tw=fitz.TextWriter(page.rect,color=color); tw.append((cx-w/2,cy+size*0.36),s,font=font,fontsize=size); tw.write_text(page)
if __name__=="__main__":
    d=fitz.open("Kimyo_3-qism_yakuniy_v39.pdf"); H3O(d[85]); d.save("r4/h3o_t.pdf")
    d[85].get_pixmap(dpi=150,clip=fitz.Rect(55,150,530,470)).save("r4/h3o_t.png")
