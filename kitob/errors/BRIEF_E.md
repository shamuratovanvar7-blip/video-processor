# Kitobdagi imloviy va kimyoviy xatolarni topish

Fayl: `/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v20_kapsula.pdf` (91 bet, o'zbek tilida (lotin) umumiy kimyo darsligi, "Neokimyo", 1-qism: 1-bob asosiy tushunchalar, 2-bob oksidlar, 3-bob asoslar). Sen o'z betlaringdagi **xatolarni TOPASAN** (hech narsani tuzatma, PDF'ni o'zgartirma).

## Qanday o'qiysan
- `pymupdf`: `page.get_text()` — matn qatlami (indekslar oddiy raqam bo'lib chiqadi: H2O = H₂O; zaryad/daraja belgilari ham oddiy). Aniq ko'rinish uchun har bir betni `page.get_pixmap(dpi=110)` bilan render qilib **Read bilan ko'r** (formulalardagi indekslar, jadval ustunlari, ranglar, rasmlardagi yozuvlar matn qatlamida yo'q — ularni render orqali o'qi).
- Bet raqami = PDF bet raqami (1..91), bet pastidagi raqam bilan bir xil.
- Muhit: Python + pymupdf bor; tenglama muvozanatini tekshirish uchun o'zing kichik skript yoz (atom hisobi).

## Nimani qidirasan
**A. Kimyoviy xatolar** (eng muhimi):
- Formula xatolari (noto'g'ri indeks/valentlik: masalan Na²O, FeO₃ o'rniga Fe₂O₃), noto'g'ri element belgisi/nomi (Aluminiy/Alyuminiy, Kaltsiy/Kalsiy ...), oksid/asos/kislota/tuz nomlari va klassifikatsiyasi.
- **Tenglamalar muvozanati** (har bir tenglamada atomlar soni chap=o'ng), koeffitsientlar, reaksiya mahsulotlari to'g'riligi, reaksiya shartlari (t°, katalizator), gaz ↑ / cho'kma ↓ belgilari.
- Oksidlanish darajasi va valentlik qiymatlari, zaryadlar, molyar massa va hisoblash natijalari (masalan "1 mol H₂SO₄ = 98 g"), Avogadro soni (6,02·10²³), formulalar (n = m/M, N = n·N_A, V = n·V_m va h.k.), masala yechimlari va javoblari.
- Moddalarning xossalari (rangi, agregat holati, eruvchanligi, zichligi), tabiiy nomlari (kvars SiO₂, pirolyuzit MnO₂, surik Pb₃O₄, kaustik soda NaOH, soda Na₂CO₃, ohak, gips ...), ta'rif va qoidalar (toza modda/aralashma, oddiy/murakkab modda, amfoterlik, indikator ranglari).
- Matn va formula/jadval/rasm o'rtasidagi ziddiyat; bir bet ichida yoki betlar orasida o'zaro ziddiyat.
**B. Imloviy xatolar:** harf/so'z xatolari, noto'g'ri yozilgan atamalar, tutuq belgisi va o‘/g‘ (o‘zbek lotin imlosi), bosh/kichik harf, qo'shma so'z/ajratib-chiziqcha, tinish belgilari, takrorlangan yoki tushib qolgan so'z, ikki xil yozilish (bir atama turli betlarda ikki xil), grammatika va uslubiy noaniqliklar, shrift/belgi muammolari ("?", kvadrat, noto'g'ri belgi).
Eslatma: kitobda tutuq belgisi ikki xil ko'rinishda uchrashi mumkin (‘ ’ ʻ ʼ '); bunday **belgi aralashmasi** haqida har bir agent faqat **bitta umumiy qator** yozsin (qaysi so'z/betlarda), har bir uchrashuvni alohida sanama.

## Oldin tuzatilgan (qayta xabar berma)
O'zgartirilganlar: ρ belgisi (6-bet), fosfor rasmlari tartibi (11), Distillyator (22), suyuqlikka (35), Kalsiy (41), qum donasi (46), 1 mol H₂SO₄ da (59), kvars SiO₂ / pirolyuzit MnO₂ / surik Pb₃O₄ (66), N₂O₃ ko'k / N₂O₅ oq (68), kislota/ishqor ± jadvali (74), superoksid (74–75), 2BaO + O₂ = 2BaO₂ (75), kaustik soda (80), Fe(OH)₂/Mn(OH)₂ oq (85), metilzarg'aldoq to'q sariq (87), formulalardagi pastki indekslar (67, 68, 80, 90, 91). Bular endi to'g'ri bo'lishi kerak: agar hanuz xato ko'rsang — xabar ber.

## Natija (har bir agent)
`kitob/errors/eK.md` — Markdown jadval, har bir topilma bir qator:
| № | bet | iqtibos (aniq matn/formula, qaysi joyda) | tur (kimyo / imlo / raqam / atama / tinish / belgi / uslub) | nima noto'g'ri (qisqa) | to'g'ri variant | ishonch (yuqori / o'rta / past) |
- **Yuqori** = aniq xato (dalil bilan); **o'rta** = ehtimoliy; **past** = shubha. Taxmin qilma: noaniq bo'lsa "past" deb belgila va sababini yoz.
- Har bir tenglama uchun muvozanat tekshirilganini yoz: oxirida "Tekshirilgan tenglamalar: N ta, nomuvofiq: M ta" (nomuvofiqlari jadvalda).
- Oxirida: o'z oralig'ingdagi betlar ro'yxati va "xatosiz betlar" (aniq ko'rilgan, xato yo'q).
- Javob sifatida 120 so'zdan oshmaydigan xulosa: nechta topilma (yuqori/o'rta/past) va eng muhim 3 ta.
- Faqat o'z betlaringni ko'r, hech qaysi faylni (PDF ham) o'zgartirma, Git'ga tegma. Faqat `kitob/errors/eK.md` yoz.
