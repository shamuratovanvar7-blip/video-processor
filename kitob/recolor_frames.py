import pikepdf,sys
from pikepdf import Operator
# usage: recolor_frames.py OUT.pdf [SRC.pdf]
SRC=sys.argv[2] if len(sys.argv)>2 else '/root/.claude/uploads/151220f8-44cb-5bc6-9a7b-65372a71d60c/3d2480fc-Organik_kimyo_Alkenlar_Termes5.pdf'
DST=sys.argv[1]
pdf=pikepdf.open(SRC)
TEAL=(0.082,0.627,0.639); CY=[0.0,0.8,1.0]
MINLEN=int(sys.argv[3]) if len(sys.argv)>3 else 0
DASHCURVE=len(sys.argv)>4 and sys.argv[4]=='dash'   # 20: leave short teal strokes (chemical bonds) alone
def isteal(a):
    # the book's teal in its several spellings (0.082/0.078/0.071/0.08 .627 .639, flowchart 0.122 .647 .577)
    try:
        r, g, b = [float(x) for x in a]
        return 0.06 <= r <= 0.135 and 0.615 <= g <= 0.66 and 0.56 <= b <= 0.65
    except Exception: return False
PATHOPS={'m','l','re','c','v','y','h'}
PAINT={'S','s'}
CLEAR={'f','F','f*','B','B*','b','b*','n'}
changed=0
def process(obj):
    global changed
    ins=list(pikepdf.parse_content_stream(obj))
    out=[];stroke=None;lw=1.0;pstart=None;curve=False;hasre=False;n=0;pts=[];gst=[];maxl=0;last=None
    for a,o in ins:
        op=str(o)
        if op=='RG': stroke=a
        elif op in('G','K','SC','SCN','CS'): stroke=None   # black/other stroke colour: not teal any more
        elif op=='q': gst.append((stroke,lw))
        elif op=='Q' and gst: stroke,lw=gst.pop()
        if op=='w':
            try: lw=float(a[0])
            except Exception: pass
        if op in PATHOPS:
            if pstart is None: pstart=len(out)
            if op in('c','v','y'): curve=True
            if op=='re': hasre=True
            try:
                v=[float(x) for x in a]
                if op=='l' and last is not None: maxl=max(maxl,abs(v[0]-last[0])+abs(v[1]-last[1]))
                if len(v)>=2 and op!='re': last=(v[-2],v[-1])
                if op=='re': pts+=[(v[0],v[1]),(v[0]+v[2],v[1]+v[3])]
                else: pts+=list(zip(v[0::2],v[1::2]))
            except Exception: pass
            out.append((a,o)); continue
        if op in PAINT and pstart is not None:
            big=bool(pts) and (max(p[0] for p in pts)-min(p[0] for p in pts)>=20 or max(p[1] for p in pts)-min(p[1] for p in pts)>=20)
            dim=max(max(p[0] for p in pts)-min(p[0] for p in pts),max(p[1] for p in pts)-min(p[1] for p in pts)) if pts else 0
            tiny=bool(pts) and lw<0.45   # thin table rules / dashes (bonds are thicker)
            pts=[]
            if stroke is not None and isteal(stroke) and curve and big:
                if DASHCURVE and maxl<30:   # all-curve line (polymer chain drawing), not a frame: keep
                    out.append((a,o))
                elif DASHCURVE:   # the only frame here: make it dashed cyan instead of removing it
                    out[pstart:pstart]=[([],Operator('q')),(CY,Operator('RG')),([0.6],Operator('w')),([pikepdf.Array([3,2]),0],Operator('d'))]
                    out.append((a,o)); out.append(([],Operator('Q'))); n+=1
                else:
                    del out[pstart:]; n+=1
            elif stroke is not None and isteal(stroke) and not curve and (big or tiny or hasre or lw>=0.7 or MINLEN == 0):
                out.insert(pstart,([pikepdf.Object.parse(str(x).encode()) if False else x for x in CY],Operator('RG')))
                out.append((a,o)); out.append((list(stroke),Operator('RG'))); n+=1
            else: out.append((a,o))
            pstart=None;curve=False;hasre=False;maxl=0;last=None; continue
        if op in CLEAR or op in('W','W*'):
            if op in CLEAR: pstart=None;curve=False;pts=[];hasre=False;maxl=0;last=None
            out.append((a,o)); continue
        out.append((a,o))
    if n:
        changed+=n
        data=pikepdf.unparse_content_stream(out)
        return data
    return None
seen=set()
def walk(obj,res):
    data=process(obj)
    if data is not None:
        if isinstance(obj,pikepdf.Stream) or True:
            pass
    return data
for pg in pdf.pages:
    stack=[(pg,pg.Resources,True)]
    while stack:
        obj,res,ispage=stack.pop()
        data=process(obj)
        if data is not None:
            if ispage: pg.Contents=pdf.make_stream(data)
            else: obj.write(data)
        # recurse
        ins=pikepdf.parse_content_stream(obj) if data is None else pikepdf.parse_content_stream(pikepdf.Stream(pdf,data))
        for a,o in ins:
            if str(o)=='Do':
                x=res.XObject[str(a[0])]
                if x.objgen in seen or x.get('/Subtype')!='/Form': continue
                seen.add(x.objgen); stack.append((x,x.get('/Resources',res),False))
pdf.save(DST); print('recolored strokes',changed)
