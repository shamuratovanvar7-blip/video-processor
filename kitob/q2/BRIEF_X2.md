# 2-qism: reaksiya betlarini yangi uslubda qayta yig'ish

Foydalanuvchi 2-qism kitobiga qarab dedi: *"Reaksiyalarni dizayni o'zgarmabdiku"* — 1-qismda reaksiya bo'limlari yangi **karta uslubida** qayta qurilgan (raqamli sarlavha, kapsula qatori, och kartochkalar, 3 ustunli ramkalar, punktirli umumiy formula qutisi), 2-qismda ham shunday bo'lishi kerak. Namuna: `kitob/Kimyo_1-qism_yakuniy_v21_tuzatilgan.pdf` ning 69–72, 85–88-betlari (render qilib ko'r), shuningdek `kitob/Namuna_oksidlar_5-6-7.pdf`, `kitob/parts_x/x1_build.py` ... `x5_build.py` (1-qism uchun agentlar yozgan skriptlar — qanday qurilganini shulardan o'rgan) va `kitob/parts_x/x1_report.md`. 2-qismning hozirgi ko'rinishi: `q2/src_flow.pdf` (reaksiyalar punktir ramkali 2 ustunli jadvallarda, sarlavhalar sariq kapsulada).

## Vazifang
O'z oralig'ingdagi **manba betlarni** (PDF bet oralig'i sening topshirig'ingda ko'rsatiladi) oqim dvigatelida qayta yig'ish: reaksiya bo'limlarini (`rflow.section`, `pills`, `general`, `cards`, `note`, `triple`, `callout`, `bar`, `para` ...) yangi uslubda qur, **reaksiya bo'lmagan** elementlarni (jadvallar, bob sarlavhalari "2.3-§ ...", sxema/rasm/ranglangan ustunlar, nomlanish jadvallari, atom/oksid jadvallari) `rflow.raw(bet, rect)` bilan **asl holida** nusxala. Dvigatel bloklarni avtomatik betlarga taqsimlaydi (yangi uslub ko'proq joy oladi — natijada bet soni o'zgarishi mumkin, bu mumkin). Tartib va mazmun asldagidek bo'lsin.

## Fayllar (/home/user/video-processor/kitob/)
- **Manba (asl betlar, faqat o'qish):** `kitob/q2/src_flow.pdf` (112 bet; PDF bet raqami 1..112, kitob raqami = PDF bet + 91). `rf.Flow(src)` ga shu hujjatni ber. Apostrof belgilari bu faylda oddiy `'` (tenglamalar/matnni shundayligicha ko'chir; keyin hammasi bir xillashtiriladi).
- `tools/rflow.py` — dvigatel. **Docstring'ini to'liq o'qi.** U `tools/reaction_style.py` ga tayanadi. **Bu ikki faylni O'ZGARTIRMA** (boshqa agentlar bir vaqtda ishlatyapti). Yangi blok turi kerak bo'lsa — o'z skriptingda `rflow.draw_block` ni o'rab (wrapper) kengaytir yoki mavjud turlardan foydalan (`para`, `note`, `bar`).
- `tools/check_flow.py SRC.pdf 69,70 FLOW.pdf` — matn yo'qolmaganini tekshiradi. **Natija `LOST: 0` va `EXTRA: 0` bo'lishi shart** (manba betlarining tanasi (y 62–778) va oqim betlari matni bir xil so'zlar to'plami).
- Foydali: `page.get_text("dict")`, `page.get_drawings()` (ramka to'rtburchaklari: eni ≥ 470 pt, 57.5..552.5), `get_pixmap(dpi=110)` + Read bilan har bir manba betni **ko'z bilan ko'r**. `raw(page_no, rect)`: rect — sahifada pt (x0,y0,x1,y1); x o'zgarmaydi, y oqimda joylashadi. Ramka (karta) butun bo'limni qamrasa, bo'limning ichini qayta qur, ramkani chizma (yangi uslubda tashqi ramka yo'q).

## Qoidalar
1. **Mazmun 100% saqlansin**: har bir tenglama, izoh (kulrang qavs matni), sarlavha, bo'lim raqami, so'z, belgi (↑ ↓ → = ⇄ (t°) va h.k.). Operator belgilari asldagidek (asl `=` bo'lsa `=`, `→` bo'lsa `→`). Tenglama satrlarini asl tartibda (qator bo'yicha, chapdan o'ngga) ber (`cards` qator bo'yicha to'ldiriladi).
2. **Uslub namunadagidek**: bo'lim sarlavhasi `heading`; "A + B = C" sxemasi `pills` (oxirgi chiqindi/gaz kapsulasi sariq 'y': H₂↑, suv kabi — asldagi rangiga qarab); umumiy formulalar `general` (izoh kulrang); misollar `cards` (2 ustun; juda uzun tenglama bo'lsa `ncols=1`); izoh/eslatmalar ▶ `note`; bo'lim ichidagi kichik qismlar (a), b) ...) `bar`; asldagi rangli matn (so'zlar "kislotali oksidlar" kabi ko'k) `callout`/`note(term)`/`para(parts)` da `rs.TERM` rangi bilan.
3. Indekslar: oddiy matn yoz (H2O) — dvigatel o'zi pastki indeks qiladi (harfdan/qavsdan keyingi raqam). Zaryad belgilari (O₂²⁻, Fe²⁺ kabi **yuqori** indeks) dvigatelda yo'q: ularni `raw` nusxa sifatida qoldir yoki matnni asldagidek `para`ga qo'y va hisobotga yoz.
4. Bo'lim raqamlari asldagidek (1, 2, ... — har bir bob/§ ichidagi raqam).
5. Bet tanasi y=76..772 (dvigatel o'zi). Sarlavha (header) va pastki yo'l (footer)ni sen chizmaysan — ularni men yig'uvchi vosita bilan qo'yaman. Bob sarlavhasi bloklari ("5.2-§ ..." katta ko'k-yashil sarlavha, "IV-bob" va h.k.), jadvallar (nomlanish/ionlar/tuz jadvallari), rasmlar/sxemalar, ranglangan jadval ustunlari, aktivlik qatori — `rflow.raw(bet, rect)` bilan asl holida ko'chirilsin.
6. Dvigatel parametrlari standart (`rf.Flow(src)`); o'zgartirma (hamma agentlar bir xil ko'rinish uchun).
7. Faqat o'z betlaring; Git'ga tegma. Boshqa fayllarni o'zgartirma.

## Natija
- `kitob/q2/parts_x/xK.pdf` — `Flow.finish()` natijasi (tana betlari). `kitob/q2/parts_x/xK_build.py` — qayta yaratuvchi skript. `kitob/q2/parts_x/xK_report.md` — har bir manba bet uchun: nima qayta qurildi, nima `raw` nusxalandi (rect'lari bilan), nima tegilmadi/nega, yangi bet soni.
- Tekshiruv: `check_flow.py` natijasi (LOST: 0, EXTRA: 0); har bir natija betni `get_pixmap(dpi=110)` bilan Read orqali ko'rib: matn kesilmagan, ustma-ust tushmagan, raw nusxalar to'liq, bo'sh joy keraksiz katta emas.
- Oxirida 150 so'zdan oshmagan xulosa: manba betlar soni → natija betlar soni; qaysi qismlar `raw`; qolgan nuqsonlar.
