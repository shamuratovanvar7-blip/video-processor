#!/usr/bin/env python3
"""Shrink the book PDF: photo-like PNG images -> JPEG (q92, 4:4:4), fully-opaque soft masks dropped.

Per image: encode JPEG; use it only when it is clearly smaller than the existing Flate stream
(ratio <= RATIO) and the round-trip error is small (so flat icons / line art stay lossless).
Usage: compress.py SRC.pdf DST.pdf
"""
import io, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pymupdf
from PIL import Image

Q, RATIO, MAXERR = 92, 0.6, 3.2

def main(src, dst):
    d = pymupdf.open(src)
    n = conv = dropped = 0
    before = after = 0
    for x in range(1, d.xref_length()):
        try:
            if d.xref_get_key(x, "Subtype")[1] != "/Image":
                continue
            flt = d.xref_get_key(x, "Filter")[1]
            if "Flate" not in flt:
                continue
            cs = d.xref_get_key(x, "ColorSpace")[1]
            bpc = d.xref_get_key(x, "BitsPerComponent")[1]
            if bpc != "8":
                continue
            if cs.endswith("0 R"):
                if "Indexed" in d.xref_object(int(cs.split()[0])):
                    continue
            elif cs not in ("/DeviceRGB", "/DeviceGray"):
                continue
            w, h = int(d.xref_get_key(x, "Width")[1]), int(d.xref_get_key(x, "Height")[1])
            raw = d.xref_stream_raw(x)
            n += 1
            # soft mask: drop when fully opaque
            sm = d.xref_get_key(x, "SMask")
            sm_x = int(sm[1].split()[0]) if sm[0] == "xref" else None
            if sm_x is not None:
                m = pymupdf.Pixmap(d, sm_x)
                ma = np.frombuffer(m.samples, np.uint8)
                if ma.min() >= 254:
                    d.xref_set_key(x, "SMask", "null")
                    dropped += 1
                    sm_x = None
            if w < 24 or h < 24:
                continue
            data = d.xref_stream(x)                       # exact decoded samples (no colour-management round trip)
            ch = len(data) // (w * h)
            if ch not in (1, 3) or len(data) != w * h * ch:
                continue
            arr = np.frombuffer(data, np.uint8).reshape(h, w, ch)
            mode = "RGB" if ch == 3 else "L"
            im = Image.fromarray(arr if ch == 3 else arr[:, :, 0], mode)
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=Q, subsampling=0, optimize=True)
            jb = buf.getvalue()
            if len(jb) > RATIO * len(raw):
                continue
            rt = np.asarray(Image.open(io.BytesIO(jb)).convert(mode), dtype=float)
            err = np.abs(rt - (arr if ch == 3 else arr[:, :, 0]).astype(float)).mean()
            if err > MAXERR:
                continue
            d.update_stream(x, jb, compress=False)
            d.xref_set_key(x, "Filter", "/DCTDecode")
            d.xref_set_key(x, "DecodeParms", "null")
            conv += 1
            before += len(raw)
            after += len(jb)
        except Exception as e:
            print("skip", x, repr(e)[:80])
    d.save(dst, garbage=4, deflate=True, clean=True)
    print(f"images seen {n}, JPEG {conv}, opaque masks dropped {dropped}; image bytes {before/1e6:.1f} -> {after/1e6:.1f} MB")

if __name__ == "__main__":
    main(*sys.argv[1:3])
