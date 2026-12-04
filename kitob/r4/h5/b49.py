import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
d=fitz.open("r4/h5/out11.pdf")
NAVY=(0x1b/255,0x25/255,0x60/255);PUR=(0x8b/255,0x1f/255,0xa9/255);BLK=(0,0,0)
RED=(0.84,0.22,0.18);TEAL=(0.05,0.53,0.49);CY=(0,.8,1)
def W(p,r,c=(1,1,1)): p.draw_rect(R(r),color=None,fill=c)
def wrap(cv,x0,y,width,toks,size,lead):
    # toks: list of (text,color); words split on spaces
    words=[]
    for t,c in toks:
        parts=t.split(' ')
        for k,w in enumerate(parts):
            if k>0: words.append((' ',c))
            if w: words.append((w,c))
    line=[];lw=0;lines=[]
    for w,c in words:
        ww=cv.width([(w,'n')],size)
        if w==' ':
            if line: line.append((w,c));lw+=ww
            continue
        if lw+ww>width and line:
            while line and line[-1][0]==' ': lw-=cv.width([(' ','n')],size);line.pop()
            lines.append(line);line=[];lw=0
        line.append((w,c));lw+=ww
    if line: lines.append(line)
    for ln in lines:
        x=x0
        for w,c in ln: x=cv.text(x,y,[(w,'n')],size,c)
        y+=lead
    return y
def deg(p,bb):
    x0,y0,x1,y1=bb;h=y1-y0
    tw=fitz.TextWriter(p.rect,color=NAVY);tw.append((x1+0.1,y0+h*0.78),'°',font=rs.STIX,fontsize=h*0.8);tw.write_text(p)
# forced degree marks on small exponents
deg(d[359-315],(107.3,606.1,110.7,617.1));deg(d[360-315],(121.5,295.4,124.9,306.4));deg(d[360-315],(187.6,295.4,191.1,306.4))
# ---------- 349: k and a,b notes
p=d[349-315];W(p,(275,680,526,757.5));cv=rs.Canvas(p);S=10.2;L=12.2;y=690.5
def ln(lbl,txt):
    global y
    x=cv.text(276.2,y,[(lbl,'n')],S,PUR) if lbl else 276.2+cv.width([('k','n')],S)
    cv.text(x,y,[(txt,'n')],S,BLK);y+=L
ln('v',' reaksiya tezligi, mol/(l·s)')
ln('k',' tezlik konstantasi: C ga bog‘liq emas,')
ln(None,' lekin temperatura va katalizatorga bog‘liq')
ln('[A], [B]',' konsentratsiya, mol/l')
ln('a, b',' tenglamadagi koeffitsiyentlar (oddiy,')
ln(None,' bir bosqichli reaksiyalar uchun)')
cv.flush()
# ---------- 351: why n^(a+b)
p=d[351-315];box=R(54,294,290,372)
sh=p.new_shape();sh.draw_rect(box,radius=0.06);sh.finish(color=CY,fill=(0.90,0.97,0.97),width=.75,dashes="[2.25 1.8] 0");sh.commit()
cv=rs.Canvas(p);S=10
x=cv.text(62,309,[('Nega n','n')],S,PUR,True);x=cv.text(x,309,[('a + b','sup')],S,PUR,True);cv.text(x,309,[('?','n')],S,PUR,True)
y=wrap(cv,62,323,222,[('Bosim n marta oshsa, har bir gazning konsentratsiyasi ham n marta ortadi:',NAVY)],S,12.5)
x=62;y+=2
for t,st in [('v','n'),('2','sub'),(' = k·(n[A])','n'),('a','sup'),('·(n[B])','n'),('b','sup'),(' = n','n'),('a + b','sup'),('·v','n'),('1','sub')]:
    x=cv.text(x,y,[(t,st)],S+0.5,NAVY)
