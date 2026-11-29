#!/usr/bin/env python3
"""Foto/rasmdan oq fonni olib, oq konturli 'stiker' (PNG, shaffof fon) yasaydi.
Ishlatilishi: python3 tools/sticker.py crops/x.png st/x.png [--tol 22] [--stroke 9] [--maxw 520]
Rangli shakllar (arka, doira, kvadrat) ustiga fotolarni qo'yishda shu kerak: aks holda oq to'rtburchak ko'rinadi.
Shaffof shisha/muz/suv kabi rasmlar uchun tol ni kichik (12-16) qil. Natijani doim Read bilan ko'r."""
import sys,argparse
from PIL import Image,ImageDraw,ImageFilter,ImageChops
ap=argparse.ArgumentParser();ap.add_argument('src');ap.add_argument('dst');ap.add_argument('--tol',type=int,default=22);ap.add_argument('--stroke',type=int,default=9);ap.add_argument('--maxw',type=int,default=520)
a=ap.parse_args()
im=Image.open(a.src).convert('RGBA');bg=Image.new('RGBA',im.size,(255,255,255,255));bg.alpha_composite(im);im=bg
w,h=im.size;sc=a.maxw/max(w,h);im=im.resize((max(1,int(w*sc)),max(1,int(h*sc))),Image.LANCZOS)
pad=a.stroke*3;cv=Image.new('RGBA',(im.width+pad*2,im.height+pad*2),(255,255,255,255));cv.paste(im,(pad,pad))
for seed in [(0,0),(cv.width-1,0),(0,cv.height-1),(cv.width-1,cv.height-1)]:
    ImageDraw.floodfill(cv,seed,(255,255,255,0),thresh=a.tol)
al=cv.split()[3].filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8));cv.putalpha(al)
mask=al.point(lambda v:255 if v>40 else 0)
outline=mask.filter(ImageFilter.MaxFilter(a.stroke*2+1)).filter(ImageFilter.GaussianBlur(1))
out=Image.new('RGBA',cv.size,(0,0,0,0))
sh=Image.new('RGBA',cv.size,(0,0,0,0));sh.putalpha(outline.point(lambda v:int(v*0.30)));sh=ImageChops.offset(sh,5,7).filter(ImageFilter.GaussianBlur(4));out.alpha_composite(sh)
wt=Image.new('RGBA',cv.size,(255,255,255,255));wt.putalpha(outline);out.alpha_composite(wt);out.alpha_composite(cv)
out=out.crop(out.getbbox());out.save(a.dst);print('ok',a.dst,out.size)
