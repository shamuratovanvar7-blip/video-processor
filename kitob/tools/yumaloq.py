"""Vektor yo'l koordinatalarini (m l c v y re) 2 xonagacha yaxlitlash — ko'zga ko'rinmas, hajm kamayadi."""
import sys, pikepdf
from decimal import Decimal
from pikepdf import Name
src, dst, nd = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2
PATH = {b'm', b'l', b'c', b'v', b'y', b're'}
Q = Decimal(1).scaleb(-nd)
pdf = pikepdf.open(src)
seen = set(); before = after = 0


def rnd(v):
    if isinstance(v, Decimal):
        r = v.quantize(Q).normalize()
        return r if r != 0 else Decimal(0)
    return v


def proc(stream):
    global before, after
    if stream.objgen in seen: return
    seen.add(stream.objgen)
    try: ins = pikepdf.parse_content_stream(stream)
    except Exception: return
    raw0 = len(stream.read_raw_bytes()); new = []; ch = False
    for operands, op in ins:
        if isinstance(op, pikepdf.Operator) and bytes(op) in PATH:
            ops2 = [rnd(o) for o in operands]; ch = True
            new.append(pikepdf.ContentStreamInstruction(ops2, op))
        else:
            new.append(pikepdf.ContentStreamInstruction(operands, op) if not isinstance(op, bytes) else (operands, op))
    if ch:
        data = pikepdf.unparse_content_stream(new)
        stream.write(data)
    before += raw0; after += len(stream.read_raw_bytes())


for x in pdf.objects:
    if isinstance(x, pikepdf.Stream) and x.get('/Subtype') == Name.Form: proc(x)
for pg in pdf.pages:
    c = pg.obj.get('/Contents')
    if c is None: continue
    for s in (c if isinstance(c, pikepdf.Array) else [c]): proc(s)
pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print(f'oqimlar {before/1e6:.1f} -> {after/1e6:.1f} MB')
