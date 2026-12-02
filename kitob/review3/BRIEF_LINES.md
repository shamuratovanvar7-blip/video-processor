# CHIZIQLAR bir xilligini tekshirish — faqat TOPASAN, tuzatma

Fayl: `/home/user/video-processor/kitob/Kimyo_3-qism_yakuniy_v25.pdf` (106 bet; kitob bet raqami = PDF bet + 203). Sening betlaring oralig'idagi HAR BIR betni render qil (`pymupdf`: `page.get_pixmap(dpi=100)` → PNG → Read bilan ko'r) va har bir betning ramka burchaklari, yon chiziqlari, jadval chiziqlarini `clip=` bilan **200 dpi** da kattalashtirib ham tekshir (kamida har betda 2 ta joyni).

Kitobda hamma chiziq bir xil bo'lishi kerak: ramka (karta) chizig'i = ingichka (≈0,75 pt) punktir feruza/ko'k (#00CCFF). Foydalanuvchi shikoyati: bitta ramkaning yuqori chizig'i qalin yirik punktir, yon chizig'i ingichka mayda punktir bo'lib chiqqan.

## Nimani qidirasan
1. **Bir ramkada turli qalinlik/punktir**: yuqori/pastki chiziq bilan yon chiziqlari bir xil emas.
2. **Qalinroq/yirikroq punktirli ramkalar** (boshqa betlardagidan farqli), ikkilangan (ikki marta chizilgan, "ikki qatlam") chiziqlar, soyali/xira chiziqlar.
3. **Boshqa rangdagi chiziqlar**: ramka kulrang, qora, to'q ko'k, yashil, pushti bo'lsa (ichki rasm chiziqlari — strelka, shkala, molekula — hisobga olinmaydi; faqat ramka/jadval/ajratgich chiziqlari).
4. **Jadval chiziqlari**: katak chiziqlari qalinligi/rangi/punktiri bir jadval ichida yoki jadvaldan jadvalga farq qilsa; ba'zi qator chizig'i yo'q yoki uzilgan.
5. **Uzilgan/yarim chiziqlar**, yolg'iz qolgan chiziq bo'laklari, ramka burchagi yumaloq emas yoki turlicha radiusda.
6. **Ichki ramkalar** (kartaning ichidagi kichik quti): chizig'i tashqi ramkadan farq qilsa (qalinroq, kulrang, to'liq chiziq o'rniga punktir va hokazo).

## Natija
Faqat `/home/user/video-processor/kitob/review3/<nom>.md` yoz (boshqa hech narsani o'zgartirma, Git'ga tegma). Jadval, har bir nuqson bir qator:
| bet (PDF) | joyi (y pt, chap/o'ng/markaz; qaysi ramka) | nuqson (aniq: qaysi chiziq qanday) | turi (1–6) | jiddiylik (yuqori/o'rta/past) |
Taxmin qilma: aniq ko'rmagan narsani yozma. Oxirida "Muammosiz betlar: ..." va 60 so'zdan oshmaydigan xulosa.
