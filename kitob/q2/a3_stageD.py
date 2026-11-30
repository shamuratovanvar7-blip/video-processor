import pymupdf
doc=pymupdf.open('/home/user/video-processor/kitob/q2/a3_C.pdf')
FONT='/home/user/video-processor/kitob/fonts/stix/STIXTwoText-latin.ttf'
p=doc[66]
p.add_redact_annot(pymupdf.Rect(445.9,543.9,499.2,557.6),fill=False)
p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
f=pymupdf.Font(fontfile=FONT); size=8.6; w=f.text_length('kartoshka',fontsize=size)
p.insert_text((472.5-w/2,553.9),'kartoshka',fontsize=size,fontname='stixr',fontfile=FONT,color=(0,0,0))
doc.save('/home/user/video-processor/kitob/q2/a3_D.pdf',garbage=3,deflate=True)
