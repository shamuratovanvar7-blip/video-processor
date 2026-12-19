# Kitob boshiga titul, 2-bet, so'zboshi va mundarija qo'shadi.
import fitz, json, sys, math
FD='/usr/local/lib/python3.13/dist-packages/matplotlib/mpl-data/fonts/ttf/'
FN={'r':FD+'STIXGeneral.ttf','b':FD+'STIXGeneralBol.ttf','i':FD+'STIXGeneralItalic.ttf','bi':FD+'STIXGeneralBolIta.ttf'}
FO={k:fitz.Font(fontfile=v) for k,v in FN.items()}
W,H=594.96,841.92
TEAL=(0.0745,0.7333,0.6863); LT=(0.71,0.918,0.902); NAVY=(0x14/255,0x20/255,0x6a/255)
TITLE=(0x2e/255,0x2a/255,0x7a/255); BLACK=(0,0,0); WHITE=(1,1,1); YEL=(1,1,0.4); MARN=(0x7B/255,0x0D/255,0x2A/255)

def tw(t,f,s): return FO[f].text_length(t,fontsize=s)
def txt(p,x,y,t,f='r',s=12,c=BLACK):
    p.insert_text((x,y),t,fontname='F'+f,fontfile=FN[f],fontsize=s,color=c)
def ctxt(p,y,t,f='r',s=12,c=BLACK,cx=W/2): txt(p,cx-tw(t,f,s)/2,y,t,f,s,c)
def rtxt(p,xr,y,t,f='r',s=12,c=BLACK): txt(p,xr-tw(t,f,s),y,t,f,s,c)
def wrap(t,f,s,w):
    L=[];cur=''
    for wd in t.split():
        n=(cur+' '+wd).strip()
        if tw(n,f,s)<=w: cur=n
        else: L.append(cur);cur=wd
    if cur:L.append(cur)
    return L
def para(p,x,y,w,t,f='r',s=12,c=BLACK,lh=1.35,align='j',indent=0):
    lines=wrap(t,f,s,w-indent) if indent==0 else None
    if indent:
        words=t.split();lines=[];cur='';first=True
        for wd in words:
            ww=w-(indent if not lines else 0);n=(cur+' '+wd).strip()
            if tw(n,f,s)<=ww: cur=n
            else: lines.append(cur);cur=wd
        if cur:lines.append(cur)
    for k,l in enumerate(lines):
        xo=x+(indent if k==0 else 0);ww=w-(indent if k==0 else 0)
        if align=='c': ctxt(p,y,l,f,s,c,cx=x+w/2)
        elif align=='j' and k<len(lines)-1 and ' ' in l:
            ws=l.split();gap=(ww-sum(tw(a,f,s) for a in ws))/(len(ws)-1);xx=xo
            for a in ws: txt(p,xx,y,a,f,s,c);xx+=tw(a,f,s)+gap
        else: txt(p,xo,y,l,f,s,c)
        y+=s*lh
    return y
def rrect(p,r,fill=None,col=None,rad=0.25,w=1,dash=None):
    p.draw_rect(r,color=col,fill=fill,radius=rad,width=w,dashes=dash)
def header(p):
    p.draw_rect(fitz.Rect(0,24.75,W,45),fill=TEAL,color=None)
    txt(p,52,39,'N E O K I M Y O','r',11.5,WHITE)
    p.draw_rect(fitz.Rect(0,790,W,812),fill=TEAL,color=None)
    ctxt(p,805,'S H A M U R A T O V   A N V A R   •   U M U M I Y   K I M Y O','r',10,WHITE)
def boxhead(p,y0,t):
    r=fitz.Rect(57,y0,W-57,y0+58);rrect(p,r,fill=LT,rad=0.3)
    ctxt(p,y0+38,t,'r',28,BLACK)
    return y0+58

