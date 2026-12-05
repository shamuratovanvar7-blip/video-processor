import fitz,numpy as np
Z=2
XL,XR=40,556
def rowtypes(page,y0=62,y1=783):
    pm=page.get_pixmap(matrix=fitz.Matrix(Z,Z),clip=fitz.Rect(XL,y0,XR,y1))
    a=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,pm.n)[:,:,:3].astype(int)
    nw=(a.min(2)<235)
    xs=XL+np.arange(pm.width)/Z
    frame=(abs(xs-51.0)<1.6)|(abs(xs-544.3)<1.6)
    t=np.full(pm.height,'w')
    anyc=nw.any(1)
    other=(nw&~frame).any(1)
    t[anyc]='s'; t[other]='c'
    teal=(np.abs(a-np.array([21,160,163])).sum(2)<90)|(np.abs(a-np.array([120,200,203])).sum(2)<70)
    tc=(teal&nw).sum(1); oc=(nw&~teal).sum(1)
    t[(tc>120)&(oc<12)&(t=='c')]='t'
    cy=nw&(a[:,:,1]>a[:,:,0]+25)
    t[(nw.sum(1)==cy.sum(1))&(t=='c')]='v'
    return t,a
