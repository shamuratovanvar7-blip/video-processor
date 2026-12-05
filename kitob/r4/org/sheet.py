import fitz,sys
from PIL import Image
d=fitz.open(sys.argv[1]); ks=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else range(len(d))
ims=[]
for k in ks:
    pm=d[k].get_pixmap(dpi=int(sys.argv[4]) if len(sys.argv)>4 else 40);ims.append(Image.frombytes('RGB',(pm.width,pm.height),pm.samples))
w,h=ims[0].size;cols=min(7,len(ims));rows=(len(ims)+cols-1)//cols
sh=Image.new('RGB',(cols*(w+6),rows*(h+6)),(90,90,90))
for j,im in enumerate(ims): sh.paste(im,((j%cols)*(w+6),(j//cols)*(h+6)))
sh.save(sys.argv[2])
