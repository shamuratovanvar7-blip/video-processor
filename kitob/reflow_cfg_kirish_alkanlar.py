CHAPTERS=[(1,15),(16,40)]
SAVED={}
def prepare(ch, blocks, all_):
    a,b=ch
    if a==1:
        SAVED['formulas']=[x for x in blocks if x.pno==14 and x.y0>250][0]
        blocks=[x for x in blocks if not (x.pno==0 and 125<x.y0<145)]      # 1-bet kichik sarlavha
        blocks=[x for x in blocks if x.pno!=14]                          # 15-bet: 19-band + umumiy formulalar
    if a==16:
        f=SAVED['formulas']; f.gap=10.0
        blocks=blocks[:1]+[f]+blocks[1:]
    return blocks
