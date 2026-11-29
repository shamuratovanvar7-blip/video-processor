# Kimyo 1-qism — v3 "Jasur plakat" dizayni (manba)

Qurish: `npm i playwright` (Chromium kerak), so'ng
```
node toc3.js     # mundarijani yangilaydi (frag/p00_b_toc.html)
node build.js    # kimyo_new.pdf yasaydi
```
- `design.css` — yagona dizayn tizimi (3 ta rang mavzusi: I bob binafsha, II qizil, III zumrad).
- `frag/` — sahifalar (HTML), `openers.json` — bob ochilishlari, `fonts/` — Bricolage Grotesque, Space Grotesk.
- `crops/`, `img/`, `st/` — kitobda ishlatilgan rasmlar.
- `GUIDE.md` — dizayn qoidalari.
Eslatma: `build.js` va `toc3.js` ishlashi uchun `pages/`, `hi/`, `txt/` kerak emas (ular faqat tahrir paytida manba sahifalarni ko'rish uchun edi).
