import sys
sys.path.insert(0, '/home/user/video-processor/kitob/tools')
import pymupdf
import remove_black as rb

SRC = '/home/user/video-processor/kitob/q2/s3.pdf'
DST = '/home/user/video-processor/kitob/q2/a3_A.pdf'
doc = pymupdf.open(SRC)
R = pymupdf.Rect


def drop_dark(page):
    n = 0
    for a in list(page.annots() or []):
        fc = a.colors.get('fill') or a.colors.get('stroke')
        if a.type[1] == 'Square' and fc and max(fc) < 0.45:
            page.delete_annot(a); n += 1
    return n


def kill(page, rect, pad=0.6):
    r = R(rect) + (-pad, -pad, pad, pad)
    rb.redact(page, [tuple(r)], text=True, gfx=rb.G_COV, img=rb.IMG)


def bands(doc, pno, y_s, bl, y_e=781.0):
    """bl: [(a,b),...] ascending; each band removed (content below shifts up)."""
    segs = []; cur = y_s; cum = 0.0
    for a, b in bl:
        if a > cur + 1e-6:
            segs.append((cur, a, -cum))
        cum += b - a
        cur = b
    segs.append((cur, y_e, -cum))
    rb.compact(doc, pno, y_s, y_e, segs)


def pg(n): return doc[n - 1]

# page 60
for n in (60, 64, 65, 66, 79, 80):
    drop_dark(pg(n))
kill(pg(60), (231.1, 481, 384.7, 505)); kill(pg(60), (64.5, 529, 199.9, 555.4))
bands(doc, 59, 482.0, [(482.0, 500.0), (536.0, 558.5)])
# page 64
kill(pg(64), (65.9, 480.1, 165.3, 506.4))
bands(doc, 63, 470.0, [(487.0, 508.5)])
# page 65
kill(pg(65), (21.7, 657.2, 561.9, 783.0), pad=0)
# page 66
kill(pg(66), (197, 156, 412, 178))
bands(doc, 65, 152.0, [(152.0, 170.0)])
# page 79, 80
kill(pg(79), (27.0, 481.0, 550.9, 708.0))
kill(pg(80), (28.0, 62.9, 577.8, 521.8))
doc.save(DST, garbage=3, deflate=True)
print('ok')
