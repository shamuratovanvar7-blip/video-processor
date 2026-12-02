#!/usr/bin/env python3
"""Redraw raster orbital cells (thick grey boxes with navy arrows) as vector cells of the book style
(white, navy rounded outline, blue up-arrow / red down-arrow).
    cellredraw.py SRC.pdf DST.pdf [--report]
"""
import sys, io, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import numpy as np, pymupdf, scipy.ndimage as ndi
from PIL import Image
import imglabel as il
NAVY=(0.165,0.23,0.43); BLUE=(61/255,119/255,209/255); RED=(216/255,63/255,68/255)
def detect(rgb):
    r,g,b=[rgb[...,i].astype(int) for i in range(3)]
    grey=(abs(r-g)<16)&(abs(g-b)<16)&(r>55)&(r<135)
    sat=(np.maximum(np.maximum(r,g),b)-np.minimum(np.minimum(r,g),b))
    ink=(((r<85)&(g<95)&(b>65)&(b<160)&(b-r>20)) | ((sat>38)&(np.minimum(np.minimum(r,g),b)<235))) & ~grey
    if grey.sum()<2000: return []
    wall=ndi.binary_dilation(grey|ink,iterations=1)
    lab,n=ndi.label(~wall)
    H,W=grey.shape; out=[]
    for k,sl in enumerate(ndi.find_objects(lab),1):
        h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
        if not (45<=h<=620 and 35<=w<=520 and 0.3<w/h<1.6): continue
        if sl[0].start<=1 or sl[1].start<=1 or sl[0].stop>=H-1 or sl[1].stop>=W-1: continue
        m=(lab[sl]==k)
        if m.sum()<0.22*w*h: continue
        # a real cell: grey border all around the interior
        y0,y1,x0,x1=sl[0].start,sl[0].stop,sl[1].start,sl[1].stop
        t=grey[max(0,y0-9):y0,x0:x1].mean(); bt=grey[y1:y1+9,x0:x1].mean(); l=grey[y0:y1,max(0,x0-9):x0].mean(); rr=grey[y0:y1,x1:x1+9].mean()
        if min(t,bt,l,rr)<0.30: continue
        out.append(dict(x0=x0-7,x1=x1+7,y0=y0-7,y1=y1+7,ix0=x0,ix1=x1,iy0=y0,iy1=y1))
    res=[]
    for c in out:
        sub=ink[c["iy0"]-4:c["iy1"]+4,c["ix0"]-6:c["ix1"]+6]
        lab2,n2=ndi.label(ndi.binary_dilation(sub,iterations=1))
        arrs=[]
        for k2,sl in enumerate(ndi.find_objects(lab2),1):
            hh=sl[0].stop-sl[0].start
            if hh<0.35*(c["iy1"]-c["iy0"]): continue
            m=(lab2[sl]==k2)&sub[sl]
            t3=m[:max(1,hh//3)].sum(1).mean(); b3=m[-max(1,hh//3):].sum(1).mean()
            arrs.append(("up" if t3>=b3 else "down",(sl[1].start+sl[1].stop)/2+c["ix0"]-6))
        c["arrows"]=sorted(arrs,key=lambda t:t[1]); res.append(c)
    return [dict(y0=0,y1=0,cells=res)] if res else []
def arrow(p,x,ytop,ybot,col,up=True,w=1.0):
    s=p.new_shape(); s.draw_line((x,ybot if up else ytop),(x,ytop+2.4 if up else ybot-2.4)); s.finish(color=col,width=w,lineCap=1); s.commit()
    tip=ytop if up else ybot; d=2.8 if up else -2.8
    s=p.new_shape(); s.draw_polyline([(x-2.7,tip+(4.2 if up else -4.2)),(x,tip),(x+2.7,tip+(4.2 if up else -4.2))]); s.finish(color=col,width=w,closePath=False,lineCap=1,lineJoin=1); s.commit()
def main(src,dst,report=False):
    d=pymupdf.open(src); done=0; log=[]
    xrefs={}
    for i,p in enumerate(d,1):
        for im in p.get_image_info(xrefs=True):
            if im["xref"] and im["width"]>150 and im["height"]>60: xrefs.setdefault(im["xref"],set()).add(i)
    for xref,pages in sorted(xrefs.items()):
        try: rgb,alpha=il.load_rgba(d,xref)
        except Exception: continue
        res=detect(rgb)
        if not res: continue
        pages=sorted(pages); H,W=rgb.shape[:2]
        vis=il.visible_rects(d,pages,xref,alpha,W,H)
        log.append((xref,pages,len(res[0]["cells"]),[(c["x0"],len(c["arrows"])) for c in res[0]["cells"]][:4]))
        if report:
            # restore picture
            b=io.BytesIO(); Image.fromarray(rgb).save(b,"PNG"); d[pages[0]-1].replace_image(xref,stream=b.getvalue()); continue
        clean=rgb.copy()
        for c in res[0]["cells"]:
            reg=rgb[max(0,c["y0"]-30):c["y1"]+30,max(0,c["x0"]-30):c["x1"]+30].reshape(-1,3).astype(int)
            lightm=(reg.min(1)>225)
            if lightm.sum()>0.2*len(reg): bg=np.array([np.bincount(reg[lightm][:,i]).argmax() for i in range(3)],np.uint8)
            else:
                nb=(reg.max(1)-reg.min(1)<18)&(reg.min(1)>150); bg=np.median(reg[nb],axis=0).astype(np.uint8) if nb.sum()>20 else np.array([255,255,255],np.uint8)
            clean[max(0,c["y0"]-6):c["y1"]+6,max(0,c["x0"]-6):c["x1"]+6]=bg
        b=io.BytesIO(); Image.fromarray(clean).save(b,"PNG",optimize=True); d[pages[0]-1].replace_image(xref,stream=b.getvalue())
        for pg in pages:
            rect=vis.get(pg)
            if rect is None: continue
            p=d[pg-1]; sx,sy=rect.width/W,rect.height/H
            for c in res[0]["cells"]:
                X0=rect.x0+(c["ix0"]-3)*sx; X1=rect.x0+(c["ix1"]+3)*sx; Y0=rect.y0+(c["iy0"]-3)*sy; Y1=rect.y0+(c["iy1"]+3)*sy
                s_=p.new_shape(); s_.draw_rect(pymupdf.Rect(X0+0.5,Y0+0.5,X1-0.5,Y1-0.5),radius=0.14); s_.finish(color=NAVY,fill=(1,1,1),width=1.1,closePath=True); s_.commit()
                ar=c["arrows"]; w=X1-X0; ya=Y0+(Y1-Y0)*0.16; yb=Y1-(Y1-Y0)*0.16
                ups=[a for a in ar if a[0]=="up"]; dns=[a for a in ar if a[0]=="down"]
                if ups and dns: arrow(p,X0+w*0.33,ya,yb,BLUE,True); arrow(p,X0+w*0.67,ya,yb,RED,False)
                elif ups: arrow(p,X0+w*0.5,ya,yb,BLUE,True)
                elif dns: arrow(p,X0+w*0.5,ya,yb,RED,False)
            done+=1
    d.save(dst,garbage=4,deflate=True,clean=True)
    for l in log: print(l)
    print("images",len(log),"placements",done)
if __name__=="__main__":
    main(sys.argv[1],sys.argv[2],"--report" in sys.argv)
