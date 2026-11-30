import json,sys,pymupdf
sys.path.insert(0,'/home/user/video-processor/kitob/tools')
import imglabel as il
inp={e['xref']:e for e in json.load(open('/home/user/video-processor/kitob/cmp/imgedits/i3_input.json'))}
items=json.load(open('/home/user/video-processor/kitob/cmp/img_i3/items.json'))
only=[int(a) for a in sys.argv[1:]]
d=pymupdf.open('/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v30_yakuniy.pdf')
for x,it in items.items():
    x=int(x)
    if only and x not in only: continue
    il.relabel(d,inp[x]['pages'],x,it)
d.save('/home/user/video-processor/kitob/cmp/img_i3/test.pdf')
for x in items:
    x=int(x)
    if only and x not in only: continue
    p=d[inp[x]['pages'][0]-1]; bb=inp[x]['bbox']
    p.get_pixmap(dpi=300,clip=pymupdf.Rect(*bb)).save(f'/home/user/video-processor/kitob/cmp/img_i3/r{x}.png')
