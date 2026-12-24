# 3-10 boblar (Sikloalkanlar ... Ko'p atomli spirtlar): bo'shliqsiz qayta oqimlash.
# Qo'lda olib tashlangan rasmlar (manba bet raqami bilan, edit_arenlar_spirtlar.py dan keyin):
#   104-bet: 'sigma-skelet va pi-bulut' rasmlari;  105-bet: 'Benzol strukturasi' rasmi;  140-bet: matn ko'rinishidagi 2-chi H-bog' formulasi
import reflow2 as R
CHAPTERS=[(39,48),(49,74),(75,85),(86,89),(90,102),(103,121),(122,130),(131,146),(147,148)]
TARGET={(103,121):17,(122,130):7}
MINPAGES={(131,146):16}
MBLIST={(131,146):(8.0,)}      # Spirtlar bobida kesish uchun 8 pt li oq oraliqlar ham yetarli (reaksiya qatorlari orasi)
CUTS={  # (manba bet 1-asosli, blok y0): [(ya, yb), ...]  -- blok ichidan olib tashlanadigan oraliqlar
    (104,376): [(490, 660)],
    (105,62): [(208, 383)],
    (140,108): [(196, 247)],
    (139,422): [(545, 640)],  # 'Misol 1-2' qutilari
    (143,472): [(540, 631)],  # 'Misol 1-2' (140 C dan past / yuqori)
    (146,62): [(238, 346)],   # '2 ta misol' (Misol 1-2)
    (56,210): [(281, 354)],   # sis-/trans-buten-2 va eten rasmlari
}
def remove(b, ranges):
    """blok ichidan [ya, yb] oraliqlarni olib tashlaydi; blok boshqa joyga bo'linishi mumkin (kesish nuqtalari virtual koordinatada)"""
    vmap, cur_s, cur_v, saved, cuts = [], b.y0, b.y0, 0.0, list(b.cuts)
    for ya, yb in sorted(ranges):
        vmap.append((cur_v, cur_v + (ya - cur_s), cur_s)); cur_v += ya - cur_s; cur_s = yb
        newc = []
        for (c0, c1) in cuts:
            if c1 <= ya: newc.append((c0, c1))
            elif c0 >= yb: newc.append((c0 - (yb - ya), c1 - (yb - ya)))
        cuts = newc; saved += yb - ya
    vmap.append((cur_v, cur_v + (b.y1 - cur_s), cur_s))
    b.vmap = vmap; b.cuts = cuts; b.y1 = b.y1 - saved
    return b
DROPCUTS={(144,62): [328.0]}   # sarlavha (sariq belgi) bet oxirida yolg'iz qolmasligi uchun, undan keyingi kesish nuqtasi olib tashlanadi
def prepare(ch, blocks, all_):
    # manba betning birinchi bloki (gap=0) boshqa betdagi blokdan keyin qo'yilsa, ramka chegaralari bir-biriga yopishib qolmasin
    for i in range(1, len(blocks)):
        if blocks[i].gap < 3 and blocks[i].pno != blocks[i - 1].pno:
            blocks[i].gap = 7.0
    if ch == (122, 130):       # 'Tabiiy manbalar' bobining oxirgi 2 beti (masalalar, xulosa) olib tashlandi
        blocks = [x for x in blocks if x.pno < 128]
    for x in blocks:
        k = (x.pno + 1, round(x.y0))
        if k in DROPCUTS:
            x.cuts = [cc for cc in x.cuts if round(cc[0]) not in [round(v) for v in DROPCUTS[k]]]
        if k in CUTS:
            remove(x, CUTS[k]); print('   olib tashlandi', k, CUTS[k])
    return blocks
