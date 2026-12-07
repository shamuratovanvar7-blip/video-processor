"""PDF ni sifatini o'zgartirmay kichraytirish: bir xil obyektlarni (rekursiv) birlashtirish + siqish."""
import sys, hashlib, pikepdf
from pikepdf import Name, Dictionary, Array, Stream

src, dst = sys.argv[1], sys.argv[2]
pdf = pikepdf.open(src)
SKIP_T = {'/Page', '/Pages', '/Catalog'}
memo, busy = {}, set()


def okey(o):
    """Bevosita bo'lmagan qiymat uchun kanonik kalit."""
    if isinstance(o, (Dictionary, Stream)) or isinstance(o, Array):
        if o.is_indirect: return ('R', ikey(o.objgen))
    if isinstance(o, Array): return ('A',) + tuple(okey(v) for v in o)
    if isinstance(o, Dictionary): return ('D',) + tuple((k, okey(o[k])) for k in sorted(o.keys()) if k != '/Parent')
    return ('V', repr(o))


def ikey(og):
    if og in memo: return memo[og]
    if og in busy: return ('cyc', og)
    busy.add(og)
    o = pdf.get_object(og)
    t = str(o.get('/Type', '')) if isinstance(o, (Dictionary, Stream)) else ''
    if t in SKIP_T: k = ('uniq', og)
    elif isinstance(o, Stream):
        d = tuple((kk, okey(o[kk])) for kk in sorted(o.keys()) if kk not in ('/Length',))
        k = ('S', d, hashlib.sha1(o.read_raw_bytes()).hexdigest())
    elif isinstance(o, (Dictionary, Array)):
        k = okey_direct(o)
    else: k = ('V', repr(o))
    busy.discard(og)
    if any(isinstance(x, tuple) and x and x[0] == 'cyc' for x in _flat(k)): k = ('uniq', og)
    memo[og] = k
    return k


def okey_direct(o):
    if isinstance(o, Array): return ('A',) + tuple(okey(v) for v in o)
    return ('D',) + tuple((kk, okey(o[kk])) for kk in sorted(o.keys()) if kk != '/Parent')


def _flat(k):
    st = [k]
    while st:
        x = st.pop()
        if isinstance(x, tuple):
            yield x; st.extend(x)


sys.setrecursionlimit(100000)
groups = {}
for o in pdf.objects:
    if not isinstance(o, (Dictionary, Stream, Array)) or not o.is_indirect: continue
    k = ikey(o.objgen)
    if k[0] == 'uniq': continue
    groups.setdefault(hash(k), []).append(o.objgen)
rep = {}
for gl in groups.values():
    if len(gl) > 1:
        for og in gl[1:]: rep[og] = gl[0]
print('takroriy obyektlar:', len(rep))


def fix(o):
    if isinstance(o, (Dictionary, Stream)):
        for kk in list(o.keys()):
            v = o[kk]
            if isinstance(v, (Dictionary, Stream, Array)) and v.is_indirect and v.objgen in rep:
                o[kk] = pdf.get_object(rep[v.objgen])
            elif isinstance(v, (Dictionary, Array)) and not v.is_indirect: fix(v)
    elif isinstance(o, Array):
        for i, v in enumerate(o):
            if isinstance(v, (Dictionary, Stream, Array)) and v.is_indirect and v.objgen in rep:
                o[i] = pdf.get_object(rep[v.objgen])
            elif isinstance(v, (Dictionary, Array)) and not v.is_indirect: fix(v)


for o in list(pdf.objects):
    if isinstance(o, (Dictionary, Stream, Array)): fix(o)
pdf.remove_unreferenced_resources()
pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate,
         recompress_flate=True)
