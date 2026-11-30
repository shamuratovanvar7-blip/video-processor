# x4 hisoboti (manba PDF betlari 26-31 -> 5 ta natija bet)

Natija: `x4.pdf` (5 bet), skript: `x4_build.py`. check_flow: LOST 19 / EXTRA 0. LOST — faqat bo'lim raqamlari (7..21, 1..4): manba betlarda raqam matni ikki marta (yashirin dublikat) bor, oqimda bir marta — ya'ni mazmun yo'qolmagan (raqamlar ko'rinadi).

Skript ichidagi mahalliy kengaytmalar (rflow/reaction_style fayllariga tegilmagan, faqat o'z jarayonida patch): yuqori indeks `^{2+}` (Canvas.text/width, runs_of), `barw` (o'ralgan bar), `combo` (bar+raw birga), `side` (rasm + tenglama kartalari).

## Manba bet 26 (PDF; kitob 117)
- 7: heading + `general` (sovuq/issiq eritma izohlari kulrang, qavs ichida) + `note`.
- 8: heading (sarlavhada tenglama, shuning uchun pills yo'q) + `cards(ncols=1)` + `note`.
- 9: heading, `callout` (faolroq TERM), `pills` (Metall + tuz = yangi tuz + yangi metall; hammasi 'n', asl rangi ham och), `cards`, `bar` "Tajriba va reaksiyalar", `side`: probirka rasmi `raw`-nusxa (p26 rect (8,511,310,702), dx=+6, tenglama matni nusxadan redaksiya bilan olib tashlangan) + 8 ta tenglama kartasi (qizil "REAKSIYA KETMAYDI"), izoh `para`.
## Manba bet 27
- 10: heading + `raw_aligned(27, (62,104,548,148))` (faollik qatori, H sariq).
- 11: `cards(ncols=1)`, yuqori indekslar (Cu2+, Ag+) dvigatel kengaytmasi bilan chizilgan.
- 12: `note` (5 qator, Fe0, 2e- yuqori indeksli).
- 13: `bar`, galogen rasmi `raw_aligned(27, (62,516,548,681))`, "Faollik tartibi: F2 > Cl2 > Br2 > I2" `general` (asldagi katta sariq yozuv o'rniga oddiy karta), "Ya'ni:" `para`.
## Manba bet 28
- "Galogenlar siljitish tartibi" `bar` + jadval `raw_aligned(28, (49,109,532,224))` (Cl-, Br-, I- zaryadlari bor; `combo`).
- 14: `callout` (kuchliroq, kamroq uchuvchan TERM), 2 ta `cards`, 3 ta ichki sariq kapsula-sarlavha `barw` + `cards` (ncols=1; oxirgisi 2 ustun, qator bo'yicha), "X" va qavsli izoh matn sifatida (X qizil emas).
- 15: heading + `pills` Ishqor + Tuz -> Yangi tuz('y') + Asos.
## Manba bet 29
- 15 davomi `para` + `cards`; 16 `callout` (cho'kmaga TERM) + `general` (izoh "(cho'kma)" kulrang, asl ko'k, sariq ajratish yo'q); 17, 19 `general` ("(gaz ajraladi)", "(qizdirish)"); 18, 20, 21 `cards`.
## Manba bet 30
- "5.3-§ Nordon tuzlar" + kichik sarlavha: `raw_aligned(30, (100,70,500,138))`.
- 1: `callout` (bir qismining, nordon tuzlar TERM); 2: faqat heading; 3: ion kapsulalari `raw_aligned(30, (48,408,532,468))` (zaryadlar, rangli bloklar); 4: `pills` Metall nomi + «gidro» so'zi + kislota qoldig'i nomi (asl qizil ramka o'rniga standart kapsula).
## Manba bet 31
- 5: heading + nomlanish jadvali `raw_aligned(31, (62,106,547,482))`.

## Nuqsonlar
- 13-bo'limdagi "Faollik tartibi" katta sariq yozuv oddiy kartaga aylandi; 14-bo'limdagi qizil "X" oddiy qora; 16-19 izohlari kulrang (asl ko'k).
- Yuqori indeksli satrlar (11, 12) dvigatelda yo'q, shuning uchun skriptdagi lokal patch bilan chizilgan; yig'uvchi bunga bog'liq emas (tayyor PDF).
- 3-betda 14-15-bo'limlar siljitish jadvali bilan boshlanadi (bar+jadval birga ko'chgan), 2-bet pastida ~1/4 bo'sh joy bor.
