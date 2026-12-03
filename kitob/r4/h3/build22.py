import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,"/home/user/video-processor/kitob/r4/h3")
import fitz,orb
R=fitz.Rect
B=fitz.open("r4/h2/bitta.pdf");RG=fitz.open("r4/h3/rangli.pdf");H2=fitz.open("r4/h2/hammasi2.pdf")
d=fitz.open("Kimyo_4-qism_yakuniy_v19.pdf")
W=lambda p,r:p.draw_rect(r,color=None,fill=(1,1,1))
def ecrop(col,row): x0=0 if col==0 else 1418;return R(x0+4,row*735+157,x0+843,row*735+718)
def fit(p,box,src,clip,doc=B):
    sc=min(box.width/clip.width,box.height/clip.height);w,h=clip.width*sc,clip.height*sc
    x=box.x0+(box.width-w)/2;y=box.y0+(box.height-h)/2;p.show_pdf_page(R(x,y,x+w,y+h),doc,src,clip=clip);return R(x,y,x+w,y+h)
def A(kp,fr,col,row):
    p=d[kp-315];fr=R(fr);W(p,R(fr.x0+1.5,fr.y0+35,fr.x1-1.5,fr.y1-1.5))
    return fit(p,R(fr.x0+10,fr.y0+36,fr.x1-10,fr.y1-6),0,ecrop(col,row))
KI={"sp":0,"sp2":1,"sp3":2,"sp3d":3,"sp3d2":4}
def drawR(p,box,kind):
    i=KI[kind];r=RG[i];x1=max([x["rect"].x1 for x in r.get_drawings() if x["rect"].width<1400 and x["rect"].y0>95]+[b[2] for b in r.get_text("blocks") if b[1]>95])
    return fit(p,box,i,R(38,120,min(1417.9,x1+8),812),RG)
def Bx(kp,box,kind,wipe=None):
    p=d[kp-315];W(p,wipe or box);return drawR(p,box,kind)
# sp
print(A(317,(57.4,206.6,552.4,445.1),0,0))
p=d[2];W(p,R(59,508,551,778))
e=drawR(p,R(64,510,546,737),"sp")
fit(p,R(200,738,400,772),0,R(1965,230,2295,305),H2)
# sp2
print(A(319,(57.4,490.9,552.4,764.6),1,0)); Bx(320,R(53,134,527,364),"sp2")
# sp3
p=d[8];W(p,R(53,334,557,785))
_c=RG[2];_cl=R(38,120,1373.8,812);_h=476/_cl.width*_cl.height
sh=p.new_shape();sh.draw_rect(R(57.4,341.6,552.4,341.6+_h+14),radius=0.02);sh.finish(color=(0,.8,1),width=.75,dashes="[2.25 1.8] 0",fill=(1,1,1));sh.commit()
print("sp3 card",341.6+_h+14);drawR(p,R(67,348.6,543,348.6+_h),"sp3")

# sp3d
print(A(327,(57.4,460.1,552.4,779.6),1,1)); Bx(328,R(55,362,525,610),"sp3d",R(53,344,527,626))
p=d[12];W(p,R(54,744,561,761))
sh=p.new_shape();sh.draw_rect(R(57.4,460.1,552.4,779.6),radius=0.02);sh.finish(color=(0,.8,1),width=.75,dashes="[2.25 1.8] 0");sh.commit()
# sp3d2
print(A(329,(57.4,204.4,552.4,425.6),0,2)); Bx(329,R(70,474,539,744),"sp3d2",R(68,459,541,758))
d.save("r4/h3/out9.pdf",garbage=4,clean=True,deflate=True)
o=fitz.open("r4/h3/out9.pdf")
from PIL import Image
ims=[]
for k in (317,319,320,323,327,328,329):
    o[k-315].get_pixmap(dpi=55).save("r4/h3/t.png");ims.append(Image.open("r4/h3/t.png").copy())
S=Image.new("RGB",(ims[0].width*4,ims[0].height*2),"white")
for j,im in enumerate(ims):S.paste(im,((j%4)*ims[0].width,(j//4)*ims[0].height))
S.save("r4/h3/B22.png")
