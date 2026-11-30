# a3 hisobot — PDF betlari 57–84 (kitob betlari 148–175)

Natija: `q2/parts_a/a3.pdf` (28 bet, s3.pdf bazasidan). Ishchi skriptlar: `q2/a3_stageA.py` (A), `a3_stageB.py` (B), `a3_fit82.py` + `a3_stageC.py` (C), `a3_stageD.py` (D). Oldin/keyin: `q2/render/a3_before_N.png`, `a3_after_N.png` (N = PDF bet, 110 dpi).

## A. O'chirilgan qora bloklar (to'liq matn nusxasi)
Har bir blokning ustidagi to'q ko'k to'rtburchak, uning Square annotation'i (alohida ob'ekt edi, o'chirildi) va ostidagi hamma narsa olib tashlandi. Bo'sh joy yopildi (tagidagi mazmun yuqoriga surildi, karta ramkasi qisqardi; ramka burchagi kesilmaydi).

- **60-bet (kitob 151)**
  1. Sarlavha ostidagi kichik sarlavha: `Umumiy g'oya va algoritm` — pastdagi karta 18 pt yuqoriga.
  2. Karta ichidagi "1" doirasi + sariq chip: `1` `Asosiy g'oya` — 22.5 pt yuqoriga (karta qisqardi).
- **64-bet (155)**: karta chipi `1` `Ma'nosi` — 21.5 pt yuqoriga; pastdagi 2 ta karta ham siljidi.
- **65-bet (156)**: pastdagi to'liq karta (ramka bilan):
  `7` `Ahamiyati`
  - Kimyoviy birikmalarning tarkibini tushunishda muhim.
  - Elementlarning bir necha birikmalari orasidagi munosabatni ko'rsatadi.
  - Atom-molekulyar nazariyaning muhim dalillaridan biri hisoblanadi.
  (joyi bo'sh qoldi — sahifa oxiri)
- **66-bet (157)**: `164-masala: jadval bo'yicha X ni toping` (sarlavha ostidagi yozuv) — hamma karta 18 pt yuqoriga.
- **79-bet (170)**: sahifa pastidagi karta `12` `Eslab qoling`:
  - Unum faqat mahsulotga nisbatan hisoblanadi; mol nisbatlari tenglama koeffitsiyentlaridan olinadi.
  - Agar ikkala reagent miqdori berilgan bo'lsa, avval yetishmaydigan modda aniqlanadi va hisob shu modda bo'yicha olib boriladi.
  - Hajm bilan ishlaganda faqat gazlar uchun Vm = 22,4 L/mol (n.sh.) ishlatiladi.
  - Qo'shimchasi bor reagentda avval toza modda massasi topiladi, so'ngra unum qo'llanadi.
  - Bosqichlarning unumi ko'paytiriladi, qo'shilmaydi.
  - (ichki quti) Diqqat! Masalada «unum» mahsulotga tegishli bo'lsa, reagent massasini topishda bo'linadi (m_nazar = m_amal · 100 / η), mahsulot massasini topishda esa ko'paytiriladi. Shu ikkisini aralashtirib yuborish eng ko'p uchraydigan xato!
- **80-bet (171)**: butun sahifa kartasi `13` `Mashqlar` (sahifada faqat header/footer qoldi; bet soni o'zgarmadi):
  1. 100 g CaCO3 parchalanganda unum 90% bo'lsa, necha litr CO2 (n.sh.) ajraladi? A) 22,4 B) 20,16 C) 17,92 D) 11,2
  2. 5,6 g temir oltingugurt bilan qizdirilganda 7,04 g FeS hosil bo'ldi. Reaksiya unumini (%) toping. A) 70 B) 75 C) 80 D) 90
  3. 11,2 L (n.sh.) N2 dan sintezda 5,6 L (n.sh.) NH3 olindi. Unumni (%) toping. A) 25 B) 50 C) 20 D) 40
  4. Unumi 50% bo'lgan sintezda 34 g NH3 olish uchun necha gramm N2 kerak? A) 28 B) 112 C) 56 D) 84
  5. 180 g glukozaning spirtli bijg'ishida 82,8 g etanol olindi. Unumni (%) toping. A) 80 B) 85 C) 95 D) 90
  6. 24,6 g nitrobenzol olish uchun atsetilendan benzol (unum 75%), so'ng nitrolash (unum 80%) o'tkazildi. Zarur atsetilen miqdorini (mol) toping. A) 0,5 B) 1 C) 2 D) 1,5
  7. Tarkibida 20% qo'shimcha bo'lgan 200 g texnik CaC2 suv bilan to'liq reaksiyaga kirishdi. Necha litr (n.sh.) atsetilen hosil bo'ladi? A) 44,8 B) 64 C) 56 D) 70
  8. 40 g texnik ohaktosh xlorid kislota bilan reaksiyaga kirishib, 7,84 L (n.sh.) CO2 ajratdi. Ohaktosh tarkibidagi CaCO3 ning massa ulushini (%) toping. A) 75 B) 87,5 C) 80 D) 92,5
  9. Tarkibida 10% qo'shimcha bo'lgan 100 g texnik CaCO3 dan (unum 80%) necha gramm CaO olinadi? A) 50,4 B) 56 C) 40,32 D) 45,36
  Javoblar: 1-B, 2-C, 3-A, 4-C, 5-D, 6-B, 7-C, 8-B, 9-C

