# Kitob betlaridagi xato va kamchiliklarni topish — faqat TOPASAN, tuzatma

Fayl: `/home/user/video-processor/kitob/Kimyo_3-qism_yakuniy_v25.pdf` (106 bet; kitob bet raqami = PDF bet + 203). Sening betlaring oralig'idagi HAR BIR betni render qil (`pymupdf`: `page.get_pixmap(dpi=100)` → PNG → Read bilan ko'r; shubhali joylarni `clip=` bilan 160–200 dpi'da kattalashtir). Betni tashlab ketma.

## Qidiriladigan nuqsonlar (ramka chizig'i qalinligini emas — buni boshqa agentlar tekshiradi)
1. **Ortiqcha / kesilgan rasm**: kartalar orasida ramkasiz qolgan yoki yarim ko'rinadigan shar, ikonka, rasm bo'laklari.
2. **Katta bo'shliqlar**: karta ichida yoki bet pastida 40 pt dan katta bo'sh joy; rasm va matn orasidagi ko'zga tashlanadigan bo'shliq.
3. **Yetim sarlavhalar / bo'linish**: karta sarlavhasi bir betda, mazmuni keyingi betda; jadval yoki rasm sarlavhasi ajralgan.
4. **Matn nuqsonlari**: ustma-ust tushgan yoki quti chizig'idan chiqib ketgan matn, qirqilgan so'z/harf, noto'g'ri indeks/daraja belgisi, "?" yoki kvadrat belgi, o'qib bo'lmaydigan (oq fon ustida oq, to'q ustida to'q) matn.
5. **Rasm ichidagi yozuvlar**: xira/piksel (yaqinlashtirganda) yozuv, matn shriftidan farqli, ikkilangan yozuv, joyidan siljigan yorliq/strelka.
6. **Yacheykalar (orbital kataklar)**: uslubi bir xil bo'lishi kerak (oq fon, to'q ko'k ramka, ko'k ↑, qizil ↓); firuza-punktirli yoki kulrang, strelkasi yo'q yoki noto'g'ri soni, kataklar ustma-ust.
7. **Dizayn**: tekislanmagan elementlar, bir xil kartalar turli o'lchamda, raqam doirasi/yorliq yo'q yoki sarlavha tartibi buzilgan (raqam ketma-ketligi: 1,2,3...).
8. **Mazmun**: aniq kimyoviy/imlo/raqam xatosi (faqat ishonchli bo'lsa: formula indeksi, tenglama muvozanati, element nomi, o'zbekcha imlo, apostrof/tutuq belgisi aralashmasi bitta qator).

## Natija
Faqat `/home/user/video-processor/kitob/review3/<nom>.md` yoz (boshqa hech narsani o'zgartirma, Git'ga tegma). Jadval, har bir nuqson bir qator:
| bet (PDF) | joyi (aniq y pt va chap/o'ng) | nuqson (qisqa, aniq) | turi (1–8) | jiddiylik (yuqori/o'rta/past) | to'g'ri variant (bo'lsa) |
Taxmin qilma: aniq ko'rmagan narsani yozma. Oxirida "Muammosiz betlar: ..." va 60 so'zdan oshmaydigan xulosa.
