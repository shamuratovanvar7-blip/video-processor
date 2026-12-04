import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from collections import Counter
R=fitz.Rect
d=fitz.open("r4/h5/out14.pdf")
def fnt(ch,bold):
    for c,f in rs._pieces(ch,bold): return f
def col(c): return ((c>>16&255)/255,(c>>8&255)/255,(c&255)/255)
OLD=("Van’t-Hoff","Van't-Hoff","Van t-Hoff");NEW="Vant-Goff"
cnt=0
for pi in range(31,47):
    p=d[pi]
    lines=[]
    raw=p.get_text('rawdict')['blocks']
    aps=[(c['c'],c['origin'][0],c['origin'][1]) for b in raw for l in b.get('lines',[]) for s in l['spans'] for c in s['chars'] if c['c'] in '’‘' and len(s['chars'])==1]
    for b in raw:
        for l in b.get('lines',[]):
            ch=[]
            for s in l['spans']:
                for c in s['chars']: ch.append(dict(c=c['c'],x=c['origin'][0],y=c['origin'][1],bb=R(c['bbox']),sz=s['size'],col=s['color'],bold='Bold' in s['font']))
            for c in ch:
                if c['c']==' ':
                    for a,ax,ay in aps:
                        if abs(ay-c['y'])<1 and c['bb'].x0-1<=ax<=c['bb'].x1+1: c['c']=a;c['x']=ax
            t=''.join(c['c'] for c in ch)
            if any(o in t for o in OLD): lines.append((ch,t))
    pix=p.get_pixmap(dpi=144);seen=[]
    for ch,t in lines:
        k=min(t.find(o) for o in OLD if o in t)
        bb=R(ch[k]['bb']);[bb.include_rect(c['bb']) for c in ch]
        if any(abs(bb.x0-s.x0)<1 and abs(bb.y0-s.y0)<1 for s in seen): continue
        # visibility: dark pixels in the word box
        wb=R(ch[k]['bb']);[wb.include_rect(c['bb']) for c in ch[k:k+10]]
        dk=tot=0
        for yy in range(int(wb.y0*2)+2,int(wb.y1*2)-1):
            for xx in range(int(wb.x0*2),int(wb.x1*2)):
                tot+=1;q=pix.pixel(min(xx,pix.width-1),min(yy,pix.height-1))
                if sum(q)<400: dk+=1
        if dk/max(tot,1)<0.06: continue
        seen.append(bb)
        sz=ch[k]['sz'];bold=ch[k]['bold']
        adv=[ch[i+1]['x']-ch[i]['x']-fnt(ch[i]['c'],ch[i]['bold']).text_length(ch[i]['c'],fontsize=ch[i]['sz']) for i in range(len(ch)-1) if abs(ch[i+1]['y']-ch[i]['y'])<0.5 and ch[i]['sz']==sz]
        extra=sorted(adv)[len(adv)//2] if adv else 0
        out=[];x=ch[k]['x']
        for g in NEW:
            out.append(dict(ch[k],c=g,x=x));x+=fnt(g,bold).text_length(g,fontsize=sz)+extra
        delta=x-ch[k+10]['x'] if k+10<len(ch) else 0
        new=ch[:k]+out+[dict(c,x=c['x']+delta) for c in ch[k+10:]]
        shift=-delta/2 if sz>=14 else 0
        # background
        cn=Counter()
        for yy in range(int(bb.y0*2),int(bb.y1*2),2):
            for xx in range(int(bb.x0*2),int(bb.x1*2),2):
                q=pix.pixel(min(xx,pix.width-1),min(yy,pix.height-1))
                if sum(q)>450: cn[q]+=1
        bgc=[v/255 for v in cn.most_common(1)[0][0]]
        cov=R(bb.x0-0.5,bb.y0+0.6,bb.x1+0.5,bb.y1+0.4) if sz<14 else R(bb.x0-0.5,bb.y0+0.2,bb.x1+0.5,bb.y1-0.2) if sz<20 else R(bb.x0-0.5,bb.y0+2,bb.x1+0.5,bb.y1-1)
        p.draw_rect(cov,color=None,fill=bgc)
        for c in new:
            if not c['c'].strip(): continue
            tw=fitz.TextWriter(p.rect,color=col(c['col']));tw.append((c['x']+shift,c['y']),c['c'],font=fnt(c['c'],c['bold']),fontsize=c['sz']);tw.write_text(p)
        cnt+=1;print(pi+315,round(sz,1),round(delta,2),t[:50])
print(cnt)
d.save("r4/h5/out15.pdf",garbage=4,clean=True,deflate=True)
