# i4 hisobot (2- va 3-qism rasmlari)

Natija: `cmp/imgedits/i4_edits.json` (14 rasm, 116 yozuv). Sinov: `cmp/img_i4/` (skriptlar `edits_a.py`, `edits_b.py`, `refine.py`, `finalize.py`; render `t_<xref>.png`). Box'lar qo'lda aniqlangan, so'ng `refine.py` bilan yozuv satriga siqilgan (qo'shni satrlar bir-biriga tegmasligi uchun), rang esa yozuv pikselining eng to'q 15% medianidan olingan.

| file | bet | xref | almashtirildi | izoh |
|---|---|---|---|---|
| 2 | 26 | 2470 | 4 (Fe, Cu, CuSO4, FeSO4) | OCR "CusO/FeSO" xato edi; to'g'ri indekslar bilan. Yozuv yonidagi yengil iz juda xira. |
| 2 | 47..79 | 764 | 3 (2,4 g Mg; 1,6 g O2; 4 g MgO) | |
| 2 | 48..78 | 770 | 6 (CO2, 4,4 g, CaCO3, 10 g, CaO, 5,6 g) | OCR "449" aslida "4,4 g". |
| 2 | 106 | 1999 | 3 (250.0, ikkita °C) | **O'tkazib yuborildi: "-65.0"** (ko'k pillada oq yozuv; vosita fon kulrang qiymatini "och" deb hisoblab, yozuvni o'chira olmaydi). Shu sababli ikki shkalada uslub biroz farq qiladi. |
| 2 | 106 | 2000 | 2 (havo kengayadi, suv kengayadi) | |
| 2 | 109 | 2022 | 10 (Bosim (atm), Harorat (K), P1-P4, T1-T4) | `thr=12` berildi; ba'zi harflar yonida juda xira dog' qoldi. |
| 3 | 2 | 1410 | 41 (barcha nomlar, A/B/C harflari, jadval matni) | Qalin A/B/C bold. "folga" (yuqorida) fon bilan aralashgan joyda biroz xira. |
| 3 | 3 | 627 | 4 (Atomning/Yadroning o'lchami ≈ 10^-8 / 10^-18 sm, Atom, Yadro) | O'lcham chizig'i matn ostida; chiziqni saqlash uchun box pastdan qisqartirilgan, `size=6.7/6.8`, `baseline_pad=1.4` berilgan. "≈" STIX'da yo'q, vosita zaxira shriftni (DejaVu) ishlatadi. |
| 3 | 3 | 1413 | 2 | |
| 3 | 3 | 1414 | 14 | |
| 3 | 4 | 1417 | 8 (Yadro, protonlar..., Elektron qobig'i (e⁻), Z⁺) | |
| 3 | 6 | 1421 | 18 (nomlar, Z = ... qatorlari, N/O/F/Ne/Na/Mg) | |
| 3 | 8 | 1501 | 1 (Na) | |
| 3 | 8 | 650 | 1 (Na) | |

## O'tkazib yuborilgan rasmlar
- **3-qism xref 1412 (bet 3) va 1502 (bet 8)**: kirishda bor, lekin ular 627 va 650 ning ko'rinmas dublikati (testda 1412/1502 ni almashtirish sahifa renderini o'zgartirmadi; 627/650 ni almashtirish o'zgartirdi). Ikkala nusxaga yozsak matn ikki marta chiqadi, shuning uchun faqat ko'rinadigan 627 va 650 berildi.

## Mazmun bo'yicha kuzatuvlar (to'g'rilanmagan)
- xref 1413: rasmda "no’xat" (tutuq `’`), 1414 da esa "NO‘XAT", "no‘xatdan" (`‘`). Rasmda qanday bo'lsa, shunday yozildi.
- xref 1417: "( proton va" — qavsdan keyin ortiqcha bo'shliq bor edi; vektor matnda "(proton va" deb yozildi (faqat probel).
- xref 2022: eksa "Bosim (atm)", "Harorat (K)" — o'zgarishsiz.

## Xulosa
14 rasmda 116 yozuv vektor matnga almashtirildi, hammasi 250-300 dpi renderda tekshirildi. Bitta yozuv ("-65.0", xref 1999) vosita cheklovi tufayli qoldirildi, ikkita ko'rinmas dublikat (1412, 1502) berilmadi. Qolgan yozuvlar atrofida faqat juda xira iz qolgan joylar bor.
