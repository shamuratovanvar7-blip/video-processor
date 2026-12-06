# Asosiy matnni (kolontitullardan tashqari) umumiy obyektlarning O'ZIDAN olib tashlash.
# Redaksiya har sahifa uchun manba sahifalarning nusxasini yaratib, faylni ~9 marta kattalashtirardi;
# bu yerda har bir oqim (sahifa + Form XObject) bir marta, joyida tahrirlanadi.
# Matn ko'rsatish operatori (Tj/TJ/'/") o'z oqimi koordinatasida y ∈ (Y0, Y1) bo'lsa o'chiriladi.
import sys, pikepdf
Y0, Y1 = 58.9, 786.9


def mul(a, b):
    return [a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3],
            a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3],
            a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5]]


def strip(ops, allt=False):
    I = [1, 0, 0, 1, 0, 0]
    ctm, st = I, []
    tm = tlm = I; TL = 0
    out = []; n = 0
    for operands, op in ops:
        o = str(op)
        f = [float(x) for x in operands] if o in ('cm', 'Tm', 'Td', 'TD', 'TL') else None
        if o == 'q': st.append(ctm)
        elif o == 'Q': ctm = st.pop() if st else I
        elif o == 'cm': ctm = mul(f, ctm)
        elif o == 'BT': tm = tlm = I
        elif o == 'Tm': tm = tlm = f
        elif o == 'Td': tm = tlm = mul([1, 0, 0, 1, f[0], f[1]], tlm)
        elif o == 'TD': TL = -f[1]; tm = tlm = mul([1, 0, 0, 1, f[0], f[1]], tlm)
        elif o == 'TL': TL = f[0]
        elif o == 'T*': tm = tlm = mul([1, 0, 0, 1, 0, -TL], tlm)
        elif o in ("'", '"'): tm = tlm = mul([1, 0, 0, 1, 0, -TL], tlm)
        if o in ('Tj', 'TJ', "'", '"'):
            m = mul(tm, ctm); y = m[5]
            rot = abs(m[1]) > 1e-3 or abs(m[2]) > 1e-3   # burilgan matn (shrift.py uni qayta yozmaydi) qoladi
            if not rot and (allt or Y0 < y < Y1):
                n += 1
                if o == "'": out.append(([], pikepdf.Operator('T*')))
                elif o == '"':
                    out += [([operands[0]], pikepdf.Operator('Tw')), ([operands[1]], pikepdf.Operator('Tc')), ([], pikepdf.Operator('T*'))]
                continue
        out.append((operands, op))
    return out, n


def run(src, dst):
    pdf = pikepdf.open(src)
    tot = 0
    for obj in pdf.objects:
        if isinstance(obj, pikepdf.Stream) and obj.get('/Subtype') == '/Form':
            bb = [float(v) for v in obj.BBox]
            # kichik formalar (fix.py qo'shgan bo'laklar) — o'z koordinatasida, butun matni olib tashlanadi
            new, n = strip(pikepdf.parse_content_stream(obj), allt=bb[3] - bb[1] < 800 and abs(bb[3] - bb[1] - 54) > 1)
            if n: obj.write(pikepdf.unparse_content_stream(new)); tot += n
    for p in pdf.pages:
        new, n = strip(pikepdf.parse_content_stream(p))
        if n:
            p.obj.Contents = pdf.make_stream(pikepdf.unparse_content_stream(new)); tot += n
    pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    print('olib tashlandi:', tot)


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
