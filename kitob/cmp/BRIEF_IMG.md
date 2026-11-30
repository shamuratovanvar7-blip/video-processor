# Rasm ichidagi yozuvlarni vektor matnga almashtirish

Foydalanuvchi: *"barcha yozuvlar bir xil bo'lsin, yaqinlashtirilganda ham tiniq bo'lishi kerak."* Kitob PDF'larida ba'zi rasmlar ichida yozuv "pishirib qo'yilgan" (piksel). Vazifa: sening rasmlaringdagi har bir yozuvni (formula, raqam, yorliq) rasmdan **o'chirib**, xuddi shu joyga **vektor matn** (STIX Two Text) yozish.

## Fayllar (/home/user/video-processor/kitob/)
- Yakuniy kitoblar (faqat o'qish, **o'zgartirma**): `Kimyo_1-qism_yakuniy_v30_yakuniy.pdf` (file=1), `Kimyo_2-qism_yakuniy_v10_yakuniy.pdf` (file=2), `Kimyo_3-qism_yakuniy_v7_yakuniy.pdf` (file=3).
- Sening rasmlaring ro'yxati: `cmp/imgedits/<senning_nomi>_input.json` — har bir element: `file`, `xref`, `pages` (rasm shu betlarda), `img_px` (eni, balandligi, piksel), `bbox` (sahifada, pt), `texts` (OCR taxmini: matn, ishonch, `box` = 4 nuqta, **rasm pikselida**). **OCR matni ko'pincha xato** (CuSO4 → "CusO", 4,4 g → "449") va ba'zi yozuvlarni umuman topmaydi — har bir rasmni **o'zing ko'rib** (Read) aniq matnni belgila.
- Vosita: `tools/imglabel.py` (docstringni o'qi): `il.relabel(doc, pages, xref, items)`; item: `dict(box=(x0,y0,x1,y1), text="...", bold=False, color=None, size=None, align="center")`; `box` — eski yozuvning **rasm pikselidagi** to'rtburchagi (OCR box'laridan boshla, kerak bo'lsa renderga qarab o'zing aniqla); indeks: `H2O`, `SO4` — harfdan keyingi raqam avtomatik pastki indeks; zaryad: `Cu^{2+}`, `SO4^{2-}`. Rasm piksellaridan yozuv o'chiriladi (inpaint), ustidan vektor yoziladi. `thr=` (item ichida) — yozuv pikselini aniqlash chegarasi (default 60: fonga nisbatan kuchli farq).

## Qanday ishlaysan (har bir rasm uchun)
1. Rasmni sahifada render qil (`page.get_pixmap(dpi=200..300, clip=bbox)`) va **ko'r**. Rasmdagi **barcha** yozuvlar ro'yxatini tuz (rasmning o'zidagi bosma yozuvlar: nomlar, formulalar, raqamlar, birliklar, shkala sonlari...). Strelka, chiziq, shakl — tegma.
2. Har bir yozuv uchun aniq matnni (o'zbek lotin: oʻ/gʻ uchun `o‘ g‘`, tutuq `’`; birliklar: kitobda `g`, `mL`, `L`, `kJ`...) va pikseldagi `box`ini yoz. Asldagi yozuv qalin bo'lsa `bold=True`.
3. O'z nusxangda sina: `d = pymupdf.open(<file>)`, `il.relabel(d, pages, xref, items)`, `d.save("cmp/img_<nom>/test.pdf")`, so'ng sahifani 300 dpi'da render qilib **ko'r**: eski yozuv izi (soya, dog') qolmasligi, yangi yozuv joyi/o'lchami/rangi asldagiga mos kelishi, hech narsa qirqilmagan bo'lishi shart. Yaxshi chiqmasa: `box`ni, `thr`ni, `size`, `baseline_pad`ni sozla. Fon murakkab (rasm/alanga/shisha ustida) va o'chirish izi yomon bo'lsa — shu yozuvni **o'tkazib yubor** va hisobotda yoz.
4. Bir rasm bir necha betda uchrasa (`pages`), bitta element sifatida `pages=[...]` bilan ber (matn har bir ko'rinadigan joylashuvga yoziladi).
5. Natija (deterministik, men keyin yakuniy fayllarga qo'llayman): `cmp/imgedits/<nom>_edits.json` — ro'yxat: `{"file": 1|2|3, "pages": [..], "xref": N, "items": [{"box":[x0,y0,x1,y1], "text":"...", "bold":false, ...}, ...]}`. Faqat ishonchli tekshirilgan rasmlar kirsin.
6. Hisobot `cmp/imgedits/<nom>_report.md`: har bir rasm uchun (file, bet, xref): nechta yozuv almashtirildi / nima o'tkazib yuborildi va nega. Oxirida 100 so'zdan oshmagan xulosa.

## Qoidalar
- Yakuniy PDF'larga, `tools/` ga va boshqa agentlarning fayllariga tegma; Git'ga tegma. Faqat `cmp/imgedits/` va `cmp/img_<nom>/` ga yoz.
- Mazmunni o'zgartirma (xato ko'rsang — hisobotga yoz, matnni to'g'rilab yozma).
- Bir rasm — bitta element; rasm ichida bo'lmagan yozuvga (sahifa matni) tegma.
