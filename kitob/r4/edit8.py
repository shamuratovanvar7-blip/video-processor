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
# --- P99: remove cuboid picture
p=W[98]; p.draw_rect(R(318,447,536,610.3),color=None,fill=(1,1,1),width=0)
tm=left(S[98],100,300)
put(p,690-0,99,(30,704,565,742),dx=tm-left(S[99],400,660)) if False else None
# pill "Moddalarda..." under metal card (card ends ~637.6)
put(p,655,99,(30,412,565,448),dx=0)
sh=p.new_shape();sh.draw_line((537.8,447),(537.8,610.5));sh.finish(color=(0,0.8,1),width=0.75,dashes="[2.25 1.8] 0");sh.commit()
# --- P100
t=left(S[100],150,500)
blank(W[99])
put(W[99],74-2,100,(30,70,565,586),0)
top=74+(586-70)-2+10-4
frame(W[99],t,top,172);head(W[99],t,top,2,"Tuzilishi va bog‘lar (davomi)");minis(W[99],t,top,[specs.n2h4,specs.s2cl2]);print("P100 end",top+172)
# --- P101
blank(W[100]);p=W[100]
frame(p,t,74,444);head(p,t,74,3,"Tuzilishi va bog‘lar (davomi)");minis(p,t,74,[specs.nh4cl,specs.na2s2,specs.cac2,specs.etnh3cl,specs.na2s2o3,specs.k2c2o4])
put(p,528,100,(30,650,565,702),0)
dxq=t-left(S[101],610,715); put(p,590,101,(30,596,565,724),dxq)
sh=p.new_shape();sh.draw_circle((62.7,611.2),10.8);sh.finish(color=None,fill=(0.502,0,0.125));sh.commit()
tw=fitz.TextWriter(p.rect,color=(1,1,1));tw.append((59.7,615.2),"4",font=rs.STIX,fontsize=11);tw.write_text(p)
# --- P102: sigma/pi
blank(W[101]);dxs=t-left(S[103],340,520);put(W[101],72,103,(30,248,565,785),dxs)
# --- P103: table
blank(W[102]);dxt=t-left(S[104],150,400);put(W[102],72,104,(30,70,565,520),dxt)
W.delete_pages([103,104])
W.save("r4/e8.pdf");print(len(W))
from PIL import Image
ims=[]
for n in (99,100,101,102,103):
    W[n-1].get_pixmap(dpi=45).save(f"r4/w{n}.png");ims.append(Image.open(f"r4/w{n}.png"))
m=Image.new("RGB",(sum(i.width for i in ims),ims[0].height),"white");x=0
for i in ims:m.paste(i,(x,0));x+=i.width
m.save("r4/w.png")
