import sys,re;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from mlib import _fnt
d=fitz.open('o5.pdf');cnt=0
def chars_of(l):
    return [dict(c=c['c'],o=fitz.Point(c['origin']),bb=R(c['bbox']),sz=s['size'],col=col(s['color'])) for s in l['spans'] for c in s['chars']]
for pn in range(496,501):
    p=d[pn-477];pix=p.get_pixmap(matrix=fitz.Matrix(2,2))
    def vis(b):
        n=dk=0
        for yy in range(int(b.y0*2),int(b.y1*2)):
            for xx in range(int(b.x0*2),int(b.x1*2)):
                n+=1;dk+=sum(pix.pixel(xx,yy))<550
        return dk/max(n,1)>0.04
    L=[l for b in p.get_text('rawdict')['blocks'] for l in b.get('lines',[])]
    jobs=[];seen=[]
    for l in L:
        C=chars_of(l)
        if l['bbox'][0]<380 or not C or C[0]['c']!='(' or not vis(C[0]['bb']): continue
        X0=C[0]['o'].x;y0,y1=l['bbox'][1],l['bbox'][3]
        if any(abs(X0-a)<1 and abs(y0-b)<2 for a,b in seen): continue
        seen.append((X0,y0))
        row=[]
        for l2 in L:
            cy=(l2['bbox'][1]+l2['bbox'][3])/2
            if y0<cy<y1:
                for c in chars_of(l2):
                    if c['bb'].x0>=X0-0.5 and c['c'].strip() and vis(c['bb']) or (c['c']==' ' and False): row.append(c)
        row.sort(key=lambda c:c['o'].x)
        t=''.join(c['c'] for c in row)
        if ')' not in t or not re.search(r'(oksidlovchi|qaytaruvchi)',t+''): 
            if ')' not in t: continue
        k=next(i for i,c in enumerate(row) if c['c']==')')
        jobs.append((R(X0-0.5,y0+2,566,y1-2),row,k))
    for band,row,k in jobs: p.add_redact_annot(band,fill=False)
    if jobs: p.apply_redactions(images=0,graphics=0)
    for band,row,k in jobs:
        w0=row[1]['o'].x-row[0]['o'].x
        w1=_fnt(')',False).text_length(')',fontsize=row[k]['sz'])
        for i,c in enumerate(row):
            if i==0 or i==k: continue
            sh=w0+(w1 if i>k else 0)
            tw=fitz.TextWriter(p.rect,color=c['col']);tw.append((c['o'].x-sh,c['o'].y),c['c'],font=_fnt(c['c'],False),fontsize=c['sz']);tw.write_text(p)
        cnt+=1
print('labels',cnt)
d.save('o6.pdf',garbage=3,deflate=True)
