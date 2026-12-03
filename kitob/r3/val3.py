import warnings,re; warnings.filterwarnings("ignore")
import pymupdf
d=pymupdf.open("Kimyo_3-qism_yakuniy_v34.pdf")
YEL=(1,0.93,0.25)
def hl(p,bb,op=0.55):
    r=pymupdf.Rect(bb[0]-0.5,bb[1]+1.5,bb[2]+0.5,bb[3]-0.5)
    p.draw_rect(r,color=None,fill=YEL,fill_opacity=op,radius=0.3,overlay=True)
# A) config text pages 29,30 : valence terms by period
for pn in (28,29):
    p=d[pn]; W=p.get_text("words")
    for w in W:
        if not (w[4].isdigit() and w[0]<100 and w[1]>60 and 1<=int(w[4])<=30): continue
        Z=int(w[4]); yc=(w[1]+w[3])/2
        per=1 if Z<=2 else 2 if Z<=10 else 3 if Z<=18 else 4
        val={1:("1s",),2:("2s","2p"),3:("3s","3p"),4:("3d","4s")}[per]
        for t in W:
            if t[0]>380 and abs((t[1]+t[3])/2-yc)<6 and re.fullmatch(r"\d[spd]\d+",t[4]) and t[4][:2] in val: hl(p,t[:4])
# page 33 / 34 text
for pn,val in ((32,("2s","2p")),(33,("3d","4s"))):
    p=d[pn]
    for t in p.get_text("words"):
        if re.fullmatch(r"\d[spd]\d+",t[4]) and t[4][:2] in val and t[1]>60: hl(p,t[:4])
# B) cells on pages 33/34
NA=[(0.1059,0.1451,0.3765),(0.165,0.235,0.43)]
def close(a,b): return all(abs(x-y)<0.03 for x,y in zip(a,b))
for pn,val in ((32,("2s","2p")),(33,("3d","4s"))):
    p=d[pn]; dr=p.get_drawings()
    cells={}; arrows=[]
    for x in dr:
        r=x['rect']
        if x['color'] and any(close(x['color'],c) for c in NA) and 12.5<r.width<17.6 and abs(r.width-r.height)<0.4:
            cells[(round((r.x0+r.x1)/2/2),round((r.y0+r.y1)/2/2))]=r
        elif x['fill'] is None and x['color'] and r.height<13 and (x['color'][2]>0.7 and x['color'][0]<0.3 or x['color'][0]>0.8 and x['color'][1]<0.35): arrows.append(r)
    labs=[w for w in p.get_text("words") if w[4] in val and w[1]>60]
    n=0
    for r in cells.values():
        cx,cy=(r.x0+r.x1)/2,(r.y0+r.y1)/2
        cand=[l for l in labs if 3<cy-l[3]<40 and abs((l[0]+l[2])/2-cx)<70]
        if not cand: continue
        l=min(cand,key=lambda l:abs((l[0]+l[2])/2-cx)+0.3*abs(cy-l[3]))
        if not any(r.x0-1<(a.x0+a.x1)/2<r.x1+1 and r.y0-1<(a.y0+a.y1)/2<r.y1+1 for a in arrows): continue
        h=(r.width/2)-1
        p.draw_rect(pymupdf.Rect(cx-h,cy-h,cx+h,cy+h),color=None,fill=YEL,fill_opacity=0.6,overlay=True); n+=1
    print(pn+1,"cells",n)
d.save("r3/t3_val3.pdf",garbage=3,deflate=True)
d=pymupdf.open("r3/t3_val3.pdf")
for pn in (28,32,33): d[pn].get_pixmap(dpi=60).save(f"r3p/w{pn+1}.png")
from PIL import Image
ims=[Image.open(f"r3p/w{n}.png") for n in (29,33,34)]
c=Image.new("RGB",(ims[0].width*3,ims[0].height))
for k,i in enumerate(ims): c.paste(i,(k*i.width,0))
c.save("r3p/w.png")
