# Set page margins: inner 1.5 cm, outer 2 cm (frame x 51..543.75 in source).
import sys, pikepdf
src, dst, first = sys.argv[1], sys.argv[2], int(sys.argv[3])
CM = 72/2.54; PW = 595.28; X0, X1 = 51.0, 543.75
inner, outer = 1.5*CM, 2.0*CM
s = (PW - inner - outer) / (X1 - X0)
pdf = pikepdf.open(src)
for i, pg in enumerate(pdf.pages):
    odd = (first + i) % 2 == 1          # odd = right-hand page, inner side left
    left = inner if odd else outer
    tx = left - s*X0
    pg.contents_coalesce()
    body = pg.Contents.read_bytes()
    # outer-edge gap fill: thin teal stubs (header / footer)
    if odd:
        gx = s*PW + tx; rects = [(gx-1, PW-gx+1)]; ys = [(34.75, 42.25), (801.0, 808.5)]
    else:
        rects = [(0, tx+1)]; ys = [(34.0, 43.0), (800.25, 809.25)]
    fill = b''.join(b'%.3f %.3f %.3f %.3f re f\n' % (x, 841.89-b, w, b-a)
                    for x, w in rects for a, b in ys)
    pg.Contents = pdf.make_stream(b'q %.6f 0 0 1 %.4f 0 cm\n' % (s, tx) + body +
                                  b'\nQ\nq 0.082 0.627 0.639 rg\n' + fill + b'Q\n')
pdf.save(dst)
