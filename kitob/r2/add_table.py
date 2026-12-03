import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs, textfix as tf
d=pymupdf.open("r2/t3_img.pdf")
CY=(0,0.8,1); YEL=(1,1,0.4); MAR=(0.5,0,0.125); HD=(0.7098,0.9176,0.9020); NAVY=(0.0784,0.1255,0.4157)
n0=len(d); _s=pymupdf.open("r2/t3_img.pdf"); d.insert_pdf(_s,from_page=104,to_page=104)       # copy of page 105 (kitob 308, same parity)
p=d[n0]
p.add_redact_annot(pymupdf.Rect(0,64,596,772)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
p.draw_rect(pymupdf.Rect(0,64,596,772),color=None,fill=(1,1,1),overlay=True)
# footer number
for s in tf.page_spans(p):
    if s["bbox"].y0>770 and s["text"].strip()=="308":
        c=(s["bbox"].x0+s["bbox"].x1)/2; p.add_redact_annot(pymupdf.Rect(s["bbox"].x0,s["bbox"].y0+0.5,s["bbox"].x1,s["bbox"].y1-0.5)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
        w=pymupdf.TextWriter(p.rect,color=(0,0,0)); wd=tf.FONT.text_length("310",fontsize=s["size"]); w.append((c-wd/2,s["origin"][1]),"310",font=tf.FONT,fontsize=s["size"]); w.write_text(p); break
x0,x1=43.1,538.2; top=74
def RT(x,y,runs,size,col=(0,0,0)):
    cv=rs.Canvas(p); e=cv.text(x,y,runs,size,col); cv.flush(); return e
def RW(runs,size): return rs.Canvas(None).width(runs,size)
cols=["Birikma","Ionli bog‘","Kovalent qutbli bog‘","Kovalent qutbsiz bog‘","Metall bog‘","Kristall panjara"]
cw=[1.0,0.9,1.25,1.3,0.95,1.25]; tot=sum(cw); sc=(x1-x0-20)/tot; cw=[c*sc for c in cw]
xs=[x0+10]
for c in cw: xs.append(xs[-1]+c)
rows=["O2","CaO","SO2","H2SO4","(NH4)2SO4","NH3","H2O2","SiO2","KOH","Ca","Na2O2","CaCl2","CaC2","FeS2","C2H6","HCOOK"]
HH=30; RH=20.5; title_h=34; intro_h=36
H=title_h+intro_h+HH+RH*len(rows)+14
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(x0,top,x1,top+H),radius=0.03); sh.finish(color=CY,fill=(1,1,1),width=0.75,dashes="[2.25 1.8] 0",closePath=True); sh.commit()
cx=x0+20.5
sh=p.new_shape(); sh.draw_circle((cx,top+16),10.5); sh.finish(color=None,fill=MAR); sh.commit()
w=RW([("1","n")],12); RT(cx-w/2,top+20.2,[("1","n")],12,(1,1,1))
t="Mustaqil topshiriq: bog‘ turlari va kristall panjara"; tw=RW([(t,"n")],12.5)+24
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(x0+33,top+6,x0+33+tw,top+26),radius=0.5); sh.finish(color=None,fill=YEL); sh.commit()
RT(x0+45,top+20.2,[(t,"n")],12.5)
intro1="Jadvalni to‘ldiring: har bir birikmada qanday bog‘ turlari (+ / −) va qanday turdagi kristall panjara"
intro2="(molekulyar / atom / ionli / metall) borligini ko‘rsating."
RT(x0+12,top+title_h+10,rs.runs_of(intro1),10); RT(x0+12,top+title_h+22,rs.runs_of(intro2),10)
y=top+title_h+intro_h
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(xs[0],y,xs[-1],y+HH)); sh.finish(color=None,fill=HD); sh.commit()
for j,c in enumerate(cols):
    words=c.split(" ")
    if j in (2,3,5) :
        l1,l2=words[0]+" "+words[1],(" ".join(words[2:]) if len(words)>2 else "")
        if j==5: l1,l2="Kristall","panjara"
        if j==2: l1,l2="Kovalent","qutbli bog‘"
        if j==3: l1,l2="Kovalent","qutbsiz bog‘"
        for k,l in enumerate((l1,l2)):
            w=RW([(l,"n")],9.6); RT((xs[j]+xs[j+1])/2-w/2,y+12+k*10.5,[(l,"n")],9.6)
    else:
        w=RW([(c,"n")],10); RT((xs[j]+xs[j+1])/2-w/2,y+HH/2+3.5,[(c,"n")],10)
y+=HH
for r in rows:
    sh=p.new_shape(); sh.draw_line((xs[0],y),(xs[-1],y)); sh.finish(color=CY,width=0.75,dashes="[2.25 1.8] 0"); sh.commit()
    runs=rs.runs_of(r); w=RW(runs,10.5); RT((xs[0]+xs[1])/2-w/2,y+RH/2+3.7,runs,10.5,NAVY)
    y+=RH
for xv in xs[1:-1]:
    sh=p.new_shape(); sh.draw_line((xv,top+title_h+intro_h+HH),(xv,y)); sh.finish(color=CY,width=0.75,dashes="[2.25 1.8] 0"); sh.commit()
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(xs[0],top+title_h+intro_h,xs[-1],y)); sh.finish(color=CY,fill=None,width=0.75,dashes="[2.25 1.8] 0",closePath=True); sh.commit()
print("table bottom",y,"card bottom",top+H)
d.save("r2/t3_tab.pdf",garbage=4,deflate=True,clean=True)
d=pymupdf.open("r2/t3_tab.pdf"); d[n0].get_pixmap(dpi=75).save("/tmp/claude-0/i107.png"); print(len(d))
