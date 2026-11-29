import cv2, numpy as np
im=cv2.imread('x1272.png'); out=im.copy(); H,W=im.shape[:2]
# --- 1. flask underside
A=(328,291); B=(441,291); C=(443,326)
mask=np.zeros((H,W),np.uint8)
pts=np.array([[A[0]-6,A[1]-2],[B[0]+1,B[1]-2],[C[0]+2,C[1]+1],[A[0]+60,A[1]+27]],np.int32)
# polygon below line A->C-ish curve
curve=[A,(345,297),(380,311),(415,321),C]
poly=np.array([(A[0],A[1]-1)]+curve[1:]+[(C[0],A[1]-1)],np.int32)
poly_up=np.array([(A[0]+8,279),(C[0],279),(C[0],A[1]-1),(A[0],A[1]-1)],np.int32)
cv2.fillPoly(mask,[poly],255)
mask=cv2.dilate(mask,np.ones((3,3),np.uint8))
# fill: pull colours from just above, vertical smear
src=out.copy()
for x in range(300,450):
    col=src[270:289,x].mean(0)
    ys=np.where(mask[:,x]>0)[0]
    for y in ys:
        t=(y-290)/40.0
        out[y,x]=col*(1-min(1,t*1.0))*0+col
out=cv2.inpaint(out,mask,3,cv2.INPAINT_TELEA) if False else out
sm=cv2.GaussianBlur(out,(0,0),9)
up=np.zeros((H,W),np.float32); cv2.fillPoly(up,[poly_up],1.0)
rp=np.clip((np.arange(H)[:,None]-279)/12.,0,1)
upm=up*rp
mm=np.maximum(cv2.GaussianBlur(mask.astype(np.float32)/255,(0,0),1.5),upm)[...,None]
# colours for upper blend: blur of pre-existing content
out=out.copy()
# blend smear toward light glass tone toward the edge
light=np.array([205,205,200],np.float32)
yy=np.arange(H)[:,None,None].astype(np.float32)
tt=np.clip((yy-290)/35,0,1)
sm2=sm*(1-0.55*tt)+light*0.55*tt
out=(out*(1-mm)+sm2*mm).astype(np.uint8)
# glass edge: light band + dark line
ov=out.copy()
c=np.array(curve,np.int32)
cv2.polylines(ov,[c+[0,-3]],False,(225,222,215),4,cv2.LINE_AA)
cv2.polylines(ov,[c],False,(112,118,124),2,cv2.LINE_AA)
m2=np.zeros((H,W),np.uint8); cv2.fillPoly(m2,[np.concatenate([c+[0,-6],c[::-1]+[0,4]])],255)
m2=cv2.GaussianBlur(m2,(3,3),0)/255.
out=(out*(1-m2[...,None])+ov*m2[...,None]).astype(np.uint8)
# soften block-edge: clear anything below the curve inside the rect is white already
# --- 2. shadow right of beaker
w=(im==255).all(2)
x0,x1,y0,y1=870,1075,760,915
reg=np.zeros((H,W),bool); reg[y0:y1,x0:x1]=True
white=w&reg
# mirror about beaker center
cx=703
mir=np.zeros_like(im)
for x in range(x0,x1):
    sx=2*cx-x
    mir[y0:y1,x]=im[y0:y1,sx]
m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1
# feather: left edge soft
for x in range(x0,x0+45): m[:,x]*=(x-x0)/45
for y in range(y1-20,y1): m[y,:]*=(y1-y)/20
for x in range(x1-25,x1): m[:,x]*=(x1-x)/25
m=cv2.GaussianBlur(m,(0,0),3)
wm=cv2.dilate(white.astype(np.uint8),np.ones((3,3)))[...,None]
alpha=(m[...,None])*1.0
blue=((im[...,0].astype(int)-im[...,2].astype(int))>70)&((im[...,0]<200))
blue=blue|((im.max(2)<150)); blue=cv2.dilate(blue.astype(np.uint8),np.ones((3,3)))[...,None]>0
alpha=np.where(blue,0,alpha)
out=np.where((reg[...,None]),(out*(1-alpha)+mir*alpha),out).astype(np.uint8)
# gray patch behind dot
patch=np.zeros((H,W),np.uint8)
sub=out[780:860,750:840].astype(int)
g=(sub[...,2]>115)&(sub[...,2]<185)&(sub[...,0]>170)
patch[780:860,750:840]=g
dark=(out.max(2)<150)|((out[...,0].astype(int)-out[...,2].astype(int))>60)
dark=cv2.dilate(dark.astype(np.uint8),np.ones((5,5)))
patch[dark>0]=0
patch=cv2.dilate(patch,np.ones((3,3),np.uint8))
cv2.imwrite('patch.png',patch*255)
out=cv2.inpaint(out,patch,6,cv2.INPAINT_TELEA)
cv2.imwrite('x1272_fix.png',out)
cv2.imwrite('f1.png',cv2.resize(out[200:360,230:520],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
cv2.imwrite('f2.png',cv2.resize(out[700:1000,380:1100],None,fx=1.5,fy=1.5))
