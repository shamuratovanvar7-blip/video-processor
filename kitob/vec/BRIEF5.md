# Sharli rasmlarni (atom / molekula modellari) vektorga o'tkazish — barcha betlar

Foydalanuvchi 5 ta namunani ko'rib tasdiqladi ("juda zo'r") va aytdi: **barcha betlarda shunday qil**. Maqsad: kitobdagi sharli (3D "to'p") rasmlarni — atom ikonkalari, molekula modellari, gaz/suyuqlik/qattiq modda zarrachalari sxemalari — PDF'ning o'z gradient obyektlari bilan **haqiqiy vektor** qilib qayta chizish (aniq chet, kichik hajm).

## Qaysi rasmlar vektor bo'ladi, qaysilari yo'q
- **Ha:** silliq soyalangan sharlar (bir yoki bir nechta, bir-birini qisman yopishi mumkin), tekis/oq fonda: H₂O, CO₂, NH₃, O₂, N₂, H₂, CH₄, H₂S modellari; harfli atom ikonkalari (H, C, N, O, Na, Al, Ca, Fe ... shar ichida harf); 5-, 8-, 34-, 36-, 38-, 41-, 42-, 43-, 44-, 50-, 51-, 56-betlardagi zarrachalar sxemalari (mayda sharlar to'dasi ham — har bir mayda molekula alohida doira to'plami).
- **Yo'q (tegma):** fotosuratlar (shakar, tuz, metallar, jihozlar, odam, o'simlik, muz va h.k.), shisha idish/kolba/stakan, 3D bo'lmagan oddiy ikonkalar, orbitali atom modellari (yadro+orbita chiziqlari), diagramma/strelka rasmlari, bar chart. Shubhada — tegma, hisobotga yoz.
- Rasm sharlardan tashqari narsalarni ham o'z ichiga olsa (masalan soya, harf, chiziq): soyani `shadow=` bilan, harfni `labels=` bilan qayta chiz; boshqa narsa (oq fondagi shtrix, yopishgan boshqa rasm) bo'lsa — butun rasmni o'tkazib yubor.

## Vositalar (/home/user/video-processor/kitob/)
- `tools/vectorize.py` — ASOSIY. Docstring'ini to'liq o'qi. `propose(doc, page, rect_pt, png=...)` Hough nomzod aylanalarni va tekshirish rasmini beradi; `replace(doc, page, rect_pt, circles=[(cx,cy,r)...], hide_xrefs=[...], shadow=..., labels=[...], ignore=[...], check_png=...)` sharlarni o'lchab, eski rasmni sahifadan olib tashlab, vektorni xuddi shu to'rtburchakka chizadi va **o'xshashlik xatosi** (`score`, 0–255; kichik yaxshi) qaytaradi. `score > 22` bo'lsa o'zi qo'llamaydi.
- `tools/vecsphere.py` — ichki (gradient o'lchash, qatlam tartibi, yaltiroq dog'). Kerak bo'lsa `stroke_frac`, `spec_scale`, `refine_span` ni sozla.
- Namunalar: `vec/vektor_namunalar.pdf`, `tools/vec_showcase.py` (H₂O, CO₂, NH₃, suv, O₂ — qanday aylana tanlanganini shu yerda ko'r).
- BAZA: `Kimyo_1-qism_yakuniy_v5.pdf` (90 bet). **O'zgartirma** — nusxa ol (`pymupdf.open(...)`; o'z nusxangda ishla). Python: pymupdf, numpy, cv2, scipy.

