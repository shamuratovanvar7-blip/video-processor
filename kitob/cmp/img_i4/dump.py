import sys,json,pymupdf,numpy as np,cv2
sys.path.insert(0,"tools")
import imglabel as il
files={1:"Kimyo_1-qism_yakuniy_v30_yakuniy.pdf",2:"Kimyo_2-qism_yakuniy_v10_yakuniy.pdf",3:"Kimyo_3-qism_yakuniy_v7_yakuniy.pdf"}
inp=json.load(open("cmp/imgedits/i4_input.json"))
docs={}
for e in inp:
    f=e['file']; d=docs.setdefault(f,pymupdf.open(files[f]))
    rgb,a=il.load_rgba(d,e['xref'])
    bgr=cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR)
    for i,t in enumerate(e['texts']):
        b=np.array(t['box'],np.int32)
        cv2.polylines(bgr,[b],True,(0,0,255),2)
        cv2.putText(bgr,str(i),(int(b[:,0].min()),int(b[:,1].min())-3),0,0.8,(255,0,0),2)
    cv2.imwrite(f"cmp/img_i4/f{f}_{e['xref']}.png",bgr)
    cv2.imwrite(f"cmp/img_i4/f{f}_{e['xref']}_raw.png",cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR))
    print(f,e['xref'],[(i,t['text'],[list(map(int,p)) for p in (t['box'][0],t['box'][2])]) for i,t in enumerate(e['texts'])])
