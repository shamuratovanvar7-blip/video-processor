import sys, json, glob, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, imglabel as il
for n in (int(a) for a in sys.argv[1:]):
    d=pymupdf.open(f"q{n}/s5.pdf"); done=0; bad=[]
    for f in sorted(glob.glob(f"q{n}/imgedits/[jk]*_edits.json")):
        for el in json.load(open(f)):
            try:
                il.relabel(d, el["pages"], el["xref"], el["items"], clear_text=bool(el.get("clear_vector_text_rects")))
                if il.relabel.last_skipped: bad.append((el["xref"],el["pages"],"not visible"))
                else: done+=1
            except Exception as ex: bad.append((el["xref"],el["pages"],str(ex)[:80]))
    d.save(f"q{n}/s6.pdf",garbage=4,deflate=True,clean=True)
    print(n,"relabelled",done,"bad",bad)
