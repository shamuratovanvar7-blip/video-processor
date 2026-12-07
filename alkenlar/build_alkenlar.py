"""Alkenlar PDF: recolored original + definition block on page 52 (no separate intro page).
Inputs: recolored original (/tmp/.../out.pdf from recolor_frames.py), defblock.pdf. Output: final PDF."""
import pikepdf,sys
from pikepdf import Operator
SRC,DEF,DST=sys.argv[1:4]
S=0.91; CX=297.64; TOP=776.0; SPLIT=678.0; H=65.0
base=pikepdf.open(SRC); d=pikepdf.open(DEF)
pg=base.pages[0]
form=base.copy_foreign(pikepdf.Page(d.pages[0]).as_form_xobject())
form['/BBox']=pikepdf.Array([48,706,500,774.2])
pg.Resources.XObject[pikepdf.Name('/DefBlk')]=form
ops=list(pikepdf.parse_content_stream(pg))
head,rest=ops[:6],ops[6:]
groups=[];cur=[];depth=0
for a,o in rest:
    op=str(o)
    if op=='q': depth+=1
    cur.append((a,o))
    if op=='Q':
        depth-=1
        if depth==0: groups.append(cur);cur=[]
if cur: groups.append(cur)
low=lambda g:any(str(o)=='Tm' and float(a[5])<76.39 for a,o in g)
stay=[g for g in groups if low(g)]; body=[x for g in groups if not low(g) for x in g]
fy=lambda y:S*y+(1-S)*TOP
a_bot=fy(SPLIT)
blk_top=a_bot-5; blk_bot=blk_top-H
b_top=blk_bot-5.5; D=a_bot-b_top
bx=CX-S*(CX-50.4)
Q=Operator('Q');q=Operator('q')
def clip(y0,y1): return [([],q),([0,y0,595.28,y1-y0],Operator('re')),([],Operator('W')),([],Operator('n'))]
def cm(dy): return [([S,0,0,S,(1-S)*CX,(1-S)*TOP-dy],Operator('cm'))]
new=head
new+=clip(a_bot-0.2,TOP+1)+cm(0)+body+[([],Q)]
new+=[([],q),([1,0,0,1,bx-49.5,blk_top-772.5],Operator('cm')),([pikepdf.Name('/DefBlk')],Operator('Do')),([],Q)]
new+=clip(60,b_top)+cm(D)+body+[([],Q)]
cover=[([],q),([1,1,1],Operator('rg')),([8,80,60,48],Operator('re')),([],Operator('f')),([],Q)]
new+=cover+[x for g in stay for x in g]
pg.Contents=base.make_stream(pikepdf.unparse_content_stream(new))
base.save(DST); print('ok',len(base.pages),'pages; D=%.1f block_bottom=%.1f'%(D,blk_bot))
