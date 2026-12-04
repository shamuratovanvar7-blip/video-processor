import fitz,sys
d=fitz.open(sys.argv[1]);n=int(sys.argv[2]);keys=sys.argv[3:]
p=d[n-421]
for b in p.get_text('dict')['blocks']:
    for l in b.get('lines',[]):
        t=''.join(s['text'] for s in l['spans'])
        if any(k in t for k in keys):
            print('L',[round(v,1) for v in l['bbox']],'|',t)
            print('   ',[(s['text'],round(s['size'],1),hex(s['color']),s['font'][-7:],round(s['origin'][0],1),round(s['origin'][1],1)) for s in l['spans']])
