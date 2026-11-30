import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, imglabel as il
FILES = {1: "Kimyo_1-qism_yakuniy_v30_yakuniy.pdf", 2: "Kimyo_2-qism_yakuniy_v10_yakuniy.pdf", 3: "Kimyo_3-qism_yakuniy_v7_yakuniy.pdf"}
OUT = {1: "Kimyo_1-qism_yakuniy_v31_rasm_yozuv.pdf", 2: "Kimyo_2-qism_yakuniy_v11_rasm_yozuv.pdf", 3: "Kimyo_3-qism_yakuniy_v8_rasm_yozuv.pdf"}
edits = []
for n in ("i1", "i2", "i3", "i4", "i5"):
    edits += json.load(open(f"cmp/imgedits/{n}_edits.json"))
for k in (1, 2, 3):
    d = pymupdf.open(FILES[k]); done = 0; bad = []
    for el in [e for e in edits if e["file"] == k]:
        if el.get("clear_vector_text_rects") and not il.is_visible(d, el["pages"], el["xref"]):
            bad.append((el["xref"], el["pages"], "covered: old vector text kept")); continue
        for pg in el["pages"]:
            for r in el.get("clear_vector_text_rects", []):
                page = d[pg - 1]
                page.add_redact_annot(pymupdf.Rect(*r))
                page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
        try:
            il.relabel(d, el["pages"], el["xref"], el["items"])
            if il.relabel.last_skipped: bad.append((el["xref"], el["pages"], "NOT VISIBLE -> skipped"))
            else: done += 1
        except Exception as ex:
            bad.append((el["xref"], el["pages"], str(ex)[:80]))
    d.save(OUT[k], garbage=4, deflate=True, clean=True)
    print("file", k, "images relabelled:", done, "errors:", bad)
