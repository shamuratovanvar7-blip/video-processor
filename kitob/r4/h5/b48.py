import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from collections import Counter
R=fitz.Rect;P=fitz.Point
d=fitz.open("r4/h5/out10.pdf")
Z=4
def fnt(ch,bold=False):
    for c,f in rs._pieces(ch,bold): return f
def mask(pix,r):
    out=set()
    for yy in range(int(r.y0*Z),int(r.y1*Z)):
        for xx in range(int(r.x0*Z),int(r.x1*Z)):
            if 0<=xx<pix.width and 0<=yy<pix.height and sum(pix.pixel(xx,yy))<600: out.add((xx,yy))
    return out
def visible(p,pix,s):
    b=R(s['bbox']);t=fitz.open();tp=t.new_page(width=p.rect.width,height=p.rect.height)
    tw=fitz.TextWriter(tp.rect)
    for c in s['chars']:
        if c['c'].strip(): tw.append(c['origin'],c['c'],font=fnt(c['c']),fontsize=s['size'])
    tw.write_text(tp);tpix=tp.get_pixmap(matrix=fitz.Matrix(Z,Z))
    A=mask(pix,b);B=mask(tpix,b)
    if not B: return False
    Ad=set((x+dx,y+dy) for x,y in A for dx in (-1,0,1) for dy in (-1,0,1))
    Bd=set((x+dx,y+dy) for x,y in B for dx in (-1,0,1) for dy in (-1,0,1))
    return len([q for q in B if q in Ad])/len(B)>0.85 and len([q for q in A if q in Bd])/max(len(A),1)>0.6
def bgcol(pix,r):
    cnt=Counter()
    for yy in range(int(r.y0*Z),int(r.y1*Z),2):
        for xx in range(int(r.x0*Z),int(r.x1*Z),2):
            if 0<=xx<pix.width and 0<=yy<pix.height:
                q=pix.pixel(xx,yy)
                if sum(q)>450: cnt[q]+=1
    return [v/255 for v in cnt.most_common(1)[0][0]] if cnt else [1,1,1]
def col(s): c=s['color'];return ((c>>16&255)/255,(c>>8&255)/255,(c&255)/255)
n=Counter()
for bk in range(346,362):
    p=d[bk-315]
    sp=[s for b in p.get_text('rawdict')['blocks'] for l in b.get('lines',[]) for s in l['spans']]
    for s in sp: s['text']=''.join(c['c'] for c in s['chars'])
    pix=p.get_pixmap(matrix=fitz.Matrix(Z,Z))
    ops=[]   # (span, charindex, kind)
    for s in sp:
        t=s['text']
        for i,c in enumerate(t):
            if bk>=358 and c=='V' and t[i+1:i+2]!='a': ops.append((s,i,'v'))
            if bk>=358 and c=='L' and t[i+1:i+2]=='·': ops.append((s,i,'l'))
            if 357<=bk<=360 and c=='t' and i>0 and t[i-1]=='Δ': ops.append((s,i,'deg'))
            if bk==353 and t.startswith('t = ') and i==0: ops.append((s,i,'tau'))
    vis={}
    for s,i,k in ops:
        ch=s['chars'][i];cb=R(ch['bbox'])
        dk=0;tot=0
        for yy in range(int(cb.y0*Z)+2,int(cb.y1*Z)-1):
            for xx in range(int(cb.x0*Z),int(cb.x1*Z)):
                tot+=1;q=pix.pixel(min(xx,pix.width-1),min(yy,pix.height-1))
                if sum(q)<380: dk+=1
        if dk/max(tot,1)<0.06: n['hidden']+=1;continue
        b=R(ch['bbox']);ox,oy=ch['origin'];sz=s['size']
        if k in ('v','l','tau'):
            g={'v':'v','l':'l','tau':'τ'}[k]
            cov=R(b.x0-0.2,b.y0+0.5,b.x1+0.2,b.y1+0.3)
            p.draw_rect(cov,color=None,fill=bgcol(pix,cov))
            f=fnt(g);w=f.text_length(g,fontsize=sz);ow=b.width
            tw=fitz.TextWriter(p.rect,color=col(s));tw.append((ox+(ow-w)/2 if k!='tau' else ox,oy),g,font=f,fontsize=sz);tw.write_text(p)
        else:
            tw=fitz.TextWriter(p.rect,color=col(s));tw.append((b.x1+0.1,oy-sz*0.05),'°',font=fnt('°'),fontsize=sz*0.8);tw.write_text(p)
        n[k]+=1
    if bk==352:
        s=[s for s in sp if 'Vant-Goff' in s['text']][0];b=R(s['bbox']);oy=s['origin'][1]
        rest=[t for t in sp if R(t['bbox']).x0>=b.x1-1 and abs(t['origin'][1]-oy)<1]
        x1=max([R(t['bbox']).x1 for t in rest]+[b.x1])
        cov=R(b.x0-0.3,b.y0+0.3,x1+0.5,b.y1+0.8);p.draw_rect(cov,color=None,fill=bgcol(pix,cov))
        cv=rs.Canvas(p);x=cv.text(b.x0,oy,[("Van’t-Hoff qoidasi:",'n')],s['size'],col(s))
        for t in sorted(rest,key=lambda t:t['bbox'][0]): x=cv.text(x,oy,[(t['text'],'n')],t['size'],col(t))
        cv.flush();print('352 line end',x,'orig',x1)
print(n)
d.save("r4/h5/out11.pdf",garbage=4,clean=True,deflate=True)
