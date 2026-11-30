import sys,json; sys.path.insert(0,'tools')
import pymupdf, imglabel as il
d=pymupdf.open('Kimyo_1-qism_yakuniy_v30_yakuniy.pdf')
import pymupdf as P
only=set(map(int,sys.argv[1:]))
pg=d[12]
for e in json.load(open('cmp/imgedits/i1_input.json')):
    if e['pages']==[13]: pg.add_redact_annot(P.Rect(*e['bbox']))
pg.apply_redactions(images=P.PDF_REDACT_IMAGE_NONE,graphics=P.PDF_REDACT_LINE_ART_NONE,text=P.PDF_REDACT_TEXT_REMOVE)
for e in json.load(open('cmp/img_i1/edits_draft.json')):
    if only and e['xref'] not in only: continue
    r=il.relabel(d,e['pages'],e['xref'],e['items']); print(e['xref'],[(x['text'],x['size']) for x in r])
d.save('cmp/img_i1/test.pdf')
