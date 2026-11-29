# v7 hisobot (61-70-betlar)

Natija: kitob/parts_v/v7.pdf (10 bet, bazadan aynan nusxa, o'zgartirishsiz). Vektorlangan rasm: 0 ta. Oldin/keyin PNG: yo'q (o'zgargan bet yo'q).

## Vektorlangan
Yo'q. Barcha sharli rasmlar allaqachon vektor yoki vektorga o'tkazilmaydigan turda.

## Bet bo'yicha (hammasi render qilib ko'rildi)
- 61: Birikish sxemasi (A + B -> AB) sharlari - sahifaning o'z vektori (get_images = 0, gradient/shading), raster yo'q -> tegilmadi. Fe/S/O doirachalari ham vektor.
- 62: Parchalanish va o'rin olish sxemalari sharlari - allaqachon vektor (raster rasm 0) -> tegilmadi.
- 63: Almashinish sxemasi (AB + CD) sharlari - allaqachon vektor. Raster xref 2319-2327 (kolba, tutun, olov, burun ikonkalari) - shar emas -> tegilmadi.
- 64: Raster xref 2350, 2352 (oksidlanish darajasi: tekis rangli doira + strelka + elektron belgisi, 3D emas), 2354, 2356 (issiqlik kolbalari), 2358, 2360 (kolbalar) - shar emas. Xref 2362 (katalizator: soyalangan ko'k/qizil sharlar, lekin rasm tarkibida strelkalar va qora yoy-qavs bor) -> BRIEF 8-band bo'yicha butun rasm o'tkazib yuborildi, raster qoldi.
- 65, 66: sharli rasm yo'q (matn, jadval, ramkalar).
- 67, 68: oksid doirachalari (Na2O, CaO, ... ) - tekis rangli, 3D bo'lmagan, allaqachon vektor (raster 0) -> tegilmadi.
- 69, 70: sharli rasm yo'q.

## O'tkazib yuborilganlar
- 64-bet xref 2362 (katalizator sharlari + strelka + yoy): sharlardan tashqari shtrix elementlar bor.

Piksel tekshiruvi: v7.pdf bazaning 61-70 betlari bilan bir xil (select).
