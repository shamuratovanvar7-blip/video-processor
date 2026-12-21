"""p99: cross-page clean-up after p01..p15
 - 131-132: running head 'Tabiiy manbalar' like 124-130 (p13.header_pill)
 - 122: band 18 -> 16 (120 renumbered 17 -> 15)
 - 138: 'C3H8O dan' restored (spirt izomeriyasi C3H8O dan boshlanadi)
 - spelling unified book-wide: IUPAC -> IUPAK, -dien -> -diyen
"""
import importlib.util, os, pymupdf
HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


DIEN = [7, 64, 65, 71, 77, 78, 79, 80, 96, 122, 123, 126]
IUPAC = [9, 10, 51, 55, 56, 78, 80, 92, 94, 95, 137, 138, 139, 149]


def sub(t):
    n = t
    if 'IUPAC' in n:
        n = n.replace('IUPAC', 'IUPAK')
    if 'dien' in n:
        n = n.replace('dien', 'diyen')
    return n if n != t else None


def apply(doc, L):
    p13 = _load('p13'); p09 = _load('p09')
    for pn in (131, 132):
        p13.header_pill(L, doc[pn - 1])
    # 138: restore the original word (clip of the untouched page)
    r = doc[137].rect
    hits = L.orig(doc, 0)[137].search_for('C3H8O dan')
    hits = [h for h in hits if 400 < h.y0 < 430]
    if hits:
        u = pymupdf.Rect(hits[0])
        for h in hits[1:]:
            u |= h
        L.move(doc, 137, u + (-1, -1, 1, 1), 0, 0, bg=(1, 1, 1))
    # 122 band digits
    p = doc[121]
    L.rt(p, '18', '16', bg=sample_pill(p, '18'))
    # reword on a snapshot of the *current* state
    L._orig[id(doc)] = pymupdf.open('pdf', doc.tobytes())
    for pn in sorted(set(DIEN) | set(IUPAC)):
        p09.reword(doc, L, pn - 1, sub)


def sample_pill(page, s):
    r = page.search_for(s)[0]
    pm = page.get_pixmap(dpi=72, clip=pymupdf.Rect(r.x0 - 2.5, r.y0 + 2, r.x0 - 1.5, r.y0 + 4))
    px = pm.pixel(0, 0)
    return tuple(c / 255 for c in px[:3])
