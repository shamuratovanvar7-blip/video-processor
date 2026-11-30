import sys; sys.path.insert(0,'/home/user/video-processor/kitob/tools'); sys.path.insert(0,'/home/user/video-processor/kitob/q2/a2work')
import pymupdf
import remove_black as rb
R=pymupdf.Rect
FILL=(0.816,0.996,0.959)
def del_annots(page):
    for a in list(page.annots() or []): page.delete_annot(a)
def gred(page,r):   # graphics-only, fully covered
    page.add_redact_annot(R(r),fill=False)
    page.apply_redactions(images=rb.IMG_NONE,graphics=rb.G_COV,text=rb.TXT_NONE)
def tred(page,r):
    page.add_redact_annot(R(r),fill=False)
    page.apply_redactions(images=rb.IMG_NONE,graphics=rb.G_NONE,text=rb.TXT)
def full(page,r):
    page.add_redact_annot(R(r),fill=False)
    page.apply_redactions(images=rb.IMG,graphics=rb.G_COV,text=rb.TXT)
def stamp(page,snapbytes,clip,dx,dy):
    W,H=page.rect.width,page.rect.height
    s=rb.strip_source(snapbytes,clip,W,H); c=R(clip)
    page.show_pdf_page(R(c.x0+dx,c.y0+dy,c.x1+dx,c.y1+dy),s,0,clip=c)
def bands(doc,pno,y_s,y_e,bl):
    segs=[];cur=y_s;sh=0.0
    for b0,b1 in bl:
        segs.append((cur,b0,-sh)); sh+=b1-b0; cur=b1
    segs.append((cur,y_e,-sh))
    rb.compact(doc,pno,y_s,y_e,segs)
def p51(doc):
    pg=doc[50]; del_annots(pg); bands(doc,50,358,781,[(404.0,423.6)])
def p53(doc):
    pg=doc[52]; del_annots(pg); gred(pg,(47,685.3,152,710.2)); tred(pg,(47,685.3,152,710.2)); bands(doc,52,665,781,[(689.0,712.8)])
def p55(doc):
    pg=doc[54]; del_annots(pg); bands(doc,54,162,781,[(170.0,309.5)])
def p45(doc):
    pg=doc[44]; del_annots(pg); bands(doc,44,64,781,[(66.0,174.0)])
def p44(doc):
    pg=doc[43]; del_annots(pg)
    snap=rb.snapshot(doc,43).tobytes()
    gred(pg,(45,342,293,385)); tred(pg,(45,342,293,385))
    full(pg,(293.5,343.5,528.5,379))
    sh=pg.new_shape(); sh.draw_rect(R(53.2,346.5,527.2,376.5),radius=0.27); sh.finish(fill=FILL,color=None,width=0); sh.commit()
    stamp(pg,snap,(298,344.2,430,376.5),53.2-294.8,0)
    gred(pg,(47,558.5,535,595.0)); tred(pg,(50,561,530,595.0))
    gred(pg,(47,662.2,535,697.0)); tred(pg,(50,664,530,697.0))
    bands(doc,43,485,781,[(559.2,592.2),(660.5,697.2)])
def p43(doc):
    pg=doc[42]; del_annots(pg)
    snap=rb.snapshot(doc,42).tobytes()
    gred(pg,(64,424.3,296,623.5)); tred(pg,(66,425,296,623))
    full(pg,(306,424.5,543,681)); tred(pg,(66,636,185,655))
    tops=[427.5+35*i for i in range(5)]+[618.5,653.5]
    srcs=[427.5,463.5,498.8,541.5,581.2,614.2,648.8]
    for cy0,nt in zip(srcs,tops):
        sh=pg.new_shape(); sh.draw_rect(R(67.5,nt,541.5,nt+30),radius=0.27); sh.finish(fill=FILL,color=None,width=0); sh.commit()
        stamp(pg,snap,(312,cy0-2.2,530,cy0+30),67.5-308.2,nt-cy0)
    stamp(pg,snap,(66,637.5,184,654),0,601.0-638.4+0.0)
def apply(doc):
    for f in (p43,p44,p45,p51,p53,p55): f(doc)
if __name__=='__main__':
    import stepB
    d=pymupdf.open(stepB.SRC); stepB.apply(d); apply(d)
    d.save('/tmp/a2/work.pdf',garbage=3,deflate=True)
    for n in (43,44,45,51,53,55): d[n-1].get_pixmap(dpi=110).save(f'/tmp/a2/a_{n}.png')
