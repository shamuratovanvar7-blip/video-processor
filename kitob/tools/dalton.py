#!/usr/bin/env python3
"""Cover cut-off orange 'Dalton' atom balls (orange sphere with blue dots) that stand outside / between cards.
    dalton.py SRC.pdf DST.pdf"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pymupdf
from scipy import ndimage
src,dst=sys.argv[1:3]; S=3
d=pymupdf.open(src); log=[]
for pg,p in enumerate(d,1):
    pm=p.get_pixmap(dpi=72*S,alpha=False); A=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).astype(int)
    r,g,b=A[...,0],A[...,1],A[...,2]
    org=(r>225)&(g>140)&(g<225)&(b<150)&(r-b>90)
    org[:int(62*S)]=False; org[int(778*S):]=False
    m=ndimage.binary_closing(org,iterations=3)
    lab,n=ndimage.label(m)
    for k,sl in enumerate(ndimage.find_objects(lab),1):
        h=(sl[0].stop-sl[0].start)/S; w=(sl[1].stop-sl[1].start)/S
        if not (22<=w<=60 and 4<=h<=60): continue
        if (lab[sl]==k).sum()<0.35*w*h*S*S: continue
        x0=sl[1].start/S; x1=sl[1].stop/S; y0=sl[0].start/S; y1=sl[0].stop/S
        # a stray ball: white on the left/right/outside, i.e. no text next to it within 6 pt on both sides and the ball is not part of a figure
        side=A[sl[0],:][:,max(0,sl[1].start-int(10*S)):sl[1].start]
        right=A[sl[0],:][:,sl[1].stop:sl[1].stop+int(10*S)]
        def white(a): return a.size==0 or (a.min(2)>240).mean()>0.9
        if not (white(side) and white(right)): continue
        # no text words overlapping the neighbourhood (so it is not an icon inside a text card)
        words=[w_ for w_ in p.get_text("words") if x0-3<w_[0]<x1+3 and y0-3<w_[1]<y1+3]
        if words: continue
        # keep the ball if it is whole (round, taller than 0.8 width) and sits inside a card: cards have a cyan frame on its left within 40pt
        cyl=((A[sl[0],:][:,max(0,sl[1].start-int(40*S)):sl[1].start,2]>185)&(A[sl[0],:][:,max(0,sl[1].start-int(40*S)):sl[1].start,2]-A[sl[0],:][:,max(0,sl[1].start-int(40*S)):sl[1].start,0]>30))
        log.append((pg,round(x0),round(y0),round(x1),round(y1),round(h/w,2)))
for l in log: print(l)
print(len(log))
import json; json.dump(log,open(dst+".json","w"))
