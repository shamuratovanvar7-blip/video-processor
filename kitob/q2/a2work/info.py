import pymupdf,sys
d=pymupdf.open('/home/user/video-processor/kitob/q2/s3.pdf')
def info(n,y0,y1,x0=-1,x1=999):
    p=d[n-1]
    print('--- page',n)
    for i,dr in enumerate(p.get_drawings()):
        r=dr['rect']
        if r.y1>=y0 and r.y0<=y1 and r.x1>=x0 and r.x0<=x1:
            f=dr.get('fill'); c=dr.get('color')
            print('D',i,[round(v,1) for v in r],f and tuple(round(c_,3) for c_ in f),c and tuple(round(c_,2) for c_ in c),dr['type'],len(dr['items']),dr.get('width'))
    for b in p.get_text('dict')['blocks']:
        if b['type']==0:
            for l in b['lines']:
                r=l['bbox']
                if r[3]>=y0 and r[1]<=y1 and r[2]>=x0 and r[0]<=x1: print('T',[round(v,1) for v in r],''.join(s['text'] for s in l['spans'])[:60], l['spans'][0]['size'])
        else:
            r=b['bbox']
            if r[3]>=y0 and r[1]<=y1: print('I',[round(v,1) for v in r])
if __name__=='__main__':
    a=sys.argv; info(int(a[1]),float(a[2]),float(a[3]),*(float(x) for x in a[4:6]))
