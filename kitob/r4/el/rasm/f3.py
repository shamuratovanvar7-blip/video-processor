import numpy as np,sys,io,fitz,os,cv2
from PIL import Image
D='/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/fx/'
sys.path.insert(0,D);from pt import vinterp,hinterp
d=fitz.open('/home/user/video-processor/kitob/Kimyo_5-qism_elektroliz_v14.pdf')
def load(x):
    p=D+f'w{x}.npy'
    if os.path.exists(p): return np.load(p)
    return np.asarray(Image.open(io.BytesIO(d.extract_image(x)['image'])).convert('RGB')).astype(float)
def prof(A,r0,r1,c0,c1,f0,f1,seed=0,feather=4):
    pr=np.median(A[f0:f1,c0:c1],0)
    rng=np.random.default_rng(seed)
    blk=pr[None]+rng.normal(0,1.0,(r1-r0,c1-c0,1))
    # feather towards bottom/top boundary rows if adjacent region kept
    old=A[r0:r1,c0:c1].copy();A[r0:r1,c0:c1]=blk
    if r1<f0:
        for k in range(feather):
            t=(k+1)/(feather+1);A[r1-feather+k,c0:c1]=blk[-feather+k]*(1-t)+A[r1,c0:c1]*t
def inp(A,mask,r=4):
    u=np.clip(A,0,255).astype(np.uint8)
    o=cv2.inpaint(u,mask.astype(np.uint8)*255,r,cv2.INPAINT_TELEA).astype(float);A[mask]=o[mask]
OPS={
 209:[('p',0,58,434,462,62,80)],
 210:[('p',0,62,426,462,64,84)],
 238:[('p',0,60,432,460,62,78)],240:[('p',0,60,432,460,62,78)],
 235:[('p',0,56,750,778,60,78),('r',84,101,761,774),('d',)],239:[('p',0,56,750,778,60,78),('r',84,101,761,774),('d',)],
 263:[('v',42,64,759,775)],266:[('v',42,64,759,775)],
 276:[('p',0,60,424,454,62,80)],
 296:[],
 314:[('v',136,158,1464,1476),('v',140,158,576,590)],
 319:[('v',120,162,579,594),('h',94,106,1452,1480),('c',99,107,580,594,16)],
 297:[('v',139,153,1466,1476),('v',139,153,578,590)],
 313:[('p',134,156,568,590,158,176),('v',132,172,306,320),('v',130,172,1197,1209),('c',96,106,1450,1464,16),('v',142,153,1455,1462)],
 262:[('red',52,72,365,384),('dk',62,77,847,855,140)],265:[('red',52,72,365,384),('dk',62,77,847,855,140),('dk',55,70,358,373,90)],
 264:[('dk',58,72,366,380,120),('dk',62,75,842,850,120),('cap',165,192,395,450)],267:[('dk',58,72,366,380,120),('dk',62,75,842,850,120),('cap',165,192,395,450)],
}
for x,ops in OPS.items():
    A=load(x) if x!=296 else np.load(D+'f296.npy')
    for k,o in enumerate(ops):
        if o[0]=='p': prof(A,*o[1:],seed=k+x)
        elif o[0]=='v': vinterp(A,*o[1:],seed=k+x)
        elif o[0]=='h': hinterp(A,*o[1:],seed=k+x)
        elif o[0]=='d':
            m=np.zeros(A.shape[:2],bool);m[84:98,752:768]=A[84:98,752:768].mean(2)>140
            yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]];m&=~((xx-752)>(98-yy)*0.9+8)
            m=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))>0
            u=np.clip(A,0,255).astype(np.uint8);oo=cv2.inpaint(u,m.astype(np.uint8)*255,3,cv2.INPAINT_NS).astype(float);A[m]=oo[m]
        elif o[0]=='red':
            r0,r1,c0,c1=o[1:];m=np.zeros(A.shape[:2],bool);s_=A[r0:r1,c0:c1];m[r0:r1,c0:c1]=(s_[...,0]-s_[...,1]>25)
            m=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))>0;inp(A,m,4)
        elif o[0]=='dk':
            r0,r1,c0,c1,th=o[1:];m=np.zeros(A.shape[:2],bool);s_=A[r0:r1,c0:c1]
            lab=(s_[...,2]-s_[...,0]>15)|(s_[...,0]-s_[...,2]>40)
            m[r0:r1,c0:c1]=(s_.mean(2)<th)|((s_[...,0]-s_[...,1]>25)&(s_.mean(2)<170))
            print('dk',x,m.sum());m=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))>0;m[r0:r1,c0:c1]&=True;inp(A,m,4)
        elif o[0]=='cap':
            r0,r1,c0,c1=o[1:];s_=A[r0:r1,c0:c1];rm=s_[...,0]-np.maximum(s_[...,1],s_[...,2])>15
            s_[...,0]=np.where(rm,np.maximum(s_[...,1],s_[...,2])+3,s_[...,0]);A[r0:r1,c0:c1]=s_
        elif o[0]=='r':
            m=np.zeros(A.shape[:2],bool);m[o[1]:o[2],o[3]:o[4]]=True;inp(A,m,5)
        elif o[0]=='c':
            r0,r1,c0,c1,dx=o[1:];A[r0:r1,c0:c1]=A[r0:r1,c0+dx:c1+dx]
        elif o[0]=='m':
            r0,r1,c0,c1,th=o[1:];bg=np.median(A[r0:r1,c1:c1+8].reshape(-1,3),0)
            m=np.zeros(A.shape[:2],bool);m[r0:r1,c0:c1]=A[r0:r1,c0:c1].mean(2)>bg.mean()+th
            m=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))>0;inp(A,m)
    np.save(D+f'w{x}.npy',A)
