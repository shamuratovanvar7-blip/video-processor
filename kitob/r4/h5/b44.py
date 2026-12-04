import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,"/home/user/video-processor/kitob/tools")
import fitz,reaction_style as rs
R=fitz.Rect;P=fitz.Point
d=fitz.open("r4/h5/out6.pdf");SRC=fitz.open("r4/h5/out6.pdf")
CY=(0,.8,1)
def W(p,x0,y0,x1,y1,c=(1,1,1)): p.draw_rect(R(x0,y0,x1,y1),color=None,fill=c)
def mv(p,spi,y0,y1,ny,dx=0,x0=30,x1=565): p.show_pdf_page(R(x0+dx,ny,x1+dx,ny+(y1-y0)),SRC,spi,clip=R(x0,y0,x1,y1))
def frame(p,r,sides="tblr"):
    sh=p.new_shape()
    if sides=="tblr": sh.draw_rect(r,radius=0.02)
    else:
        if "t" in sides: sh.draw_line(r.tl,r.tr)
        if "b" in sides: sh.draw_line(r.bl,r.br)
        if "l" in sides: sh.draw_line(r.tl,r.bl)
        if "r" in sides: sh.draw_line(r.tr,r.br)
    sh.finish(color=CY,width=.75,dashes="[2.25 1.8] 0");sh.commit()
def num(p,cx,cy,n):
    sh=p.new_shape();sh.draw_circle(P(cx,cy),11.2);sh.finish(color=None,fill=(0.5,0,0.125));sh.commit()
    cv=rs.Canvas(p);w=cv.width([(str(n),'n')],11,True);cv.text(cx-w/2,cy+3.9,[(str(n),'n')],11,(1,1,1),True);cv.flush()
# ---- 343 (idx 28): keep card 7 top grid, drop grid 2 + caption + card 8; add Xossalari card
p=d[28];W(p,30,352,565,790)
for rr in ((53,128,62,360),(548,128,557,360)): W(p,*rr)
frame(p,R(57.4,128.6,552.4,360))
DY=372-74.6
mv(p,29,72,231,72+DY,dx=14.3,x0=30,x1=550)
num(p,78.0,102.75+DY,8)
# ---- 344 (idx 29): heading, card 10->9, card 11->10 (+panels from 345)
p=d[29];W(p,30,62,565,790)
mv(p,29,238,292,73)                       # heading+subtitle 242..290 -> 77..
D10=133-300.4;mv(p,29,298,666,298+D10);num(p,63.75,328.5+D10,9)
T=505.0;D11=T-675.4
mv(p,29,677,762,677+D11,x0=44,x1=537)        # card 11 title+intro
num(p,63.75,703.5+D11,10)
Y2=677+D11+85                              # where panels go
mv(p,30,104,272,Y2,dx=-14.3,x0=60,x1=550)
B11=Y2+(272-104)+6;frame(p,R(43.1,T,538.1,B11))
print("344 card10 bottom",B11)
# ---- 345 (idx 30): rest of card 11 continuation + card 12->11
p=d[30];W(p,30,62,565,790)
C0=266;mv(p,30,C0,492,75,x0=60,x1=550)
E=75+(494.6-C0);frame(p,R(57.4,72.6,552.4,E))
D12=E+14-519.4;mv(p,30,517,782,517+D12);num(p,78.0,558.0+D12,11)
print("345 bottom",779.6+D12)
# ---- 346 (idx 31): heading + renumber
p=d[31];num(p,63.75,164.25,12);num(p,63.75,574.5,13)
sp=[s for b in SRC[31].get_text('rawdict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if 'taqqoslash' in ''.join(c['c'] for c in s['chars'])][0]
txt=''.join(c['c'] for c in sp['chars']);k=txt.index(' va ');xe=sp['chars'][k]['bbox'][0]
x0s=sp['chars'][0]['bbox'][0];w=xe-x0s;cx=290.6
W(p,110,74,470,106)
nx0=cx-w/2-22.3;nx1=cx+w/2+22.3
mv(p,31,75.0,105.0,75.0,dx=nx0-120.8,x0=120.0,x1=140.0)
mv(p,31,75.0,105.0,75.0,dx=nx1-459.8,x0=440.0,x1=460.6)
W(p,nx0+19.2,75.8,nx1-18.8,104.2,(0.7098,0.9176,0.9020))
mv(p,31,76,104,76,dx=cx-w/2-x0s,x0=x0s-1,x1=xe)
# ---- 347 (idx 32): drop the two stray cards
p=d[32];W(p,30,255,565,790)
# ---- 341 (idx 26): metal panel text overflow
p=d[26];p.add_redact_annot(R(463.5,394,600,440));p.apply_redactions(images=0,graphics=0,text=0)
p.add_redact_annot(R(463.5,394,600,440));p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE)
cv=rs.Canvas(p);C=(0x1b/255,0x25/255,0x60/255)
sps=[s for b in SRC[26].get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['bbox'][0]>464 and 393<s['bbox'][1]<430]
col=sps[0]['color'];C=((col>>16&255)/255,(col>>8&255)/255,(col&255)/255)
y=[s['origin'][1] for s in sps];print('orig',[round(v,1) for v in y],[s['text'] for s in sps])
y0=min(y);
cv.text(464.9,y0,[("“elektron gazi” —",'n')],9.6,C)
cv.text(464.9,y0+14.3,[("delokalizatsiya-",'n')],9.6,C)
xe=cv.text(464.9,y0+28.6,[("langan e",'n')],9.6,C);cv.text(xe,y0+28.6-4,[("−",'n')],7,C)
print('w',cv.width([("delokalizatsiya-",'n')],10.5))
cv.flush()
d.save("r4/h5/out7.pdf",garbage=4,clean=True,deflate=True)
