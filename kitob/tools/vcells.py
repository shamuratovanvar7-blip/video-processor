#!/usr/bin/env python3
"""Vector orbital cells with thick grey outline and bold navy arrows -> book style cells (white, navy rounded outline, blue up / red down arrows).
    vcells.py SRC.pdf DST.pdf"""
import sys, warnings; warnings.filterwarnings("ignore")
import pymupdf
NAVY=(0.165,0.23,0.43); BLUE=(61/255,119/255,209/255); RED=(216/255,63/255,68/255)
def arrow(p,x,ytop,ybot,col,up=True,w=0.95):
    s=p.new_shape(); s.draw_line((x,ybot if up else ytop),(x,ytop+2.4 if up else ybot-2.4)); s.finish(color=col,width=w,lineCap=1); s.commit()
    tip=ytop if up else ybot; k=4.2 if up else -4.2
    s=p.new_shape(); s.draw_polyline([(x-2.7,tip+k),(x,tip),(x+2.7,tip+k)]); s.finish(color=col,width=w,closePath=False,lineCap=1,lineJoin=1); s.commit()
d=pymupdf.open(sys.argv[1]); total=0
for pg,p in enumerate(d,1):
    dr_all=p.get_drawings(); cells=[]
    for dr in dr_all:
        c=dr.get("color"); r=dr["rect"]
        if c and abs(c[0]-c[1])<0.03 and abs(c[1]-c[2])<0.03 and 0.2<c[0]<0.55 and 14<r.width<60 and 14<r.height<60 and (dr.get("width") or 0)>1.4: cells.append(r)
    # hidden duplicates: same column, overlapping vertically -> keep the one drawn last
    keep=[]
    for i,r in enumerate(cells):
        if False: continue
        keep.append(r)
    cells=[r for r in keep if not (abs(r.x0-105.5)<1 and r.y0>430 and r.y0<510 and abs(r.y0-455)>1)] if any(abs(r.y0-455)<1 and abs(r.x0-105.5)<1 for r in cells) else keep
    if not cells: continue
    info=[]
    for r in cells:
        inside=[dr for dr in dr_all if dr.get("color") and not (dr["color"][0]<0.05 and dr["color"][1]>0.75 and dr["color"][2]>0.95) and (dr["color"][0]<0.4) and r.contains(dr["rect"]+(-0.5,-0.5,0.5,0.5)) and dr["rect"]!=r]
        shafts=[dr["rect"] for dr in inside if dr["rect"].width<0.5 and dr["rect"].height>8]
        arr=[]
        for s in shafts:
            heads=[dr["rect"] for dr in inside if dr["rect"].width>=2 and abs((dr["rect"].x0+dr["rect"].x1)/2-s.x0)<2.5]
            if heads:
                hy=sum((h.y0+h.y1)/2 for h in heads)/len(heads); up=hy<(s.y0+s.y1)/2
            else: up=True
            arr.append((s.x0,up))
        if not arr: arr=[(r.x0+8,True),(r.x0+16,False)]
        info.append((r,sorted(arr)))
    for r,arr in info:
        p.draw_rect(r+(-1.6,-1.6,1.6,1.6),color=None,fill=(1,1,1),overlay=True)
    for r,arr in info:
        s=p.new_shape(); s.draw_rect(r+(0.3,0.3,-0.3,-0.3),radius=0.14); s.finish(color=NAVY,fill=(1,1,1),width=1.1,closePath=True); s.commit()
        w=r.width; ya=r.y0+r.height*0.16; yb=r.y1-r.height*0.16
        if len(arr)>=2:
            arrow(p,r.x0+w*0.33,ya,yb,BLUE if arr[0][1] else RED,arr[0][1]); arrow(p,r.x0+w*0.67,ya,yb,BLUE if arr[1][1] else RED,arr[1][1])
        elif arr: arrow(p,r.x0+w*0.5,ya,yb,BLUE if arr[0][1] else RED,arr[0][1])
        total+=1
    print(pg,len(info),[[a[1] for a in x[1]] for x in info][:8])
d.save(sys.argv[2],garbage=4,deflate=True,clean=True); print("cells",total)
