import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
d=fitz.open("r4/h5/out12.pdf");p=d[349-315]
NAVY=(0x1b/255,0x25/255,0x60/255);PUR=(0x8b/255,0x1f/255,0xa9/255);RED=(0.80,0.15,0.12)
cv=rs.Canvas(p);cx=156.7;S=9.4
def cline(y,runs):
    w=sum(cv.width([(t,st)],S) for t,st,c in runs);x=cx-w/2
    for t,st,c in runs: x=cv.text(x,y,[(t,st)],S,c)
    return w
print(cline(729,[("Fe — qattiq modda, formulaga yozilmaydi:",'n',NAVY)]))
print(cline(742,[("v = k · [HCl]",'n',PUR),("2",'sup',PUR)]))
print(cline(755,[("[HCl] ≈ 2× ↑ (10% → 20%) ⇒ v: 2",'n',NAVY),("2",'sup',NAVY),(" = 4× ↑",'n',RED)]))
cv.flush()
d.save("r4/h5/out13.pdf",garbage=4,clean=True,deflate=True)