def art(p,cx,cy,R):
    # markazdagi bezak: och doira, benzol halqasi, atom orbitalari
    p.draw_circle((cx,cy),R,fill=(0.88,0.96,0.95),color=None)
    # benzol
    bx,by,br=cx-R*0.38,cy-R*0.05,R*0.32
    pts=[fitz.Point(bx+br*math.cos(math.radians(90+60*k)),by+br*math.sin(math.radians(90+60*k))) for k in range(6)]
    for k in range(6): p.draw_line(pts[k],pts[(k+1)%6],color=NAVY,width=2.2)
    p.draw_circle((bx,by),br*0.55,color=TEAL,width=1.8)
    for k in range(6):
        q=pts[k];o=fitz.Point(bx+(br+R*0.16)*math.cos(math.radians(90+60*k)),by+(br+R*0.16)*math.sin(math.radians(90+60*k)))
        p.draw_line(q,o,color=NAVY,width=1.6);p.draw_circle(o,R*0.045,fill=[TEAL,MARN,(0.87,0.52,0.18)][k%3],color=None)
    # atom
    ax,ay,ar=cx+R*0.42,cy+R*0.12,R*0.36
    for ang in (0,60,120):
        sh=p.new_shape();m=fitz.Matrix(ang)
        n=72;P=[fitz.Point(ar*math.cos(2*math.pi*t/n),ar*0.36*math.sin(2*math.pi*t/n))*m+(ax,ay) for t in range(n+1)]
        sh.draw_polyline(P);sh.finish(color=TEAL,width=1.6,closePath=True);sh.commit()
    p.draw_circle((ax,ay),R*0.07,fill=MARN,color=None)
    for ang,t0 in ((0,0.2),(60,2.4),(120,4.3)):
        e=fitz.Point(ar*math.cos(t0),ar*0.36*math.sin(t0))*fitz.Matrix(ang)+(ax,ay);p.draw_circle(e,R*0.035,fill=NAVY,color=None)

def titul(doc,cfg):
    p=doc.new_page(width=W,height=H)
    p.draw_rect(fitz.Rect(0,0,W,14),fill=TEAL,color=None);p.draw_rect(fitz.Rect(0,H-14,W,H),fill=TEAL,color=None)
    ctxt(p,100,'ANVAR SHAMURATOV','b',16,NAVY)
    ctxt(p,250,'UMUMIY KIMYO','b',54,TITLE)
    r=fitz.Rect(W/2-70,272,W/2+70,302);rrect(p,r,fill=YEL,col=(0,0.8,1),rad=0.5,w=0.8)
    ctxt(p,293,cfg['kitob'],'b',17,NAVY)
    ctxt(p,335,'Uslubiy qo‘llanma','i',15,BLACK)
    art(p,W/2,520,135)
    ctxt(p,770,'Toshkent – 2027','r',15,BLACK)

def ikkinchi(doc,cfg,npages):
    p=doc.new_page(width=W,height=H)
    x=70;y=80
    for l in ('UO‘K 54(072)','KBK 24.1','Sh 26'): txt(p,x,y,l,'r',12);y+=15
    y+=18;txt(p,x,y,'Shamuratov, A.','b',12);y+=15
    a='Umumiy kimyo. '+cfg['kitob']
    t2=' [Matn]: uslubiy qo‘llanma / A. Shamuratov. – Toshkent: muallif nashri, 2027. – %d b.'%npages
    txt(p,x,y,a,'b',12);xx=x+tw(a,'b',12)+3
    ws=t2.split();cur=''
    while ws and tw((cur+' '+ws[0]).strip(),'r',12)<=W-70-xx: cur=(cur+' '+ws.pop(0)).strip()
    txt(p,xx,y,cur,'r',12);y+=15
    if ws: y=para(p,x,y,W-140,' '.join(ws),'r',12,lh=1.25,align='l')
    y+=30
    y=para(p,x,y,W-140,cfg['annot'],'i',12,lh=1.4,indent=28)
    y=para(p,x,y,W-140,'Uslubiy qo‘llanma oliy ta’lim tashkilotlariga kirish uchun abituriyentlarga, akademik litsey va maktab o‘quvchilariga, qolaversa, o‘qituvchilarga mo‘ljallangan.','i',12,lh=1.4,indent=28)
    y=max(y+80,470)
    para(p,x+10,y,W-160,'Ushbu kitob uchun barcha huquqlar A. Shamuratovga tegishli bo‘lib, uning ruxsatisiz kitobni turli shakl va ko‘rinishda chop etish, elektron va audio shaklda tarqatish man etiladi va O‘zbekiston Respublikasi qonunlariga muvofiq tartibda javobgarlikka tortiladi.','i',12,lh=1.4,align='c')
    rtxt(p,W-70,760,'© A. Shamuratov, 2027','r',13)

