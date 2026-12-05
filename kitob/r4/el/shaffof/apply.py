# Shaffof rasmlarni manba PDF ga yozish: rang JPEG, alfa kanal SMask (Flate)
import fitz,io,sys,numpy as np
from PIL import Image
src,dst,dirp=sys.argv[1:4]
d=fitz.open(src)
L=[194,195,209,210,228,231,233,234,235,236,237,239,240,242,243,245]
for x in L:
    im=np.asarray(Image.open(f'{dirp}/{x}.png'));h,w=im.shape[:2]
    b=io.BytesIO();Image.fromarray(im[...,:3]).save(b,'JPEG',quality=93,subsampling=0)
    sm=d.get_new_xref()
    d.update_object(sm,f'<< /Type /XObject /Subtype /Image /Width {w} /Height {h} /ColorSpace /DeviceGray /BitsPerComponent 8 >>')
    d.update_stream(sm,im[...,3].tobytes())
    d.update_stream(x,b.getvalue(),compress=0)
    d.xref_set_key(x,'Filter','/DCTDecode');d.xref_set_key(x,'DecodeParms','null')
    d.xref_set_key(x,'ColorSpace','/DeviceRGB');d.xref_set_key(x,'SMask',f'{sm} 0 R')
d.save(dst,garbage=3,deflate=True)
