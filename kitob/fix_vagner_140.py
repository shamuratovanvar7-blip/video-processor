"""Remove the '140 °C da — oddiy efir (alken emas)...' line, and replace the raster Vagner figure
(KMnO4 tube + alkene -> MnO2 tube, whose 2nd tube was crooked) by the vector drawing
alkenlar/vagnerfig.pdf.  usage: fix_vagner_140.py IN OUT"""
import sys, zlib
import pymupdf as fz

src, dst = sys.argv[1:3]
d = fz.open(src)
VF = fz.open(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'alkenlar', 'vagnerfig.pdf'))
done = set()
for p in d:
    lines = []
    for b in p.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans'])
            if 'oddiy efir (alken emas)' in t:
                lines.append(fz.Rect(l['bbox']))
    for r in lines:
        p.add_redact_annot(r + (-1, 0.5, 1, -0.5), fill=False)
        print('text line removed p', p.number + 1, r)
    if lines:
        p.apply_redactions(images=fz.PDF_REDACT_IMAGE_NONE, graphics=fz.PDF_REDACT_LINE_ART_NONE,
                           text=fz.PDF_REDACT_TEXT_REMOVE)
    for i in p.get_image_info(xrefs=True):
        x = i['xref']
        if x and x not in done and d.xref_get_key(x, 'Width')[1] == '1250' and d.xref_get_key(x, 'Height')[1] == '287':
            pix = fz.Pixmap(d, x)
            ba = bytearray(pix.samples)
            W, H, n = pix.width, pix.height, pix.n
            ba[:] = b'\xff' * len(ba)
            d.update_stream(x, zlib.compress(bytes(ba), 9), compress=False)
            d.xref_set_key(x, 'DecodeParms', 'null')
            d.xref_set_key(x, 'Filter', '/FlateDecode')
            done.add(x)
            b = fz.Rect(i['bbox'])
            p.add_redact_annot(fz.Rect(b.x0 + b.width * 570 / 1250, b.y0 + 3, b.x1, b.y1 + 1), fill=False)
            p.apply_redactions(images=fz.PDF_REDACT_IMAGE_NONE, text=fz.PDF_REDACT_TEXT_NONE,
                               graphics=1)
            p.show_pdf_page(b, VF, 0, keep_proportion=False, overlay=True)
            print('tube removed, image xref', x, 'p', p.number + 1)
d.save(dst, garbage=3, deflate=True)
