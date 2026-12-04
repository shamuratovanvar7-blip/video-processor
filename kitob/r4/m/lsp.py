import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
import q_lib as Q, reaction_style as rs
def _words(s,color):
    segs=Q.parse(s,color);words=[[]]
    for t,st,b,c in segs:
        for ch in t:
            if ch==' ': words.append([])
            else: words[-1].append((ch,st,b,c))
    return [w for w in words if w]
def lpara(p,x,y,w,s,size=10.99,lead=None,color=Q.NAVY,sp=0.75,align='l'):
    lead=lead or size*1.25;cv=rs.Canvas(p)
    cw=lambda c:cv.width([(c[0],c[1])],size,c[2])
    ww=lambda wd:sum(cw(c) for c in wd)+sp*(len(wd)-1)
    space=cv.width([(' ','n')],size)+sp*2
    lines=[];cur=[];curw=0
    for wd in _words(s,color):
        a=ww(wd)
        if cur and curw+space+a>w: lines.append((cur,curw));cur=[];curw=0
        curw+=(space if cur else 0)+a;cur.append(wd)
    if cur: lines.append((cur,curw))
    for ln,lw in lines:
        xx=x if align=='l' else x+(w-lw)/2
        for k,wd in enumerate(ln):
            if k: xx+=space
            for j,c in enumerate(wd):
                cv.text(xx,y,[(c[0],c[1])],size,c[3],c[2]);xx+=cw(c)+(sp if j<len(wd)-1 else 0)
        y+=lead
    cv.flush();return y
def lwidth(s,size=10.99,sp=0.75):
    cv=rs.Canvas(None);t=0
    wds=_words(s,Q.NAVY)
    for wd in wds: t+=sum(cv.width([(c[0],c[1])],size,c[2]) for c in wd)+sp*(len(wd)-1)
    return t+(cv.width([(' ','n')],size)+sp*2)*(len(wds)-1)
