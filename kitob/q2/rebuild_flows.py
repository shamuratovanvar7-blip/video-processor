"""Re-run the agents' build scripts with apostrophes already typeset as U+2018 / U+2019 (patched runs_of)."""
import sys, re, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import reaction_style as rs, rflow as rf, textfix as tf
_orig = rs.runs_of
def runs_of(s):
    return _orig(tf.fix_apostrophes(s))
rs.runs_of = runs_of; rf.runs_of = runs_of
for name in dir(rf):
    if getattr(rf, name, None) is _orig: setattr(rf, name, runs_of)
import pymupdf
_app = pymupdf.TextWriter.append
def _append(self, pos, text, *a, **kw):
    if isinstance(text, str) and "'" in text:
        text = tf.fix_apostrophes(text)
    return _app(self, pos, text, *a, **kw)
pymupdf.TextWriter.append = _append
k = sys.argv[1]
src = open(f"/home/user/video-processor/kitob/q2/parts_x/x{k}_build.py").read()
src = src.replace("q2/parts_x/x%s.pdf" % k, "q2/parts_xa/x%s.pdf" % k).replace("parts_x/x%s.pdf" % k, "parts_xa/x%s.pdf" % k)
sys.argv = sys.argv[:1]
assert "parts_xa" in src, "OUT path not patched"
g = {"__name__": "__main__", "__file__": f"x{k}_build.py"}
exec(compile(src, f"x{k}_build.py", "exec"), g)
