"""Draw page-number badges 1..N (Latin Modern bold, as in the rest of the book) on every page whose
printed number changed or whose footer was borrowed from a neighbour.
usage: renumber_1qism.py IN.pdf INFO.json OUT.pdf"""
import sys, json
import fitz

IN, INFO, OUT = sys.argv[1:4]
REDACT = len(sys.argv) > 4 and sys.argv[4] == 'redact'
FONT = '/usr/share/texmf/fonts/opentype/public/lm/lmroman10-bold.otf'
font = fitz.Font(fontfile=FONT)
info = json.load(open(INFO))
doc = fitz.open(IN)
n = 0
for k, x in enumerate(info):
    new = x['new']
    if new == x['old'] and not x['flip']:
        continue
    pg = doc[k]
    cx = 563.88 if new % 2 else 31.4
    cy = 803.6
    if REDACT:   # redaksiya sahifa shakllarini (Form XObject) nusxalab fayl hajmini oshiradi, shuning uchun default o'chiq;
        pg.add_redact_annot(fitz.Rect(cx - 19.5, cy - 19.5, cx + 19.5, cy + 19.5))   # eski raqam ustidan shaffof bo'lmagan nishon chiziladi
        pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=1, text=0)
    sh = pg.new_shape()
    sh.draw_circle((cx, cy), 18.4)
    sh.finish(color=None, fill=(1, 1, 1), width=0)
    sh.draw_rect(fitz.Rect(cx - 19.5, 796.0, cx + 19.5, 813.5) & fitz.Rect(31.2 if new % 2 == 0 else 0, 0, 564.1 if new % 2 else 595.28, 842))
    sh.finish(color=None, fill=(0.082, 0.627, 0.639), width=0)
    sh.draw_circle((cx, cy), 17.15)
    sh.finish(color=(0.08, 0.63, 0.64), fill=(1, 1, 0.4), width=0.9)
    sh.commit()
    t = str(new)
    w = font.text_length(t, 13)
    pg.insert_text((cx - w / 2, 808.02), t, fontsize=13, fontname='LMBn%d' % k, fontfile=FONT, color=(0, 0, 0))
    n += 1
doc.save(OUT, garbage=3, deflate=True)
print('renumbered', n)
