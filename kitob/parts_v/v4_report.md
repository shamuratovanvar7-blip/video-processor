# v4 hisobot (betlar 31-40)

v4.pdf: aynan 10 bet (baza 31..40). Vektorlangan rasm guruhlari: **23 ta qayta chizish (3 bet: 34, 36, 38)**, jami ~190 shar. O'tkazib yuborilgani: 31-bet (lupa ichidagi zarrachalar).
Skriptlar (qayta ishlash uchun): /tmp/claude-0/s/{work.py,jobs34.py,jobs36.py,jobs38.py}.

## Vektorlangan (bet, joy pt, sharlar, score, hide_xrefs)
| Bet | Rasm | Joy (pt) | Sharlar | Score | hide_xrefs |
|---|---|---|---|---|---|
| 34 | bug'lanish paneli (8 H2O, 8 soya, strelka qayta chizildi) | 58,113,282,219 | 24 | 4.62 | 851, 853 |
| 34 | reaksiya paneli (O2, 2H2, 2H2O, soya, strelka; "O2" yozuvi qayta chizildi) | 320,113,504,219 | 12 | 5.48 | 852 |
| 36 | H2 / O2 / N2 modellari | 70-245 x 173-199 | 2+2+2 | 5.36/5.56/4.79 | 862 / 866 / 870 |
| 36 | CO2 model | 269,185,311,204 | 3 | 4.15 | 873 |
| 36 | CH4 model (+soya, bog'lar) | 335,173,377.5,207 | 5 | 4.37 | 877 |
| 36 | NH3 model (+soya, bog'lar) | 401,173,445,201 | 4 | 4.23 | 881, 918 |
| 36 | H2S model (+bog'lar) | 469,185,509,208 | 3 | 3.99 | 883, 920 |
| 36 | mayda to'dalar H2 / O2 / N2 (soya + 7 ta oq iz-chiziq) | y 199-237 | 14/12/14 | 3.86/4.73/5.03 | 864 / 868 / 871 |
| 36 | CO2 to'da | 268.5,204.5,310.5,238.3 | 21 | 3.84 | 875, 922 |
| 36 | CH4 to'da | 336,206,377,243.3 | 35 | 3.58 | 879 |
| 36 | NH3 to'da (bog'lar) | 402,199,445.5,237 | 28 | 3.71 | 882, 924 |
| 36 | H2S to'da (bog'lar) | 467.5,206,508.5,244.5 | 21 | 3.08 | 885, 926 |
| 38 | 3 ta CO2 (+soya) | y 474-501, x 105/150/193 | 3x3 | 4.54/5.88/4.52 | 954 |
| 38 | 4 ta NH3 (+soya, bog'lar) | y 474-502, x 334/375/416/456 | 4x4 | 5.11/5.24/5.35/5.11 | 952 |

Izohlar: 36-betda mayda to'dalardagi harakat "iz-chiziqlari" (xira kulrang shtrix) avtomatik topilib vektor chiziq sifatida qayta chizilgan; molekula bog'lari (tayoqchalar) sharlar orasiga kulrang chiziq bilan qo'shilgan. Qatlam tartibi to'dalarda "pastroq shar oldinda" qoidasi bilan o'rnatilgan (asldagi tartibga mos). Vektor ostidan eski rasm qolmagan (render tekshirildi), 34-betdagi yozuvlar (O2, 2H2, reaksiya, 2H2O, suv -> suv) joyida.
Aniqlik: 36-bet CO2 to'dasida bitta shar bir oz oqish rangda (asldagiga nisbatan), boshqa nuqson yo'q.

## Bet bo'yicha
- 31: **o'tkazib yuborildi.** Muz/suv/bug' dumaloq lupa ichidagi 40-60 ta mayda H2O molekulalari ko'k fonli doira va shisha/muz fotosuratiga yopishgan (fon/ramka + fotosurat — butun rasm qoidasi). Tegilmadi.
- 32: yo'q (diagramma: bug'/muz/suv fotosuratlari, strelkalar).
- 33: yo'q (fotosuratlar).
- 34: ha (yuqoridagi 2 panel). Qolgan rasmlar fotosurat.
- 35: yo'q (zanjir fotosuratlari).
- 36: ha (7 model + 7 mayda to'da). Suyuqlik/qattiq/metall rasmlari fotosurat (tegilmadi).
- 37: yo'q (fotosuratlar).
- 38: ha (CO2 x3, NH3 x4).
- 39: yo'q (matn/formulalar).
- 40: yo'q (matn).

Piksel tekshiruvi: 31, 32, 33, 35, 37, 39, 40-betlar bazaga bir xil (diff=0); 34, 36, 38 da o'zgarish faqat vektor to'rtburchaklari ichida.
Oldin/keyin: render/v4_before_34.png, v4_after_34.png, v4_before_36.png, v4_after_36.png, v4_before_38.png, v4_after_38.png (200 dpi).
