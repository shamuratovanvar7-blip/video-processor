# Qolgan nuqsonlarni tuzatish (vektorlash 2-bosqich)

Foydalanuvchi: *"qolgan nuqsonlarni ham tuzat."* 1-bosqichda (BRIEF5.md) sharli rasmlar vektorga o'tkazildi, lekin ba'zilari o'tkazib yuborilgan yoki kamchiligi bor. Endi har bir agent o'z ro'yxatidagilarni tuzatadi. **Avval BRIEF5.md ni to'liq o'qi** (vositalar, jarayon, qabul mezoni) — bu hujjat faqat qo'shimchalar.

## Fayllar (/home/user/video-processor/kitob/)
- BAZA: `Kimyo_1-qism_yakuniy_v7.pdf` (90 bet; sharli rasmlar vektor, siqilgan). **O'zgartirma**, nusxa ol. Asl rasterlar kerak bo'lsa: `Kimyo_1-qism_yakuniy_v5.pdf` (90 bet, 1-bosqichdan oldingi; shu betlar raster holida).
- 1-bosqich hisobotlari (har bir rasm uchun qaysi aylana/parametr ishlatilgani, nega o'tkazib yuborilgani): `parts_v/v1_report.md … v9_report.md`.
- Vositalar: `tools/vectorize.py`, `tools/vecsphere.py` (docstringlarni o'qi). **`tools/vecsphere.py` va `tools/vectorize.py` ni faqat 1-agent o'zgartira oladi.** Boshqa agentlar kerak bo'lsa ularning nusxasini o'z skript papkangga (scratchpad yoki `kitob/vec/wK/`) ko'chirib, o'sha nusxani o'zgartirsin (yoki vositani import qilib, ustidan o'z funksiyangni yoz) — bir vaqtda tahrir to'qnashmasligi uchun.
- Tayoqchalar (bog'lar): 1-bosqichda 8-betdagi CO₂ va NaCl uchun "alohida gradientli to'rtburchak" bilan chizilgan — shu usulni o'rgan (`parts_v/v1_report.md`, 8-bet; PDF'da: `Kimyo_1-qism_yakuniy_v7.pdf` 8-bet): tayoqcha = ikki sharni bog'lovchi silindr, uzunasiga chiziqli gradient (o'rtada och, chetlarda to'q kulrang), uchlari sharlar ostida qolsin.
- Python: pymupdf, numpy, cv2, scipy, PIL.

## Natija (har bir agent)
- `kitob/parts_w/wK.pdf` — **faqat sen o'zgartirgan betlar** (bazadagi tartibda), `garbage=3, deflate=True`.
- `kitob/parts_w/wK_pages.json` — o'zgartirilgan bet raqamlari ro'yxati (masalan `[8, 41, 42, 51]`), wK.pdf betlari bilan bir xil tartibda.
- `kitob/parts_w/wK_report.md`: har bir nuqson uchun qator: bet, nima edi, nima qilindi, natija (tuzatildi / qisman / tuzatib bo'lmadi + sababi).
- Oldin/keyin PNG (yirik, 250+ dpi, o'zgargan joy): `kitob/render/wK_before_N.png`, `wK_after_N.png` — Read bilan ko'rib tasdiqla. Har bir tuzatish asl rasmga (v5) va qo'shni elementlarga mos bo'lsin; boshqa narsa buzilmasin (o'zgarmagan betlar bazaga piksel jihatdan bir xil bo'lishi kerak — tekshir).
- Faqat o'z betlaringda ishla (boshqa agentlar boshqa betlarni tahrirlayapti). Git'ga tegma. Oxirida 150 so'zdan oshmaydigan xulosa.

## Sifat talabi
"O'tkazib yuborildi" bu safar oxirgi chora: avval ikki-uch xil yondashuvni sinab ko'r (aylanalarni qo'lda berish, `ignore`/`labels`/`shadow`, tayoqcha chizish, rasmning bir qismini vektor + qolganini raster qoldirish, parametrlarni sozlash). Faqat natija asldan aniq yomon bo'lsa — raster qoldir va sababini aniq yoz.
