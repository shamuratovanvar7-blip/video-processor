import sys, re, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, textfix as tf
src, dst = sys.argv[1:3]
d = pymupdf.open(src); e = tf.Edits(d); n = 0
SKIP = {79} if "Kimyo_1" in src else set()
for pn, page in enumerate(d, 1):
    if pn in SKIP:
        continue
    for sp in tf.page_spans(page):
        if sp["bbox"].y0 < 70 or sp["bbox"].y1 > 779:           # header / footer have hidden duplicates: leave
            continue
        new = tf.fix_apostrophes(sp["text"])
        if new != sp["text"]:
            m = re.search(r"\S*\w'\w\S*", sp["text"])
            if m and e.replace(pn, m.group(0), tf.fix_apostrophes(m.group(0)), y=sp["origin"][1]):
                n += 1
rep = e.apply()
print("fixed", n, [r for r in rep if "ok" not in r[3]][:3])
d.save(dst, garbage=4, deflate=True, clean=True)
