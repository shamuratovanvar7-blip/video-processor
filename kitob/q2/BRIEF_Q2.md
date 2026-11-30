# 2-qism kitobini tozalash — sening sahifa oralig'ing uchun 1-bosqich

Fayl: `/home/user/video-processor/kitob/q2/s3.pdf` (112 bet, "Neokimyo – Umumiy kimyo, 2-qism", kitob betlari 92–203; PDF bet raqami 1..112, kitob raqami = PDF bet + 91). **Bu BAZA — o'zgartirma, nusxa ol.** 1-qismda foydalanuvchi bilan qilingan barcha ishlar endi shu faylga ham qo'llanyapti. Shrift (STIX Two Text), ranglar (#01F9C6 oilasi, matn #0000E6) va xira rasmlar yaxshilash allaqachon bajarilgan. Sening vazifang — o'z betlaringda quyidagi ishlarni **ketma-ket** bajarish.

Ko'rish uchun: 1-qismning tayyor natijasi `kitob/Kimyo_1-qism_yakuniy_v21_tuzatilgan.pdf` (bir xil dizayn: masalan 4, 26, 42, 85-betlar) — shu uslubga mos kel. Har bir betni `page.get_pixmap(dpi=110)` bilan render qilib **Read bilan ko'r**.

## A. Qora bloklarni olib tashlash (eng muhim)
Foydalanuvchi: *"qora bilan bo'yalganlarni olib tashla, tagidagi yozuvlari bilan"*. Faylda to'q ko'k-qora (#002160) to'rtburchaklar bor: ularning ustidagi qora matn o'qilmaydi. Ro'yxat: `q2/black_blocks.json` ({bet: [[x0,y0,x1,y1], ...]}, pt). Har biri uchun:
1. To'rtburchakni va uning ichidagi **hamma narsani** (matn, rasm, vektor, ichidagi oq/yupqa ramkalar) butunlay olib tashla (`add_redact_annot` + `apply_redactions(images=PDF_REDACT_IMAGE_REMOVE, graphics=PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED, text=PDF_REDACT_TEXT_REMOVE)`; qo'shni bloklarga tegib ketmasin — avval qanday ob'ektlar kesishishini tekshir; kerak bo'lsa rect'ni toraytir). Ko'p qatlamli (bir narsa ikki marta chizilgan) bo'lishi mumkin — render bilan tekshir.
2. Bu bloklar ba'zan oq/och ramkali konteyner ichida: bo'sh qolgan ramka qismini ham yop (ramkani qisqartir yoki olib tashla).
3. **Bo'sh qolgan joyni yop** (foydalanuvchi: *"bo'sh qolgan joyga siljimaydimi? ochiq joylarni boshqattan ko'rib chiq"*): olib tashlangan blokdan **pastdagi** mazmunni yuqoriga siljit (`show_pdf_page(..., clip=...)` bilan betning pastki qismini qayta qurish usuli: `tools/remove_black.py` ni o'qi). Yonma-yon bloklardan biri o'chirilsa — qolganini konteyner kengligiga kengaytir yoki markazla. Sahifa pastida oxirgi blok bo'lsa — joyi bo'sh qoladi, bu normal. Header/footer va bet raqamlariga tegma.
4. Hisobotda har bir o'chirilgan blok uchun ichidagi matnning **to'liq nusxasini** yoz (keyin foydalanuvchi so'rasa qaytarish uchun).

## B. Kesilgan rasmlar
`q2/cutoff_candidates.json` (`page`, `xref`, `bbox`, `edges`): rasm chetida kontent tekis kesilgan joylar. Har bir nomzod va sening betlaringdagi har qanday ko'rinadigan kesilish: **tuzatildi** yoki **kesilish emas (dalil bilan)**. Usullar: sharlar kesilsa `tools/spherefix.py` (`load_image`, `detect_circles`, `complete_spheres`, `place`); boshqa tekis kesilgan alfa-fonli suratlar — chet alfasini so'ndir; katak/chegara uzilsa chiziqni tikla. "Tiklab bo'lmadi" bo'lsa ham tekis kesilgan chet qolmasin.

## C. Sharli (3D "to'p") molekula/atom rasmlarini vektorga o'tkazish
Foydalanuvchi tasdiqlagan: atom ikonkalari va molekula modellari (silliq soyalangan sharlar, oq fonda) PDF gradient obyektlari bilan haqiqiy vektor qilinadi. To'liq usul va qoidalar: `kitob/vec/BRIEF5.md` (o'qi; `tools/vectorize.py`: `propose`, `replace`). Fotosurat, shisha idish, orbitali modellar, diagramma — tegma. Harflar shar ichida: shrift sifatida **STIX Two Text** (`fonts/stix/STIXTwoText-latin.ttf`) ishlat (vectorize.py CMU yo'li o'rnatgan bo'lsa, o'z skriptingda almashtir). Sifat yomonlashsa — raster holida qoldir.

## D. Bo'sh joylar, ustma-ust tushishlar
Qolgan sahifalarni ko'zdan kechir: yon tomondagi teshiklar, bloklar orasidagi 40 pt dan katta bo'shliq, matn ramkadan chiqib ketishi (ustma-ust, kesilish), jadval chiqib ketishi. `q2/gaps.json` yordam beradi. Aniq nuqson bo'lsagina tuzat. Sahifaning pastki bo'sh qismi — tabiiy, tegma. Boshqa betdan blok ko'chirma, bet soni o'zgarmasin.

## Texnik qoidalar
- Hamma matn **STIX Two Text** (`fonts/stix/STIXTwoText-latin.ttf`; qalin kerak emas; indekslar uchun kichik belgi). Yangi matn yozsang: rang mavjud span'dan; asosiy qora, atama/ta'rif ranglari `#0000E6`, ramka/to'ldirish `#01F9C6` oilasi (och: `#9FFDEA`, `#CCFEF4`), kapsula sariq `#FFFF66`, raqam doirasi `#800020`.
- O'zgarmagan betlar bazaga piksel jihatdan bir xil bo'lishi shart (tekshir). Bet soni (sening oralig'ingda) o'zgarmasin.
- Asboblar: `tools/*.py` (o'qi, lekin ularni o'zgartirma — boshqa agentlar ham ishlatadi; o'z nusxangni `q2/` da yarat). Python: pymupdf, pikepdf, numpy, PIL, scipy, cv2.
- Faqat o'z betlaringda ishla; Git'ga tegma; boshqa fayllarni o'zgartirma.

## Natija
- `kitob/q2/parts_a/aK.pdf` — faqat sening betlaringdan, ketma-ket (K — sening raqaming); `doc.select` + `save(garbage=3, deflate=True)`.
- `kitob/q2/parts_a/aK_report.md`: har bir o'zgargan bet uchun (nima edi → nima qilindi); A bandi bo'yicha o'chirilgan bloklarning matn nusxasi; B bo'yicha qaror jadvali; C bo'yicha vektorlangan/o'tkazilgan rasmlar; o'zgarmagan betlar; qolgan nuqsonlar.
- Oldin/keyin PNG: `kitob/q2/render/aK_before_N.png`, `aK_after_N.png` (faqat o'zgargan betlar) — Read bilan ko'rib tasdiqla.
- Oxirida 150 so'zdan oshmagan xulosa.
