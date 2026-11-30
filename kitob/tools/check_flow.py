#!/usr/bin/env python3
"""Compare the text of source pages with the text of a re-flowed PDF (bag of tokens): nothing may be lost or invented.
Usage: check_flow.py SRC.pdf 69,70,71,72 FLOW.pdf
Tokens: words, formulas, numbers and the operators + = → ↑ ↓.  ▶ / bullets / page numbers / header text are ignored.
"""
import re, sys, collections, warnings
warnings.filterwarnings("ignore")
import pymupdf
def toks(text):
    text = text.replace("▶", " ").replace("‘", "’").replace("'", "’").replace("ʻ", "’")
    text = re.sub(r"N E O K I M Y O", " ", text)
    return collections.Counter(re.findall(r"[A-Za-zА-Яа-я0-9()↑↓°’\-]+|→|=|\+", text))
src = pymupdf.open(sys.argv[1]); pages = [int(x) for x in sys.argv[2].split(",")]
flow = pymupdf.open(sys.argv[3])
a = collections.Counter()
for p in pages:
    pg = src[p - 1]
    a += toks(pg.get_text("text", clip=pymupdf.Rect(0, 62, 595, 778)))
b = collections.Counter()
for pg in flow:
    b += toks(pg.get_text("text"))
lost, extra = a - b, b - a
print("source tokens:", sum(a.values()), "| flow tokens:", sum(b.values()))
print("LOST (in source, not in flow):", sum(lost.values()), dict(list(lost.most_common(40))))
print("EXTRA (in flow, not in source):", sum(extra.values()), dict(list(extra.most_common(40))))
sys.exit(0 if not lost and not extra else 1)
