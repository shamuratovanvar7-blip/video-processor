"""300 dpi dan yuqori rasmlarni 300 dpi ga tushirish (bosma sifati saqlanadi)."""
import sys, io, fitz
from PIL import Image
src, dst, TD = sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 300
d = fitz.open(src); done = set(); n = 0; b0 = b1 = 0
for p in d:
    for im in p.get_images(full=True):
        x, smask = im[0], im[1]
        if x in done: continue
        done.add(x)
        try: rs = p.get_image_rects(x)
        except Exception: continue
        if not rs: continue
        wpt = max(r.width for r in rs); hpt = max(r.height for r in rs)
        W, H = im[2], im[3]
        dpi = min(W / wpt * 72, H / hpt * 72) if wpt > 0 and hpt > 0 else 0
        if dpi < TD * 1.15: continue
        k = TD / dpi; nw, nh = max(1, round(W * k)), max(1, round(H * k))
        try: pix = fitz.Pixmap(d, x)
        except Exception: continue
        if pix.n - pix.alpha >= 4 or pix.colorspace is None: continue
        if pix.alpha: pix = fitz.Pixmap(pix, 0)
        mode = 'L' if pix.n == 1 else 'RGB'
        img = Image.frombytes(mode, (pix.width, pix.height), pix.samples).resize((nw, nh), Image.LANCZOS)
        raw0 = len(d.xref_stream_raw(x)); filt = d.xref_get_key(x, 'Filter')[1]
        buf = io.BytesIO()
        if filt == '/DCTDecode': img.save(buf, 'JPEG', quality=92, subsampling=0, optimize=True); nf = 'DCTDecode'
        else: buf.write(__import__('zlib').compress(img.tobytes(), 9)); nf = 'FlateDecode'
        data = buf.getvalue()
        if len(data) >= raw0: continue
        d.update_stream(x, data, compress=0)
        d.xref_set_key(x, 'Filter', '/' + nf); d.xref_set_key(x, 'Width', str(nw)); d.xref_set_key(x, 'Height', str(nh))
        d.xref_set_key(x, 'DecodeParms', 'null'); d.xref_set_key(x, 'BitsPerComponent', '8')
        d.xref_set_key(x, 'ColorSpace', '/DeviceGray' if mode == 'L' else '/DeviceRGB')
        if smask:
            try:
                mp = fitz.Pixmap(d, smask)
                mi = Image.frombytes('L', (mp.width, mp.height), mp.samples).resize((nw, nh), Image.LANCZOS)
                d.update_stream(smask, __import__('zlib').compress(mi.tobytes(), 9), compress=0)
                d.xref_set_key(smask, 'Filter', '/FlateDecode'); d.xref_set_key(smask, 'Width', str(nw)); d.xref_set_key(smask, 'Height', str(nh))
                d.xref_set_key(smask, 'DecodeParms', 'null'); d.xref_set_key(smask, 'BitsPerComponent', '8')
            except Exception: pass
        n += 1; b0 += raw0; b1 += len(data)
d.save(dst, garbage=3, deflate=True, use_objstms=1)
print(f'{n} rasm: {b0/1e6:.1f} -> {b1/1e6:.1f} MB')
