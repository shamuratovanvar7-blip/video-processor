import sys,json;sys.path.insert(0,"tools")
import pymupdf,imglabel as il
E_=json.load(open('cmp/img_i2/edits_draft.json'))
only=[int(a) for a in sys.argv[1:]]
d=pymupdf.open('Kimyo_1-qism_yakuniy_v30_yakuniy.pdf')
for e in E_:
    for o in il.relabel(d,e['pages'],e['xref'],e['items']): print(e['xref'],o)
d.save('cmp/img_i2/test.pdf')
o=pymupdf.open('Kimyo_1-qism_yakuniy_v30_yakuniy.pdf')
for e in E_:
    if only and e['xref'] not in only: continue
    r=pymupdf.Rect(e['bbox'])+(-3,-3,3,3); pn=e['pages'][0]-1
    d[pn].get_pixmap(dpi=300,clip=r).save(f"cmp/img_i2/new_{e['xref']}.png")
    o[pn].get_pixmap(dpi=300,clip=r).save(f"cmp/img_i2/old_{e['xref']}.png")
