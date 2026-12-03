import sys,fitz,numpy as np,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import reaction_style as rs
R=fitz.Rect
F="Kimyo_3-qism_yakuniy_v45.pdf"
PILL=(0.7098,0.9176,0.9020)
# ---- step 0: heading text fixes in a pre-doc
P=fitz.open(F)
def retext(p,y0,y1,new,size=30,fill=PILL):
    pill=[dr["rect"] for dr in p.get_drawings() if dr.get("fill") and all(abs(a-b)<.01 for a,b in zip(dr["fill"],fill)) and dr["rect"].y0>y0-12 and dr["rect"].y1<y1+12 and dr["rect"].width>150][0]
    base=None
    for b in p.get_text("dict",clip=R(0,y0,595,y1))["blocks"]:
        for l in b.get("lines",[]):
            for s in l["spans"]:
                if s["size"]>25: base=s["origin"][1]
    p.add_redact_annot(R(pill.x0+4,pill.y0+1,pill.x1-4,pill.y1-1))
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE,text=fitz.PDF_REDACT_TEXT_REMOVE)
    w=rs.STIX.text_length(new,fontsize=size); cx=(pill.x0+pill.x1)/2
    tw=fitz.TextWriter(p.rect,color=(0,0,0)); tw.append((cx-w/2,base),new,font=rs.STIX,fontsize=size); tw.write_text(p)
retext(P[78],135,182,"12.1-§ Kovalent bog‘lanish")
retext(P[96],500,552,"12.8-§ Vodorod bog‘lanish")
retext(P[103],250,302,"12.10-§ σ va π bog‘lanish")
pg=P[99]; pg.add_redact_annot(R(535.5,150,540,160)); pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,text=fitz.PDF_REDACT_TEXT_NONE)
for rr in ((100,62,170,72),(57,62,72,72),(270,72,290,77),(532,68,541,80),(40,150,60,160)):
    pg.add_redact_annot(R(*rr))
pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,text=fitz.PDF_REDACT_TEXT_NONE)
pg.add_redact_annot(R(55,58,175,80)); pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE,text=fitz.PDF_REDACT_TEXT_REMOVE)
P.save("r4/_P.pdf")
S=fitz.open("r4/_P.pdf");W=fitz.open("r4/_P.pdf")
def left(p,y0,y1):
    pm=p.get_pixmap(dpi=100,clip=R(0,y0,595,y1));a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,pm.n)[:,:,:3].astype(int)
    c=np.where((((a[:,:,0]<160)&(a[:,:,1]>150)&(a[:,:,2]>200)&(a[:,:,2]-a[:,:,0]>60))).sum(0)>pm.h*0.12)[0]; return c[0]*.72
def blank(p,y0=66): p.draw_rect(R(30,y0,565,790),color=None,fill=(1,1,1),width=0)
def stack(di,blocks,cursor,target):
    p=W[di]
    for si,y0,y1,gap,ref in blocks:
        dx=target-left(S[si],*ref); top=cursor+gap; c=R(30,y0-2,565,y1+2)
        p.show_pdf_page(R(c.x0+dx,top-2,c.x1+dx,top-2+c.height),S,si,clip=c); cursor=top+(y1-y0)
    return cursor
def heading(p,top,L,text):
    r=R(L+29.4,top,L+465.9,top+43.6); sh=p.new_shape(); sh.draw_rect(r,radius=0.45); sh.finish(color=None,fill=PILL); sh.commit()
    w=rs.STIX.text_length(text,fontsize=30); tw=fitz.TextWriter(p.rect,color=(0,0,0)); tw.append(((r.x0+r.x1)/2-w/2,top+29),text,font=rs.STIX,fontsize=30); tw.write_text(p)
# PDF95
t=left(S[94],100,380); blank(W[94],400)
c=stack(94,[(94,462,546,0,(100,380))],400,t) if False else None
p=W[94]; p.show_pdf_page(R(30,404,565,404+(546-462+4)),S,94,clip=R(30,460,565,548))
c=stack(94,[(95,74,341,0,(100,330))],404+88+8,t); print("95",c)
# PDF96
blank(W[95]); t=left(S[95],380,670)
c=stack(95,[(95,356,683,0,(380,670)),(96,74,245,10,(100,240))],74,t); print("96",c)
# PDF97
blank(W[96]); t=left(S[96],580,760)
c=stack(96,[(96,506,549,0,(580,760)),(96,562,767,10,(580,760)),(97,73,297,10,(100,290)),(97,306,344,8,(100,290))],74,t); print("97",c)
# PDF98
blank(W[97]); t=left(S[97],380,570)
c=stack(97,[(97,358,577,0,(380,570)),(97,585,775,8,(600,770)),(98,74,346,10,(100,340))],74,t); print("98",c)
# PDF99
blank(W[98]); t=left(S[98],380,640)
c=stack(98,[(98,357,642,0,(380,640))],74,t); print("99a",c)
heading(W[98],c+10,t,"12.9-§ Metall bog‘lanish"); c=c+10+43.6
top=c+10; H=215; p=W[98]
sh=p.new_shape(); sh.draw_rect(R(t,top,t+495.3,top+H),radius=0.03); sh.finish(color=(0,0.8,1),width=0.75,dashes="[2.25 1.8] 0",fill=None); sh.commit()
p.show_pdf_page(R(30,top+32,565,top+32+181),S,99,clip=R(30,69,565,250))
sh=p.new_shape(); sh.draw_circle((t+17,top+16),9.5); sh.finish(color=None,fill=(0.502,0,0.125))
wd=rs.STIX.text_length("Metall bog‘lanish",fontsize=12.5); sh.draw_rect(R(t+30,top+7,t+30+wd+20,top+25),radius=0.5); sh.finish(color=None,fill=(1,1,0.4)); sh.commit()
tw=fitz.TextWriter(p.rect,color=(1,1,1)); tw.append((t+14.2,top+20),"1",font=rs.STIX,fontsize=11); tw.write_text(p)
tw=fitz.TextWriter(p.rect,color=(0,0,0)); tw.append((t+40,top+20.6),"Metall bog‘lanish",font=rs.STIX,fontsize=12.5); tw.write_text(p)
c=top+H; print("99b",c)
# PDF100
blank(W[99],58); t=left(S[99],400,660)
c=stack(99,[(99,324,353,0,(400,660)),(99,384,676,10,(400,660)),(99,709,738,10,(400,660))],74,t); print("100",c)
W.save("r4/e7.pdf")
from PIL import Image
ims=[]
for n in range(95,101):
    W[n-1].get_pixmap(dpi=40).save(f"r4/y{n}.png");ims.append(Image.open(f"r4/y{n}.png"))
m=Image.new("RGB",(sum(i.width for i in ims),ims[0].height),"white");x=0
for i in ims:m.paste(i,(x,0));x+=i.width
m.save("r4/y.png")
