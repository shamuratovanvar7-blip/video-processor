import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from mlib import _fnt
d=fitz.open('o3.pdf');NAV=(0x1b/255,0x25/255,0x60/255);tot=0
for p in [d[i] for i in range(496-477,501-477)]:
    pix=p.get_pixmap(matrix=fitz.Matrix(2,2));jobs=[]
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                if s['color']!=0: continue
                for c in s['chars']:
                    if c['c']!='–' or c['origin'][0]<380: continue
                    bb=R(c['bbox']);oy=c['origin'][1];cy=oy-s['size']*0.27
                    xm=(bb.x0+bb.x1)/2;q=[sum(pix.pixel(int(xm*2),yy)) for yy in range(int((oy-sz_*0.5)*2),int(oy*2))] if (sz_:=s['size']) else []
                    if q and min(q)<250:
                        rows=[yy for yy in range(int((oy-sz_*0.5)*2),int(oy*2)) if sum(pix.pixel(int(xm*2),yy))<400];cy=(rows[0]+rows[-1])/4;jobs.append((c,s['size'],R(bb.x0+0.3,cy-0.8,bb.x1-0.3,cy+0.8)))
    for c,sz,r in jobs: p.add_redact_annot(r,fill=False)
    if jobs: p.apply_redactions(images=0,graphics=0)
    for c,sz,r in jobs:
        tw=fitz.TextWriter(p.rect,color=NAV);tw.append(c['origin'],'–',font=_fnt('–',False),fontsize=sz);tw.write_text(p)
    tot+=len(jobs)
print('dashes',tot)
d.save('o4.pdf',garbage=3,deflate=True)
