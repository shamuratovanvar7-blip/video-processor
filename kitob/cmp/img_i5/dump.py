import sys, json, io
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, imglabel as il, numpy as np, cv2
from PIL import Image
inp=json.load(open("../imgedits/i5_input.json"))
files={1:"Kimyo_1-qism_yakuniy_v30_yakuniy.pdf",2:"Kimyo_2-qism_yakuniy_v10_yakuniy.pdf",3:"Kimyo_3-qism_yakuniy_v7_yakuniy.pdf"}
d=pymupdf.open("../../"+files[3])
for e in inp:
    rgb,a=il.load_rgba(d,e["xref"])
    Image.fromarray(rgb).save(f"x{e['xref']}.png")
    ov=rgb.copy()
    for i,t in enumerate(e["texts"]):
        b=np.array(t["box"],np.int32); cv2.polylines(ov,[b],True,(255,0,0),2)
        cv2.putText(ov,str(i),tuple(b[0]),0,0.8,(255,0,255),2)
    Image.fromarray(ov).save(f"o{e['xref']}.png")
    print(e["xref"],rgb.shape,e["texts"][0]["box"] if e["texts"] else None)
