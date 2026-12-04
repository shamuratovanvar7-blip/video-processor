import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from collections import Counter
R=fitz.Rect;P=fitz.Point
d=fitz.open("r4/h5/out13.pdf")
NAVY=(0x1b/255,0x25/255,0x60/255);PILL=(0.7098,0.9176,0.9020);YEL=(1,1,0.4)
def bg(p,r):
    pix=p.get_pixmap(dpi=144,clip=r);cnt=Counter()
    for y in range(0,pix.height,2):
        for x in range(0,pix.width,2):
            q=pix.pixel(x,y)
            if sum(q)>450: cnt[q]+=1
    return [v/255 for v in cnt.most_common(1)[0][0]]
# factor boxes
for bk in (348,349,350,352,353,355):
    p=d[bk-315]
    sp=[s for b in p.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans']]
    tgt=[s for s in sp if s['text'] in ('Ta sir sirti','Ta’sir sirti','sir sirti','Ta',' ') ]
    row=[s for s in sp if ('sir sirti' in s['text']) and s['size']<12]
    s=row[0];oy=s['origin'][1]
    parts=[t for t in sp if abs(t['origin'][1]-oy)<0.5 and t['bbox'][0]>=s['bbox'][0]-25 and t['bbox'][2]<=s['bbox'][2]+1 and t['color']==s['color']]
    r=R(min(t['bbox'][0] for t in parts),s['bbox'][1],max(t['bbox'][2] for t in parts),s['bbox'][3])
    cx=(r.x0+r.x1)/2;c=bg(p,r)
    p.draw_rect(R(r.x0-0.5,r.y0+0.8,r.x1+0.5,r.y1+0.6),color=None,fill=c)
    cv=rs.Canvas(p);w=cv.width([("Sirt yuzasi",'n')],11);cv.text(cx-w/2,oy,[("Sirt yuzasi",'n')],11,NAVY);cv.flush()
    print(bk,[round(v,1) for v in r],c)
# 355 section heading -> two lines
p=d[355-315]
p.draw_rect(R(40,499,545,600),color=None,fill=(1,1,1))
x0,x1,top=58.5,522.8,503.0;h=76.6
p.draw_rect(R(x0,top,x1,top+h),color=None,fill=PILL,radius=(14/(x1-x0),14/h))
cv=rs.Canvas(p);cx=(x0+x1)/2
SP=2.5
for t,y in (("14.6-§ Qattiq moddalarda",top+29.3),("sirt yuzasining ta’siri",top+62.3)):
    w=cv.width([(t,'n')],30)+SP*(len(t)-1);x=cx-w/2
    for ch in t: x=cv.text(x,y,[(ch,'n')],30,(0,0,0))+SP
t="Reaksiya tezligiga ta’sir etuvchi omillar";w=cv.width([(t,'n')],11);cv.text(cx-w/2,top+h+14.5,[(t,'n')],11,(0x55/255,)*3)
cv.flush()
# 356 card title
p=d[356-315];t="6-omil: qattiq moddalarda sirt yuzasining ta’siri"
cv=rs.Canvas(p);w=cv.width([(t,'n')],12.5);xe=97.4+w+12
p.draw_rect(R(89.4,86.5,300,108.5),color=None,fill=(1,1,1))
p.draw_rect(R(89.3,87.8,xe-9.7,107.2),color=None,fill=YEL)
sh=p.new_shape();sh.draw_circle(P(xe-9.7,97.5),9.7);sh.finish(color=None,fill=YEL);sh.commit()
cv.text(97.4,101.2,[(t,'n')],12.5,(0,0,0));cv.flush()
# 356 legend S
p.draw_rect(R(82.3,423.8,203,436.8),color=None,fill=(1,1,1))
cv=rs.Canvas(p);x=cv.text(82.2+cv.width([('  ','n')],11),433.5,[('sirt yuzasi, cm','n')],11,(0,0,0));cv.text(x,433.5,[('2','sup')],11,(0,0,0));cv.flush()
d.save("r4/h5/out14.pdf",garbage=4,clean=True,deflate=True)
