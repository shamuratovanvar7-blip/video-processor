# x2 hisobot (manba betlar 14-19, kitob 105-110, bob 4 "Kislotalar") -> 6 bet

Qayta qurildi (rflow + o'z wrapper'lar x2_build.py ichida: group, tri, ecard, mtab, ncards, rawn):
- p14: "Asosli oksid + kislota" va "Asos + kislota": subhead + pills (suv = 'y') + 3 ustunli ramka (tri: a/b/c kapsula, ko'k oksid/asos ro'yxati, 5 tenglama, uzun tenglamalar 2 qatorga o'raladi). Ikki tashqi ramka chizilmadi.
- p15: "Aniq misollar" (subhead + cards 2 ustun); 1-bo'lim (cards + ▶ note), 2-bo'lim (note + cards ncols=1).
- p16: 3-bo'lim: bar + 3 ta ecard (tenglama + ko'k izoh «...» + 2 ta rasm raw ko'rinishida: p16 (460,140,494,175),(500,140,534,175) va y=190, 240 qatorlari); 2. Metallmas jadvali mtab (kartochkali jadval, X kataklar ko'k, "→t" dagi yuqori indeks t qo'lda chizilgan).
- p19 (+p18 pastki): "Kislotali yomg'irlar" heading + bar'lar + ncards (ko'k raqamli 3 reaksiya, ⇄ saqlangan) + 4 ta ▶ note (zarar).

raw (aligned, dx avtomatik):
- p15 (41.8,236,539.5,336): 4.7-§ bob sarlavhasi + "Metallmaslar bilan ta'siri"
- p17 (41.8,73,539.5,172): 4.8-§ bob sarlavhasi + "HCl, HNO3 va H2SO4"
- p17 (41.8,195.5,539.5,400): 1 Xlorid kislota; p17 (41.8,426.5,539.5,638.5): 2 Nitrat kislota (reaksiya emas: ishlatilishi, molekula rasmi, kapsulalar)
- p18 (56,73.2,553.8,322): 3 Sulfat kislota; p18 (66.5,409,543,738): yomg'ir sxemasi rasmi.
Bo'lim raqamlari manbadagi qora+oq ikki qatlamli matn; raw nusxada bittasi tushib qolgani uchun ko'rinmas (render_mode=3) dublikat qo'yildi (check_flow LOST 0 uchun).

check_flow: source 922 token, flow 922; LOST: 0, EXTRA: 0.
Nuqsonlar: p14 da banner sarlavhalar ("Asosli oksid + kislota" va b.) raqamsiz bo'lgani uchun `subhead` (ko'k) ishlatildi; 3-bet pastida ~25% bo'sh (4.8-§ sarlavhasi 1-bo'lim bilan birga ko'chdi), 6-bet ~25% to'lgan. Zaryad indekslari yo'q. Bet soni: 6.
