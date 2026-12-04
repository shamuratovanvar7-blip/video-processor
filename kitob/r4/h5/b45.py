import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from collections import Counter
R=fitz.Rect;P=fitz.Point
d=fitz.open("r4/h5/out7.pdf")
Z=4
def fnt(ch,bold):
    for c,f in rs._pieces(ch,bold): return f
def mask(pix,r):
    out=set()
    for yy in range(int(r.y0*Z),int(r.y1*Z)):
        for xx in range(int(r.x0*Z),int(r.x1*Z)):
            if 0<=xx<pix.width and 0<=yy<pix.height:
                q=pix.pixel(xx,yy)
                if sum(q)<600: out.add((xx,yy))
    return out
log=[]
for pi,p in enumerate(d):
    sp=[s for b in p.get_text('rawdict')['blocks'] for l in b.get('lines',[]) for s in l['spans']]
    for s in sp: s['text']=''.join(c['c'] for c in s['chars'])
    cand=[s for s in sp if 'olg‘iz' in s['text']]
    if not cand: continue
    pix=p.get_pixmap(matrix=fitz.Matrix(Z,Z))
    jobs=[]
    for s in cand:
        b=R(s['bbox']);bold='Bold' in s['font']
        # template
        t=fitz.open();tp=t.new_page(width=p.rect.width,height=p.rect.height)
        tw=fitz.TextWriter(tp.rect)
        for c in s['chars']:
            if c['c'].strip(): tw.append(c['origin'],c['c'],font=fnt(c['c'],bold),fontsize=s['size'])
        tw.write_text(tp);tpix=tp.get_pixmap(matrix=fitz.Matrix(Z,Z))
        A=mask(pix,b);B=mask(tpix,b)
        # tolerance: dilate B by 1px
        Bd=set((x+dx,y+dy) for x,y in B for dx in (-1,0,1) for dy in (-1,0,1))
        rec=len([q for q in B if q in A])/max(len(B),1)   # template ink present on page
        Ad=set((x+dx,y+dy) for x,y in A for dx in (-1,0,1) for dy in (-1,0,1))
        rec=len([q for q in B if q in Ad])/max(len(B),1)
        prec=len([q for q in A if q in Bd])/max(len(A),1)
        if rec>0.85 and prec>0.6: jobs.append(s)
        else: log.append(('skip',pi+315,round(rec,2),round(prec,2),s['text'][:40]))
    for s in jobs:
        b=R(s['bbox']);bold='Bold' in s['font'];size=s['size'];ch=s['chars'];txt=s['text']
        c=s['color'];col=((c>>16&255)/255,(c>>8&255)/255,(c&255)/255)
        nat=[fnt(x['c'],bold).text_length(x['c'],fontsize=size) for x in ch]
        adv=[ch[i+1]['origin'][0]-ch[i]['origin'][0] for i in range(len(ch)-1)]
        extra=sorted(adv[i]-nat[i] for i in range(len(adv)))[len(adv)//2] if adv else 0
        k0=min(i for i in range(len(txt)) if txt[i:i+7] in ('yolg‘iz','Yolg‘iz'))
        # build new glyph list from k0
        out=[];x=ch[k0]['origin'][0];i=k0;delta=0
        while i<len(ch):
            if txt[i:i+7] in ('yolg‘iz','Yolg‘iz'):
                w='Elektron' if txt[i]=='Y' else 'elektron'
                for g in w:
                    out.append((x,g));x+=fnt(g,bold).text_length(g,fontsize=size)+extra
                i+=7
                if i<len(ch): delta=x-ch[i]['origin'][0]
                continue
            out.append((ch[i]['origin'][0]+delta,ch[i]['c']));
            x=ch[i]['origin'][0]+delta+(adv[i] if i<len(adv) else nat[i]);i+=1
        xs=ch[k0]['origin'][0];newend=out[-1][0]+nat[-1]
        cov=R(ch[k0]["bbox"][0]-0.3,b.y0+0.3,b.x1+0.6,b.y1+0.9)
        # background: most common non-ink colour
        cnt=Counter()
        for yy in range(int(cov.y0*Z),int(cov.y1*Z),2):
            for xx in range(int(cov.x0*Z),int(cov.x1*Z),2):
                q=pix.pixel(xx,yy)
                if sum(q)>450: cnt[q]+=1
        bg=cnt.most_common(1)[0][0]
        nxt=[R(t['bbox']).x0 for t in sp if t is not s and R(t['bbox']).x0>=b.x1-1 and min(R(t['bbox']).y1,b.y1)-max(R(t['bbox']).y0,b.y0)>2]
        lim=(min(nxt)-0.4) if nxt else b.x1+(4 if bg==(255,255,255) else 0.3)
        sx=min(1.0,(lim-xs)/(newend-xs))
        p.draw_rect(cov,color=None,fill=[v/255 for v in bg])
        tw=fitz.TextWriter(p.rect,color=col);oy=ch[k0]['origin'][1]
        for xx,g in out:
            if g.strip(): tw.append((xs+(xx-xs)*sx,oy),g,font=fnt(g,bold),fontsize=size)
        tw.write_text(p)
        log.append((pi+315,round(sx,3),round(extra,2),bg,''.join(g for _,g in out)))
for l in log: print(l)
d.save("r4/h5/out8.pdf",garbage=4,clean=True,deflate=True)
