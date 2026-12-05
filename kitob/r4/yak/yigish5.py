# 5-qismni boblardan yig'ish: sahifa raqamlari ketma-ket, chap/o'ng kolontitullar juft-toqlikka mos
import fitz,re,sys
K='/home/user/video-processor/kitob/'
FILES=['Kimyo_5-qism_dissotsiatsiya_v6.pdf','Kimyo_5-qism_pH-gidroliz_v9.pdf','Kimyo_5-qism_oksidlanish_v16.pdf','Kimyo_5-qism_elektroliz_YAKUNIY.pdf']
START=421;YEL=(1,1,0.4);CY=(0,.8,1);FR=K+'fonts/stix/STIXTwoText-latin.ttf'
src=[fitz.open(K+f) for f in FILES]
def pnum(p):  # oxirgi 3 xonali span — ko'rinadigan raqam (oldingilari eski yashirin qatlamlar)
    r=None
    for b in p.get_text('dict',clip=fitz.Rect(0,785,600,842))['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                if re.fullmatch(r'\d{3}',s['text'].strip()): r=int(s['text'])
    return r
def label(p): return ' '.join(p.get_text(clip=fitz.Rect(0,0,600,62)).split())
# har bir bob yorlig'i uchun juft/toq namunaviy betlar
REF={};FOOT={}
pages=[]
for d in src:
    for i,p in enumerate(d):
        n=pnum(p);lb=label(p);pages.append((d,i,n,lb))
        REF.setdefault((lb,n%2),(d,i));FOOT.setdefault(n%2,(d,i))
print([x[2] for x in pages])
# raqamsiz pastki kolontitul namunalari
FT={}
for par,(d,i) in FOOT.items():
    t=fitz.open();t.insert_pdf(d,from_page=i,to_page=i);tp=t[0]
    cx=546.0 if par else 49.15
    tp.add_redact_annot(fitz.Rect(cx-22,785,cx+22,830))
    tp.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE)
    left=[s for b in tp.get_text('dict',clip=fitz.Rect(cx-22,785,cx+22,830))['blocks'] for l in b.get('lines',[]) for s in l['spans']]
    print('namuna',par,'qolgan matn:',[s['text'] for s in left])
    FT[par]=t
out=fitz.open();KEEP=[]  # graft-map to'qnashuvining oldini olish
for k,(d,i,n,lb) in enumerate(pages):
    new=START+k
    one=fitz.open();KEEP.append(one);one.insert_pdf(d,from_page=i,to_page=i)
    if new==n:
        out.insert_pdf(one);continue
    p=one[0];W,H=p.rect.width,p.rect.height
    rd,ri=REF[(lb,new%2)];fd,fi=FOOT[new%2]
    for r in (fitz.Rect(0,0,W,62),fitz.Rect(0,781,W,H)):
        sh=p.new_shape();sh.draw_rect(r);sh.finish(color=None,fill=(1,1,1));sh.commit()
    p.show_pdf_page(fitz.Rect(0,0,W,62),rd,ri,clip=fitz.Rect(0,0,W,62))
    p.show_pdf_page(fitz.Rect(0,781,W,H),FT[new%2],0,clip=fitz.Rect(0,781,W,H))
    cx=546.0 if new%2 else 49.15
    sh=p.new_shape();sh.draw_circle(fitz.Point(cx,805.9),18.3);sh.finish(color=None,fill=YEL);sh.commit()
    sh=p.new_shape();sh.draw_circle(fitz.Point(cx,805.9),17.9);sh.finish(color=CY,fill=YEL,width=1.1);sh.commit()
    f=fitz.Font(fontfile=FR);s=str(new);w=f.text_length(s,fontsize=14)
    p.insert_text(fitz.Point(cx-w/2,810.8),s,fontsize=14,fontname='stxr',fontfile=FR,color=(0,0,0))
    one=fitz.open('pdf',one.tobytes(garbage=1,deflate=True));KEEP.append(one)
    out.insert_pdf(one)
out.save(sys.argv[1],garbage=int(sys.argv[2]) if len(sys.argv)>2 else 4,deflate=True)
print(len(out),'bet',START,'-',START+len(out)-1)
