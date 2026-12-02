# Kitob betlarini boshidan oxirigacha ko'rib chiqish (faqat TOPASAN, tuzatma)

Fayl: berilgan PDF (`/home/user/video-processor/kitob/...`). Sening oralig'ingdagi HAR BIR betni render qil (`pymupdf`: `page.get_pixmap(dpi=100)` → PNG → Read bilan KO'R; kichik shrift/rasm uchun kerak bo'lsa `clip=` bilan 160–200 dpi). Betni tashlab ketma. Kitob bet raqami = PDF bet + offset (bet pastidagi doira ichidagi raqam).

## Nimani qidirasan (ko'zga tashlanadigan hamma nuqson)
1. **Kesilgan / yarim ko'rinadigan rasmlar**: ramka, banner yoki oq to'rtburchak tagida qolib ketgan shar/ikonka/rasm bo'laklari (sarlavha tepasi/ostida, kartalar orasida), qirqilgan idish, molekula, diagramma.
2. **Katta bo'sh joylar**: bet pastki yoki o'rtasidagi >60 pt bo'sh maydon (bet raqami va bo'sh foizini yoz).
3. **Matn nuqsonlari**: ustma-ust tushgan yoki ramkadan chiqib ketgan matn, qirqilgan so'z/harf, noto'g'ri indeks/daraja, "?" yoki kvadrat belgi, bir bet ichida ikki xil shrift, oq fon ustida oq matn yoki aksincha o'qib bo'lmaydigan matn.
4. **Rasm ichidagi yozuvlar**: xira/piksel (yaqinlashtirganda) yozuvlar, rasm ichidagi yozuv matn shriftidan farq qilsa, ikkilangan (ikki marta yozilgan) yozuv, rasm ustidagi yozuv joyidan siljigan.
5. **Dizayn**: ramka chiziqlari uzilgan/yarim, jadval chiziqlari yetishmaydi, rangli quti ichida matn o'qilmaydi, tekislanmagan elementlar, bir xil kartalar turli o'lchamda, sarlavha raqami/yorlig'i yo'q.
6. **Mazmun**: aniq kimyoviy/imlo xato (faqat ishonchli bo'lsa; tenglama muvozanati, formula indeksi, nom).

## Natija
Faqat `/home/user/video-processor/kitob/review/<nom>.md` yoz (boshqa hech narsani o'zgartirma, Git'ga tegma). Jadval:
| bet (PDF) | joyi (taxminiy y, pt yoki "tepada/pastda/chap") | nuqson | turi (kesilgan/bo'shliq/matn/rasm-yozuv/dizayn/mazmun) | jiddiylik (yuqori/o'rta/past) |
Oxirida: "Muammosiz betlar: ..." ro'yxati va 80 so'zdan oshmaydigan xulosa. Taxmin qilma: aniq ko'rmagan narsani yozma; shubhali bo'lsa "past" belgila.
