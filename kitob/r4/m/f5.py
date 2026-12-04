import sys,math;sys.path.insert(0,'/home/user/video-processor/kitob/r4/m');sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
from mlib import *
from q_lib import line,poly,box
d=fitz.open('s4.pdf')
BL=(0.1216,0.2471,0.6275);TE=(0.0745,0.7333,0.6863);RD=(0.7529,0.1255,0.1647);DK=(0.2,0.2,0.2)
def cov(p,r): box(p,r,(1,1,1),rad=0)
def smooth(p,t1,t2,xe,curves,top,axis,w=2.77):
    """bezier-style (like 376/377 originals)"""
    for x in (t2,): line(p,(x,top),(x,axis),DK,0.8,"[3 2] 0")
    for y0,y1,c in curves:
        line(p,(t1,y1),(t2,y1),DK,0.8,"[3 2] 0")
        sh=p.new_shape();sh.draw_bezier(P(t1,y0),P(t1+(t2-t1)*0.25,y0+(y1-y0)*0.7),P(t1+(t2-t1)*0.5,y1),P(t2,y1));sh.finish(color=c,width=w,closePath=False);sh.commit()
        line(p,(t2,y1),(xe,y1),c,w)
def expo(p,t1,t2,xe,curves,top,axis,w=1.57):
    """like 379 originals; curve=(y0,yjump,y1,col)"""
    line(p,(t2,top),(t2,axis),DK,0.7,"[3 2] 0")
    for y0,yj,y1,c in curves:
        pts=[(t1,y0),(t1,yj)]
        for i in range(1,61):
            x=t1+(xe-t1)*i/60;f=1-math.exp(-(x-t1)/22);pts.append((x,yj+(y1-yj)*f))
        poly(p,pts,c,w)
        line(p,(t1,y0),(xe,y0),DK,0.6,"[3 2] 0")
# G1 376 sovutilgan: N2,O2 +d ; NO -2d
p=d[14];cov(p,R(257.6,250,521,407.6))
smooth(p,256.4,384.5,516.8,[(286.2,274.2,BL),(332.1,320.1,TE),(359.8,383.8,RD)],245,408.9)
# G2 377 isitilgan endotermik: N2,O2 -d ; NO +2d
p=d[15];cov(p,R(243.3,170,506,327.6))
smooth(p,242.1,370.2,502.5,[(189.7,200.7,BL),(238.8,249.8,TE),(307.0,285.0,RD)],162,328.4)
# G3 377 SO2 isitilgan: SO2 +2x, O2 +x, SO3 -2x
p=d[15];cov(p,R(262.5,640,446,725.9))
expo(p,261.9,340.5,443.5,[(666.0,666.0,656.0,BL),(689.2,689.2,684.2,TE),(708.9,708.9,718.9,RD)],632,726.7)
# G4 378 SO2 qo'shildi: SO2 sakraydi, keyin -2x ; O2 -x ; SO3 +2x
p=d[16];cov(p,R(276.9,284,460,373.4))
expo(p,276.2,354.8,457.7,[(320.6,294.0,304.0,BL),(336.7,336.7,341.7,TE),(359.9,359.9,349.9,RD)],279,374.2)
# G6 379 PCl3,Cl2 kamaytirildi: tiklanish x, PCl5 -x
p=d[17];cov(p,R(262.6,318,446,389.9))
expo(p,261.9,340.5,443.5,[(335.3,352.0,341.3,BL),(353.2,369.9,359.2,TE),(374.7,374.7,385.4,RD)],302,390.7)
# 371: ΔH = -Q
p=d[9]
n=rep(p,"ΔH","ΔH = −Q",centered=True,yr=(700,722))
print('371',n)
d.save('s5.pdf',garbage=4,deflate=True)
