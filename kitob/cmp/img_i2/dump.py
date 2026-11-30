import sys,json;sys.path.insert(0,"tools")
import pymupdf,imglabel as il,cv2,numpy as np
d=json.load(open('cmp/imgedits/i2_input.json'))
doc=pymupdf.open('Kimyo_1-qism_yakuniy_v30_yakuniy.pdf')
for e in d:
    rgb,a=il.load_rgba(doc,e['xref'])
    im=cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR)
    # composite not needed
    s=max(1,int(900/max(im.shape[:2])))
    im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    for i,t in enumerate(e['texts']):
        b=[[v*s for v in p] for p in t['box']]
        cv2.polylines(im,[np.array(b,np.int32)],True,(0,0,255),1)
        cv2.putText(im,str(i),(int(b[0][0]),int(b[0][1])-3),0,0.5,(255,0,0),1)
    cv2.imwrite(f"cmp/img_i2/raw_{e['xref']}.png",im)
    print(e['xref'],rgb.shape,a.min(),s)
