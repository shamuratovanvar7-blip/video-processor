# Rasm ichidagi yozuvlarni vektor matnga almashtirish

Foydalanuvchi: *"barcha yozuvlar bir xil bo'lsin, yaqinlashtirilganda ham tiniq bo'lishi kerak."* Kitob PDF'larida ba'zi rasmlar ichida yozuv "pishirib qo'yilgan" (piksel). Vazifa: sening rasmlaringdagi har bir yozuvni (formula, raqam, yorliq) rasmdan **o'chirib**, xuddi shu joyga **vektor matn** (STIX Two Text) yozish.

## Fayllar (/home/user/video-processor/kitob/)
- Kitob (faqat o'qish, **o'zgartirma**): `q5/s5.pdf` (file=5; kitob bet = PDF bet + 420).
- Sening rasmlaring ro'yxati: `q5/imgedits/<j#>_input.json` — har bir element: `file`, `xref`, `pages`, `img_px`, `bbox`, `texts` (OCR taxmini; matn ko'pincha xato, box = rasm pikselida; ba'zi yozuvlar topilmagan — har bir rasmni **o'zing ko'r**).
- Rasmdagi yozuv XATOLARI (almashtirganda to'g'ri yoz, hisobotda ayt): 64-bet Na2S2O3 rasmida markaziy S = +6, ikkinchi (uchdagi) S = −2 (hozir +4 va 0); 108-bet CuCl2 rasmi: 'Umumiy reaksiya: CuCl2 → Cu + Cl2↑'; 109-bet AuCl3: '2AuCl3 → 2Au + 3Cl2↑'; 106-bet MnSO4/MnCl2 rasmida elektrod yozuvlari ulangan simlarga zid (+ ga ulangan elektrod Anod): yozuvlarni (Katod/Anod, (−)/(+)) simlar qutbiga moslab to'g'rila va hisobotda ayt; 47-bet PbBr2 jadvalda (rasm bo'lsa) — faqat hisobotga yoz.
- Vosita: `tools/imglabel.py` (docstringni o'qi): `il.relabel(doc, pages, xref, items)`; item: `dict(box=(x0,y0,x1,y1), text="...", bold=False, color=None, size=None, align="center")`; box — eski yozuvning **rasm pikselidagi** to'rtburchagi; indeks: harfdan keyingi raqam avtomatik pastki indeks (`H2O`, `SO4`); zaryad `Cu^{2+}`, `SO4^{2-}`. `thr=` (item ichida) — yozuv pikseli chegarasi (default 60).

## Qanday ishlaysan (har bir rasm uchun)
1. Rasmni sahifada render qil (`page.get_pixmap(dpi=200..300, clip=bbox)`) va **ko'r**. Rasmdagi **barcha** yozuvlar ro'yxatini tuz (rasmning o'zidagi bosma yozuvlar: nomlar, formulalar, raqamlar, birliklar, shkala sonlari...). Strelka, chiziq, shakl — tegma.
2. Har bir yozuv uchun aniq matnni (o'zbek lotin: oʻ/gʻ uchun `o‘ g‘`, tutuq `’`; birliklar: kitobda `g`, `mL`, `L`, `kJ`...) va pikseldagi `box`ini yoz. Asldagi yozuv qalin bo'lsa `bold=True`.
3. O'z nusxangda sina: `d = pymupdf.open('q5/s5.pdf')`, `il.relabel(d, pages, xref, items)`, `d.save("q5/img_<j#>/test.pdf")`, so'ng sahifani 300 dpi'da render qilib **ko'r**: eski yozuv izi (soya, dog') qolmasligi, yangi yozuv joyi/o'lchami/rangi asldagiga mos kelishi, hech narsa qirqilmagan bo'lishi shart. Yaxshi chiqmasa: `box`ni, `thr`ni, `size`, `baseline_pad`ni sozla. Fon murakkab (rasm/alanga/shisha ustida) va o'chirish izi yomon bo'lsa — shu yozuvni **o'tkazib yubor** va hisobotda yoz.
4. Bir rasm bir necha betda uchrasa (`pages`), bitta element sifatida `pages=[...]` bilan ber (matn har bir ko'rinadigan joylashuvga yoziladi).
5. Natija (deterministik, men keyin yakuniy fayllarga qo'llayman): `q5/imgedits/<j#>_edits.json` — ro'yxat: `{"file": 5, "pages": [..], "xref": N, "items": [{"box":[x0,y0,x1,y1], "text":"...", "bold":false, ...}, ...]}`. Faqat ishonchli tekshirilgan rasmlar kirsin.
6. Hisobot `q5/imgedits/<j#>_report.md`: har bir rasm uchun (file, bet, xref): nechta yozuv almashtirildi / nima o'tkazib yuborildi va nega. Oxirida 100 so'zdan oshmagan xulosa.

## Qoidalar
- PDF'larga, `tools/` ga va boshqa agentlarning fayllariga tegma; Git'ga tegma. Faqat `q5/imgedits/` va `q5/img_<j#>/` ga yoz.
- Mazmunni o'zgartirma (xato ko'rsang — hisobotga yoz, matnni to'g'rilab yozma).
- Bir rasm — bitta element; rasm ichida bo'lmagan yozuvga (sahifa matni) tegma.