## B. Kesilgan rasmlar — qaror jadvali
| Bet | Rasm (bbox pt) | Qaror |
|---|---|---|
| 81 | gaz zarrachalari qutisi (353,442) | kesilish emas: o'ng/chap devor to'liq, eng chetki ustun oq; faqat pastdagi 5 qator och-ko'k chiziq oqartirildi |
| 81 | kolba (89,682), sharcha (331,682) | tuzatildi: pastki 17 qatorli och-ko'k tekis chiziq (artefakt) oqartirildi |
| 81 | bulut (439,682) | tuzatildi: yuqori tekis kesilish (15% kengligi) 40 px silliq so'ndirildi + pastki chiziq oqartirildi |
| 81 | porshenli silindr (193,682) | kesilish yo'q (chetlar oq) |
| 82 | avtomobil tutuni (469.5,639) | tuzatildi: o'ng chetdagi tekis kesilgan quvur 60 px so'ndirildi (tiklab bo'lmaydi) |
| 82 | sharlar (183,624) | pastki chetdagi ingichka ip uchlari so'ndirildi |
| 83 | alanga/gorelka (206,166), (206,230), (204,289) | tuzatildi: chap chetdagi shlang kesilishi so'ndirildi; 925 da yuqori chiziq oqartirildi |
| 83 | razryad trubkasi (202,349) | tuzatildi: chap/o'ng kesilgan uchlar so'ndirildi, yuqoridagi chiziq oqartirildi |
| 83 | probirkalar (208,400) | kesilish emas (probirkalar to'liq ko'rinadi, chet faqat oqimtir soya) |
| 83 | "Gaz" idish (205,490) | tuzatildi: yuqoridagi 71 qatorli och-ko'k to'rtburchak artefakt oqartirildi (strelka qoldi) |
| 84 | "Ishqordan keyin" idishi (449,109) | tuzatildi (spherefix): o'ng devori yo'q va O2 shari chetda kesilgan edi — shar to'ldirildi, o'ng devor chap devor akslantirilib tiklandi, atrofdagi och-ko'k tasma oqartirildi |
| 84 | boshqa 3 idish | kesilish yo'q |
Rasmlar JPEG q94 bilan qayta yozildi.

## C. Vektorlangan (82-bet, 13 ta, hammasi `score` 7–13; shar aylanalari masofa-transformi bilan topilgan)
H2 887 (2 shar, 7.0), O2 889 (10.2), N2 891 (11.2), Cl2 893 (11.7), F2 895 (9.4), O3 897 (3 shar, 9.8), CO2 899 (3, 10.6), CO 901 (10.8), NH3 903 (4 shar + 3 ta ko'k tayoqcha, 10.1), CH4 905 (5 shar + 4 tayoqcha; yuqori va pastki H tekis kesilgan edi — to'liq qayta chizildi, 12.9), SO2 907 (8.6), H2S 909 (o'ng H kesilgan edi — to'liq shar + rect o'ngga 60 px kengaytirildi, 9.6), NO2 911 (3 shar + 2 tayoqcha, 10.2). Shar ichida harf yo'q. Tayoqchalar (bog'lar) vektor chiziq bilan qo'lda chizildi.
O'tkazib yuborilgan (tegilmadi): 81-bet — zarrachali quti (strelkalar), kolba, silindr, sharcha, bulut (shisha/diagramma); 82-bet fotolar (osmon, sharlar, gorelka, stakan, tutun); 83-bet fotolar; 84-bet — 4 ta idish (shisha idish ichida mayda molekulalar). 65-bet CO/CO2/N2O doirachalari asl vektor.

## D. Boshqa tuzatishlar
- 67-bet: "kartoshka" yozuvi doiradan chiqib turardi — STIX bilan 8.6 pt ga kichraytirildi, markazlandi.
- Boshqa betlarda aniq nuqson (teshik, ustma-ust) topilmadi. Mayda, tegilmagan kuzatuvlar: 81-bet "Misollar va ko'rinishi" katagi 2-uyasi (silindr) boshqalardan past; 81-bet 2-karta chap ustuni ostida ~50 pt bo'sh joy (asl dizayn); 59-bet o'ng quti chapdagidan past.

## O'zgarmagan betlar (bazaga piksel jihatdan bir xil, tekshirildi)
57, 58, 59, 61, 62, 63, 68–78. O'zgargan: 60, 64, 65, 66, 67, 79, 80, 81, 82, 83, 84.

## Qolgan nuqsonlar
- 80-bet endi bo'sh (header/footer), 79 va 65-betlar pastida katta bo'sh joy (blok o'chirilgani uchun).
- 60 va 64 betlarda kartalar raqamlari ketma-ketligi uzildi (o'chirilgan "1" kartasi/chipi).
- 83/84 dagi lab. asboblari tekis kesilgan joylari tiklanmadi, faqat silliq so'ndirildi.
