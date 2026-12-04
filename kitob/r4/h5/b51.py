import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
d=fitz.open("r4/h5/out12.pdf");p=d[349-315]
NAVY=(0x1b/255,0x25/255,0x60/255);PUR=(0x8b/255,0x1f/255,0xa9/255);RED=(0.80,0.15,0.12);CY=(0,.8,1)
p.draw_rect(R(54,583,259.4,758.2),color=None,fill=(1,1,1))
def mol(c,kind):
    r,f,s=((3.4,(0.96,0.97,1.0),NAVY) if kind=='H' else (4.6,(0.62,0.30,0.72),(0.38,0.12,0.48)))
    for dx in (-r*0.85,r*0.85):
        sh=p.new_shape();sh.draw_circle(P(c[0]+dx,c[1]),r);sh.finish(color=s,fill=f,width=.7);sh.commit()
def box(x0,y0,Hs,Is):
    sh=p.new_shape();sh.draw_rect(R(x0,y0,x0+90,y0+74),radius=0.06);sh.finish(color=CY,fill=(0.94,0.98,1.0),width=.75);sh.commit()
    for c in Hs: mol((x0+c[0],y0+c[1]),'H')
    for c in Is: mol((x0+c[0],y0+c[1]),'I')
box(61,590,[(20,18),(62,52)],[(66,20),(24,54)])
box(163,590,[(18,16),(58,14),(30,56),(72,44)],[(48,34),(16,38)])
cv=rs.Canvas(p);S=9.2
def ctext(cx,y,runs,size=S):
    w=sum(cv.width([(t,st)],size,b) for t,st,c,b in runs);x=cx-w/2
    for t,st,c,b in runs: x=cv.text(x,y,[(t,st)],size,c,b)
ctext(106,676,[("2 H",'n',NAVY,False),("2",'sub',NAVY,False),(" + 2 I",'n',NAVY,False),("2",'sub',NAVY,False)])
ctext(106,688,[("2 · 2 = ",'n',NAVY,False),("4",'n',RED,True),(" juft",'n',NAVY,False)])
ctext(208,676,[("4 H",'n',NAVY,False),("2",'sub',NAVY,False),(" + 2 I",'n',NAVY,False),("2",'sub',NAVY,False)])
ctext(208,688,[("4 · 2 = ",'n',NAVY,False),("8",'n',RED,True),(" juft",'n',NAVY,False)])
# legend dots
mol((70,697.5),'H');cv.text(77,700.6,[("H",'n'),("2",'sub')],8,NAVY);mol((104,697.5),'I');cv.text(113,700.6,[("I",'n'),("2",'sub')],8,NAVY)
cv.text(128,700.6,[("juft = H",'n'),("2",'sub'),("–I",'n'),("2",'sub'),(" to‘qnashuv imkoniyati",'n')],8,NAVY)
ctext(156.7,715,[("H",'n',NAVY,True),("2",'sub',NAVY,True),(" + I",'n',NAVY,True),("2",'sub',NAVY,True),(" → 2HI",'n',NAVY,True)],10)
ctext(156.7,729,[("v = k · [H",'n',PUR,False),("2",'sub',PUR,False),("] · [I",'n',PUR,False),("2",'sub',PUR,False),("]",'n',PUR,False)],10)
ctext(156.7,742,[("[H",'n',NAVY,False),("2",'sub',NAVY,False),("] 2× ↑ ⇒ juftlar 2× ↑ ⇒ ",'n',NAVY,False),("v 2× ↑",'n',RED,True)])
ctext(156.7,754,[("[H",'n',NAVY,False),("2",'sub',NAVY,False),("] va [I",'n',NAVY,False),("2",'sub',NAVY,False),("] 2× ↑ ⇒ ",'n',NAVY,False),("v 4× ↑",'n',RED,True)])
cv.flush()
d.save("r4/h5/out13.pdf",garbage=4,clean=True,deflate=True)
