import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs,numpy as np
R=fitz.Rect
d=fitz.open("r4/h5/out4.pdf");v14=fitz.open("Kimyo_4-qism_yakuniy_v14.pdf")
d.delete_pages(17,20);d.insert_pdf(v14,from_page=17,to_page=20,start_at=17)
NAVY=np.array([27,37,96.]);WHITE=np.array([255,255,255.])
import os
PAL={
"A":({"H":((236,246,255),(80,150,235)),"C":((226,246,241),(22,140,125)),"N":((234,230,255),(110,85,215)),"O":((255,228,222),(230,90,75)),"P":((255,240,200),(225,155,25))},
     ((1.0,0.975,0.86),(0.90,0.66,0.20)),((0.94,0.90,1.0),(0.52,0.35,0.85))),
"B":({"H":((255,248,214),(214,170,40)),"C":((226,236,255),(60,110,205)),"N":((222,246,226),(50,150,85)),"O":((255,222,212),(200,50,35)),"P":((255,232,210),(225,120,40))},
     ((0.94,0.98,0.98),(0.18,0.62,0.60)),((1.0,0.92,0.84),(0.92,0.50,0.15))),
"D":({"H":((228,255,196),(137,254,5)),"C":((214,234,255),(30,144,255)),"N":((232,226,255),(120,80,210)),"O":((255,220,208),(253,60,6)),"P":((255,236,200),(225,150,20))},
     ((0.86,0.97,1.0),(0.008,0.80,0.996)),((1.0,0.90,0.86),(0.99,0.235,0.024))),
"C":({"H":((255,210,200),(215,60,45)),"C":((214,218,226),(70,76,92)),"N":((170,200,255),(40,80,200)),"O":((255,160,160),(185,30,30)),"P":((255,200,130),(200,110,10))},
     ((0.82,0.96,0.90),(0.10,0.55,0.40)),((0.88,0.82,1.0),(0.45,0.28,0.80))),
}
NEW,SIG,PI=PAL[os.environ.get("PALV","A")]
def remap(A,old,new):
    old=np.array(old,float);new=np.array(new,float);sh=A.shape;C=A.reshape(-1,3).astype(float)
    best=np.full(len(C),1e18);out=np.zeros_like(C)
    for i in range(len(old)):
        for j in range(i+1,len(old)):
            a,b=old[i],old[j];ab=b-a;den=(ab*ab).sum() or 1
            t=np.clip(((C-a)@ab)/den,0,1);P=a+t[:,None]*ab;dd=((C-P)**2).sum(1)
            m=dd<best;best[m]=dd[m];out[m]=new[i]+t[m,None]*(new[j]-new[i])
    return out.reshape(sh)
def dist(a,b): return float(np.sqrt(((np.array(a,float)-np.array(b,float))**2).sum()))
def scan(A,x,y,dx,dy,fill):
    """walk from (x,y) through fill, border; return (edge_pos, border_color)"""
    h,w,_=A.shape;bc=None;k=0;inb=False
    while 0<=x<w and 0<=y<h and k<400:
        c=A[y,x]
        if not inb:
            if dist(c,fill)>55: inb=True;bc=c.copy();bmax=c.copy()
        else:
            # track darkest border pixel
            if dist(c,WHITE)>dist(bmax,WHITE) and dist(c,NAVY)>45: bmax=c.copy()
            if dist(c,WHITE)<30 or (dist(c,NAVY)<40 and dist(bmax,NAVY)>60) or (dist(c,bmax)>70 and dist(c,fill)>55 and k>3 and dist(c,WHITE)>30 and dist(c,NAVY)<60):
                return (x,y),bmax
        x+=dx;y+=dy;k+=1
    return (x,y),(bmax if inb else fill)
def pscan(A,x,y,dx,dy,fill,maxk=110):
    h,w,_=A.shape;k=0;bs=None
    while 0<=x<w and 0<=y<h and k<maxk:
        c=A[y,x].astype(float)
        if bs is None:
            if dist(c,fill)>55: bs=c
        else:
            if dist(c,bs)>65: return (x,y)
        x+=dx;y+=dy;k+=1
    return (x,y)
