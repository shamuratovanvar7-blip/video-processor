import sys, json, glob, re, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, imglabel as il
FN={1:"Kimyo_1-qism_yakuniy_v32_tekis.pdf",2:"Kimyo_2-qism_yakuniy_v13_tekis.pdf",3:"Kimyo_3-qism_yakuniy_v10_tekis.pdf"}
for n in (1,2,3):
    d=pymupdf.open(FN[n]); done=0; bad=[]
    inp={}
    for f in glob.glob(f"r{n}/imgedits/m*_input.json"):
        for e in json.load(open(f)): inp[e["xref"]]=e
    norm=lambda t: re.sub(r"[\s\^{}−–—-]","",t).replace("2+","").lower()
    for f in sorted(glob.glob(f"r{n}/imgedits/m*_edits.json")):
        for el in json.load(open(f)):
            try:
                info=inp.get(el["xref"])
                if info:
                    bx=info["bbox"]; W,H=info["img_px"]; pg=d[el["pages"][0]-1]
                    live=[(pymupdf.Rect(w[:4]),norm(w[4])) for w in pg.get_text("words") if pymupdf.Rect(bx).intersects(pymupdf.Rect(w[:4]))]
                    keep=[];sk=0
                    for it in el["items"]:
                        x0,y0,x1,y1=it["box"]; cx=bx[0]+(x0+x1)/2*(bx[2]-bx[0])/W; cy=bx[1]+(y0+y1)/2*(bx[3]-bx[1])/H
                        t=norm(it["text"])
                        if t and any(abs((r.x0+r.x1)/2-cx)<14 and abs((r.y0+r.y1)/2-cy)<8 and (t in w2 or w2 in t) and w2 for r,w2 in live): sk+=1
                        else: keep.append(it)
                    if sk: print("  skipped duplicates",el["xref"],sk,"of",len(el["items"]))
                    el["items"]=keep
                    if not keep: continue
                il.relabel(d, el["pages"], el["xref"], el["items"], clear_text=bool(el.get("clear_vector_text_rects")))
                if il.relabel.last_skipped: bad.append((el["xref"],"not visible"))
                else: done+=1
            except Exception as ex: bad.append((el["xref"],str(ex)[:60]))
    d.save(f"r{n}/s1.pdf",garbage=4,deflate=True,clean=True); print(n,"done",done,"bad",bad)
