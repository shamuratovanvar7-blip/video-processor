import sys; sys.path.insert(0,'/home/user/video-processor/kitob/q2')
from a4_lib import *

def stitch(d,n,y_s,y_e,segs,stamps=(),p0doc=None,pre=()):
    """pre: [(rect,text?)] redactions before snapshot. segs (s0,s1,dy)."""
    idx=n-85
    page=d[idx]
    for r in pre:
        redact(page,[r],text=True,gfx=G_COV,img=IMG)
    p0=snapshot(d,idx) if p0doc is None else p0doc
    compact(d,idx,y_s,y_e,segs,stamps=stamps,p0=p0)

def apply_all(d):
    for p in d:
        for a in list(p.annots() or []):
            if a.type[1]=='Square': p.delete_annot(a)
    # 90: bottom black block with cards 5 & 6
    redact(pg(d,90),[(38,583,591,758)],text=True,gfx=G_COV,img=IMG)
    # 93: bottom black block ("4 Misol" container)
    redact(pg(d,93),[(20,639,586,780)],text=True,gfx=G_COV,img=IMG)
    # 92: whole "14 Misollar" container removed; capsule moves to top
    stitch(d,92,74,781,[(420,781,75.75-429.8)])
    # 96
    stitch(d,96,232,781,[(387.5,534.6,-152.3),(567.0,578.0,-184.7),(641.0,781,-241.8)])
    # 97
    stitch(d,97,405,781,[(480,781,-66.8)])
    # 98
    stitch(d,98,211,781,[(497,781,(209.6+29.2)-499.1)])
    # 100
    p=pg(d,100)
    redact(p,[(312,224,548,256)],text=True,gfx=G_COV,img=IMG)   # right strip "1 Pa = 1 N/m2"
    redact(p,[(60,272,296,334)],text=True,gfx=G_COV,img=IMG)    # left "P = F/S" block
    p0=snapshot(d,15)
    redact(p,[(315,254.5,546,298)],text=True,gfx=G_COV,img=IMG) # yellow box (re-placed)
    compact(d,15,190,781,[(190,274.4,0.0),(330.8,781,-56.4)],stamps=[((315,254.5,546,298),-28.5)],p0=p0)
    # 102
    stitch(d,102,52,781,[(210,781,75.75-213.8)])
    # 103
    stitch(d,103,492,781,[(612,781,-113.3)])
    return d

if __name__=='__main__':
    d=load()
    apply_all(d)
    d.save('/home/user/video-processor/kitob/q2/work_a4/stageA.pdf',garbage=3,deflate=True)
    for n in (90,92,93,96,97,98,100,102,103):
        render(d,n,f'/home/user/video-processor/kitob/q2/work_a4/A_{n}.png',dpi=80)
