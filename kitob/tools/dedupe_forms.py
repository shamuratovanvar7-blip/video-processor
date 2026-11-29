#!/usr/bin/env python3
"""Forms with identical content + resources -> one master form; every duplicate becomes a tiny wrapper
(`/Fm0 Do`) that keeps its own /Matrix, /BBox (clip) and /Group.  Rendering is unchanged.
Usage: dedupe_forms.py SRC.pdf DST.pdf
"""
import sys, hashlib, collections, warnings
warnings.filterwarnings("ignore")
import pikepdf
from pikepdf import Name, Dictionary, Array, Stream

MIN_BYTES = 500
src, dst = sys.argv[1:3]
SKIP_PAGES = {int(a) for a in sys.argv[3:]}          # pages whose forms must stay untouched
pdf = pikepdf.open(src)
keep = set()
def walk(res):
    if res is None or "/XObject" not in res:
        return
    for k, v in res.XObject.items():
        if v.objgen in keep:
            continue
        keep.add(v.objgen)
        if v.get("/Subtype") == Name.Form:
            walk(v.get("/Resources"))
for pn in SKIP_PAGES:
    walk(pdf.pages[pn - 1].get("/Resources"))
groups = collections.defaultdict(list)
for obj in pdf.objects:
    if not isinstance(obj, Stream):
        continue
    if obj.get("/Subtype") != Name.Form or obj.objgen in keep:
        continue
    try:
        data = obj.read_bytes()
    except Exception:
        continue
    if len(data) < MIN_BYTES:
        continue
    res = obj.get("/Resources")
    rk = repr(res.objgen) if (res is not None and res.is_indirect) else repr(res)
    groups[(hashlib.sha1(data).hexdigest(), rk)].append((obj, data))
saved = n_groups = n_wrap = 0
for key, members in groups.items():
    if len(members) < 2:
        continue
    n_groups += 1
    first, data = members[0]
    res = first.get("/Resources")
    master = pdf.make_stream(data)
    master["/Type"] = Name.XObject
    master["/Subtype"] = Name.Form
    master["/BBox"] = Array([-32000, -32000, 32000, 32000])
    if res is not None:
        master["/Resources"] = res
    for obj, d in members:
        before = len(obj.read_raw_bytes())
        obj.write(b"/Fm0 Do\n")
        obj["/Resources"] = Dictionary(XObject=Dictionary(Fm0=master))
        for k in ("/Filter", "/DecodeParms"):
            if k in obj:
                del obj[k]
        n_wrap += 1
        saved += before
pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
print(f"form groups deduped {n_groups}, wrappers {n_wrap}, ~{saved/1e6:.1f} MB of raw form bytes replaced")
