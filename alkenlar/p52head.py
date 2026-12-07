# Replace the p.52 section heading with "4.1-§ Alkenlarning umumiy formulalari" (secs.pdf page 2).
import sys, pikepdf
src, secs, dst = sys.argv[1:4]
pdf = pikepdf.open(src); sp = pikepdf.open(secs)
f = pdf.copy_foreign(pikepdf.Page(sp.pages[1]).as_form_xobject())
pg = pdf.pages[0]; pg.contents_coalesce()
pg.Resources.XObject[pikepdf.Name('/H41')] = f
s = 0.91; x, top = 73.25, 116.75
pg.Contents = pdf.make_stream(pg.Contents.read_bytes() +
    b'\nq %.4f 0 0 %.4f %.3f %.3f cm /H41 Do Q\n' % (s, s, x, 841.89 - top - 38.5*s))
pdf.save(dst)
