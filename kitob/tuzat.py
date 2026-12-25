"""Xatolar ro'yxatidagi tuzatishlarni ikkala qismga qo'llaydi.

python3 tuzat.py IN1.pdf IN2.pdf OUT1.pdf OUT2.pdf [modul ...]
"""
import glob
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tuzat'))
sys.dont_write_bytecode = True
from lib import Book                                                    # noqa: E402

in1, in2, out1, out2, *mods = sys.argv[1:]
bk = Book(in1, in2)
for m in mods or sorted(os.path.basename(f)[:-3] for f in glob.glob(os.path.join(HERE, 'tuzat', 'b*.py'))):
    importlib.import_module(m).apply(bk)
    print(m, 'ok')
for d, out in zip(bk.docs, (out1, out2)):
    d.save(out, garbage=4, deflate=True, use_objstms=1)