cv.flush()
# ---------- 355: heading, illustration, yellow box
p=d[355-315]
W(p,(58,77.5,523,102.8),(0.7098,0.9176,0.9020))
cv=rs.Canvas(p);t='Katalizator — tunnel o‘xshatishi va aktivlangan kompleks';w=cv.width([(t,'n')],16)
cv.text(290.6-w/2,93.8,[(t,'n')],16,BLK);cv.flush()
W(p,(40,108,541,512))
F=R(42.8,118,538.5,366)
sh=p.new_shape();sh.draw_rect(F,radius=0.03);sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0",fill=(0.97,0.995,1.0));sh.commit()
YG=318;YP=334
# sky / ground
sh=p.new_shape();sh.draw_rect(R(43.5,YG,537.8,365.3));sh.finish(color=None,fill=(0.93,0.88,0.78));sh.commit()
# mountain
PK=P(300,150);L0=P(150,YG);R0=P(452,YG)
sh=p.new_shape()
sh.draw_polyline([L0,P(205,250),P(255,190),PK,P(345,195),P(395,255),R0])
sh.finish(color=(0.25,0.50,0.32),fill=(0.72,0.86,0.70),width=1.2,closePath=True);sh.commit()
sh=p.new_shape();sh.draw_polyline([P(268,176),PK,P(330,180),P(318,186),P(300,180),P(285,188)]);sh.finish(color=None,fill=(1,1,1),closePath=True);sh.commit()
# tunnel
TY=262
def slx(y,a,b): return a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)
xl=slx(TY,L0,P(205,250)) if TY>250 else slx(TY,P(205,250),P(255,190))
xr=slx(TY,P(395,255),R0) if TY>255 else slx(TY,P(345,195),P(395,255))
sh=p.new_shape();sh.draw_rect(R(xl,TY-9,xr,TY+9));sh.finish(color=(0.45,0.40,0.34),fill=(0.62,0.57,0.50),width=.8,dashes='[3 2] 0');sh.commit()
for xx in (xl,xr):
    sh=p.new_shape();sh.draw_oval(R(xx-7,TY-13,xx+7,TY+13));sh.finish(color=(0.30,0.26,0.22),fill=(0.25,0.22,0.20),width=1);sh.commit()
# products plateau lower
sh=p.new_shape();sh.draw_rect(R(452,YG,537.8,YP));sh.finish(color=None,fill=(0.97,0.995,1.0));sh.commit()
sh=p.new_shape();sh.draw_line(P(452,YG),P(452,YP));sh.draw_line(P(452,YP),P(537.8,YP));sh.finish(color=(0.55,0.45,0.32),width=1);sh.commit()
sh=p.new_shape();sh.draw_rect(R(452,YP,537.8,365.3));sh.finish(color=None,fill=(0.93,0.88,0.78));sh.commit()
sh=p.new_shape();sh.draw_line(P(43.5,YG),P(452,YG));sh.finish(color=(0.55,0.45,0.32),width=1);sh.commit()
def arrowhead(p,a,b,c,s=6):
    import math
    ang=math.atan2(b.y-a.y,b.x-a.x)
    q1=P(b.x-s*math.cos(ang-0.45),b.y-s*math.sin(ang-0.45));q2=P(b.x-s*math.cos(ang+0.45),b.y-s*math.sin(ang+0.45))
    sh=p.new_shape();sh.draw_polyline([q1,b,q2]);sh.finish(color=None,fill=c,closePath=True);sh.commit()
# red path over the pass
rp=[P(115,YG-4),L0+(0,-4),P(205,246),P(255,186),P(300,145),P(345,191),P(395,251),P(452,YG-4),P(470,YP-4),P(505,YP-4)]
sh=p.new_shape();sh.draw_polyline(rp);sh.finish(color=RED,width=2.2,dashes="[5 3] 0",lineJoin=1,closePath=False);sh.commit()
arrowhead(p,P(255,186),P(282,162),RED);arrowhead(p,P(470,YP-4),P(512,YP-4),RED)
# teal path through tunnel
tp=[P(115,YG-9),P(150,YG-9),P(xl-2,TY+4),P(xr+2,TY+4),P(452,YG-9),P(470,YP-9),P(505,YP-9)]
sh=p.new_shape();sh.draw_polyline(tp);sh.finish(color=TEAL,width=2.4,lineJoin=1,closePath=False);sh.commit()
arrowhead(p,P(150,YG-9),P(xl-6,TY+9),TEAL);arrowhead(p,P(470,YP-9),P(512,YP-9),TEAL)
# energy scale
for yy,c in ((145,RED),(TY+4,TEAL)):
    sh=p.new_shape();sh.draw_line(P(70,yy),P(296 if c==RED else xl,yy));sh.finish(color=c,width=.6,dashes="[1.5 2] 0");sh.commit()
sh=p.new_shape();sh.draw_line(P(70,YG-1),P(70,149));sh.finish(color=RED,width=1.3);sh.commit();arrowhead(p,P(70,YG),P(70,145),RED,5)
sh=p.new_shape();sh.draw_line(P(92,YG-1),P(92,TY+8));sh.finish(color=TEAL,width=1.3);sh.commit();arrowhead(p,P(92,YG),P(92,TY+4),TEAL,5)
cv=rs.Canvas(p)
x=cv.text(74,205,[('E','n')],12,RED);cv.text(x,205,[('a','sub')],12,RED)
x=cv.text(96,295,[('E','n')],12,TEAL);x=cv.text(x,295,[('a','sub')],12,TEAL);cv.text(x,295,[('′','n')],12,TEAL)
cv.text(52,352,[('Reagentlar','n')],11,NAVY,True)
cv.text(458,355,[('Mahsulotlar','n')],11,NAVY,True)
# legend
lx,ly=356,140
sh=p.new_shape();sh.draw_rect(R(lx-6,ly-8,532,ly+52),radius=0.08);sh.finish(color=(0.8,0.8,0.8),fill=(1,1,1),width=.6);sh.commit()
sh=p.new_shape();sh.draw_line(P(lx,ly+4),P(lx+18,ly+4));sh.finish(color=RED,width=2.2,dashes="[4 2] 0");sh.commit()
cv.text(lx+23,ly+8,[('Katalizatorsiz:','n')],10,RED,True)
cv.text(lx+23,ly+20,[('baland dovondan oshish','n')],9.5,NAVY)
sh=p.new_shape();sh.draw_line(P(lx,ly+32),P(lx+18,ly+32));sh.finish(color=TEAL,width=2.4);sh.commit()
cv.text(lx+23,ly+36,[('Katalizator bilan:','n')],10,TEAL,True)
cv.text(lx+23,ly+48,[('past tunnel orqali o‘tish','n')],9.5,NAVY)

