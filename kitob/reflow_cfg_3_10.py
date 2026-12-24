# 3-10 boblar (Sikloalkanlar ... Ko'p atomli spirtlar): bo'shliqsiz qayta oqimlash.
# Qo'lda olib tashlangan rasmlar (manba bet raqami bilan, edit_arenlar_spirtlar.py dan keyin):
#   104-bet: 'sigma-skelet va pi-bulut' rasmlari;  105-bet: 'Benzol strukturasi' rasmi;  140-bet: matn ko'rinishidagi 2-chi H-bog' formulasi
import reflow2 as R
CHAPTERS=[(39,48),(49,74),(75,85),(86,89),(90,102),(103,121),(122,130),(131,146),(147,148)]
TARGET={(103,121):17}
CUTS={  # (manba bet 1-asosli, blok y0): [(ya, yb), ...]  -- blok ichidan olib tashlanadigan oraliqlar
    (104,376): [(490, 660)],
    (105,62): [(208, 383)],
    (140,108): [(196, 247)],
    (56,210): [(281, 354)],   # sis-/trans-buten-2 va eten rasmlari
}
def remove(b, ranges):
    parts, cur, saved = [], b.y0, 0.0
    for ya, yb in sorted(ranges):
        parts.append((cur, ya)); cur = yb; saved += yb - ya
    parts.append((cur, b.y1))
    b.parts = parts; b.cuts = []; b.y1 = b.y1 - saved
    return b
def prepare(ch, blocks, all_):
    # manba betning birinchi bloki (gap=0) boshqa betdagi blokdan keyin qo'yilsa, ramka chegaralari bir-biriga yopishib qolmasin
    for i in range(1, len(blocks)):
        if blocks[i].gap < 3 and blocks[i].pno != blocks[i - 1].pno:
            blocks[i].gap = 7.0
    for x in blocks:
        k = (x.pno + 1, round(x.y0))
        if k in CUTS:
            remove(x, CUTS[k]); print('   olib tashlandi', k, CUTS[k])
    return blocks
