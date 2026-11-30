import pymupdf
STIX='/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin.ttf'
def do12(d):
    p=d[11]
    row=pymupdf.Rect(64,247,570,268)
    pills=[]
    for dr in p.get_drawings():
        r=dr['rect']
        if abs(r.y0-249.0)<0.2 and abs(r.y1-265.5)<0.2 and dr.get('fill') and r.width<40 and r.x0>60: pills.append((r,dr['fill']))
    pills.sort(key=lambda t:t[0].x0)
    assert len(pills)==20,len(pills)
    spans=[]
    for b in p.get_text('dict',clip=row)['blocks']:
        for l in b['lines']:
            for s in l['spans']: spans.append((s['text'],s['size'],s['origin']))
    p.add_redact_annot(row,fill=False)
    p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    k=(542.4-67.5)/(pills[-1][0].x1-67.5)
    mp=lambda x:67.5+(x-67.5)*k
    font=pymupdf.Font(fontfile=STIX)
    sh=p.new_shape()
    for r,f in pills:
        nr=pymupdf.Rect(mp(r.x0),r.y0,mp(r.x1),r.y1)
        sh.draw_rect(nr,radius=0.3); sh.finish(fill=f,color=None,width=0)
    sh.commit()
    tw=pymupdf.TextWriter(p.rect,color=(0,0,0))
    for r,f in pills:
        ss=[s for s in spans if r.x0-0.5<=s[2][0]<=r.x1]
        tot=sum(font.text_length(t,fontsize=sz) for t,sz,o in ss)
        c=mp((r.x0+r.x1)/2); x=c-tot/2
        for t,sz,o in ss:
            tw.append((x,o[1]),t,font=font,fontsize=sz); x+=font.text_length(t,fontsize=sz)
    tw.write_text(p)
if __name__=='__main__':
    d=pymupdf.open('/home/user/video-processor/kitob/q2/s3.pdf'); d.select(list(range(28)))
    do12(d)
    d[11].get_pixmap(dpi=130,clip=pymupdf.Rect(40,200,570,310)).save('/tmp/claude-0/sp/w/p12after.png')
