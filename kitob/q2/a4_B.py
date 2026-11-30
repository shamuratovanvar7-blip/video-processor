import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2')
from a4_lib import *
from a4_img import *
import numpy as np

def fix99(d):
    p=pg(d,99); xr=1130
    o=get_rgb(d,xr); H,W=o.shape[:2]; E=60
    ext=o[:, W-E:W][:, ::-1]
    new=np.concatenate([ext,o],axis=1)
    patch_image(d,p,xr,new,ext=(E,0,0,0))

if __name__=='__main__':
    d=load()
    fix99(d)
    render(d,99,'/home/user/video-processor/kitob/q2/work_a4/B_99.png',dpi=220,clip=pymupdf.Rect(400,540,560,670))
