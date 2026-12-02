# RAMKALAR (frames) nuqsonlarini topish — faqat TOPASAN, tuzatma

Fayl: `/home/user/video-processor/kitob/Kimyo_3-qism_yakuniy_v20.pdf` (106 bet; kitob bet raqami = PDF bet + 203). Sening betlaring oralig'idagi HAR BIR betni render qil (`pymupdf`: `page.get_pixmap(dpi=100)` → PNG → Read bilan ko'r; shubhali joylarni `clip=` bilan 160–200 dpi'da kattalashtir). Betni tashlab ketma.

## Faqat ramka (punktir feruza chiziqli quti / karta) muammolari
1. **Qoldiq / yarim ramka chizig'i**: hech nima o'rab turmagan ramka burchagi, bet pastidagi yoki kartalar orasidagi uzilgan gorizontal/vertikal punktir chiziq (masalan karta tagidagi yolg'iz "- - - -" chiziq), kartaning yuqori yoki pastki cheti yo'q.
2. **Bo'sh ramka**: ichida hech narsa yo'q yoki deyarli yo'q karta (faqat sarlavha yorlig'i va bo'sh joy).
3. **Kesilgan ramka**: bet pastida karta ramkasi tugamasdan uzilib qolgan (pastki cheti yo'q) yoki karta ikki betga bo'lingan, lekin ikkinchi betda davomi ramkasiz.
4. **Mazmun ramkadan tashqarida**: matn/rasm/jadval ramka chizig'idan chiqib ketgan yoki ramka kichik, ichidagi narsa sig'maydi.
5. **Ramkalar chizig'i bir-birini kesadi / ustma-ust** (ikki ramka bir-biriga kirib ketgan), yoki ramka chizig'i matn ustidan o'tgan.
6. **Ramkaning o'lchami/hizasi**: bir qatordagi kartalar turli kenglikda, chap/o'ng chekkasi tekis emas, karta kengligi boshqa kartalardan farq qiladi.
7. **Ramka bilan sarlavha yorlig'i**: raqam doirasi/sariq yorliq ramka chizig'idan chiqib ketgan yoki ramkaning ustida emas.
8. **Ramka oldida/ichida katta bo'shliq**: karta ichida 40 pt dan katta bo'sh joy.

## Natija
Faqat `/home/user/video-processor/kitob/review2/<nom>.md` yoz (boshqa hech narsani o'zgartirma, Git'ga tegma). Jadval, har bir nuqson bir qator:
| bet (PDF) | joyi (taxminiy y, pt va chap/o'ng) | nuqson (qisqa, aniq) | turi (1–8 raqami) | jiddiylik (yuqori/o'rta/past) |
Muhim: har bir qatorda aniq `y` (pt) ni yoz — men bu bo'yicha tuzataman. Taxmin qilma: aniq ko'rmagan narsani yozma. Oxirida "Muammosiz betlar: ..." va 60 so'zdan oshmaydigan xulosa.
