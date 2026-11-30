# 2-qism kitobini tozalash — sening sahifa oralig'ing uchun 1-bosqich

Fayl: `/home/user/video-processor/kitob/q3/s3.pdf` (111 bet, "Neokimyo – Umumiy kimyo, 3-qism", kitob betlari 204–314; PDF bet raqami 1..111, kitob raqami = PDF bet + 203). **Bu BAZA — o'zgartirma, nusxa ol.** 1-qismda foydalanuvchi bilan qilingan barcha ishlar endi shu faylga ham qo'llanyapti. Shrift (STIX Two Text), ranglar (#01F9C6 oilasi, matn #0000E6) va xira rasmlar yaxshilash allaqachon bajarilgan (1- va 2-qism bilan bir xil dizayn: 1-qism `kitob/Kimyo_1-qism_yakuniy_v21_tuzatilgan.pdf`, 2-qism `kitob/Kimyo_2-qism_yakuniy_v3.pdf`). Sening vazifang — o'z betlaringda quyidagi ishlarni **ketma-ket** bajarish.

Ko'rish uchun: 1-qismning tayyor natijasi `kitob/Kimyo_1-qism_yakuniy_v21_tuzatilgan.pdf` (bir xil dizayn: masalan 4, 26, 42, 85-betlar) — shu uslubga mos kel. Har bir betni `page.get_pixmap(dpi=110)` bilan render qilib **Read bilan ko'r**.

## A. (bu faylda qora bloklar yo'q — o'tkazib yubor)

## B. Kesilgan rasmlar
`q3/cutoff_candidates.json` (`page`, `xref`, `bbox`, `edges`): rasm chetida kontent tekis kesilgan joylar. Har bir nomzod va sening betlaringdagi har qanday ko'rinadigan kesilish: **tuzatildi** yoki **kesilish emas (dalil bilan)**. Usullar: sharlar kesilsa `tools/spherefix.py` (`load_image`, `detect_circles`, `complete_spheres`, `place`); boshqa tekis kesilgan alfa-fonli suratlar — chet alfasini so'ndir; katak/chegara uzilsa chiziqni tikla. "Tiklab bo'lmadi" bo'lsa ham tekis kesilgan chet qolmasin.

## C. Sharli (3D "to'p") molekula/atom rasmlarini vektorga o'tkazish
Foydalanuvchi tasdiqlagan: atom ikonkalari va molekula modellari (silliq soyalangan sharlar, oq fonda) PDF gradient obyektlari bilan haqiqiy vektor qilinadi. To'liq usul va qoidalar: `kitob/vec/BRIEF5.md` (o'qi; `tools/vectorize.py`: `propose`, `replace`). Fotosurat, shisha idish, orbitali modellar, diagramma — tegma. Harflar shar ichida: shrift sifatida **STIX Two Text** (`fonts/stix/STIXTwoText-latin.ttf`) ishlat (vectorize.py CMU yo'li o'rnatgan bo'lsa, o'z skriptingda almashtir). Sifat yomonlashsa — raster holida qoldir.

## D. Bo'sh joylar, ustma-ust tushishlar
Qolgan sahifalarni ko'zdan kechir: yon tomondagi teshiklar, bloklar orasidagi 40 pt dan katta bo'shliq, matn ramkadan chiqib ketishi (ustma-ust, kesilish), jadval chiqib ketishi. `q3/gaps.json` yordam beradi. Aniq nuqson bo'lsagina tuzat. Sahifaning pastki bo'sh qismi — tabiiy, tegma. Boshqa betdan blok ko'chirma, bet soni o'zgarmasin.

## Texnik qoidalar
- Hamma matn **STIX Two Text** (`fonts/stix/STIXTwoText-latin.ttf`; qalin kerak emas; indekslar uchun kichik belgi). Yangi matn yozsang: rang mavjud span'dan; asosiy qora, atama/ta'rif ranglari `#0000E6`, ramka/to'ldirish `#01F9C6` oilasi (och: `#9FFDEA`, `#CCFEF4`), kapsula sariq `#FFFF66`, raqam doirasi `#800020`.
- O'zgarmagan betlar bazaga piksel jihatdan bir xil bo'lishi shart (tekshir). Bet soni (sening oralig'ingda) o'zgarmasin.
- Asboblar: `tools/*.py` (o'qi, lekin ularni o'zgartirma — boshqa agentlar ham ishlatadi; o'z nusxangni `q2/` da yarat). Python: pymupdf, pikepdf, numpy, PIL, scipy, cv2.
- Faqat o'z betlaringda ishla; Git'ga tegma; boshqa fayllarni o'zgartirma.

## Natija
- `kitob/q3/parts_a/aK.pdf` — faqat sening betlaringdan, ketma-ket (K — sening raqaming); `doc.select` + `save(garbage=3, deflate=True)`.
- `kitob/q3/parts_a/aK_report.md`: har bir o'zgargan bet uchun (nima edi → nima qilindi); A bandi bo'yicha o'chirilgan bloklarning matn nusxasi; B bo'yicha qaror jadvali; C bo'yicha vektorlangan/o'tkazilgan rasmlar; o'zgarmagan betlar; qolgan nuqsonlar.
- Oldin/keyin PNG: `kitob/q3/render/aK_before_N.png`, `aK_after_N.png` (faqat o'zgargan betlar) — Read bilan ko'rib tasdiqla.
- Oxirida 150 so'zdan oshmagan xulosa.
