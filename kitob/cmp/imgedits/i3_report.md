# i3 hisoboti (13 rasm, hammasi file=1)

## Asosiy topilma
Yakuniy PDF'da (v30) 1561, 1562, 2070, 2089, 2090, 2091, 2092, 2095 rasmlari ustida **allaqachon jonli vektor matn** bor (rasm ichidagi piksel yozuv oqish "cover" to'rtburchaklari bilan yopilgan, ustiga matn yozilgan). Sahifada ko'rinadigan yozuv hozir ham vektor. `relabel` ni shularga qo'llasam, mavjud matn ustiga **ikkinchi nusxa** tushadi (test qilib ko'rdim: 1561/1562/2070 da ikkilangan yozuv chiqdi). Shuning uchun ular `edits` ga **kiritilmadi**.

## Rasm bo'yicha
| xref | bet | holat |
|---|---|---|
| 2197 | 50 | **Almashtirildi**: 1 yozuv (`Na`, oq qalin, binafsha shar ustida). Test: iz qolmadi, joyi/rangi mos. Faqat shu xref ko'rinadigan (2194 pastda yashirin, tegmadim: unga yozsa yozuv ikkilanadi). |
| 2194 | 50 | O'tkazib yuborildi: 2197 ning yashirin nusxasi (5 ta qatlam). |
| 1561 | 26 | O'tkazildi: 10 yozuv sahifada allaqachon vektor. **Mazmun farqi**: rasmda yuqori yorliq piksel "Sovuq suv", sahifadagi vektor "Iliq suv" (to'g'ri: Libix sovutgichida suv pastdan kiradi, yuqoridan chiqadi). Pikseldagi "Sovuq suv" yopilgan, o'zgartirmadim. |
| 1562 | 26 | O'tkazildi: 3 yozuv allaqachon vektor (yopilgan). |
| 2070 | 43 | O'tkazildi: H, N, P, -3, IV, + (16 yozuv) allaqachon vektor. |
| 2089, 2090 | 44 | O'tkazildi: atomlar va +3/+1, V allaqachon vektor. |
| 2091, 2095 | 44 | O'tkazildi: Fe, S, II, -1, +2 allaqachon vektor (2091/2095 bir joyda, ikki variant). |
| 2092 | 44 | O'tkazildi: Na, Ca, C, IV allaqachon vektor. **Muammo**: pastki molekuladagi o'rta "IV" uchlik bog' chizig'iga tegib turibdi (rasm va sahifada). |
| 1432 | 23 | O'tkazildi: tarozi LCD ekranidagi "0.000 g" qurilma rasmining bir qismi, murakkab fon. |
| 1598 | 30 | O'tkazildi: stakan shishasidagi "100/60" darajalar shisha tasviri bilan birga. |
| 1683 | 32 | O'tkazildi: stakan shkalasi (200/150/100/50); yuqoridagi "20_" suv chizig'i bilan kesilgan, to'liq o'qib bo'lmaydi, qisman almashtirish nomuvofiq bo'lardi. |

## Xulosa
13 rasmdan 1 tasi (2197) almashtirildi. 8 tasida vektor matn allaqachon bor (ikkilanish xavfi), 3 tasida faqat shisha/LCD shkalasi (murakkab fon). Agar rasm ichidagi yashirin piksel yozuvlarni ham tozalash kerak bo'lsa, `text=""` bilan faqat o'chirish mumkin; ayting. Sinov kodi: `cmp/img_i3/`.
