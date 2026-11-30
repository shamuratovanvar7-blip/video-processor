# b2 hisoboti — PDF bet 29–56 (kitob 232–259)

Baza: `q3/s3.pdf` (o'zgartirilmagan). Ish nusxasi/skriptlar: `q2/b2_lib.py`, `b2_comp.py`, `b2_apply.py`. Natija: `q3/parts_a/b2.pdf` (28 bet, bet soni o'zgarmagan).

## O'zgargan betlar (PDF bet / kitob bet)
| Bet | Nima edi | Nima qilindi |
|---|---|---|
| 49 / 252 | alfa-zarracha (4 shar) va beta-elektron (ko'k shar) raster | vektorga o'tkazildi (score 5.8, 3.8) |
| 50 / 253 | jadvaldagi proton, neytron, elektron, pozitron, alfa-zarracha raster (ichida +/− belgilari) | 5 ta vektor (score 6.7–9.1); +/− belgilari oq vektor chiziq sifatida qayta chizildi. Gamma-kvant (to'lqin) tegilmadi |
| 51 / 254 | U→Th+zarracha, N+zarracha→O+zarracha, X→Y+zarracha raster | 3 ta vektor (score 7.5, 7.2, 8.4); strelka va "+" belgilari ham vektor ko'pburchak; harflar (U, Th, N, O, X, Y) STIX Two Text. X shari pastdan kesilgan edi — to'liq shar qayta chizildi (B bandi) |
| 54 / 257 | Al+zarracha→P+zarracha raster | vektor (score 7.3), harflar Al, P STIX |
| 55 / 258 | 5 qizil va 5 yashil nuqta (izotoplar), N→O sxemasi | 3 ta vektor (score 4.5, 4.3, 7.1), harflar N, O STIX |
| 56 / 259 | neytron, proton, alfa-zarracha raster | 3 ta vektor (score 6.9, 7.2, 6.3) |

Jami 17 ta rasm vektorlandi.

## B. Kesilgan rasmlar
| Nomzod | Qaror |
|---|---|
| `cutoff_candidates.json`: bet 51, xref 880 (bbox 67.5,557.2,272.2,606.8; bu faylda xref 830) — X sharining pastki qismi tekis kesilgan | **tuzatildi**: aylana yuqori yoy bo'yicha eng kichik kvadratlar usuli bilan tiklandi (markaz 261,246, r 203 px), vektor shar to'liq chizildi (rasm tagiga 2.3 pt qo'shimcha joy, pastdagi chip ramkasigacha 2 pt qoldi) |
| Boshqa betlarda ko'rinadigan kesilish | topilmadi (hamma betlar ko'zdan kechirildi) |

## C. O'tkazib yuborilgan (tegilmadi)
- bet 49, xref 798 (X+zarracha→Y+zarracha): fotorealistik yaltiroq sharlar, pol aksi/soya bilan — oddiy vektor shar uslubidan farq qiladi.
- bet 49, xref 796 va bet 50, xref 819: gamma-kvant to'lqini (shar emas).
- bet 52, xref 844: X yadro + punktir orbita doirasi + qizil strelka (orbital model).
- bet 54, xref 874: Pb→Au sxemasi qizil xoch va strelka bilan (boshqa shakllar aralash, Au shari yassi gradient).
- bet 29: yadro/orbita modeli (orbital — tegilmadi).

## A. / D.
A bandi: bu faylda qora blok yo'q. D bandi: `gaps.json` va barcha betlarni ko'zdan kechirish — yon teshiklar, ustma-ust tushish, jadval chiqib ketishi topilmadi; 24–44 pt oraliqlar sarlavha/blok orasidagi tabiiy bo'shliqlar. Tuzatish kerak bo'lmadi.

## O'zgarmagan betlar
29–48, 52, 53 — bazaga piksel jihatdan bir xil (100 dpi'da tekshirildi). O'zgargan: 49, 50, 51, 54, 55, 56.

## Qolgan nuqsonlar
- 49-bet alfa-zarrachasida chap-yuqori qizil sharda ozgina ichki dog' (asl rasmdagi xiralik ta'siri), ko'rinishi yaxshi.
- Skip qilingan 5 ta rasm raster holida (yuqorida).

Oldin/keyin: `q3/render/b2_before_N.png`, `b2_after_N.png` (N = 49, 50, 51, 54, 55, 56).
