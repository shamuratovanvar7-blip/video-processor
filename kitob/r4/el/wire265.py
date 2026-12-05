# 519-bet (v4) xref 265: tashqi ikki sim rangini to'g'rilash (chap: qizil->qora, o'ng: qora->qizil)
import fitz,numpy as np,PIL.Image as I,io
from scipy import ndimage as ndi
src='../../Kimyo_5-qism_elektroliz_v4.pdf';d=fitz.open(src);X=265
pm=fitz.Pixmap(d,X);a=np.frombuffer(pm.samples,dtype=np.uint8).reshape(pm.h,pm.w,3).astype(float);a2=a.copy()
def big(m,n=150):
    lab,k=ndi.label(m);sz=ndi.sum(m,lab,range(1,k+1));keep=np.zeros(k+1,bool);keep[1:]=sz>n;return keep[lab]
# left zone: red -> black
y0,y1,x0,x1=0,215,330,545
reg=a[y0:y1,x0:x1];R,G,B=reg[...,0],reg[...,1],reg[...,2]
isred=big((R>90)&(G<0.55*R)&(B<0.6*R),60);isred=ndi.binary_dilation(isred,iterations=3)&(R>G+18)&(R>B+12)
v=np.clip(8+G[isred]*0.55,0,255);reg2=reg.copy();reg2[isred]=np.stack([v,v,v],1);a2[y0:y1,x0:x1]=reg2
# right zone: dark -> red
y0,y1,x0,x1=0,215,690,880
reg=a[y0:y1,x0:x1];sat=reg.max(2)-reg.min(2)
isdk=big((reg.max(2)<62)&(sat<30))
isdk=ndi.binary_dilation(isdk,iterations=2)&(reg.max(2)<120)&(sat<40)
L=reg.mean(2);reg2=a2[y0:y1,x0:x1].copy();Ld=L[isdk]
reg2[isdk]=np.stack([np.clip(70+Ld*2.6,0,255),np.clip(Ld*0.35,0,255),np.clip(Ld*0.4,0,255)],1);a2[y0:y1,x0:x1]=reg2
im=I.fromarray(np.clip(a2,0,255).astype(np.uint8));im.crop((300,0,900,320)).save('/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/w265.png')
I.fromarray(a.astype(np.uint8)).crop((300,0,900,320)).save('/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/w265o.png')
buf=io.BytesIO();im.save(buf,'JPEG',quality=92)
d[6].replace_image(X,stream=buf.getvalue()) if any(i[0]==X for i in d[6].get_images()) else [p.replace_image(X,stream=buf.getvalue()) for p in d if any(i[0]==X for i in p.get_images())][:1]
d.save('../../Kimyo_5-qism_elektroliz_v5.pdf',garbage=3,deflate=True)
