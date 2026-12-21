"""usage: apply_patches.py BASE.pdf OUT.pdf [patches/pNN.py ...]   (default: all patches/p*.py)"""
import sys, glob, importlib.util, pymupdf, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patchlib as L
base, out = sys.argv[1], sys.argv[2]
files = sys.argv[3:] or sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patches', 'p*.py')))
doc = pymupdf.open(base)
L.orig(doc, 0)            # freeze the untouched pages (source for L.move / L.place)
for f in files:
    spec = importlib.util.spec_from_file_location('pp', f)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    try:
        m.apply(doc, L); print('ok  ', f)
    except Exception as e:
        print('FAIL', f, repr(e))
doc.save(out, garbage=3, deflate=True)
