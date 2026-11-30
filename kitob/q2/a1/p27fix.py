import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2/a1')
from flat import *
import cv2
J={1441:((88.5,541.5,144,579.8),[(257,308,175),(545,308,173)]),
1442:((200.2,540,258,581.2),[(245,323,213),(598,323,213)]),
1443:((314.2,534.8,385.5,586.5),[(322,402,256),(746,402,256)]),
1444:((441.8,532.5,521.2,588.8),[(311,471,296),(811,471,296)])}
def do27(d,png=None,apply=True):
    out={}
    ref0={}
    for x,(r,cs) in J.items():
        r=pymupdf.Rect(r); pad=3
        R=pymupdf.Rect(r.x0-pad,r.y0-pad,r.x1+pad,r.y1+pad)
        ref0w=vz.render_ref(d,27,r)[0].shape[1]
        sc=r.width/ref0w
        ref,dpi=vz.render_ref(d,27,R)
        H,W=ref.shape[:2]; k=W/R.width
        cc=[((c[0]*sc+pad)*k,(c[1]*sc+pad)*k,c[2]*sc*k) for c in cs]
        pdf,sp,order,an=vz.build(ref,cc,spec_scale=0.0)
        score,vimg=vz._score(ref,pdf)
        out[x]=(round(score,2),[(round(a['c'][0]),round(a['c'][1]),round(a['r'])) for a in sp])
        if png: cv2.imwrite(f'{png}{x}.png',cv2.cvtColor(np.hstack([ref,np.full((H,12,3),190,np.uint8),vimg]),cv2.COLOR_RGB2BGR))
        if apply and score<=22:
            d[26].delete_image(x)
            d[26].show_pdf_page(R,pymupdf.open('pdf',pdf),0)
    return out
if __name__=='__main__':
    d=pymupdf.open('/home/user/video-processor/kitob/q2/s3.pdf'); d.select(list(range(28)))
    print(do27(d,'/tmp/claude-0/sp/w/c27_'))
    d[26].get_pixmap(dpi=250,clip=pymupdf.Rect(80,525,530,600)).save('/tmp/claude-0/sp/w/p27after.png')
