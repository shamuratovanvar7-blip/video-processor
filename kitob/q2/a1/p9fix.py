import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2/a1')
from flat import *
def do9(d):
    T=[((110,520,154,558),[(308,232,149),(138,414,74),(491,414,74)]),
    ((204,517.5,258,566),[(368,323,193),(152,152,114),(596,141,114),(210,528,114)]),
    ((343,517.5,418,566),[(488,323,193),(260,152,114),(715,141,114),(306,539,114),(727,516,114),(112,38,68),(954,357,68)])]
    # legend dots as rect + px circles
    L=[((226,583.5,235,592.5),None),((250.5,583.5,260,592.5),None),((275,583.5,284.5,592.5),None)]
    jobs=[]
    for r,cs in T:
        ref,_=vz.render_ref(d,9,r); jobs.append((r,cs,[sample(ref,*c) for c in cs]))
    for r,_ in L:
        ref,_=vz.render_ref(d,9,r); H,W=ref.shape[:2]
        cs=[(W/2,H/2,min(W,H)*0.45)]
        jobs.append((r,cs,[sample(ref,*cs[0])]))
    # arrow colour
    arrow_col=(0.0,0.0,0.13)
    d[8].delete_image(1327)
    for r,cs,f in jobs: draw_discs(d,9,r,cs,fills=f,halo=(r[3]-r[1])>20)
    pg=d[8]; sh=pg.new_shape()
    y=540.5
    sh.draw_line((276,y),(321,y)); sh.finish(color=arrow_col,width=1.5)
    sh.draw_polyline([(320.5,y-4.1),(328.8,y),(320.5,y+4.1)]); sh.finish(color=arrow_col,fill=arrow_col,closePath=True,width=0.3)
    sh.commit()
if __name__=='__main__':
    d=pymupdf.open('/home/user/video-processor/kitob/q2/s3.pdf'); d.select(list(range(28)))
    do9(d)
    d[8].get_pixmap(dpi=300,clip=pymupdf.Rect(90,510,490,600)).save('/tmp/claude-0/sp/w/p9after.png')
