# i1 hisobot (file=1, Kimyo_1-qism v30)

Almashtirildi: 12 ta rasm, 34 ta yozuv (`i1_edits.json`). Sinov: `cmp/img_i1/final_test.pdf` (13-bet 250 dpi ko'rildi).

| file/bet/xref | holat |
|---|---|
| 1/7/1129 | HCl (1) almashtirildi; shkala yo'q |
| 1/7/1130 | NaOH (1). Stakan shkalasi 100/80/60/40/20 o'tkazib yuborildi (shisha ustida xira, izsiz o'chmaydi) |
| 1/11/1264 | O'TKAZILDI: qalamdagi "0540" fotosuratdagi o'yilgan belgi, matn emas |
| 1/13/1278 | O2 (1) |
| 1/13/1279, 1282 | KMnO4, O2 (2+2). 1279 tepasidagi qirqilgan "ilab O2" bo'lagi sahifada ko'rinmaydi, tegmadim |
| 1/13/2868 | 5, B, Boron, +5 (4) |
| 1/13/2862, 2866 | 6, C, Carbon (3+3) |
| 1/13/2863 | 8, O, Oxygen (3) |
| 1/13/2864, 2867 | 12, Mg, Magnesium, doiradagi Mg (4+4) |
| 1/13/2865 | 20, Ca, Calcium, 6, C, Carbon (6) |
| 1/17/1310 | O'TKAZILDI: faqat shkala sonlari (100/80/40/20), ko'k suyuqlik ustida oq yozuv; vosita faqat qora yozuvni o'chiradi |
| 1/18/1322 | O'TKAZILDI: H2SO4 qiya (burilgan), vosita burolmaydi; H2O sans-qalin, serif bilan farq qiladi, ikkalasi bir xil bo'lishi uchun ikkalasi qoldirildi; shkala 200/100 xira |

## MUHIM: 13-betda allaqachon vektor yozuv bor
Yakuniy v30 PDF'ning 13-betida bu rasmlar ustida **vektor matn (STIX) allaqachon chizilgan** (B, Boron, +5, KMnO4, O2 ...), piksel yozuv esa tagida. Shundan relabel qilsak yozuv **ikkilanadi**. Shu sabab 13-betdagi har bir element `clear_vector_text_rects` (sahifa pt, rasm bbox'i) maydoniga ega: relabel'dan OLDIN shu to'rtburchaklardagi matnni olib tashlash kerak:
`page.add_redact_annot(rect)` ... `apply_redactions(images=PDF_REDACT_IMAGE_NONE, graphics=PDF_REDACT_LINE_ART_NONE, text=PDF_REDACT_TEXT_REMOVE)`. Shunday sinab, natija toza (final_test.pdf).

Eslatma: B/Oxygen kartochkalarida asl rasmda yozuv orqasida och rangli to'rtburchak (rasmning o'zida) bor; olib bo'lmaydi.

## Xulosa
12 rasmda 34 yozuv vektorga almashtirildi, tekshirildi. 4 rasm (1264, 1310, 1322 va 1130 shkalasi) o'tkazildi: foto belgi, shisha ustidagi shkala, qiya matn. 13-betda eski vektor matnni oldin o'chirish shart.
