import sys,json,io,os,numpy as np,fitz
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__));from gen import build
S='/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/'
SRC='/home/user/video-processor/kitob/Kimyo_5-qism_elektroliz_v14g.pdf'
d=fitz.open(SRC);sp=json.load(open(os.path.join(os.path.dirname(__file__),'specs.json')))
os.makedirs(S+'tr',exist_ok=True)
for x in sys.argv[1:]:
    A=np.asarray(Image.open(io.BytesIO(d.extract_image(int(x))['image'])).convert('RGB'))
    res=build(A,sp[x],dbg=S+f'tr/m{x}.png')
    Image.fromarray(res,'RGBA').save(S+f'tr/{x}.png')
    a=res[...,3:4]/255.;wh=(res[...,:3]*a+255*(1-a)).astype(np.uint8)
    Image.fromarray(wh).save(S+f'tr/w{x}.png')