for pi in range(17,21):
    p=d[pi];spans=[]
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            for s in l["spans"]: spans.append(s)
    imgs=p.get_image_info(xrefs=True);pills=[]
    for info in imgs:
        xr=info["xref"];bb=R(info["bbox"]);pix=fitz.Pixmap(d,xr)
        if pix.alpha or pix.n!=3: pix=fitz.Pixmap(fitz.csRGB,pix)
        W,H=pix.width,pix.height;A=np.frombuffer(pix.samples,np.uint8).reshape(H,W,3).copy()
        sx=W/bb.width;sy=H/bb.height
        P2I=lambda x,y:(int((x-bb.x0)*sx),int((y-bb.y0)*sy))
        # atoms
        for s in spans:
            t=s["text"].strip()
            if t in NEW and s["color"] in (0x1b2560,0) and s["size"]>6.5 and R(s["bbox"]) in bb:
                sb=R(s["bbox"]);cx,cy=P2I((sb.x0+sb.x1)/2,(sb.y0+sb.y1)/2)
                fill=A[cy,cx].astype(float)
                if dist(fill,WHITE)<8: continue
                ext=[];bcs=[]
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    (ex,ey),bc=scan(A,cx,cy,dx,dy,fill);ext.append((ex,ey));bcs.append(bc)
                x0=max(0,ext[1][0]-2);x1=min(W,ext[0][0]+3);y0=max(0,ext[3][1]-2);y1=min(H,ext[2][1]+3)
                bc=max(bcs,key=lambda c:dist(c,fill))
                reg=A[y0:y1,x0:x1].copy()
                nf,ns=NEW[t]
                newreg=np.clip(remap(reg,[WHITE,fill,bc,NAVY],[WHITE,nf,ns,ns]),0,255).astype(np.uint8)
                yy,xx=np.mgrid[y0:y1,x0:x1]
                if t=="H":
                    rr=(ext[0][0]-ext[1][0]+ext[2][1]-ext[3][1])/4+1.5
                    m=(xx-cx)**2+(yy-cy)**2<=rr*rr
                else: m=np.ones(reg.shape[:2],bool)
                reg[m]=newreg[m];A[y0:y1,x0:x1]=reg
        # pills: group label spans
        groups=[];
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines",[]):
                cur=[s for s in l["spans"] if s["text"].strip()]
                if not cur or not (R(l["bbox"]) in bb): continue
                txt="".join(s["text"] for s in cur)
                isS=all(s["color"]==0x0e877e for s in cur)
                isP=("π:" in txt) and cur[0]["color"]==0x8b1fa9
                if isS or isP: groups.append((cur,isP))
        for cur,isP in groups:
            gb=R(cur[0]["bbox"])
            for s in cur: gb|=R(s["bbox"])
            cx,cy=P2I((gb.x0+gb.x1)/2,(gb.y0+gb.y1)/2+0.6)
            # find fill sample left of text
            fx,_=P2I(gb.x0-1.0,0);fill=A[cy,fx].astype(float)
            rx=pscan(A,P2I(gb.x1+0.8,0)[0],cy,1,0,fill)[0];lx=pscan(A,fx,cy,-1,0,fill)[0]
            ty=pscan(A,cx,cy,0,-1,fill)[1];by=pscan(A,cx,cy,0,1,fill)[1]
            r=R(bb.x0+lx/sx,bb.y0+ty/sy,bb.x0+rx/sx,bb.y0+by/sy)
            pills.append((r,cur,isP))
        pix2=fitz.Pixmap(fitz.csRGB,W,H,A.tobytes(),False);p.replace_image(xr,pixmap=pix2)
    for r,cur,isP in pills:
        f,st=PI if isP else SIG
        rr=R(r.x0-0.9,r.y0-0.8,r.x1+1.0,r.y1+1.0)
        sh=p.new_shape();sh.draw_rect(rr,radius=0.42);sh.finish(color=st,fill=f,width=0.9);sh.commit()
    cv=rs.Canvas(p)
    for r,cur,isP in pills:
        x=cur[0]["origin"][0]
        for s in cur: x=cv.text(x,s["origin"][1],[(s["text"].strip() if s is not cur[0] else s["text"],'n')],s["size"],(0,0,0))+0.15
    cv.flush();print(pi+315,len(pills))
d.save(os.environ.get("OUTP","r4/h5/out5.pdf"),garbage=4,clean=True,deflate=True)
o=fitz.open(os.environ.get("OUTP","r4/h5/out5.pdf"));o[20].get_pixmap(dpi=200,clip=R(60,470,330,600)).save("r4/h5/z.png")
