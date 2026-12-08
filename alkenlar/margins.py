# Page margins: inner (binding) side INNER cm, outer side OUTER cm (frame x 51..543.75 in source).
# usage: margins.py SRC DST FIRST_PAGE_NO [INNER_CM OUTER_CM]
import sys, pikepdf
src, dst, first = sys.argv[1], sys.argv[2], int(sys.argv[3])
CM = 72/2.54; PW = 595.28; X0, X1 = 51.0, 543.75
inner = float(sys.argv[4]) * CM if len(sys.argv) > 4 else 2.0 * CM
outer = float(sys.argv[5]) * CM if len(sys.argv) > 5 else 1.5 * CM
s = (PW - inner - outer) / (X1 - X0)
THICK = [(29.75, 47.25), (796.0, 813.5)]   # header/footer stubs at the inner page edge
THIN = [(34.5, 42.5), (800.5, 809.0)]      # stubs at the outer page edge
pdf = pikepdf.open(src)
for i, pg in enumerate(pdf.pages):
    odd = (first + i) % 2 == 1          # odd = right-hand page, inner side left
    tx = (inner if odd else outer) - s*X0
    pg.contents_coalesce()
    body = pg.Contents.read_bytes()
    fill = b''
    lg, rg = tx, PW - (s*PW + tx)        # uncovered strips at left / right page edge
    for gap, x, ys in ((lg, 0, THICK if odd else THIN), (rg, PW - rg - 1, THIN if odd else THICK)):
        if gap > 0:
            fill += b''.join(b'%.3f %.3f %.3f %.3f re f\n' % (x, 841.89-b, gap+1, b-a) for a, b in ys)
    pg.Contents = pdf.make_stream(b'q %.6f 0 0 1 %.4f 0 cm\n' % (s, tx) + body +
                                  b'\nQ\nq 0.082 0.627 0.639 rg\n' + fill + b'Q\n')
pdf.save(dst)
