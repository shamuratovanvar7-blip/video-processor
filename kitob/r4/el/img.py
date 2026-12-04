import fitz,numpy as np,PIL.Image as I,io,sys
d=fitz.open('/home/user/video-processor/kitob/Kimyo_5-qism_yakuniy_v7.pdf')
OUT={}
def fix(x):
    pm=fitz.Pixmap(d,x);a=np.frombuffer(pm.samples,dtype=np.uint8).reshape(pm.h,pm.w,3).astype(float)
    # locate glyphs in DC box: red '+' and dark '-' in rows 0..70, x 450..760
    A=a[0:46];r,g,b=A[...,0],A[...,1],A[...,2]
    red=(r>150)&(g<0.5*r)&(b<0.5*r);red[:,:480]=False;red[:,560:]=False
    dk=A.max(2)<70;dk[:,:660]=False;dk[:,730:]=False
    ys,xs=np.where(red);pb=(ys.min()-3,ys.max()+4,xs.min()-4,xs.max()+5)
    ys,xs=np.where(dk);mb=(ys.min()-3,ys.max()+4,xs.min()-4,xs.max()+5)
    print(x,'plus',pb,'minus',mb)
    reg=a[0:200,340:845].copy();R_,G,B=reg[...,0],reg[...,1],reg[...,2]
    isred=(R_>90)&(G<0.55*R_)&(B<0.6*R_)
    L=reg.mean(2);sat=reg.max(2)-reg.min(2)
    from scipy import ndimage as ndi
    isdk=(reg.max(2)<62)&(sat<30)
    lab,n=ndi.label(isdk);sz=ndi.sum(isdk,lab,range(1,n+1))
    keep=np.zeros(n+1,bool);keep[1:]=sz>600;isdk=keep[lab]
    isdk=ndi.binary_dilation(isdk,iterations=2)&(reg.max(2)<120)&(sat<40)
    lab,n=ndi.label(isred);sz=ndi.sum(isred,lab,range(1,n+1))
    keep=np.zeros(n+1,bool);keep[1:]=sz>600;isred=keep[lab]
    new=reg.copy()
    v=np.clip(8+G[isred]*0.55,0,255);new[isred]=np.stack([v,v,v],1)
    Ld=L[isdk];new[isdk]=np.stack([np.clip(70+Ld*2.6,0,255),np.clip(Ld*0.35,0,255),np.clip(Ld*0.4,0,255)],1)
    a2=a.copy();a2[0:200,340:845]=new
    # restore glyph areas then swap glyphs: take original patches
    def patch(bb): return a[bb[0]:bb[1],bb[2]:bb[3]].copy()
    P,M=patch(pb),patch(mb)
    a2[pb[0]:pb[1],pb[2]:pb[3]]=a[pb[0]:pb[1],pb[2]:pb[3]]
    a2[mb[0]:mb[1],mb[2]:mb[3]]=a[mb[0]:mb[1],mb[2]:mb[3]]
    bg=lambda bb:np.median(a[bb[0]:bb[1],bb[2]-6:bb[2]-2].reshape(-1,3),0)
    # erase both glyphs with local bg
    for bb in (pb,mb):
        h,w=bb[1]-bb[0],bb[3]-bb[2]
        left=a[bb[0]:bb[1],bb[2]-3:bb[2]-1].mean(1);right=a[bb[0]:bb[1],bb[3]+1:bb[3]+3].mean(1)
        t=np.linspace(0,1,w)[None,:,None]
        a2[bb[0]:bb[1],bb[2]:bb[3]]=left[:,None,:]*(1-t)+right[:,None,:]*t
    # draw '-' at plus centre, '+' at minus centre using masks
    def paste(src_bb,dst_bb,maskf):
        S=a[src_bb[0]:src_bb[1],src_bb[2]:src_bb[3]];mk=maskf(S)
        cy=(dst_bb[0]+dst_bb[1])//2;cx=(dst_bb[2]+dst_bb[3])//2
        h,w=mk.shape;y0=cy-h//2;x0=cx-w//2
        T=a2[y0:y0+h,x0:x0+w];al=mk[...,None];a2[y0:y0+h,x0:x0+w]=T*(1-al)+S*al
    redm=lambda S:np.clip(((S[...,0]-S[...,1])-30)/80,0,1)
    dkm=lambda S:np.clip((150-S.mean(2))/80,0,1)
    paste(mb,pb,dkm);paste(pb,mb,redm)
    im=I.fromarray(np.clip(a2,0,255).astype(np.uint8));im.save('f%d.png'%x)
    buf=io.BytesIO();im.save(buf,'JPEG',quality=92);OUT[x]=buf.getvalue()
for x in (1140,1141,1143,1144,1145): fix(x)
for p in d:
    pass
for x,b in OUT.items():
    # find a page using xref
    for p in d:
        if any(i[0]==x for i in p.get_images()): p.replace_image(x,stream=b);break
d.save('v7img.pdf',garbage=3,deflate=True)
