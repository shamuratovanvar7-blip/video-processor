# b1 hisobot (PDF bet 1-28, kitob 204-231)

Natija: `kitob/q3/parts_a/b1.pdf` (28 bet). Skript: `kitob/q3/work_b1/b1_fix.py` (baza `q3/s3.pdf` o'zgartirilmagan).
Oldin/keyin: `kitob/q3/render/b1_before_N.png`, `b1_after_N.png` (200 dpi), N = 1, 3, 5, 8, 17, 20, 23, 24, 28.

## A. Qora bloklar
Bu faylda yo'q, o'tkazib yuborildi.

## B. Kesilgan rasmlar (qaror jadvali)
Nomzod xref raqamlari s3.pdf dagi xref bilan mos kelmadi (survey boshqa fayldan). Quyida s3.pdf xref.

| Bet | Rasm (xref s3) | Qaror |
|---|---|---|
| 1 | Bor modeli (1440) | TUZATILDI: tashqi orbita va yuqori elektron tepada, pastki elektron pastda kesilgan edi. Orbita aylanasi fit qilinib pad qatorlarga chizildi, ikkala elektron to'liq elektron spriti bilan to'ldirildi. |
| 1 | Rezerford modeli (1439) | TUZATILDI: orbita uchi yuqori chetda ~1 px kesilgan, 3 qator pad bilan uch to'ldirildi. |
| 2 | Rezerford tajribasi (1375) | KESILISH EMAS: pastki chetdagi ko'k ramka chizig'i to'liq (3 px oq qoldiq bilan), burchaklari yumaloq, chet qatorlar oq. |
| 2 | Shryodinger bulut ikonkasi (1441) | KESILISH EMAS: yuqorida faqat siyrak xira nuqtalar (intensivlik <20%), tekis chet yo'q; 300 dpi da ko'rinmaydi. |
| 3 | Atom/yadro o'lchami (1377) | TUZATILDI: (a) chet qatorlarda och-ko'k panel ramkasi qoldig'i (xira chiziq va burchaklar) oqartirildi; (b) atom sharining pastki qismi ~2 px tekis kesilgan edi, spherefix bilan to'ldirildi. |
| 8 | Na+ rasmi (1446) | TUZATILDI: chap chetda 13 ta pushti qoldiq piksel (matn qoldig'i) inpaint qilindi. |
| 8 | Na, Cl atom/ion rasmlari (1445, 1447, 1448) | KESILISH EMAS: tekshirildi, disk 4..297 qator, 3..296 ustun (298 dan), to'liq doira, faqat pastki chetga urinadi. |
| 11 | Vodorod izotoplari (1399) | KESILISH EMAS: panel yumaloq burchaklari va to'rt tomon chegarasi to'liq ko'rinadi (zoom bilan tekshirildi). |
| 24 | Atom modeli diagrammasi (611) | TUZATILDI: yuqori orbitadagi elektron ~31 px kesilgan edi; spherefix bilan to'ldirildi (faqat elektron atrofidagi kichik bo'lak, boshqa matnlar ustiga tushmasin deb yuqoridagi "−" matni qayta yozildi). |
| 28 | Xona ikonkalari (652, 9 joylashuv) | TUZATILDI: har birining yuqori-chap burchagida binafsha ramka qoldig'i (vertikal chiziq) bor edi, oqartirildi. |

## C. Sharli rasmlar vektorga o'tkazildi
| Bet | Rasm | Sharlar | score | Izoh |
|---|---|---|---|---|
| 1 | Dalton qattiq shar (1437) | 1 | 12.3 | hide xref 1437 (faqat shu betda) |
| 1 | Tomson modeli (1438) | 1 katta + 8 elektron | 11.9 | elektronlardagi "−" belgilari alohida oq chiziq sifatida chizildi; hide xref 1438 |
| 5 | Neytron kulrang shar | 1 | 16.4 | inline raster rasm bo'lgani uchun (delete_image ishlamaydi) mint fon rangi bilan yopilib, ustiga vektor chizildi |

O'tkazib yuborilganlar (tegilmadi, sabab): p1 Rezerford/Bor (orbitali modellar); p2 Shryodinger bulut (orbital model); p3 atom/yadro rasmi 1377, 1378, 1442 (shisha shar, orbitalar, nuqtali halqa, matn bilan); p4 stadion/no'xat (foto); p5 3D atom rasmi 1383 (orbitali); p6, p8-p12, p24 orbita diagrammalari (yassi, soyasiz); p7 Z+ va yadro rasmi (murakkab diagramma); p17, p19, p21-p23 s/p/d/f orbital shakllari (orbital modellar); p28 xona ikonkalari (shar emas).

## D. Bo'sh joylar, ustma-ust tushishlar
- p17 "Orbitallar shakli": to'rt yorliq bir-biriga yopishib "sharsimongantelsimon..." bo'lib qolgan edi: shrift 9.2 dan 8.0 ga kichraytirilib, ustun markazlariga qo'yildi (STIX).
- p23 s/p/d/f harflari ostidagi nomlarga tegib turardi: harflar 1.2 pt yuqoriga, nomlar 2.2 pt pastga surildi.
- p20 jadval katagida "14 e⁻" ikkinchi qatorga o'tib ketgan edi: bitta qatorga (9 pt) qo'yildi; STIX da ⁻ belgisi yo'q, shuning uchun kichraytirilgan "−" ishlatildi.
- gaps.json: 24 pt dan katta bo'shliqlar (p23, 25-28) bloklar orasidagi oddiy intervallar, yon teshiklar yo'q. Tegilmadi.

## O'zgargan betlar
1, 3, 5, 8, 17, 20, 23, 24, 28.

## O'zgarmagan betlar
2, 4, 6, 7, 9-16, 18, 19, 21, 22, 25-27: s3.pdf bilan 150 dpi da piksel-piksel bir xil (tekshirildi). Bet soni 28.

## Qolgan nuqsonlar / eslatmalar
- p17: "d" ostidagi yorliq manbada ham "gantelsimon" (p dagi bilan bir xil); matn mazmuni o'zgartirilmadi, p23 da shu joy "to'rt bargli". Muharrir tekshirishi kerak.
- p3, p5, p6 va boshqa betlarda atama so'zlari ochiq-yashil (#01F9C6) rangda ("proton", "nuklon", "100 ming marta"), oq/sariq fonda kontrasti past. Baza dizayni, tegilmadi.
- p27: "To'rtta kvant soni" katagidagi "n" qutisi ko'k-kulrang to'ldirish (palitradan tashqari), "+1/2 yoki -1/2" yaqin joylashgan. Tegilmadi.
- p8 Na+ rasmida chap chetda 1 piksel juda xira qoldiq bo'lishi mumkin (ko'zga ko'rinmaydi).
