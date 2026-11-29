# w1 hisobot (K=1)
Natija: parts_w/w1.pdf (5 bet: 8, 34, 41, 42, 51), w1_pages.json = [8,34,41,42,51]. Oldin/keyin: render/w1_before_N.png, w1_after_N.png (250 dpi). Skriptlar: vec/w1/ (vecsphere.py, vectorize.py nusxalari + build_w1.py, j41.py, j8.py, shadowfix.py).

| bet | nuqson | nima qilindi | natija |
|---|---|---|---|
| 8 NaCl | harflar shar chetiga yaqin, yaltiroq dog' harfni qoplagan | shar markazlari qo'lda; yaltiroq dog' ignore-boxdan tashqarida (qo'lda spec_manual); Na/Cl oq CMU Serif Roman, har biri o'z shar markazida; tayoqcha (gradientli, burchaksiz to'rtburchak) sharlar ostida; soya asl rangida (211) | tuzatildi |
| 51 H | oq yaltiroq dog' yo'q | vecsphere: spec_manual + spec_core (oq/kulrang sharga ham dog'); kulrang kontur | tuzatildi |
| 51 O, Al | yashil dog' asldan farq qilardi | yangi 'blob' qatlami (soft-mask luminosity radial: yashil dog' + kulrang-pushti gradient) | yaxshilandi |
| 51 C,N,Na,Ca,Fe | kontur rangi (asl: kulrang kontur) | rim=(112,112,132), ingichka | tuzatildi |
| 41, 42 | ikonkalar "ko'proq 3D" (pastki chetda to'q yoy) | profil shar markazi oldidagi yorug' fokusdan o'lchanadi, chekka tekis (prof_manual, tashqi qism cap), to'q kontur (55,55,62), 0.06r/0.11r qalinlik, harflar qora (asl 9.46/9.28 pt) | asl bilan deyarli bir xil |
| 41 'Tuzilishi', 42 Na2SO4 modeli | raster | tegilmadi (tayoqcha/qavs/zaryad belgilari rasm ichida) | raster qoldi |
| 34 | (d) vektorlashdan keyin v5'da rasm ostida yashirin bo'lgan "suv → suv" matni ko'rinib qolgan edi | redaction bilan faqat shu matn olib tashlandi | tuzatildi |
| 8 (H2,O2,C,S8,H2O,CO2,CH4) | (d) soya asldan ochroq/ko'kimtir | multiply-blend soya (asldagi soyadan o'lchangan ellips va rang), sharlar qirqib tashlangan | yaxshilandi |

## Tekshirilgan, tegilmagan (d)
4, 5, 9, 36, 38, 48: yonma-yon solishtirildi, aniq nuqson topilmadi (mayda: 5-betda H sharlari konturi biroz yengil, 9-bet H2/Br2 asli shaffof ustma-ust; S8 chetlari biroz qorong'i; 8-bet CH4/S8 mayda tayoqchalari yo'q) — qo'lga olinmadi.

Yangi vecsphere imkoniyatlari: spec_manual, spec_auto, spec_off, spec_core, rim, rim_w, rim_outer, prof_cap, prof_manual, focal, blob (soft-mask), rods (soya/tayoqcha), ignore spec aniqlashda ham qo'llanadi.
Piksel tekshiruvi: bazaga (v7) nisbatan faqat 8, 34, 41, 42, 51 betlar va faqat o'zgartirilgan joylarda farq bor; qolgan 85 bet farq 0.
