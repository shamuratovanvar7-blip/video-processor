import fitz,sys
d=fitz.open(sys.argv[1]);n=int(sys.argv[2]);keys=sys.argv[3:]
p=d[n-421]
for b in p.get_text('dict')['blocks']:
    for l in b.get('lines',[]):
        t=''.join(s['text'] for s in l['spans'])
        if any(k in t for k in keys):
            s=l['spans'][0];print([round(v,1) for v in l['bbox']],s['font'],round(s['size'],2),hex(s['color']),'|',t)
