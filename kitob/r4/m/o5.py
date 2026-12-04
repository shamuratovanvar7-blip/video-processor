import sys,re;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from mlib import _fnt
d=fitz.open('o4.pdf');cnt=0
def chars_of(l):
    out=[]
    for s in l['spans']:
        for c in s['chars']: out.append(dict(c=c['c'],o=fitz.Point(c['origin']),bb=R(c['bbox']),sz=s['size'],col=col(s['color'])))
    return out
for pn in range(496,501):
    p=d[pn-477];pix=p.get_pixmap(matrix=fitz.Matrix(2,2))
    L=[l for b in p.get_text('rawdict')['blocks'] for l in b.get('lines',[])]
    def vis(ch):
        b=ch['bb'];n=dk=0
        for yy in range(int(b.y0*2),int(b.y1*2)):
            for xx in range(int(b.x0*2),int(b.x1*2)):
                n+=1;dk+=sum(pix.pixel(xx,yy))<550
        return dk/max(n,1)>0.04
    jobs=[]
    for l in L:
        C=chars_of(l);t=''.join(c['c'] for c in C)
        if l['bbox'][0]<380 or not re.match(r'^[A-Z][a-z]?[+−]?\d',t) or '(' not in t: continue
        if not vis(C[0]): continue
        k=t.index('(');X0=C[0]['o'].x;sh=C[k]['o'].x-X0;y0,y1=l['bbox'][1],l['bbox'][3];yb=C[k]['o'].y
        mv=[];band=R(X0-0.5,y0+2,560,y1-2)
        for l2 in L:
            cy=(l2['bbox'][1]+l2['bbox'][3])/2
            if y0<cy<y1:
                for c in chars_of(l2):
                    if c['bb'].x0>=C[k]['bb'].x0-0.3 and c['c'].strip(): mv.append(c)
        cont=None
        for l2 in L:
            if abs(l2['bbox'][0]-X0)<1.5 and y1-3<l2['bbox'][1]<y1+6 and l2 is not l:
                C2=chars_of(l2);t2=''.join(c['c'] for c in C2)
                if '(' not in t2 and ' ' not in t2.strip() and vis(C2[0]): cont=(l2,C2)
        jobs.append((band,mv,sh,cont,yb))
    for band,mv,sh,cont,yb in jobs:
        p.add_redact_annot(band,fill=False)
        if cont: b2=R(cont[0]['bbox']);p.add_redact_annot(R(b2.x0-0.5,b2.y0+2,b2.x1+0.5,b2.y1-2),fill=False)
    if jobs: p.apply_redactions(images=0,graphics=0)
    for band,mv,sh,cont,yb in jobs:
        end=0
        for c in mv:
            tw=fitz.TextWriter(p.rect,color=c['col']);tw.append((c['o'].x-sh,c['o'].y),c['c'],font=_fnt(c['c'],False),fontsize=c['sz']);tw.write_text(p)
            end=max(end,c['o'].x-sh+_fnt(c['c'],False).text_length(c['c'],fontsize=c['sz']))
        if cont:
            C2=cont[1];x=end+_fnt(' ',False).text_length(' ',fontsize=C2[0]['sz'])+0.8;dx=x-C2[0]['o'].x
            if x+(C2[-1]['bb'].x1-C2[0]['o'].x)>566: dx=None
            for c in C2:
                o=(c['o'].x+dx,yb) if dx is not None else (c['o'].x,c['o'].y)
                tw=fitz.TextWriter(p.rect,color=c['col']);tw.append(o,c['c'],font=_fnt(c['c'],False),fontsize=c['sz']);tw.write_text(p)
        cnt+=1
print('labels',cnt)
d.save('o5.pdf',garbage=3,deflate=True)
