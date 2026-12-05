# Ortiqcha (quti yonidan chiqqan) simlarni o'chirish
import fitz,numpy as np,PIL.Image as I,io,cv2,sys
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/w2/'
XS=[194,195,209,210,239,240,265,266,267,275,276,296,297,313,314,319]
def boxes(a):
    h,w,_=a.shape;sat=a.max(2)-a.min(2);m=a.mean(2)
    g=(sat<22)&(m>120)&(m<240);g[int(h*0.35):]=False
    g=ndi.binary_opening(g,np.ones((7,7)))
    lab,n=ndi.label(g);out=[]
    for k,sl in enumerate(ndi.find_objects(lab)):
        hh=sl[0].stop-sl[0].start;ww=sl[1].stop-sl[1].start
        if ww>w*0.12 and hh>h*0.05 and ww<w*0.5 and sl[0].start<h*0.12:
            out.append((sl[0].start,sl[0].stop,sl[1].start,sl[1].stop))
    return out
def wires(a):
    R,G,B=a[...,0],a[...,1],a[...,2];sat=a.max(2)-a.min(2)
    red=(R>80)&(G<0.6*R)&(B<0.65*R)
    dk=(a.max(2)<75)&(sat<40)
    return red|dk
def runs(row,gap=7):
    d=np.diff(np.r_[0,row.astype(int),0]);s=np.where(d==1)[0];e=np.where(d==-1)[0]
    rs=[]
    for x0,x1 in zip(s,e):
        if rs and x0-rs[-1][1]<gap: rs[-1]=(rs[-1][0],x1)
        else: rs.append((x0,x1))
    return [(x0,x1) for x0,x1 in rs if x1-x0>=2]
SINGLE=[(0,102,450,757,176)]
GEOM={297:[(95,186,318,582,262),(95,186,1222,1470,262)],313:[(95,186,318,580,262),(95,186,1205,1452,262)],
      314:[(95,186,315,580,262),(95,186,1215,1467,262)],319:[(95,186,318,582,262),(95,186,1210,1462,262)]}
