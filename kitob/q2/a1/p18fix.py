import pymupdf
def do18cap(d):
    p=d[17]
    pix=p.get_pixmap(dpi=300,clip=pymupdf.Rect(420,411,430,413))
    fill=tuple(v/255 for v in pix.pixel(5,3)[:3])
    sh=p.new_shape()
    P0=pymupdf.Point(389.5,411.6);P3=pymupdf.Point(461.4,411.6)
    P1=pymupdf.Point(392.0,407.6);P2=pymupdf.Point(458.9,407.6)
    # fill cap
    sh.draw_bezier(P0,P1,P2,P3); sh.draw_line(P3,P0)
    sh.finish(fill=fill,color=fill,closePath=True,width=1.2)
    sh.commit()
    sh=p.new_shape()
    sh.draw_bezier(P0,P1,P2,P3)
    sh.finish(color=(0.43,0.43,0.43),fill=None,width=1.6,lineCap=0,closePath=False)
    sh.commit()
    sh=p.new_shape()
    for pt in (pymupdf.Point(390.2,410.5),pymupdf.Point(460.8,410.5)):
        sh.draw_circle(pt,0.85)
    sh.finish(fill=(0.43,0.43,0.43),color=None,width=0); sh.commit()
    # river nub below picture
    sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(250,736.95,264,738.6)); sh.finish(fill=(1,1,1),color=None,width=0); sh.commit()
    return fill
if __name__=='__main__':
    d=pymupdf.open('/home/user/video-processor/kitob/q2/s3.pdf'); d.select(list(range(28)))
    print(do18cap(d))
    d[17].get_pixmap(dpi=400,clip=pymupdf.Rect(372,402,484,430)).save('/tmp/claude-0/sp/w/p18cap_after.png')
    d[17].get_pixmap(dpi=400,clip=pymupdf.Rect(235,730,280,742)).save('/tmp/claude-0/sp/w/p18nub_after.png')
