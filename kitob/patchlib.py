"""Page-local patch helpers for the finished 150-page book (pymupdf).

Every patch script exposes  apply(doc, L)  where L is this module; it must touch
only its own pages (0-based index = book page - 1).  Use:

  L.rt(page, old, new, ...)      replace text (redact + re-insert in the same font/size)
  L.cover(page, rect, color)     paint a rectangle (colour auto-sampled from the page if None)
  L.line(page, p1, p2, ...)      draw a (dashed) line
  L.move(doc, pno, rect, dx, dy) move a vector region (clip of the ORIGINAL page) by dx,dy
  L.place(doc, pno, rect, pdf, ...) put a figure PDF (e.g. a TeX-made one) into rect
"""
import pymupdf, os, re

TEX = '/usr/share/texmf/fonts/opentype/public/'
FILES = {}
for sub in ('lm', 'tex-gyre'):
    d = TEX + sub
    if os.path.isdir(d):
        for f in os.listdir(d):
            FILES[f.lower()] = os.path.join(d, f)


def fontfile(name):
    """map a PDF font name like 'LMRoman12-Regular' / 'TeXGyreTermes-Bold' to an .otf file"""
    n = name.split('+')[-1]
    low = n.lower().replace(' ', '')
    low = low.replace('-identity-h', '')
    if low.startswith('lmroman'):
        key = low.replace('regular', '-regular') if '-' not in low else low
        key = re.sub(r'-+', '-', key) + '.otf'
        if key in FILES:
            return FILES[key]
    if 'termes' in low:
        st = 'regular'
        if 'bolditalic' in low: st = 'bolditalic'
        elif 'bold' in low: st = 'bold'
        elif 'italic' in low: st = 'italic'
        return FILES.get('texgyretermes-%s.otf' % st)
    return FILES.get('lmroman12-regular.otf')


_orig = {}


def orig(doc, pno):
    """frozen copy of the page before any patch (source for move/place)"""
    if id(doc) not in _orig:
        b = doc.tobytes()
        _orig[id(doc)] = pymupdf.open('pdf', b)
    return _orig[id(doc)]


def sample(page, rect, margin=1.5):
    """background colour just outside rect (left edge), as 0..1 tuple"""
    pm = page.get_pixmap(dpi=72, clip=pymupdf.Rect(rect[0] - margin - 1, rect[1], rect[0] - margin, rect[3]))
    px = pm.pixel(0, pm.height // 2)
    return tuple(c / 255 for c in px[:3])


def cover(page, rect, color=None):
    r = pymupdf.Rect(rect)
    if color is None:
        color = sample(page, r)
    page.draw_rect(r, color=None, fill=color, width=0, overlay=True)


def line(page, p1, p2, color=(0.45, 0.45, 0.45), width=0.6, dashes=None):
    page.draw_line(p1, p2, color=color, width=width, dashes=dashes, overlay=True)


def find_span(page, old, occ=0):
    """return (rect, span) of the occ-th occurrence of `old` (within one span if possible)"""
    hits = page.search_for(old)
    if not hits or occ >= len(hits):
        return None, None
    r = hits[occ]
    best = None
    for b in page.get_text('dict', clip=r)['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if pymupdf.Rect(s['bbox']).intersects(r) and old.split()[0][:1] in s['text']:
                    best = s
                    break
    return r, best


def rt(page, old, new, occ=0, font=None, size=None, dx=0, dy=0, color=None, pad=0.3, bg=None):
    """replace `old` by `new`. Glyph box is redacted (graphics/images untouched), new text
    is drawn at the old baseline-left, same font and size unless overridden."""
    r, s = find_span(page, old, occ)
    if r is None:
        raise ValueError('text not found: %r on page %d' % (old, page.number + 1))
    fname = font or (s['font'] if s else 'LMRoman12-Regular')
    fsize = size or (s['size'] if s else 11)
    col = color
    if col is None and s is not None:
        c = s['color']
        col = ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)
    base = (s['origin'][1] if s else r.y1 - 2.5)
    if bg is None:
        bg = sample(page, r)
    rr = pymupdf.Rect(r.x0 - pad, r.y0 - pad, r.x1 + pad, r.y1 + pad)
    page.add_redact_annot(rr, fill=bg)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    ff = fontfile(fname)
    fn = 'F' + os.path.basename(ff).replace('.otf', '').replace('-', '')
    page.insert_text((r.x0 + dx, base + dy), new, fontname=fn, fontfile=ff, fontsize=fsize,
                     color=col or (0, 0, 0), overlay=True)
    return r


def text(page, xy, s, font='lmroman12-regular.otf', size=11, color=(0, 0, 0)):
    ff = FILES[font]
    fn = 'F' + font.replace('.otf', '').replace('-', '')
    page.insert_text(xy, s, fontname=fn, fontfile=ff, fontsize=size, color=color, overlay=True)


def move(doc, pno, rect, dx, dy, clear=True, bg=None):
    """cut the vector region `rect` of the original page and show it shifted by (dx,dy)"""
    page = doc[pno]
    r = pymupdf.Rect(rect)
    src = orig(doc, pno)
    if clear:
        cover(page, r, bg)
    page.show_pdf_page(r + (dx, dy, dx, dy), src, pno, clip=r, overlay=True)


def place(doc, pno, rect, pdf, fpno=0, clear=True, bg=None, keep_aspect=True):
    page = doc[pno]
    r = pymupdf.Rect(rect)
    if clear:
        cover(page, r, bg)
    fd = pymupdf.open(pdf)
    page.show_pdf_page(r, fd, fpno, keep_proportion=keep_aspect, overlay=True)
