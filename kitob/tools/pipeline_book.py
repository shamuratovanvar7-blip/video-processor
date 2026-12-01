#!/usr/bin/env python3
"""Mechanical stages for a new book (same recipe as parts 1-3):
 s1 fonts (STIX; Type3 letter pages through CMU Roman first) -> s2 white text on dark teal -> s3 frames #00CCFF dashed, teal -> #13BBAF
 -> s4 soft pictures sharper, JPEG where useful, form de-duplication.
Usage: pipeline_book.py DIR   (DIR/orig.pdf must exist; results DIR/s1.pdf ... DIR/s4.pdf; surveys DIR/*.json)"""
import sys, os, subprocess, warnings, collections
warnings.filterwarnings("ignore")
import pymupdf
D = sys.argv[1].rstrip("/")
K = "/home/user/video-processor/kitob"
T = f"{K}/tools"
def run(*a):
    print("$", " ".join(a[:3]), flush=True)
    r = subprocess.run(a, cwd=K, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print("\n".join(l for l in out[-3:] if "arn" not in l), flush=True)
# s1
run("python3", f"{T}/reskin_stix.py", f"{D}/orig.pdf", f"{D}/s1a.pdf")
d = pymupdf.open(f"{D}/s1a.pdf"); t3 = []
for i, p in enumerate(d, 1):
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = s["text"].strip()
                if t and s["font"].startswith("Type3") and any(c.isalnum() for c in t) and i not in t3:
                    t3.append(i)
print("Type3 letter pages:", t3, flush=True)
if t3:
    run("python3", f"{T}/to_roman.py", f"{D}/s1a.pdf", f"{D}/s1b.pdf", *map(str, t3))
    run("python3", f"{T}/reskin_stix.py", f"{D}/s1b.pdf", f"{D}/s1c.pdf")
    a = pymupdf.open(f"{D}/s1a.pdf"); b = pymupdf.open(f"{D}/s1c.pdf")
    for i, pn in enumerate(t3):
        a.insert_pdf(b, from_page=i, to_page=i, start_at=pn); a.delete_page(pn - 1)
    a.save(f"{D}/s1.pdf", garbage=3, deflate=True)
else:
    os.replace(f"{D}/s1a.pdf", f"{D}/s1.pdf")
# s2 white text on saturated teal (teal is still #12A0A3 here)
run("python3", f"{T}/whiten.py", f"{D}/s1.pdf", f"{D}/s2.pdf")
# s3 frames + teal retarget
run("python3", f"{T}/colorframes.py", f"{D}/s2.pdf", f"{D}/s3a.pdf", "#00CCFF")
run("python3", f"{T}/retarget_teal.py", f"{D}/s3a.pdf", f"{D}/s3.pdf", "#13BBAF")
# s4 pictures
for t, out in (("blur_inventory", "blur_inventory.json"),):
    src = open(f"{T}/{t}.py").read().replace('"blur/inventory.json"', f'"{D}/blur_inventory.json"')
    open(f"{D}/{t}.py", "w").write(src)
src = open(f"{T}/enhance_blurry.py").read().replace(f"{K}/blur/inventory.json", f"{K}/{D}/blur_inventory.json").replace(f"{K}/blur/applied.json", f"{K}/{D}/blur_applied.json")
open(f"{D}/enhance_blurry.py", "w").write(src)
for t, out in (("cutoff_survey", "cutoff_candidates.json"), ("gap_survey", "gaps.json")):
    s = open(f"{T}/{t}.py").read().replace('"cutoff/candidates.json"', f'"{D}/cutoff_candidates.json"').replace('"layout/gaps.json"', f'"{D}/gaps.json"')
    open(f"{D}/{t}.py", "w").write(s)
run("python3", f"{D}/blur_inventory.py", f"{D}/s3.pdf")
run("python3", f"{D}/cutoff_survey.py", f"{D}/s3.pdf")
run("python3", f"{D}/gap_survey.py", f"{D}/s3.pdf")
run("python3", f"{D}/enhance_blurry.py", f"{D}/s3.pdf", f"{D}/s4raw.pdf", "--max-p98", "520")
run("python3", f"{T}/compress.py", f"{D}/s4raw.pdf", f"{D}/s4c.pdf")
run("python3", f"{T}/dedupe_forms.py", f"{D}/s4c.pdf", f"{D}/s4.pdf")
print("DONE", os.path.getsize(f"{D}/s4.pdf") / 1e6, "MB", flush=True)
