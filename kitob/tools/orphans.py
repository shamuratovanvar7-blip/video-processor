#!/usr/bin/env python3
"""Move orphan card headings (card title at the page bottom, content on the next page) to the next page:
the heading strip is removed from the bottom of page N, the body of page N+1 is moved down and the card frame there gets its heading.
    orphans.py SRC.pdf DST.pdf"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import reaction_style as rs
src,dst=sys.argv[1:3]; S=2
d=pymupdf.open(src); MAR=(0.5,0,0.125); YEL=(1,1,0.4); CY=(0,0.8,1)
def render(p):
    pm=p.get_pixmap(dpi=72*S,alpha=False); return np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
def cyan(A): return (A[...,2]>185)&(A[...,2]-A[...,0]>30)
def yellow(A): return (A[...,0]>240)&(A[...,1]>240)&(A[...,2]<150)&(A[...,2]>60)
def find_orphan(p):
    A=render(p); Y=yellow(A); cy=cyan(A)
    band=Y[int(640*S):int(776*S),int(50*S):int(560*S)]
    rows=np.where(band.sum(1)>60*S*0.7)[0]
    if len(rows)==0: return None
    # cluster rows
    cl=[[rows[0]]]
    for r in rows[1:]:
        if r-cl[-1][-1]<=2: cl[-1].append(r)
        else: cl.append([r])
    for c in cl:
        y0=int(640*S)+c[0]; y1=int(640*S)+c[-1]+1
        if not (14*S<=y1-y0<=26*S): continue
        xs=np.where(Y[y0:y1,int(50*S):int(560*S)].any(0))[0]+int(50*S)
        px0,px1=xs.min(),xs.max()
        below=A[y1+int(3*S):int(776*S),int(50*S):int(545*S)]
        ink=((below.min(2)<235)&~cyan(below)).mean() if below.size else 0
        if ink>0.003: continue
        # frame top above the pill
        top=None
        for yy in range(y0-1,max(0,y0-int(28*S)),-1):
            if cy[yy,int(40*S):int(560*S)].sum()>150*S: top=yy; break
        if top is None:
            top=int((y0/S-10)*S); fx0=px0/S-33 if True else 0
            fx0=57.0 if abs((px0/S-33)-57)<abs((px0/S-33)-43) else 43.0
            return dict(pill=(px0/S,y0/S,px1/S,y1/S),top=top/S,x0=fx0,x1=fx0+495)
        xr=np.where(cy[top,int(30*S):int(570*S)])[0]+int(30*S)
        return dict(pill=(px0/S,y0/S,px1/S,y1/S),top=top/S,x0=xr.min()/S,x1=xr.max()/S)
    return None
import io
from PIL import Image as _I
def erase_cyan(page,R):
    pm=page.get_pixmap(dpi=288,clip=R,alpha=False); B=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    m=(B[...,2]>215)&(B[...,1]>170)&(B[...,0]<120)&(B[...,2]-B[...,0]>110)
    if not m.any(): return
    rgba=np.zeros(m.shape+(4,),np.uint8); rgba[...,:3]=255; rgba[...,3]=m*255
    bio=io.BytesIO(); _I.fromarray(rgba,"RGBA").save(bio,"PNG"); page.insert_image(R,stream=bio.getvalue(),overlay=True)
log=[]
for i in range(len(d)-1):
    p=d[i]; o=find_orphan(p)
    if not o: continue
    nxt=d[i+1]
    words=p.get_text("words"); px0,py0,px1,py1=o["pill"]
    label=" ".join(w[4] for w in sorted([w for w in words if py0-2<(w[1]+w[3])/2<py1+2 and px0-2<w[0]<px1+2],key=lambda w:w[0]))
    import re
    label=re.sub(r"\s*([‘’ʻʼ'])\s*",r"\1",label)
    num=[w[4] for w in words if py0-3<(w[1]+w[3])/2<py1+3 and o["x0"]<w[0]<px0 and w[4].isdigit()]
    num=num[0] if num else ""
    if not num: log.append((i+1,label,'no number circle -> not a heading, skipped')); continue
    An=render(nxt); cyn=cyan(An)
    # next page first frame top
    top2=None
    for yy in range(int(66*S),int(90*S)):
        if cyn[yy,int(40*S):int(560*S)].sum()>150*S: top2=yy/S; break
    if top2 is None: log.append((i+1,label,"next top frame not found")); continue
    # next page already has a heading under its top edge?
    Yn=yellow(An)
    if Yn[int((top2+2)*S):int((top2+30)*S),int(60*S):int(500*S)].sum()>60*S*0.7*3: log.append((i+1,label,"next card already has heading")); continue
    H=34.0
    inkrows=np.where(((An[int(70*S):int(781*S)].min(2)<235)&~cyn[int(70*S):int(781*S)]).any(1))[0]
    last=70+inkrows.max()/S if len(inkrows) else 70
    # also cyan frame bottoms count: allow shifting only when free space remains
    allcy=np.where(cyn[int(70*S):int(781*S)].any(1))[0]; lastc=70+allcy.max()/S if len(allcy) else 70
    if max(last,lastc)+H>780:
        firstink=None
        rr=np.where(((An[int((top2+3)*S):int(781*S)].min(2)<235)&~cyn[int((top2+3)*S):int(781*S)]).any(1))[0]
        firstink=(top2+3)+rr.min()/S if len(rr) else None
        if firstink is not None and firstink-top2>=26:
            p.draw_rect(pymupdf.Rect(0,o["top"]-32,596,781),color=None,fill=(1,1,1),overlay=True)
            x0=o["x0"]; cx=x0+14; cy_=top2+15
            sh=nxt.new_shape(); sh.draw_circle((cx,cy_),9); sh.finish(color=None,fill=MAR); sh.commit()
            cv=rs.Canvas(nxt)
            if num: w=cv.width([(num,"n")],11); cv.text(cx-w/2,cy_+3.8,[(num,"n")],11,(1,1,1))
            pw=cv.width(rs.runs_of(label),11.5)+22
            sh=nxt.new_shape(); sh.draw_rect(pymupdf.Rect(x0+24,top2+6,x0+24+pw,top2+24),radius=0.5); sh.finish(color=None,fill=YEL); sh.commit()
            cv.text(x0+35,top2+19,rs.runs_of(label),11.5,(0,0,0)); cv.flush()
            log.append((i+1,label,"label placed in the card top margin")); continue
        if firstink is not None and firstink-top2>=3:
            p.draw_rect(pymupdf.Rect(0,o["top"]-32,596,781),color=None,fill=(1,1,1),overlay=True)
            x0=o["x0"]; cx=x0+14; cy_=top2+1
            sh=nxt.new_shape(); sh.draw_circle((cx,top2-4),7.5); sh.finish(color=None,fill=MAR); sh.commit()
            cv=rs.Canvas(nxt)
            if num: w=cv.width([(num,"n")],10); cv.text(cx-w/2,top2-0.8,[(num,"n")],10,(1,1,1))
            pw=cv.width(rs.runs_of(label),10)+20
            sh=nxt.new_shape(); sh.draw_rect(pymupdf.Rect(x0+22,top2-11,x0+22+pw,top2+3),radius=0.5); sh.finish(color=None,fill=YEL); sh.commit()
            cv.text(x0+32,top2-0.6,rs.runs_of(label),10,(0,0,0)); cv.flush()
            log.append((i+1,label,"label placed on the card top edge")); continue
        log.append((i+1,label,"no room on next page (%d)"%max(last,lastc))); continue
    # page N: remove heading + frame top
    p.draw_rect(pymupdf.Rect(0,o["top"]-32,596,781),color=None,fill=(1,1,1),overlay=True)
    # next page: shift body down by H
    srcdoc=pymupdf.open(); srcdoc.insert_pdf(d,from_page=i+1,to_page=i+1)
    nxt.add_redact_annot(pymupdf.Rect(30,top2-3,570,781)); nxt.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE,graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,text=pymupdf.PDF_REDACT_TEXT_REMOVE)
    nxt.draw_rect(pymupdf.Rect(0,top2-3,596,781),color=None,fill=(1,1,1),overlay=True)
    nxt.show_pdf_page(pymupdf.Rect(30,top2-3+H,570,781),srcdoc,0,clip=pymupdf.Rect(30,top2-3,570,781-H))
    x0,x1=o["x0"],o["x1"]
    # erase the old top edge (now at top2+H) between corners, redraw frame upward
    erase_cyan(nxt,pymupdf.Rect(x0-3,top2+H-3.0,x1+3,top2+H+9.0))
    r_=7.0; yb_=top2+H+8
    sh=nxt.new_shape()
    sh.draw_line((x0,yb_),(x0,top2+r_)); sh.draw_bezier((x0,top2+r_),(x0,top2+r_*0.4),(x0+r_*0.4,top2),(x0+r_,top2))
    sh.draw_line((x0+r_,top2),(x1-r_,top2)); sh.draw_bezier((x1-r_,top2),(x1-r_*0.4,top2),(x1,top2+r_*0.4),(x1,top2+r_))
    sh.draw_line((x1,top2+r_),(x1,yb_))
    sh.finish(color=CY,fill=None,width=0.75,dashes="[2.25 1.8] 0",closePath=False); sh.commit()
    # heading
    cx=x0+20.5; cy_=top2+16
    sh=nxt.new_shape(); sh.draw_circle((cx,cy_),10.5); sh.finish(color=None,fill=MAR); sh.commit()
    cv=rs.Canvas(nxt)
    if num: w=cv.width([(num,"n")],12); cv.text(cx-w/2,cy_+4.2,[(num,"n")],12,(1,1,1))
    pw=px1-px0
    sh=nxt.new_shape(); sh.draw_rect(pymupdf.Rect(x0+33,top2+6,x0+33+pw-0,top2+26),radius=0.5); sh.finish(color=None,fill=YEL); sh.commit()
    cv.text(x0+45,top2+20.2,rs.runs_of(label),12.5,(0,0,0)); cv.flush()
    log.append((i+1,label,"moved to next page"))
d.save(dst,garbage=4,deflate=True,clean=True)
for l in log: print(l)
