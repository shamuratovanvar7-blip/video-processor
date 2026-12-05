import fitz,sys
d=fitz.open('/home/user/video-processor/kitob/Organik_kimyo_Alkanlar.pdf')
for a in sys.argv[1:]:
    i,y0,y1=(list(map(float,a.split(':')))+[0,842])[:3] if ':' in a else (float(a),0,842)
    p=d[int(i)];print('=== page',int(i)+13)
    for b in p.get_text('dict',clip=fitz.Rect(0,y0,600,y1))['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans']);s0=l['spans'][0]
            print([round(x,1) for x in l['bbox']],round(s0['size'],1),s0['font'][:16],hex(s0['color']),t[:90])
