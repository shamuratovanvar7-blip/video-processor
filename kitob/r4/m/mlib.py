import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
from collections import Counter
R=fitz.Rect;P=fitz.Point
def col(c): return ((c>>16&255)/255,(c>>8&255)/255,(c&255)/255)
def vis_lines(p,Z=2):
    """visible text lines: list of dict(text,bbox,spans)"""
    pix=p.get_pixmap(matrix=fitz.Matrix(Z,Z));out=[]
    raw=p.get_text('rawdict')['blocks']
    aps=[(c['c'],c['origin'][0],c['origin'][1]) for b in raw for l in b.get('lines',[]) for s in l['spans'] for c in s['chars'] if c['c'] in '’‘' and len(s['chars'])==1]
    for b in raw:
        for l in b.get('lines',[]):
            sp=[]
            for s in l['spans']:
                t=''.join(c['c'] for c in s['chars'])
                if not t.strip(): continue
                bb=R(s['bbox']);dk=tot=0
                for yy in range(int((bb.y0+bb.height*0.25)*Z),int((bb.y1-bb.height*0.15)*Z)):
                    for xx in range(int(bb.x0*Z),int(bb.x1*Z)):
                        tot+=1;q=pix.pixel(min(xx,pix.width-1),min(yy,pix.height-1))
                        if sum(q)<500: dk+=1
                # fix apostrophes
                chs=list(s['chars']);tt=''
                for c in chs:
                    ch=c['c']
                    if ch==' ':
                        for a,ax,ay in aps:
                            if abs(ay-c['origin'][1])<1 and c['bbox'][0]-1<=ax<=c['bbox'][2]+1: ch=a
                    tt+=ch
                sp.append(dict(text=tt,bbox=bb,size=s['size'],color=col(s['color']),font=s['font'],origin=s['origin'],vis=dk/max(tot,1)))
            if sp: out.append(sp)
    return out,pix
def bg(pix,r,Z=2):
    cn=Counter()
    for yy in range(int(r.y0*Z),int(r.y1*Z),2):
        for xx in range(int(r.x0*Z),int(r.x1*Z),2):
            q=pix.pixel(min(max(xx,0),pix.width-1),min(max(yy,0),pix.height-1))
            if sum(q)>450: cn[q]+=1
    return [v/255 for v in cn.most_common(1)[0][0]] if cn else [1,1,1]
def dump(p,minvis=0.04):
    L,_=vis_lines(p)
    for sp in L:
        v=[s for s in sp if s['vis']>=minvis]
        if v: print([ (round(s['bbox'].x0,1),round(s['bbox'].y0,1),round(s['bbox'].x1,1),round(s['bbox'].y1,1)) for s in v][0], round(v[0]['size'],1), [s['text'] for s in v])
S='/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/'
def crop(p,r,name,z=2):
    p.get_pixmap(matrix=fitz.Matrix(z,z),clip=r).save(S+name)

ARW=fitz.Font(fontfile='/home/user/video-processor/kitob/r4/m/arrows.ttf')
def _fnt(ch,bold):
    if ch in '↑↓←→' : return ARW
    for c,f in rs._pieces(ch,bold): return f
