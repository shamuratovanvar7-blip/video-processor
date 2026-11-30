# b4 hisoboti — PDF bet 85–111 (kitob 288–314)

Natija: `parts_a/b4.pdf` (27 bet, ketma-ket). Render: `render/b4_before_N.png`, `b4_after_N.png`.

## O'zgargan betlar
| Bet | Edi | Qilindi |
|---|---|---|
| 86 | NH3 va H2O Lyuis rasmlarida chet bo'ylab tekis kesilgan och-ko'k ajratgich chiziq qoldig'i (NH3 tepasida, H2O pastida) | rasm chetidagi qatorlar oqartirildi |
| 91 | "5-chi H2O: ligand emas" yozuvida 2 indeks surilgan | oq bilan yopib, STIX Two Text bilan qayta yozildi |
| 94 | 2 ta rasm (qutblilik sxemalari) pastki/yon chetida kartochka chizig'ining uzilgan bo'laklari | och chet piksellari oqartirildi |
| 96 | Cl2 rasmida tepa/yon chet qoldiq chiziqlari | oqartirildi |
| 97 | BF3 va CH4 rasmlari tepasida uzilgan och-ko'k punktir qoldiq | oqartirildi |
| 104 | NH3 molekulalar rasmi pastki chetda tekis kesilgan (pastki NH3 yarim), "NH3" yozuvi shar bilan ustma-ust | pastki molekula yuqoridagi molekula pikselidan (siljish 769 px, moslik tekshirilgan) to'ldirildi; "NH3" yozuvi 22 pt pastga STIX bilan qayta joylandi |

## B qarori jadvali (cutoff_candidates, xref lar s3.pdf da boshqacha, bbox bo'yicha moslandi)
- p86 (3 ta): tuzatildi (yuqoridagi). CH4 rasmi: kesilish emas (14 px — ajratgich chizig'i).
- p87 ΔEM chizig'i: kesilish emas (punktir ramka o'z chizig'i).
- p90, p91 (1268, 1271): kesilish emas — "[" qavs chizig'i rasm chetida, to'liq (serif bilan).
- p91 (1272, 1273): kesilish emas — rasmning o'z punktir ramkasi.
- p93: kesilish emas (grafik). p94 (2), p96: tuzatildi (kartochka qoldig'i).
- p97 (2): tuzatildi. p104 NH3: tuzatildi; p104 H2O (1385): kesilish emas (shar to'liq, chetga yaqin).
- p107–110 (jami 16 ta): kesilish emas — chet runlari rasmning o'z punktir kartochka ramkasi (kontent kesilmagan).

## C (vektorlash)
p104 H2O, HF, NH3 sharli modellar sinab ko'rildi (score 5.0 va 6.6), lekin natija yomonroq: qatlam tartibi xato (H2O o'ng tepada), pastki o'ng O da och dog', H sharlarida pushti kontur; shtrixli vodorod bog'lari ham sharsiz element. **Raster holida qoldirildi** (NH3 faqat kesilishi tuzatildi). p96 Cl2/O2 (sharlar + tayoqcha + chaqmoq + harf) vektorlashga mos emas — o'tkazib yuborildi. Boshqa betlarda sharli rasm yo'q.

## D (bo'shliq/ustma-ust) — tuzatilmadi
- p87: 7, 8, 9-kartochkalarda ichki yuqori/past bo'sh joy (~35–70 pt) — sahifa maketi qayta qurilgan, bloklarni siljitish kerak; tegilmadi.
- p86 6-blok: "EM = 2,1 EM = 3,0" yozuvlari rasm ichida bir-biriga yaqin/punktir ramkaga tegadi (raster).
- p91 7-blok (Al(OH)4 sxemasi): qavslar "OH=[OH" ustma-ust (raster rasm).
- p107–109: rasm ichidagi indekslar noto'g'ri joylashgan (H2O2, O2F2, N2H4 — indeks harf orasiga tushgan, "IB/QKB" yozuvlari chiziqqa tegadi), rasmlar CMU-uslub shriftda (raster).
- p101, p104, p106 va boshqalar: kartochka yuqorisida ~36 pt bo'sh joy (maket xususiyati).
- p93: grafikdagi "H–F" yozuvi y o'qi bilan tegadi (raster).

## O'zgarmagan betlar
85, 87–90, 92, 93, 95, 98–103, 105–111 bazaga piksel jihatdan bir xil (100 dpi da tekshirildi).
