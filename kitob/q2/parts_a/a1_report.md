# a1 hisoboti (PDF bet 1-28 = kitob 92-119)

Natija: `q2/parts_a/a1.pdf` (28 bet). Skriptlar: `q2/a1/` (build.py, flat.py, p9fix.py, p12fix.py, p17fix.py, p18fix.py, p27fix.py). Oldin/keyin: `q2/render/a1_before_N.png`, `a1_after_N.png` (N = 9, 12, 17, 18, 27).

## A. Qora bloklar
black_blocks.json da 1-28 betlarda blok yo'q (kalitlar 43 dan boshlanadi). 28 betning hammasini ko'zdan kechirdim: #002160 qora blok yo'q. O'chirilgan matn: yo'q.

## B. Kesilgan rasmlar - qaror jadvali
| Bet | Rasm | Qaror |
|---|---|---|
| 9 | molekula rasmi (98-483 x 517-593 pt) | TUZATILDI. H2SO4 chap-yuqori qora H sharining tepasi kesilgan edi; C bandi bilan vektor qilinib shar to'liq chizildi. |
| 18 | bulut-yomg'ir rasmi (67-541 x 410-737) | TUZATILDI (qisman). Katta kulrang bulutning yuqori do'mbog'i rasm chetida tekis kesilgan edi: kesilgan joyga vektor yopma (bezier yoy, bir xil kulrang kontur va to'ldirish) chizildi. Pastki chet "kesilish emas": suv/yer to'rtburchak panel, 4 tomoni ham to'g'ri chiziq, kontent chetgacha davom etmaydi. Pastdagi 0.8 pt daryo "tumshug'i" oq bilan yopildi. |
| 27 | Cl2 (1442), Br2 (1443), I2 (1444) | TUZATILDI. O'ng sharlar rasm chetida 4-10 px kesilgan; hammasi vektorlandi (to'liq aylana). F2 (1441) kesilmagan edi, uslub bir xil bo'lishi uchun u ham vektorlandi. |
| 26 | probirka rasmi (1438) | Kesilish emas: probirka og'zi (ellips) to'liq ko'rinadi, chetlar bo'sh. |
| 25 | neytrallanish sxemasi (1518) | Kesilish emas: hamma atom/chiziq rasm ichida, chet atrofi sariq fon. |
| 16 | mayda dumaloq fotosuratlar | Kesilish emas (yumaloq niqobli rasmlar). |

## C. Vektorlashtirilgan rasmlar
Sharlar deyarli tekis (2D, kulrang/qora kontur) bo'lgani uchun o'z oddiy tekis-disk chizuvchim (`flat.py`: rang va kontur rasmdan o'lchanadi) ishlatildi; gradientli (3D) halogenlar `vectorize.py` (vecsphere) bilan.
- 9-bet: H2O (3 shar), SO3 (4), H2SO4 (7), legenda 3 nuqta; rasmdagi o'q (strelka) vektor qilib qayta chizildi. Matn (H2O, +, H O S) o'zgarmagan.
- 17-bet: HCl (2 shar), HNO3 (5 shar).
- 18-bet: H2SO4 ikonka (7 shar), 3-bandda.
- 27-bet: F2, Cl2, Br2, I2 (har biri 2 shar, score 6.2/6.2/4.9/7.1; yaltiroq dog'siz, `spec_scale=0`).
Harf yo'q (shar ichida harfli ikonka bo'lmadi). O'tkazib yuborilgan: 25-bet sxemasi (harfli tekis diagramma, 3D emas), 26-bet probirka va 16-bet fotosuratlar, 18-bet landshaft.

## D. Bo'sh joy / ustma-ust
- 12-bet (kitob 103): "Metallarning aktivlik qatori" pill qatori (Li ... Au) ramkadan 11.6 pt o'ngga chiqib ketgan edi (Au ramka tashqarisida). Qator 4.3% siqildi (x bo'yicha), pillar qayta chizildi, matn STIX Two Text da markazlashtirildi; endi ramka ichida, strelka bilan bir xil uzunlikda.
- Qolgan betlarda gaps.json dagi 26-44 pt bo'shliqlar oddiy abzas/blok oralig'i; yon tomondagi teshik yo'q (side_holes bo'sh). Sahifa pastidagi bo'sh joylar (2, 5, 6, 16, 19, 25...) tabiiy.

## O'zgargan betlar
9, 12, 17, 18, 27.
## O'zgarmagan betlar
1-8, 10, 11, 13-16, 19-26, 28: 110 dpi da baza (s3.pdf) bilan piksel jihatdan bir xil (tekshirildi). Bet soni 28 = 28.

## Qolgan nuqsonlar
- 18-bet bulut tepasi to'liq tiklanmadi (asl shakli noma'lum): yassi gumbaz bilan yopildi, ulanish joylarida 1 px kichik "tugun" bor (oddiy masshtabda ko'rinmaydi).
- 18-bet yomg'ir rasmidagi qizil strelka va tomchi chiziqlaridagi xiraroq joylar asldan (tegilmadi).