t1='Ikkala yo‘l ham bir joydan boshlanib, bir joyda tugaydi: katalizator to‘siqni pasaytiradi (E';
cv.flush()
# caption strip
cv=rs.Canvas(p);cap1='Ikkala yo‘l bir joydan boshlanib, bir joyda tugaydi — reagentlar va mahsulotlar o‘zgarmaydi.'
cap2='Katalizator faqat energiya to‘sig‘ini pasaytiradi: E'
w1=cv.width([(cap1,'n')],9.8)

cv.flush()
# ---------- yellow box with paragraph + diagram
B=R(42.7,376,538.5,497)
sh=p.new_shape();sh.draw_rect(B,radius=0.05);sh.finish(color=None,fill=(1,1,0.4));sh.commit()
cv=rs.Canvas(p);S=10.4
x=cv.text(52.5,391,[(cap1,'n')],9.6,NAVY)
toks=[('Aktivlangan kompleks',PUR),(' — reaksiya vaqtida eski bog‘lar hali to‘liq uzilmagan, yangilari hali to‘liq hosil bo‘lmagan oraliq holat. Unga yetib borish uchun zarur energiya — ',BLK),('aktivlanish energiyasi',PUR),(' (E',BLK)]
y=wrap(cv,52.5,408,282,toks+[('ₐ). Katalizator Eₐ ni pasaytiradi; u to‘g‘ri va teskari reaksiyani bir xil tezlashtiradi, shuning uchun ',BLK),('kimyoviy muvozanatni siljitmaydi',PUR),(' va mahsulot miqdorini o‘zgartirmaydi.',BLK)],S,13.2)
print('para end',y)
cv.flush()
# diagram
def atom(p,c,l):
    sh=p.new_shape();sh.draw_circle(c,7.5);sh.finish(color=NAVY,fill=(1,1,1),width=.9);sh.commit()
    cv=rs.Canvas(p);w=cv.width([(l,'n')],9.5,True);cv.text(c.x-w/2,c.y+3.3,[(l,'n')],9.5,NAVY,True);cv.flush()
def bond(p,a,b,dot=False):
    sh=p.new_shape();sh.draw_line(a,b);sh.finish(color=NAVY,width=1.4 if not dot else 1.1,dashes="[1.2 1.8] 0" if dot else None);sh.commit()
Y1,Y2=420,452
def stage(x,kind):
    A,Bp,C,D=P(x,Y1),P(x+30,Y1),P(x,Y2),P(x+30,Y2)
    if kind==0: bond(p,A,Bp);bond(p,C,D)
    if kind==1:
        for a,b in ((A,Bp),(C,D),(A,C),(Bp,D)): bond(p,a,b,True)
    if kind==2: bond(p,A,C);bond(p,Bp,D)
    for c,l in ((A,'A'),(Bp,'B'),(C,'C'),(D,'D')): atom(p,c,l)
xs=[352,424,496]
for k,x in enumerate(xs): stage(x,k)
for xa in (392,464):
    sh=p.new_shape();sh.draw_line(P(xa,436),P(xa+18,436));sh.finish(color=(0.95,0.55,0.12),width=1.4);sh.commit();arrowhead(p,P(xa,436),P(xa+21,436),(0.95,0.55,0.12),5)
# brackets around complex
sh=p.new_shape()
for xb,s in ((413,1),(465,-1)):
    sh.draw_polyline([P(xb+4*s,410),P(xb,410),P(xb,462),P(xb+4*s,462)])
sh.finish(color=NAVY,width=.9,closePath=False);sh.commit()
cv=rs.Canvas(p);cv.text(467,412,[('‡','n')],10,NAVY)
for x,t in ((367,'eski bog‘lar'),(439,'aktivlangan'),(511,'yangi bog‘lar')):
    w=cv.width([(t,'n')],8.6);cv.text(x-w/2,474,[(t,'n')],8.6,NAVY)
w=cv.width([('kompleks','n')],8.6);cv.text(439-w/2,484,[('kompleks','n')],8.6,NAVY)
cv.flush()
d.save("r4/h5/out12.pdf",garbage=4,clean=True,deflate=True)