## Jarayon (har bir bet uchun)
1. Betni render qil (`get_pixmap(dpi=120)`) va **ko'z bilan ko'r**. Sharli rasmlar ro'yxatini tuz.
2. Har bir rasm uchun joyini (sahifa pt to'rtburchagi) va uni tashkil qiluvchi **xref**larni aniqla: `page.get_images(full=True)` + `page.get_image_rects(xref)` yoki `page.get_image_info(xrefs=True)`. **DIQQAT:** maket bosqichida qayta qurilgan sahifalarda (13, 16, 23, 32, 33, 41, 42, 44, 45, 46, 48, 50, 51, 52, 56, 57, 61–63, 82–90) bir xil rasm yashirin holda ko'p marta (ichma-ich forma obyektlarida) chizilgan bo'lishi mumkin — shuning uchun to'rtburchakni **sahifaning haqiqiy ko'rinishidan** (render) tekshirib ol: bir nechta joylashuv ichidan ko'rinadigani kerak. Bir joyda bir nechta qatlam bo'lishi mumkin (asl rasm + tuzatish qatlami) — hammasini `hide_xrefs`ga kirit; shu xref boshqa sahifada/boshqa rasm sifatida ham ishlatilsa (`delete_image` hamma joylashuvni o'chiradi) bu ham sening oralig'ingda to'g'ri bo'lishi shart (ikkalasi ham vektorga o'tadi yoki ikkalasi ham kerak emas); aks holda xatoga yo'l qo'yma — tekshir.
3. `propose` bilan aylanalarni topib overlay PNG'ni Read bilan ko'r. Kerakli sharlarni tanla (ortiqcha Hough aylanalarini tashla, yetishmaganlarini qo'lda qo'sh). Aylana — to'liq shar chegarasi (qisman yopilgan sharning yopilgan qismi ham ichida). Faqat sharlar; hammasi **reference piksel** koordinatalarida.
4. `replace(... check_png=...)`: tekshirish rasmiga (chapda asl, o'ngda vektor) qara. Qabul mezoni: sharlar joyida, rang/yaltiroq dog'/kontur asl bilan o'xshash, qatlam tartibi to'g'ri (qaysi shar oldinda), soya/harf bor. `score` odatda 4–12. Yomon chiqsa: aylanani tuzat, `stroke_frac`/`spec_scale`ni sozla, `ignore=`ni (harf joyini) qo'sh. Baribir yomon bo'lsa — rasmni o'tkazib yubor va sababini yoz (xira/o'zgacha uslub, shisha shaffofligi, murakkab to'da).
5. Natijada eski rasm sahifada qolmaganini (render) va boshqa hech narsa o'zgarmaganini (qo'shni matn/ramka/rasm) tekshir. Vektor tagida eski rasmning qismi ko'rinib qolmasin.
6. Sharlarning ichidagi harflar (H, C, ...) `labels=` bilan CMU Serif Roman'da chizilsin (`vectorize.py` shrift yo'li o'rnatilgan): rang (oq/to'q) va hajm asldagiga mos. Harf pastki indekslari (₂) shriftda yo'q — kerak bo'lsa kichik raqamni alohida chiz.

## Natija
- `kitob/parts_v/vK.pdf` — faqat sening betlaringdan (ketma-ket, aynan o'sha bet soni), `doc.select([...])` + `save(garbage=3, deflate=True)`.
- `kitob/parts_v/vK_report.md`: har bir vektorlangan rasm uchun qator (bet, joy pt, sharlar soni, score, hide_xrefs); **o'tkazib yuborilganlar va sababi**; bet bo'yicha qisqa izoh. Boshqa betlarda sharli rasm yo'q bo'lsa — "yo'q" deb yoz.
- Oldin/keyin PNG: `kitob/render/vK_before_N.png`, `vK_after_N.png` (yirik, 200+ dpi, faqat o'zgargan betlar) — Read bilan ko'rib tasdiqla.
- Piksel jihatdan o'zgarmagan betlar (rasm yo'q) bazaga bir xil bo'lishi kerak (tekshir).
- Oxirida 150 so'zdan oshmaydigan xulosa (nechta rasm vektorlandi, nechta o'tkazib yuborildi).

## Qoidalar
- Faqat o'z betlaringda ishla (boshqa agentlar boshqa betlarni tahrirlayapti). Git'ga tegma.
- Sifat birinchi o'rinda: noaniq yoki yomonlashgan natijani QO'LLAMA. Foydalanuvchi aniq ko'rinishni xohlaydi, lekin asldan yomon bo'lsa — rasmni raster holida qoldir.
- Fayl hajmi: vektor odatda 2–6 KB; juda ko'p mayda doira (>60 ta) bo'lsa ham maqbul.
