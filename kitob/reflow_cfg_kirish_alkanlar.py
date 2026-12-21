import reflow2 as R
CHAPTERS=[(1,15),(16,40)]
SAVED={}
TOPADJ={(1,15):4.0}
TARGET={(1,15):13}   # 1-bob 13 betga sig'sa, ortiqcha 2 bet (14, 15) o'chiriladi (juft/toq tartib saqlanadi)
def prepare(ch, blocks, all_):
    a,b=ch
    if a==1:
        SAVED['formulas']=[x for x in blocks if x.pno==14 and x.y0>250][0]
        blocks=[x for x in blocks if not (x.pno==0 and 125<x.y0<145)]      # 1-bet kichik sarlavha
        blocks=[x for x in blocks if x.pno!=14]                          # 15-bet: 19-band + umumiy formulalar
        # 3-5-betlardagi gibridlanish ramkalari butun qoladi (bo'linmaydi), ichki katta bo'shliqlar qisqartiriladi
        for x in blocks:
            if (x.pno, round(x.y0)//10*10) in {(2,60),(2,410),(3,60),(3,210),(4,60)}:
                R.squeeze(x, keep=5.0)
    if a==16:
        f=SAVED['formulas']; f.gap=10.0
        blocks=blocks[:1]+[f]+blocks[1:]
    return blocks
