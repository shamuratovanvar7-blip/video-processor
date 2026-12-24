# Sarlavhadagi yagona so'z ("N E O K I M Y O" -> "N A N O") ni ko'rinadigan piksellar bo'yicha topib almashtiradi.
# Matn qatlamlari (yashirin nusxalar) hisobga olinmaydi: faqat bet ko'rinishida oq harflar topiladi.
# usage: rename_header_px.py IN.pdf OUT.pdf [WORD]
import sys, fitz, numpy as np
src, dst = sys.argv[1:3]
WORD = sys.argv[3] if len(sys.argv) > 3 else 'NANO'
FONT = '/usr/share/texmf/fonts/opentype/public/lm/lmroman10-bold.otf'
font = fitz.Font(fontfile=FONT)
SIZE, GAP = 11.0, 7.9
SC = 4
Y0, Y1, XA, XB = 29.5, 45.5, 40.0, 560.0
doc = fitz.open(src); n = 0; report = []
for pno, page in enumerate(doc):
    pm = page.get_pixmap(dpi=72 * SC, clip=fitz.Rect(XA, Y0, XB, Y1))
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3].astype(int)
    white = (a > 225).all(axis=2)
    cols = np.where(white[2:-2].any(axis=0))[0]
    if len(cols) == 0: report.append((pno + 1, 'bo\'sh')); continue
    runs = []; s = cols[0]; p = cols[0]
    for c in cols[1:]:
        if c - p > 2 * SC: runs.append((s, p)); s = c
        p = c
    runs.append((s, p))
    runs = [(XA + r0 / SC, XA + (r1 + 1) / SC) for r0, r1 in runs]
    # harflar: kengligi 3..12.5 pt bo'lgan oq bo'laklar; ular orasidagi oraliq 6.5..12 pt (logo bo'laklari va chet pillalari bu zanjirga kirmaydi)
    L = [r for r in runs if 3 <= r[1] - r[0] <= 12.5]
    chains = []; cur = []
    for r in L:
        if cur and 6.5 <= r[0] - cur[-1][1] <= 12: cur.append(r)
        else:
            if cur: chains.append(cur)
            cur = [r]
    if cur: chains.append(cur)
    chain = max(chains, key=len) if chains else []
    if len(chain) < 5: report.append((pno + 1, 'so\'z topilmadi', [(round(x, 1), round(y, 1)) for x, y in runs][:10])); continue
    x0 = chain[0][0]; x1 = chain[-1][1]; left = x0 < page.rect.width / 2
    # band colour: median of non-white pixels in the strip
    band = a[2:-2][~white[2:-2]]
    teal = np.median(band[(band[:, 0] < 120) & (band[:, 1] > 120)], axis=0) / 255 if len(band) else (0.082, 0.627, 0.639)
    new_w = sum(font.text_length(ch, SIZE) for ch in WORD) + (len(WORD) - 1) * GAP
    start = x0 if left else x1 - new_w
    page.draw_rect(fitz.Rect(x0 - 1.2, 31.2, x1 + 1.2, 44.6), color=None, fill=tuple(teal), overlay=True)
    tw = fitz.TextWriter(page.rect); x = start
    for ch in WORD:
        tw.append((x, 40.0), ch, font=font, fontsize=SIZE)
        x += font.text_length(ch, SIZE) + GAP
    tw.write_text(page, color=(1, 1, 1))
    n += 1
doc.save(dst, garbage=3, deflate=True)
print('almashtirildi', n, 'bet', len(doc)); print(report[:20])