DONE={}
REDACT=[False]
def rep(p,old,new,centered=False,yr=None,minvis=0.05,pad=0.5):
    """replace word old->new in visible lines of page p (char level). returns count"""
    Z=2;pix=p.get_pixmap(matrix=fitz.Matrix(Z,Z))
    raw=p.get_text('rawdict')['blocks']
    aps=[(c['c'],c['origin'][0],c['origin'][1]) for b in raw for l in b.get('lines',[]) for s in l['spans'] for c in s['chars'] if c['c'] in '’‘' and len(s['chars'])==1]
    jobs=[]
    for b in raw:
        for l in b.get('lines',[]):
            ch=[]
            for s in l['spans']:
                for c in s['chars']:
                    cc=c['c']
                    if cc==' ':
                        for a,ax,ay in aps:
                            if abs(ay-c['origin'][1])<1 and c['bbox'][0]-1<=ax<=c['bbox'][2]+1: cc=a
                    ch.append(dict(c=cc,x=c['origin'][0],y=c['origin'][1],bb=R(c['bbox']),sz=s['size'],col=s['color'],bold='Bold' in s['font']))
            t=''.join(c['c'] for c in ch)
            k=t.find(old)
            if k<0: continue
            if yr and not (yr[0]<=ch[k]['y']<=yr[1]): continue
            wb=R(ch[k]['bb'])
            for c in ch[k:k+len(old)]: wb.include_rect(c['bb'])
            dk=tot=0
            for yy in range(int((wb.y0+wb.height*0.3)*Z),int((wb.y1-wb.height*0.15)*Z)):
                for xx in range(int(wb.x0*Z),int(wb.x1*Z)):
                    tot+=1;q=pix.pixel(min(xx,pix.width-1),min(yy,pix.height-1))
                    if sum(q)<500: dk+=1
            if dk/max(tot,1)<minvis: continue
            dl=DONE.setdefault(p.number,[])
            if any(abs(wb.x0-q.x0)<2 and abs(wb.y0-q.y0)<2 for q in dl): continue
            if any(abs(wb.x0-j[2].x0)<1.5 and abs(wb.y0-j[2].y0)<1.5 for j in jobs): continue
            jobs.append((ch,k,wb))
    for ch,k,wb in jobs:
        DONE[p.number].append(wb)
        sz=ch[k]['sz'];bold=ch[k]['bold']
        adv=[ch[i+1]['x']-ch[i]['x']-_fnt(ch[i]['c'],ch[i]['bold']).text_length(ch[i]['c'],fontsize=ch[i]['sz']) for i in range(len(ch)-1) if abs(ch[i+1]['y']-ch[i]['y'])<0.5 and abs(ch[i]['sz']-sz)<0.1 and ch[i]['c']!=' ']
        extra=sorted(adv)[len(adv)//2] if adv else 0
        extra=max(0,extra)
        for i in range(1,len(ch)-1):
            if ch[i-1]['c']=='f' and ch[i]['c'] in 'il' and abs(ch[i+1]['x']-ch[i]['x'])<0.3:
                f0=ch[i-1];nx=f0['x']+_fnt('f',f0['bold']).text_length('f',fontsize=f0['sz'])+extra
                d2=nx+_fnt(ch[i]['c'],ch[i]['bold']).text_length(ch[i]['c'],fontsize=ch[i]['sz'])+extra-ch[i+1]['x']
                ch[i]=dict(ch[i],x=nx)
                for j in range(i+1,len(ch)): ch[j]=dict(ch[j],x=ch[j]['x']+d2)
        out=[];x=ch[k]['x']
        for g in new:
            out.append(dict(ch[k],c=g,x=x));x+=_fnt(g,bold).text_length(g,fontsize=sz)+extra
        e=k+len(old)
        if e<len(ch): delta=x-ch[e]['x']
        else:
            lc=ch[e-1];delta=x-(lc['x']+_fnt(lc['c'],lc['bold']).text_length(lc['c'],fontsize=lc['sz'])+extra)
        newl=ch[:k]+out+[dict(c,x=c['x']+delta) for c in ch[e:]]
        st=0 if centered else k
        shift=-delta/2 if centered else 0
        bb=R(ch[st]['bb'])
        for c in ch[st:]: bb.include_rect(c['bb'])
        if sz<14: cov=R(bb.x0-pad,bb.y0-0.6,bb.x1+pad,bb.y1+0.2)
        else: cov=R(bb.x0-pad,bb.y0+sz*0.08,bb.x1+pad,bb.y1-sz*0.05)
        if REDACT[0]:
            yb=ch[k]['y']
            p.add_redact_annot(R(bb.x0+0.3,yb-sz*0.45,bb.x1+0.5,yb-sz*0.2),fill=False)
            p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE)
        p.draw_rect(cov,color=None,fill=bg(pix,cov))
        for c in newl[st:]:
            if not c['c'].strip(): continue
            g={'ﬁ':'fi','ﬂ':'fl','ﬀ':'ff'}.get(c['c'],c['c'])
            tw=fitz.TextWriter(p.rect,color=col(c['col']));tw.append((c['x']+shift,c['y']),g,font=_fnt(g[0],c['bold']),fontsize=c['sz']);tw.write_text(p)
    return len(jobs)
