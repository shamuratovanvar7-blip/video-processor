# Qo'lda tuzatishlar (qayta oqimlashdan oldin, manba betlarda):
#  103-bet: 'Aromatiklik' ramkasidagi o'ng rasmning pastidagi ortiqcha halqa olib tashlanadi
#  107-bet: stirol va fenilatsetilen: o'rinbosar halqaning uchiga (burchagiga) ulanadi (olti burchak 90 gradusga aylantirilgan)
#  140-bet: 'tortishadi:' -> 'tortishadi.' (pastdagi H-bog' rasmi qoladi; ikkinchi, matn ko'rinishidagi H-bog' formulasi reflow'da olib tashlanadi)
# usage: edit_arenlar_spirtlar.py IN.pdf OUT.pdf
import sys, math, fitz
src, dst = sys.argv[1:3]
doc = fitz.open(src)
W = (1, 1, 1)

p = doc[102]
p.draw_rect(fitz.Rect(382, 583, 490, 621), color=None, fill=W, overlay=True)

p = doc[106]
NAVY = (0.1, 0.1, 0.45)
for cx in (120.4, 344.4):            # halqa markazi; o'ng uchi o'rinbosar bog'ining boshiga (cx + R) to'g'ri keladi
    cy, R = 611.2, 24.0
    p.draw_rect(fitz.Rect(cx - 25.5, cy - 25.5, cx + 22.6, cy + 25.5), color=None, fill=W, overlay=True)
    pts = [fitz.Point(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    p.draw_polyline(pts + [pts[0]], color=NAVY, width=0.89664, closePath=True, lineJoin=0, overlay=True)
    p.draw_circle(fitz.Point(cx - 0.2, cy), 13.2, color=NAVY, fill=None, width=0.89664, overlay=True)

p = doc[139]
p.draw_rect(fitz.Rect(290.6, 183.2, 295.0, 194.6), color=None, fill=W, overlay=True)
f = fitz.Font(fontfile='/usr/share/texmf/fonts/opentype/public/lm/lmroman12-regular.otf')
tw = fitz.TextWriter(p.rect)
tw.append((290.9, 192.2), '.', font=f, fontsize=11.46)
tw.write_text(p, color=(0, 0, 0))
doc.save(dst, garbage=3, deflate=True)
