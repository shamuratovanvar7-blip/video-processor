# x2 — manba betlar 73, 74, 75 (bob "2 Oksidlar") -> x2.pdf (3 bet)

check_flow.py (73,74,75): LOST 0, EXTRA 0 (533/533 token). Natija betlari ko'zdan kechirildi (dpi=110).

## Manba 73 (reaksiya bo'limlari 5, 6, 7, 8 — hammasi qayta qurildi)
Eslatma: betda bo'lim raqamlari 5, 6, 7, 8 (vazifa matnidagi 3/6/7/8 emas), 72-betdan davom yo'q.
- 5 Amfoter oksid + kislotali oksid = tuz: heading, pills (Tuz sariq), cards 2 ustun.
- 6 Amfoter oksid + kislota = tuz + suv: heading, pills (Tuz, Suv sariq 'y'), cards.
- 7 Amfoter oksidlarning reaksiyalari: heading + 3 ta `bar` (1., 2., 3.), har birida pills + cards.
- 8 Amfoter birikmalarning reaksiyalari: heading, kulrang izoh "Tuz: kation + anion – «yurak» qoidasi" (para, GRAY), 2 ta `bar` + pills + cards.
- Pills: dvigatelda faqat 'n'/'y' bor; asldagi "Suv" (ko'k) va "ishqor/asos" (binafsha) ranglari yo'q: Tuz/Suv/tuz/suv/kompleks tuz = 'y', qolganlari 'n'.

## Manba 74 (hammasi raw, x o'zgarmagan — juft bet)
- raw(74, (57,74,553,327)): "3. Oksidlarning xossalari (taqqoslash jadvali)" ramkasi bilan.
- raw(74, (57,352,553,452)): "2.5-§ Peroksidlar va superoksidlar" sarlavhasi + "O–O bog'i ..." izohi.
- raw(74, (57,484,553,513)): ikki yorliq (O2 2-, O2 -) — yuqori indeks zaryadlar uchun raw.
- raw(74, (57,546,553,771)): "1 Umumiy ma'lumot" ikki ustunli kartochka butunlay (zaryad yuqori indeksi, ranglangan "Misollar" qutilari).

## Manba 75
Eslatma: betda faqat 2, 3, 4, 5-bo'limlar bor; "6 Eslab qoling!", "7 Kimyoviy xossalari", "8 Ishlatilishi" bu betda YO'Q (keyingi betlarda), shuning uchun qilinmadi.
- 2 Nomlanishi: heading qayta qurildi; ikki jadval raw `rawx(75,(52,110,528,244))` — toq bet, manba x 14.4 pt chapga siljigan, shuning uchun o'z wrapper'imda +14.4 pt siljitib qo'yildi (jadval ramkasiz, ichki kenglik 67..542).
- 3 Olinishi, 4 Sovuq va issiq suv bilan ta'siri: heading + o'z `duo` bloki (2 ramkali ustun, kapsula yorlig'i "Peroksidlar:" / "Superoksidlar:" ...; oddiy matn qatorlari + tenglama kartalari). Asldagi "metallni kislorodda yondirish", "Metall oksidini oksidlash: 2BaO + O2 → 2BaO2" (ikkiga bo'lingan: matn qator + karta), "Issiq suvda:" matn qatorlari saqlangan.
- 5 H2O2 ning parchalanishi: heading, para, cards(ncols=1) "2H2O2 →(MnO2) 2H2O + O2↑", ▶ note.

## Texnik
- x2_build.py wrapper: `rawx` (x-siljitish bilan raw), `duo` (2 ustunli ramka). rflow.py/reaction_style.py o'zgartirilmagan (rf.draw_block monkeypatch, faqat shu skriptda).
- Manbada bo'lim raqami matn qatlamida ikki marta bor (yashirin dublikat); check_flow 0 chiqishi uchun heading raqami wrapper'da xuddi shu joyga ikkinchi marta (ko'rinmas farq) chiziladi.
- Natija: 3 bet -> 3 bet (73 -> 1 bet, 74 -> 1 bet, 75 -> 1 bet). Nuqsonlar: 74-betdagi raw bloklar orasidagi bo'shliq dvigatel standarti (8 pt); pills'da asl ko'k/binafsha "Suv"/"ishqor" ranglari yo'q.
