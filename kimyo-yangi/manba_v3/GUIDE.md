# NEOKIMYO v3 — "Jasur plakat" dizayn qo'llanmasi (BARCHA agentlar uchun majburiy)

Foydalanuvchi (1) sokin "toza veb-dizayn"ni ham, (2) "AI qilgan ko'rinadi"ni ham rad etdi. U C yo'nalishini tanladi: JASUR, GRAFIK PLAKAT uslubi. Maqsad: kitobni ko'rgan ustoz "buni haqiqiy ijodkor dizayner qilgan" desin. Har sahifada bitta kuchli grafik g'oya, kitob bo'yicha esa XILMA-XILLIK bo'lsin (hamma sahifa bir qolipdan chiqmasin).

## Papkalar (W4 = /tmp/claude-0/-home-user-video-processor/5fc9adae-55f5-581d-9ba1-795ec71d98b4/scratchpad/work4)
- W4/design.css — YAGONA tizim. O'ZGARTIRMA. Avval to'liq o'qi.
- W4/v2/pAA-BB.html — oldingi (v2) variant: MATN, jadval, formula, rasm yo'llari va tuzilishi (semantik klasslar). Mazmun manbai.
- W4/frag/pAA-BB.html — hozir v2 ning nusxasi (yangi CSS ostida ko'rinadi, lekin yaxshi emas va ko'pi sig'maydi). SEN SHU FAYLNI TO'LIQ QAYTA YOZASAN (rejimda ishla: o'qi, qayta loyihala, yoz).
- W4/crops/ (tayyor qirqimlar), W4/img/ (embedded rasmlar), W4/st/ (tayyor stikerlar: 1tree,1rabbit,1rock,1drop,1cup,1spoon,1ball,1pen,2ice,2water), W4/pages/p-NN.png (manba 80dpi), W4/hi/p-NN.png (manba 200dpi), W4/txt/pNN.txt.
- W4/tools/sticker.py — rasmdan oq fonni olib stiker yasaydi (qo'llanishi fayl boshida). Yangi qirqimlar/stikerlar: crops/nAA_*.png, st/nAA_*.png (AA = boshlang'ich sahifang).
- Tekshirish: `cd W4 && node build.js pAA` → preview_pAA.pdf + OVERFLOW ro'yxati. Keyin `pdftoppm -r 70 -png preview_pAA.pdf chk_pAA` va PNG larni Read bilan ko'r.

## Sahifa tuzilishi (avtomatik)
- Chap tomonda 36mm rangli ustun (rail): bob raqami, vertikal bob nomi, sahifa raqami — build qo'shadi. O'zing yozma. Kontent maydoni: chapdan 48mm, o'ngdan 14mm, ya'ni ~148mm kenglik (A4 210mm), yuqoridan 14mm, pastdan 13mm.
- Rang mavzusi bobdan olinadi: I bob binafsha+limon, II bob qizil+sariq, III bob zumrad+pushti. Faqat var(--c1) (asosiy), var(--c2) (urg'u), var(--c3), var(--t1) (och fon), var(--k) (to'q) dan foydalan — shunda rang mavzu bilan avtomatik almashadi.
- data-chapter: "I bob · Kimyoning asosiy tushunchalari" | "II bob · Oksidlar" | "III bob · Asoslar". Chap ustunda ko'rinadi. O'zgartirma.
- Bob ochilish sahifalarini men yasayman. Yangi bob sening oralig'ingda boshlansa, v2 faylingda turgan `<section class="page opener-slot" data-opener="II"></section>` ni saqla.
- Fragment fayli faqat `<section class="page" data-chapter="...">` lardan iborat (html/head/body yo'q).
- Maxsus CSS: fragment boshida <style> da, faqat `z{AA}-` prefiksi bilan (v2 dagi z-klasslar turaveradi, ammo ularni C uslubiga moslab qayta yoz). Umumiy klasslarni qayta belgilama.

## Tayyor komponentlar (design.css)
§ sarlavha `.sect` (katta c1 raqam + 28pt sarlavha), `h2.plain`, `h3.it` (`.n` indeks bilan), `h4`, `.def` (ulkan ta'rif; `<b>`/`.term` marker bilan belgilanadi), `.ex`, `.note` (och fon), `.warn` (to'q blok), `.key`/`.rule` (urg'u rangli blok, o'ng chetga chiqib ketadi), `.quote`, `.formula`, `.eqs/.eq` (reaksiyalar; strelka `<span class="ar">→</span>`), jadval (ustunlari c1 yozuvli, ink chiziqli; `td.sym`), `ul.list/ol.list`, `.main-aside/.aside`, `.g2/.g3/.g4`, `.fig/.strip/figcaption`, `.tag`, `.big` (katta raqam/belgi), `.arch/.circ/.pillsh` (rasm uchun shakl) va `.bg1/.bg2/.bg3/.bgp/.bgm` (shakl fonlari), `.bleed`.

## IJODIY QOIDALAR (eng muhimi)
Maqsad — yaratuvchi qo'li sezilsin. "AI qilgan" ko'rinish belgilari: har joyda bir xil kartochka-quti, mayda pala-partish bezak, bir xil tuzilishli sahifalar, yumshoq gradient/soya, o'rtacha ranglar.
1. HAR SAHIFADA bitta KUCHLI g'oya (1–2 ta, ortiq emas): ulkan ta'rif (20–26pt) ; fonda katta element belgisi/raqam (masalan "H₂O", "118", "Z", "mol") ni c3/t1 rangda sahifa chetidan kesib chiqarish ; fotolarni arka/doira/kapsula shakllar ustida stiker qilib joylashtirish ; to'liq kenglikdagi urg'u rangli (c2) blok ; ulkan raqamli statistika.
2. XILMA-XILLIK: ketma-ket ikki sahifa bir xil tuzilishda bo'lmasin. 1 ustun / 2 ustun / asimmetrik 2:1 / to'r / diagonal tasma / ulkan sarlavha — almashtirib tur. Siljitish va ustma-ust qo'yish (manfiy margin, nisbiy joylashuv) ishlat. Kichik burilish (-3°…+3°) faqat stiker/yorliq uchun, matn uchun emas.
3. RANG: faqat var() lar. Bir sahifada ko'pi bilan 3 ta rang bloki. Kimyoviy ma'noli ranglar (cho'kma, indikator) bundan mustasno — ular manbaga aniq mos bo'lsin.
4. TIPOGRAFIYA: sarlavhalar Bricolage 800 (siqiq, kuchli), matn Grotesk 500 9.4–10pt, formulalar Bricolage. Matn 8.6pt dan kichik bo'lmasin (jadval yozuvi 8pt gacha mumkin). Formula, indeks, daraja, kasr ANIQ va o'qiladigan bo'lsin: ijodiylik o'qilishga halaqit qilmasin.
5. RASM: foto/ob'ektni oq fon bilan rangli shakl ustiga qo'yma — stiker (tools/sticker.py) qil. Diagramma/molekula modellari (oq fonli) oq maydonda qolsin. Rasm kichkina bo'lib qolmasin (kamida 28–40mm).
6. Qaytariladigan elementlar (jadval, ro'yxat) toza va tartibli; ijodiylik sarlavha, ta'rif, rasm va ajratib ko'rsatilgan bloklarda bo'lsin.
7. To'ldirish: har sahifa 88–100% to'lgan bo'lsin. Sig'masa yangi sahifa och; bo'sh qolsa rasmlarni kattalashtir / ulkan sarlavha / urg'u bloki qo'sh (faqat manbada bor mazmundan; yangi ma'lumot qo'shma).
8. MAZMUN 100% SAQLANSIN: matn, formula, raqam, misol, jadval qatori, rasm. Imlo: o‘ g‘ (U+2018), ta’rif (U+2019). Hech narsani tushirma, ma'noni o'zgartirma.
9. Taqiq: border-radius (faqat .arch/.circ/.pillsh), box-shadow, gradient, emoji, kichik bezak-quti.

## Tekshirish (majburiy)
1. `node build.js pAA` → OVERFLOW bo'sh.
2. PNG larni Read bilan ko'r; manba (W4/pages/p-NN.png) bilan matn to'liqligini solishtir; kamida 2 marta iteratsiya.
3. Faqat o'z fayllaringni yoz (frag/pAA-BB.html, crops/nAA_*, st/nAA_*).
4. Hisobot — 5 qatorgacha: fayl, sahifa soni, tushirilgan/shubhali joy, qaysi sahifalarda qanday g'oya ishlatilgani.