def sozboshi(doc,cfg):
    p=doc.new_page(width=W,height=H);header(p)
    y=boxhead(p,74,'So‘zboshi')+40
    for t in cfg['soz']: y=para(p,62,y,W-124,t,'r',12.5,lh=1.45,indent=24)+8
    rtxt(p,W-62,y+20,'Muallif','bi',12.5)

def mundarija(doc,cfg):
    items=cfg['toc'];k=0;first=True
    while k<len(items):
        p=doc.new_page(width=W,height=H);header(p)
        y=(boxhead(p,74,'Mundarija')+32) if first else 78
        first=False
        while k<len(items):
            typ,key,title,num=items[k]
            if typ=='bob':
                if y+40>775: break
                y+=6;r=fitz.Rect(57,y-14,W-57,y+8);rrect(p,r,fill=LT,rad=0.35)
                t='%s-bob. %s'%(key,title);txt(p,68,y+1,t,'b',12.5,NAVY);rtxt(p,W-68,y+1,str(num),'b',12.5,NAVY);y+=24
            else:
                if y+16>780: break
                lab='%s-§'%key;txt(p,78,y,lab,'r',11.5,TEAL);x=78+42
                n=str(num);xr=W-68;maxw=xr-x-tw(n,'r',11.5)-20
                tt=title
                while tw(tt,'r',11.5)>maxw: tt=tt[:-2]
                if tt!=title: tt=tt.rstrip(' ,')+'…'
                if 'ₛ' in tt:
                    h,t_=tt.split('ₛ');txt(p,x,y,h,'r',11.5);x2=x+tw(h,'r',11.5);txt(p,x2,y+2.5,'s','r',8);txt(p,x2+tw('s','r',8),y,t_,'r',11.5);xe=x2+tw('s','r',8)+tw(t_,'r',11.5)+4
                else: txt(p,x,y,tt,'r',11.5);xe=x+tw(tt,'r',11.5)+4;xs=xr-tw(n,'r',11.5)-4
                dw=tw('.','r',11.5)+1.6;d=xe
                while d+dw<xs: txt(p,d,y,'.','r',11.5,(0.55,0.55,0.55));d+=dw
                rtxt(p,xr,y,n,'r',11.5);y+=16
            k+=1

def build(src,dst,cfg):
    book=fitz.open(src)
    def make(n):
        f=fitz.open();titul(f,cfg);ikkinchi(f,cfg,n);sozboshi(f,cfg);mundarija(f,cfg)
        if len(f)%2: f.new_page(width=W,height=H)
        import renum
        for i in range(1,len(f)):
            pg=f[i]; odd=(i+1)%2==1
            if i>=2: renum.header(pg,odd,'','')
            renum.footer(pg,odd,i+1)
        return f
    f=make(0);f=make(len(f)+len(book))
    f.subset_fonts()
    f.save(dst.replace('.pdf','_old.pdf'),garbage=4,deflate=True)
    book.insert_pdf(f,start_at=0)
    book.save(dst,garbage=3,deflate=True)
    print(dst,len(book),'oldi:',len(f))

if __name__=='__main__':
    cfg=json.load(open(sys.argv[3]));build(sys.argv[1],sys.argv[2],cfg)
