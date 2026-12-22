# Replace the running-header word (default "N E O K I M Y O" -> "T U R O N"; OLD may be given as 4th arg).
# The header is repeated inside many clipped collage forms, so the visible copy is found
# from a render; it is covered with the band colour and the new word is set on top in the
# same font (LM Roman 10 Bold), size, letter gap and horizontal scale.
# usage: rename_header.py IN.pdf OUT.pdf [WORD]
import sys, fitz
src, dst = sys.argv[1:3]
WORD = sys.argv[3] if len(sys.argv) > 3 else 'TURON'
FONT = '/usr/share/texmf/fonts/opentype/public/lm/lmroman10-bold.otf'
font = fitz.Font(fontfile=FONT)
doc = fitz.open(src)
OLD = sys.argv[4] if len(sys.argv) > 4 else 'NEOKIMYO'
N = len(OLD)
done = 0
for pno, page in enumerate(doc):
    # candidate groups: consecutive chars spelling NEOKIMYO in the header strip
    chars = []
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    if c['bbox'][1] < 70 and c['c'].strip():
                        chars.append((c, s['size']))
    groups = []
    for i in range(len(chars) - N + 1):
        if ''.join(ch[0]['c'] for ch in chars[i:i+N]) == OLD:
            g = chars[i:i+N]
            key = tuple(round(v) for v in g[0][0]['bbox'])
            if key not in [k for k, _ in groups]: groups.append((key, g))
    if not groups: continue
    pix = page.get_pixmap(dpi=144, clip=fitz.Rect(0, 15, page.rect.width, 60))
    def px(x, y):
        X = int(x * 2); Y = int((y - 15) * 2)
        X = min(max(X, 0), pix.width - 1); Y = min(max(Y, 0), pix.height - 1)
        return pix.pixel(X, Y)
    vis = []
    for key, g in groups:
        # visible if the band behind the K is teal-ish (not white page) and K has white pixels
        k = g[2][0]['bbox']
        cols = [px(k[0] + (k[2]-k[0]) * fx, k[1] + (k[3]-k[1]) * fy) for fx in (0.2, 0.5, 0.8) for fy in (0.3, 0.5, 0.7)]
        white = sum(1 for c in cols if min(c) > 220); teal = sum(1 for c in cols if c[0] < 120 and c[1] > 120)
        if white and teal: vis.append(g)
    # overlapping copies (an older small-size header hidden under the real one): keep the 11 pt one
    vis.sort(key=lambda g: -g[0][1]); kept = []
    for g in vis:
        a0, a1 = g[0][0]['bbox'][0], g[-1][0]['bbox'][2]
        if all(a1 < k[0][0]['bbox'][0] or a0 > k[-1][0]['bbox'][2] for k in kept): kept.append(g)
    vis = kept
    for g in vis:
        x0 = g[0][0]['bbox'][0]; x1 = g[-1][0]['bbox'][2]
        y0 = min(c['bbox'][1] for c, _ in g); y1 = max(c['bbox'][3] for c, _ in g)
        size = g[0][1]; base = g[0][0]['origin'][1]
        # horizontal scale of the glyphs (pages narrowed by the margin step are condensed)
        n_adv = font.text_length('N', size); sx = (g[1][0]['origin'][0] - g[0][0]['origin'][0])
        gap_unscaled = None
        # gap: origin(E) - origin(N) - adv(N), in unscaled units after removing sx
        w_old = g[-1][0]['origin'][0] - g[0][0]['origin'][0] + font.text_length(OLD[-1], size)
        w_nom = sum(font.text_length(ch, size) for ch in OLD)
        # solve scale s and gap q from two equations using N->E and whole word
        a1 = font.text_length(OLD[0], size); d1 = g[1][0]['origin'][0] - g[0][0]['origin'][0]
        # d1 = s*(a1+q);  w_old = s*(w_nom + (N-1)q)
        q = (w_old * a1 - d1 * w_nom) / ((N - 1) * d1 - w_old)
        s = d1 / (a1 + q)
        # band colour just left of the first letter (between logo and text) / right of last
        samp = [px(x0 - 2, (y0 + y1) / 2), px(x1 + 2, (y0 + y1) / 2), px((x0 + x1) / 2, y0 + 0.5)]
        samp = [c for c in samp if c[0] < 120 and c[1] > 120] or [(21, 160, 163)]
        col = tuple(v / 255 for v in samp[0])
        left = x0 < page.rect.width / 2
        new_w = s * (sum(font.text_length(ch, size) for ch in WORD) + (len(WORD) - 1) * q)
        start = g[0][0]['origin'][0] if left else (g[-1][0]['origin'][0] + s * font.text_length(OLD[-1], size) - new_w)
        page.draw_rect(fitz.Rect(x0 - 1.2, max(y0 + 0.3, 31.2), x1 + 1.2, min(y1 - 0.3, 44.6)), color=None, fill=col, overlay=True)
        tw = fitz.TextWriter(page.rect)
        x = start
        for ch in WORD:
            tw.append((x, base), ch, font=font, fontsize=size)
            x += (font.text_length(ch, size) + q) * (1 if abs(s - 1) > 0.03 else s)
        tw.write_text(page, color=(1, 1, 1), morph=(fitz.Point(start, base), fitz.Matrix(s, 1)) if abs(s - 1) > 0.03 else None)
        done += 1; print('page', pno + 1, 'x0', round(x0, 1), 'scale', round(s, 3), 'gap', round(q, 2)) if len(vis) > 1 or abs(s - 1) > 0.03 else None
doc.save(dst, garbage=3, deflate=True)
print('headers replaced', done, 'pages', len(doc))