def fix(a,X):
    h,w,_=a.shape;R,G,B=a[...,0],a[...,1],a[...,2];sat=a.max(2)-a.min(2)
    Lm=a.mean(2);con=ndi.gaussian_filter(Lm,8)-Lm>35
    W=((R>80)&(G<0.6*R)&(B<0.65*R))|((a.max(2)<80)&(sat<40)&con)
    WT=((R>G+35)&(R>B+30)&(G<130))|((a.max(2)<100)&(sat<45)&con)
    lb=(a.min(2)>140)&((sat>25)|(a.min(2)>238));lab,n=ndi.label(lb);LB=np.zeros((h,w),bool);BOXES=[];INM=np.zeros((h,w),bool)
    for k,sl in enumerate(ndi.find_objects(lab)):
        if 2500<(sl[0].stop-sl[0].start)*(sl[1].stop-sl[1].start)<0.08*h*w and ndi.sum(lb[sl],lab[sl],k+1)>2000:
            LB[sl[0].start:sl[0].stop,sl[1].start:sl[1].stop]=True;BOXES.append((sl[0].start,sl[0].stop,sl[1].start,sl[1].stop))
    LBc=LB.copy();LB=ndi.binary_dilation(LB,iterations=4 if X in GEOM else 2)
    geo=GEOM.get(X,SINGLE);w0=11 if X in GEOM else 15;mr=4
    rm=np.zeros((h,w),bool);keep=np.zeros((h,w),bool);PR=np.zeros((h,w),bool);GC=[]
    for (y0,y1,x0,x1,yc) in geo:
        bw=x1-x0;cut=yc-(35 if X not in GEOM else 22)
        for side in (-1,1):
            reg=np.zeros((h,w),bool)
            if side<0: xa,xb=max(0,x0-int(bw*0.45)),x0-1
            else: xa,xb=x1+1,min(w,x1+int(bw*0.45))
            reg[y0:cut,xa:xb]=True
            M=W&reg&~LB;lab,n=ndi.label(M,np.ones((3,3)))
            # seeds: rows y0..y1 near box edge
            sx=slice(max(xa,x0-30),xb) if side<0 else slice(xa,min(xb,x1+30))
            ids=set(np.unique(lab[y0:y1,sx]))-{0}
            bc=slice(xb-3,xb) if side<0 else slice(xa,xa+3)
            inner=set(np.unique(lab[y1:cut,bc]))-{0}
            sz=ndi.sum(M,lab,range(1,n+1))
            top=set(np.unique(lab[0:3,:]))-{0}
            ia,ib=(xa,(x0+x1)//2) if side<0 else ((x0+x1)//2,xb)
            if X in GEOM:
                Z=np.zeros((h,w),bool);Z[y0+6:cut+6,max(0,x0-int(bw*0.5)):min(w,x1+int(bw*0.5))]=True
                M2=(W|WT)&Z&~LB;l2,n2=ndi.label(M2,np.ones((3,3)))
                GC.append((l2,n2,M2,side,x0,x1,y0,y1))
            else:
              for k in range(1,n+1):
                if k in top: continue
                if k in ids or (k not in inner and sz[k-1]>30): rm|=lab==k
            # tail rows near collar
            for y in range(cut,yc+12):
                if side<0: ta,tb=max(0,x0-int(bw*0.45)),(x0+x1)//2
                else: ta,tb=(x0+x1)//2,min(w,x1+int(bw*0.45))
                rs=[r for r in runs(WT[y,ta:tb]) if r[1]-r[0]>=mr]
                if not rs: continue
                if side<0: inner=rs[-1];outer=rs[:-1]
                else: inner=rs[0];outer=rs[1:]
                for r in outer: rm[y,ta+r[0]:ta+r[1]]=True
                a0,a1=ta+inner[0],ta+inner[1]
                if (y>=yc-12 or X not in GEOM) and (a1-a0>2.6*w0 or (len(outer)==0 and a1-a0>2.0*w0 and (y>=yc-10 or X in GEOM))):
                    PR[y:y+70,max(0,a0-(6 if X in GEOM else 25)):a1+(6 if X in GEOM else 25)]=True;break
                if a1-a0>1.5*w0:
                    if side<0: rm[y,a0:a1-w0]=True;keep[y,a1-w0:a1]=True
                    else: rm[y,a0+w0:a1]=True;keep[y,a0:a0+w0]=True
                else: keep[y,a0:a1]=True
    KD=ndi.binary_dilation(keep,iterations=3)
    for (l2,n2,M2,side,x0,x1,y0,y1) in GC:
        inn=(set(np.unique(l2[y0+8:y1-4,x0+14:x1-14]))|set(np.unique(l2[KD])))-{0}
        tp=set(np.unique(l2[0:3,:]))-{0}
        s2=ndi.sum(M2,l2,range(1,n2+1))
        for k in range(1,n2+1):
            if k in inn: INM|=l2==k
            elif k not in tp and s2[k-1]>30:
                cm=l2==k
                if side<0: cm[:,(x0+x1)//2:]=False
                else: cm[:,:(x0+x1)//2]=False
                cm[y0:y1+34,x0+3:x1-3]=False
                rm|=cm
    rm=ndi.binary_dilation(rm&~PR,iterations=4)&~LB&~ndi.binary_dilation(keep,iterations=1)&~PR
    # ring around labels: wire remnants hugging the label edge
    ZN=np.zeros((h,w),bool)
    for (y0,y1,x0,x1,yc) in geo:
        bw=x1-x0;ZN[max(0,y0-10):yc+4,max(0,x0-int(bw*0.5)):min(w,x1+int(bw*0.5))]=True
    RING=ndi.binary_dilation(LBc,iterations=16)&~ndi.binary_erosion(LBc,iterations=2)&ZN
    rw=WT&RING
    PROT=ndi.binary_dilation(INM|keep,iterations=3)|PR
    ringrm=rw&~PROT
    lab2,n2=ndi.label(ringrm);sz2=ndi.sum(ringrm,lab2,range(1,n2+1));kk=np.zeros(n2+1,bool);kk[1:]=sz2>12;ringrm=kk[lab2]
    ringrm=ndi.binary_dilation(ringrm,iterations=3)&~PROT
    for (y0,y1,x0,x1,yc) in geo: ringrm[y0:y1,x0+2:x1-2]=False
    if X in GEOM: rm|=ringrm
    # don't touch inside the box
    for (y0,y1,x0,x1,yc) in geo: rm[y0:y1,x0+2:x1-2]=False
    BX=np.zeros((h,w),bool)
    for (y0,y1,x0,x1,yc) in geo: BX[max(0,y0-10):y1+6,x0-6:x1+6]=True
    SG=16 if X in GEOM else 12
    valid=(~ndi.binary_dilation(rm|LB|WT,iterations=3)&~BX)
    if X in GEOM: valid&=(sat<30)&(a.mean(2)>50)&(a.mean(2)<215)
    valid=valid.astype(float)
    num=np.stack([ndi.gaussian_filter(a[...,c]*valid,SG) for c in range(3)],-1);den=ndi.gaussian_filter(valid,SG)[...,None]
    bg=num/np.maximum(den,1e-3)
    tel=cv2.inpaint(np.clip(a,0,255).astype(np.uint8),rm.astype(np.uint8)*255,7,cv2.INPAINT_TELEA).astype(float)
    ok=(den[...,0]>(0.004 if X in GEOM else 0.05))
    out=a.copy();fillm=rm&ok;out[fillm]=bg[fillm];out[rm&~ok]=tel[rm&~ok]
    # soften seams
    sm=ndi.binary_dilation(rm,iterations=2)&~rm&~LB
    bl=np.stack([ndi.gaussian_filter(out[...,c],1.2) for c in range(3)],-1);out[sm]=bl[sm]
    # add slight grain to filled area
    rng=np.random.default_rng(X);out[rm]+=rng.normal(0,2.0,(rm.sum(),1))
    from PIL import ImageDraw
    big=X in GEOM
    for (by0,by1,bx0,bx1) in (BOXES if X in GEOM else []):
        near=rm[max(0,by0-8):by1+8,max(0,bx0-8):bx1+8]
        if not near.any(): continue
        Wd,Hd=bx1-bx0,by1-by0
        mid=a[by0:by1,bx0+Wd//4:bx1-Wd//4];rowc=np.median(mid,1);rs=rowc.max(1)-rowc.min(1)
        col=rowc[:,0]>0  # placeholder
        st=a[max(0,by0-4):by0,bx0+15:bx1-15].reshape(-1,3);st=st[(st.max(1)-st.min(1))>60]
        if len(st)<10: continue
        bc=np.median(st,0)
        # thickness of top border at the middle column
        cx=(bx0+bx1)//2;t=0
        while by0-1-t>=0 and (a[by0-1-t,cx].max()-a[by0-1-t,cx].min())>40 and t<6: t+=1
        t=max(t,2)
        colored=rs>20
        if colored.any() and not colored.all():
            sp=int(np.argmax(~colored)) if colored[0] else int(np.argmax(colored))
            top_c=np.median(rowc[:max(sp,1)],0);bot_c=np.median(rowc[sp:],0);first_col=colored[0]
        else:
            sp=Hd;top_c=bot_c=np.median(rowc,0);first_col=True
        SS=4;pad=t+2
        X0,Y0,X1,Y1=bx0-pad,by0-pad,bx1+pad,by1+pad
        X0c,Y0c=max(0,X0),max(0,Y0);X1c,Y1c=min(w,X1),min(h,Y1)
        cw,ch=(X1c-X0c)*SS,(Y1c-Y0c)*SS
        im=I.fromarray(out[Y0c:Y1c,X0c:X1c].astype(np.uint8)).resize((cw,ch),I.NEAREST)
        msk=I.new('L',(cw,ch),0);dr=ImageDraw.Draw(im);dm=ImageDraw.Draw(msk)
        ox,oy=(X0c-X0)*SS,(Y0c-Y0)*SS
        R_=(10 if big else 12)*SS
        box=[(bx0-t-X0)*SS-ox,(by0-t-Y0)*SS-oy,(bx1+t-X0)*SS-ox-1,(by1+t-Y0)*SS-oy-1]
        lay=I.new('RGB',(cw,ch));dl=ImageDraw.Draw(lay)
        dl.rectangle([0,0,cw,ch],fill=tuple(int(v) for v in bc))
        inner=[box[0]+t*SS,box[1]+t*SS,box[2]-t*SS,box[3]-t*SS]
        im2=I.new('RGB',(cw,ch),tuple(int(v) for v in bot_c));d2=ImageDraw.Draw(im2)
        d2.rectangle([0,0,cw,(by0+sp-Y0)*SS-oy],fill=tuple(int(v) for v in top_c))
        mi=I.new('L',(cw,ch),0);ImageDraw.Draw(mi).rounded_rectangle(inner,radius=max(R_-t*SS,2),fill=255)
        dm.rounded_rectangle(box,radius=R_,fill=255)
        lay.paste(im2,(0,0),mi)
        im.paste(lay,(0,0),msk)
        out[Y0c:Y1c,X0c:X1c]=np.asarray(im.resize((X1c-X0c,Y1c-Y0c),I.LANCZOS)).astype(float)
    out=np.clip(out,0,255).astype(np.uint8)
    return out,geo,rm
if __name__=='__main__':
    d=fitz.open(sys.argv[1]);xs=set()
    for p in d:
        for im in p.get_images(full=True):
            if (im[2],im[3]) in ((1200,800),(1774,887)): xs.add(im[0])
    for X in sorted(xs):
        if X in (84,): continue
        pm=fitz.Pixmap(d,X);a=np.frombuffer(pm.samples,dtype=np.uint8).reshape(pm.h,pm.w,pm.n)[...,:3].astype(float)
        if pm.w==1774 and X not in GEOM: print('skip panel',X);continue
        out,info,rm=fix(a,X);import caps,sides;out=sides.fix_sides(out,a,rm,GEOM.get(X,SINGLE),X,panel=X in GEOM);out,lg=caps.fixcaps(out,X,GEOM.get(X,SINGLE));print(X,int(rm.sum()),[l for l in lg if l[2]=='fixed'])
        I.fromarray(out).save(S+f'{X}.png')
        if len(sys.argv)>2:
            buf=io.BytesIO();I.fromarray(out).save(buf,'JPEG',quality=92)
            d.update_stream(X,buf.getvalue(),compress=0)
            d.xref_set_key(X,'Filter','/DCTDecode');d.xref_set_key(X,'DecodeParms','null')
    if len(sys.argv)>2: d.save(sys.argv[2],garbage=3,deflate=True)
