# Rasm ichidagi yozuvlarni vektor matnga almashtirish

Foydalanuvchi: *"barcha yozuvlar bir xil bo'lsin, yaqinlashtirilganda ham tiniq bo'lishi kerak."* Kitob PDF'larida ba'zi rasmlar ichida yozuv "pishirib qo'yilgan" (piksel). Vazifa: sening rasmlaringdagi har bir yozuvni (formula, raqam, yorliq) rasmdan **o'chirib**, xuddi shu joyga **vektor matn** (STIX Two Text) yozish.

## Fayllar (/home/user/video-processor/kitob/)
- Kitob (faqat o'qish, **o'zgartirma**): `Kimyo_3-qism_yakuniy_v10_tekis.pdf` (file=3; kitob bet = PDF bet + 203).
- Sening rasmlaring: `r3/imgedits/<m#>_input.json` — elementlar: `file`, `xref`, `pages`, `img_px`, `bbox`, `texts` (OCR taxmini; **ko'pincha xato yoki shovqin** ("05401", "000..", "个个个" — bular yozuv emas): har rasmni **o'zing ko'r**, rasmda haqiqatan piksel yozuv bo'lmasa o'tkazib yubor).
- Vosita: `tools/imglabel.py`: `il.relabel(doc, pages, xref, items)`; item: `dict(box=(x0,y0,x1,y1), text="...", bold=False, color=None, size=None, align="center")`; box — eski yozuvning **rasm pikselidagi** to'rtburchagi; indeks: harfdan keyingi raqam avtomatik pastki indeks; zaryad `Cu^{2+}`; `thr=` yozuv pikseli chegarasi.

## Qanday ishlaysan (har bir rasm uchun)
1. Rasmni sahifada render qil (`page.get_pixmap(dpi=200..300, clip=bbox)`) va **ko'r**. Rasmdagi **barcha** yozuvlar ro'yxatini tuz (rasmning o'zidagi bosma yozuvlar: nomlar, formulalar, raqamlar, birliklar, shkala sonlari...). Strelka, chiziq, shakl — tegma.
2. Har bir yozuv uchun aniq matnni (o'zbek lotin: oʻ/gʻ uchun `o‘ g‘`, tutuq `’`; birliklar: kitobda `g`, `mL`, `L`, `kJ`...) va pikseldagi `box`ini yoz. Asldagi yozuv qalin bo'lsa `bold=True`.
3. O'z nusxangda sina: `d = pymupdf.open('r3/s6.pdf')`, `il.relabel(d, pages, xref, items)`, `d.save("r3/img_<m#>/test.pdf")`, so'ng sahifani 300 dpi'da render qilib **ko'r**: eski yozuv izi (soya, dog') qolmasligi, yangi yozuv joyi/o'lchami/rangi asldagiga mos kelishi, hech narsa qirqilmagan bo'lishi shart. Yaxshi chiqmasa: `box`ni, `thr`ni, `size`, `baseline_pad`ni sozla. Fon murakkab (rasm/alanga/shisha ustida) va o'chirish izi yomon bo'lsa — shu yozuvni **o'tkazib yubor** va hisobotda yoz.
4. Bir rasm bir necha betda uchrasa (`pages`), bitta element sifatida `pages=[...]` bilan ber (matn har bir ko'rinadigan joylashuvga yoziladi).
5. Natija (deterministik, men keyin yakuniy fayllarga qo'llayman): `r3/imgedits/<m#>_edits.json` — ro'yxat: `{"file": 3, "pages": [..], "xref": N, "items": [{"box":[x0,y0,x1,y1], "text":"...", "bold":false, ...}, ...]}`. Faqat ishonchli tekshirilgan rasmlar kirsin.
6. Hisobot `r3/imgedits/<m#>_report.md`: har bir rasm uchun (file, bet, xref): nechta yozuv almashtirildi / nima o'tkazib yuborildi va nega. Oxirida 100 so'zdan oshmagan xulosa.

## Qoidalar
- PDF'larga, `tools/` ga va boshqa agentlarning fayllariga tegma; Git'ga tegma. Faqat `r3/imgedits/` va `r3/img_<m#>/` ga yoz.
- Mazmunni o'zgartirma (xato ko'rsang — hisobotga yoz, matnni to'g'rilab yozma).
- Bir rasm — bitta element; rasm ichida bo'lmagan yozuvga (sahifa matni) tegma.




# Muhim talablar
Foydalanuvchi: *hamma rasm yozuvlari kitob matni bilan bir xil shriftda (STIX Two Text **Regular**, kursiv kerak emas), yaqinlashtirganda tiniq.* Ko'p rangli satrni rangli bo'laklarga bo'lib, har bir bo'lakni alohida item (`align="left"`, bir xil `size`, o'z `color`) qil. Shisha/suv ustidagi shkala sonlari: tozalash izi yaxshi chiqsa bajar, aks holda hisobotda yoz. Rasmdagi kimyoviy xato ko'rsang — hisobotga yoz (matnni o'zgartirma, aniq xato bo'lsa to'g'ri yoz va hisobotda ayt). Natija: `r3/imgedits/<m#>_edits.json` va `<m#>_report.md`; sinov faylari `r3/img_<m#>/` (git'ga kirmaydi). Faqat piksel yozuv qolgan rasmlarni qil.
