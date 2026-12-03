import sys,fitz,numpy as np,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/r4");sys.path.insert(0,"/home/user/video-processor/kitob/tools")
from mini import *
import specs,reaction_style as rs
F="Kimyo_3-qism_yakuniy_v46.pdf"
S=fitz.open(F);W=fitz.open(F)
def left(p,y0,y1):
    pm=p.get_pixmap(dpi=100,clip=R(0,y0,595,y1));a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3].astype(int)
    c=np.where((((a[:,:,0]<160)&(a[:,:,1]>150)&(a[:,:,2]>200)&(a[:,:,2]-a[:,:,0]>60))).sum(0)>pm.h*0.12)[0]; return c[0]*.72
def blank(p,y0=58): p.draw_rect(R(30,y0,565,790),color=None,fill=(1,1,1),width=0)
def put(p,top,si,clip,dx=0):
    c=R(clip);p.show_pdf_page(R(c.x0+dx,top,c.x1+dx,top+c.height),S,si,clip=c)
def frame(p,t,top,H):
    sh=p.new_shape();sh.draw_rect(R(t,top,t+495.3,top+H),radius=0.03);sh.finish(color=(0,0.8,1),width=0.75,dashes="[2.25 1.8] 0",fill=None);sh.commit()
def head(p,t,top,num,title):
    sh=p.new_shape();sh.draw_circle((t+17,top+16),9.5);sh.finish(color=None,fill=(0.502,0,0.125))
    wd=rs.STIX.text_length(title,fontsize=12.5);sh.draw_rect(R(t+30,top+7,t+30+wd+20,top+25),radius=0.5);sh.finish(color=None,fill=(1,1,0.4));sh.commit()
    tw=fitz.TextWriter(p.rect,color=(1,1,1));tw.append((t+14.2,top+20),str(num),font=rs.STIX,fontsize=11);tw.write_text(p)
    tw=fitz.TextWriter(p.rect,color=(0,0,0));tw.append((t+40,top+20.6),title,font=rs.STIX,fontsize=12.5);tw.write_text(p)
def minis(p,t,top,fs):
    for i,f in enumerate(fs):
        m=Mini(p,t+14+(i%2)*241,top+34+(i//2)*136);f(m);m.done()
F2="Kimyo_3-qism_yakuniy_v47.pdf"
S=fitz.open(F2);W=fitz.open(F2)
t=left(S[99],300,500)
p=W[99];blank(p)
frame(p,t,74,444);head(p,t,74,1,"Tuzilishi va bog‘lar");minis(p,t,74,specs.OLD6)
top=528;frame(p,t,top,172);head(p,t,top,2,"Tuzilishi va bog‘lar (davomi)");minis(p,t,top,[specs.n2h4,specs.s2cl2])
q=W[100];blank(q);frame(q,t,74,444);head(q,t,74,3,"Tuzilishi va bog‘lar (davomi)");minis(q,t,74,[specs.nh4cl,specs.na2s2,specs.cac2,specs.etnh3cl,specs.na2s2o3,specs.k2c2o4])
W.save("r4/e9.pdf");print(len(W))
from PIL import Image
ims=[]
for n in (100,101):
    W[n-1].get_pixmap(dpi=45).save(f"r4/w{n}.png");ims.append(Image.open(f"r4/w{n}.png"))
m=Image.new("RGB",(sum(i.width for i in ims),ims[0].height),"white");x=0
for i in ims:m.paste(i,(x,0));x+=i.width
m.save("r4/w.png")
