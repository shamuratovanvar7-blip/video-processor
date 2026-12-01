import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import pymupdf, textfix as tf
FONT=tf.FONT
d=pymupdf.open("r1/s3_fixed.pdf")
NAVY=(0x14/255,0x20/255,0x6A/255); TEAL=(0x0E/255,0x87/255,0x7E/255); CY=(0,0.8,1); LT=(0.8667,0.9608,0.9569); YEL=(1,1,0.4); T2=(0.0745,0.7333,0.6863)
def width(t,s): return sum(FONT.text_length(c,fontsize=s) for c in t)
def text(p,x,y,t,s,col):
    tw=pymupdf.TextWriter(p.rect,color=col)
    for ch in t:
        tw.append((x,y),ch,font=FONT,fontsize=s); x+=FONT.text_length(ch,fontsize=s)
    tw.write_text(p)
def erase(p,r):
    p.add_redact_annot(pymupdf.Rect(*r)); p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
def frame(p,r,fill=None,dash=True,w=1.0,rad=0.12):
    sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(*r),radius=rad)
    sh.finish(color=CY,fill=fill,width=w,dashes="[2.25 1.8] 0" if dash else None,closePath=True); sh.commit()
def bullet(p,x,y,t,s=11.5):
    sh=p.new_shape(); sh.draw_polyline([(x,y-7.6),(x,y-0.6),(x+6,y-4.1)]); sh.finish(color=T2,fill=T2,width=0.3,closePath=True); sh.commit()
    text(p,x+11,y,t,s,(0,0,0))
# --- p70: two chips instead of the grey subtitle
p=d[69]; erase(p,(225,698,385,716))
labels=["Olinishi","Kimyoviy xossalari"]; S=13.0; ws=[width(l,S)+22 for l in labels]; gap=12
x=297.5-(sum(ws)+gap)/2
for l,w in zip(labels,ws):
    frame(p,(x,697,x+w,721),fill=LT,rad=0.5); text(p,x+11,713.2,l,S,TEAL); x+=w+gap
# --- p73: Kimyoviy xossalari in its own frame
p=d[72]; erase(p,(44,126,540,158))
frame(p,(46,134,549,212),fill=None,rad=0.08)
hs=13.5; hw=width("Kimyoviy xossalari",hs)+24
sh=p.new_shape(); sh.draw_rect(pymupdf.Rect(56,142,56+hw,164),radius=0.5); sh.finish(color=None,fill=YEL); sh.commit()
text(p,68,157.4,"Kimyoviy xossalari",hs,NAVY)
bullet(p,60,181,"Amfoter oksidlarning barchasi metall oksidlari bo‘lib, suvda erimaydi.")
bullet(p,60,199,"Ham kislotalar, ham asoslar bilan o‘zaro ta’sirlashib, mos tuzlarni hosil qiladi.")
# --- p78: Ishlatilishi in its own frame
p=d[77]; erase(p,(84,318,320,337)); erase(p,(58,342,548,373))
frame(p,(46,313,549,394),fill=None,rad=0.08)
text(p,87.5,334.0,"Ba’zi muhim oksidlarning ishlatilishi",14.5,NAVY)
bullet(p,70,356,"Oksidlar sanoat va kundalik hayotda keng qo‘llaniladi.")
bullet(p,70,374,"Tabiat, sanoat, tibbiyot va qishloq xo‘jaligida muhim ahamiyatga ega.")
d.save("r1/s4.pdf",garbage=4,deflate=True,clean=True)
for q in (70,73,78): d[q-1].get_pixmap(dpi=75).save(f"/tmp/claude-0/f3_{q}.png")
