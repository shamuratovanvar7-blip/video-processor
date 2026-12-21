"""Merge byte-identical image and font-file streams (left duplicated when several PDFs are joined).
usage: dedupe_streams.py IN.pdf OUT.pdf"""
import sys, hashlib
import pikepdf

pdf = pikepdf.open(sys.argv[1])
canon, alias = {}, {}
for o in pdf.objects:
    if not isinstance(o, pikepdf.Stream) or not o.is_indirect:
        continue
    st = o.get('/Subtype')
    isfont = any(k in o for k in ('/Length1', '/Length2', '/Length3')) or st in ('/Type1C', '/CIDFontType0C', '/OpenType')
    if st != '/Image' and not isfont:
        continue
    d = {k: str(v) for k, v in o.items() if k not in ('/Length', '/SMask', '/Mask')}
    sm = o.get('/SMask')
    smh = hashlib.md5(sm.read_raw_bytes()).hexdigest() if isinstance(sm, pikepdf.Stream) else ''
    key = hashlib.md5(o.read_raw_bytes() + repr(sorted(d.items())).encode() + smh.encode()).hexdigest()
    if key in canon:
        alias[o.objgen] = canon[key]
    else:
        canon[key] = o

seen = set()
def walk(obj):
    if isinstance(obj, (pikepdf.Dictionary, pikepdf.Stream)):
        if obj.is_indirect:
            if obj.objgen in seen:
                return
            seen.add(obj.objgen)
        for k in list(obj.keys()):
            v = obj[k]
            if isinstance(v, pikepdf.Object) and v.is_indirect and v.objgen in alias:
                obj[k] = alias[v.objgen]
            else:
                walk(v)
    elif isinstance(obj, pikepdf.Array):
        for i in range(len(obj)):
            v = obj[i]
            if isinstance(v, pikepdf.Object) and v.is_indirect and v.objgen in alias:
                obj[i] = alias[v.objgen]
            else:
                walk(v)

for pg in pdf.pages:
    walk(pg.obj)
pdf.save(sys.argv[2], compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print('merged', len(alias), 'duplicate streams')
