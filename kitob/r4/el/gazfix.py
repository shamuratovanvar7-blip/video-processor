# Rasm yorliqlaridagi formulalar (H2, O2, CuSO4) pastki qator bilan to'qnashmasligi uchun yuqoriga suriladi
import fitz,sys
FB='/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin-bold.ttf'
src,dst=sys.argv[1:3]
d=fitz.open(src)
# (bet, x0, x1, pastki qator y0, siljish)
T=[(5,170,200,165.7,2.4),(5,398,425,165.7,2.6),(6,405,440,170.7,1.4),
   (7,260,285,630.8,1.0),(7,325,348,631.0,1.0),(7,486,508,631.3,1.0),(8,316,340,193.3,1.0)]
for pi,x0,x1,gy,dl in T:
    p=d[pi];sel=[]
    for b in p.get_text('dict',clip=fitz.Rect(x0,gy-14,x1,gy))['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                r=fitz.Rect(s['bbox'])
                if s['text'].strip() and r.y0<gy-1 and r.x0>=x0-1 and r.x1<=x1+1 and '(' not in s['text'] and 'eritma' not in s['text']: sel.append(s)
    print(pi,[s['text'] for s in sel])
    for s in sel:
        r=fitz.Rect(s['bbox']);p.add_redact_annot(fitz.Rect(r.x0+0.2,r.y0,r.x1-0.2,min(r.y1,gy-0.3)))
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE,text=fitz.PDF_REDACT_TEXT_REMOVE)
    for s in sel:
        c=s['color'];col=((c>>16)/255,((c>>8)&255)/255,(c&255)/255)
        p.insert_text((s['origin'][0],s['origin'][1]-dl),s['text'],fontsize=s['size'],fontname='stixb',fontfile=FB,color=col)
d.save(dst,garbage=3,deflate=True)
