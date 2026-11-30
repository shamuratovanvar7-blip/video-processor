import sys
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf, reaction_style as rs
from reaction_style import card, pill_c, runs_of, ACCENT, PILL, TERM, BLACK, GRAY, X0, X1
W = X1 - X0

SRC = "/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v17.pdf"
OUT = "/home/user/video-processor/kitob/parts_x/x2.pdf"
DX = 14.4   # odd source pages are shifted left by 14.4 pt relative to the engine's X0..X1

_orig = rf.draw_block
def rawx(page_no, rect, dx=DX): return dict(kind="rawx", page=page_no, rect=tuple(rect), dx=dx)
def duo(cols): return dict(kind="duo", cols=cols)   # col = dict(label, items=[str | ("t", text)])

def draw(page, cv, b, y, p, src=None):
    k = b["kind"]
    if k == "rawx":
        r = pymupdf.Rect(b["rect"])
        page.show_pdf_page(pymupdf.Rect(r.x0 + b["dx"], y, r.x1 + b["dx"], y + r.height), src, b["page"] - 1, clip=r)
        return y + r.height
    if k == "duo":
        fw = (W - 14) / 2
        def col_h(c):
            h = 10 + 17.5 + 9
            for it in c["items"]:
                h += 15 if isinstance(it, tuple) else p["STEP"]
            return h - 0 + 4
        fh = max(col_h(c) for c in b["cols"])
        for ci, c in enumerate(b["cols"]):
            fx = X0 + ci * (fw + 14)
            sh = page.new_shape()
            sh.draw_rect(pymupdf.Rect(fx, y, fx + fw, y + fh), radius=0.07)
            sh.finish(color=(0.80, 0.90, 0.88), fill=(1, 1, 1), width=0.8)
            sh.commit()
            lab = runs_of(c["label"]); lw = cv.width(lab, 9.6) + 20
            pill_c(page, fx + 10, y + 10, lw, 17.5, ACCENT, PILL)
            cv.text(fx + 20, y + 10 + 8.75 + 3.4, lab, 9.6, TERM)
            yy = y + 10 + 17.5 + 9
            for it in c["items"]:
                if isinstance(it, tuple):
                    cv.text(fx + 12, yy + 8, runs_of(it[1]), p["FS"] - 0.4, BLACK); yy += 15
                else:
                    card(page, fx + 10, yy, fw - 20, p["CH"])
                    cv.text(fx + 22, yy + p["CH"] / 2 + 3.6, runs_of(it), p["FS"], BLACK); yy += p["STEP"]
        return y + fh
    r = _orig(page, cv, b, y, p, src)
    if k == "heading":   # source keeps a duplicated (hidden) text layer for the number; reproduce it (same place, same look)
        num = str(b["num"]); cy = y + 11
        cv.text(X0 + 11 - cv.width([(num, "n")], 12) / 2, cy + 4.2, [(num, "n")], 12, (1, 1, 1))
    return r
rf.draw_block = draw

src = pymupdf.open(SRC)
fl = rf.Flow(src)
S = rf.section
N, Y = "n", "y"
blk = []

# ---------------- source page 73
blk += S(5, "Amfoter oksid + kislotali oksid = tuz",
         pills_=[("Amfoter oksid", N), ("Kislotali oksid", N), ("Tuz", Y)], ops=["+", "="],
         cards_=["Al2O3 + 3SO3 = Al2(SO4)3", "Al2O3 + 3N2O5 = 2Al(NO3)3", "ZnO + N2O5 = Zn(NO3)2", "ZnO + SO3 = ZnSO4"])
blk += S(6, "Amfoter oksid + kislota = tuz + suv",
         pills_=[("Amfoter oksid", N), ("Kislota", N), ("Tuz", Y), ("Suv", Y)], ops=["+", "=", "+"],
         cards_=["Al2O3 + 3H2SO4 = Al2(SO4)3 + 3H2O", "Al2O3 + 6HNO3 = 2Al(NO3)3 + 3H2O",
                 "ZnO + 2HNO3 = Zn(NO3)2 + H2O", "ZnO + H2SO4 = ZnSO4 + H2O"])
blk += [rf.heading(7, "Amfoter oksidlarning reaksiyalari"),
        rf.bar("1. Amfoter oksid + asosli oksid = tuz"),
        rf.pills([("Amfoter oksid", N), ("Asosli oksid", N), ("Tuz", Y)], ["+", "="]),
        rf.cards(["ZnO + CaO = CaZnO2", "ZnO + Li2O = Li2ZnO2", "Al2O3 + CaO = Ca(AlO2)2", "Al2O3 + Li2O = 2LiAlO2"]),
        rf.bar("2. Amfoter oksid + ishqor = tuz + suv"),
        rf.pills([("Amfoter oksid", N), ("ishqor", N), ("tuz", Y), ("suv", Y)], ["+", "=", "+"]),
        rf.cards(["ZnO + 2KOH = K2ZnO2 + H2O", "Al2O3 + 2NaOH = 2NaAlO2 + H2O"]),
        rf.bar("3. Amfoter oksid + ishqor + suv = kompleks tuz"),
        rf.pills([("Amfoter oksid", N), ("ishqor", N), ("kompleks tuz", Y), ("suv", Y)], ["+", "=", "+"]),
        rf.cards(["ZnO + 2KOH + H2O = K2[Zn(OH)4]", "Al2O3 + 2NaOH + 3H2O = 2Na[Al(OH)4]"])]
blk += [rf.heading(8, "Amfoter birikmalarning reaksiyalari"),
        rf.para([("Tuz: kation + anion – «yurak» qoidasi", GRAY)], size=9.4),
        rf.bar("1. Kislota + amfoter birikma"),
        rf.pills([("kislota", N), ("amfoter birikma", N), ("Tuz", Y), ("Suv", Y)], ["+", "=", "+"]),
        rf.cards(["Al2O3 + 6HCl = 2AlCl3 + 3H2O", "ZnO + 2HCl = ZnCl2 + H2O"]),
        rf.bar("2. Asos + amfoter birikma"),
        rf.pills([("asos", N), ("amfoter birikma", N), ("Tuz", Y), ("Suv", Y)], ["+", "=", "+"]),
        rf.cards(["Al2O3 + 2NaOH = 2NaAlO2 + H2O", "ZnO + 2NaOH = Na2ZnO2 + H2O"])]

# ---------------- source page 74 (even page, x unchanged)
blk += [rf.raw(74, (57, 74, 553, 327)),          # comparison table card
        rf.raw(74, (57, 352, 553, 452)),         # chapter title 2.5-§ + subtitle
        rf.raw(74, (57, 484, 553, 513)),         # two labels (O2 2-, O2 -)
        rf.raw(74, (57, 546, 553, 771))]         # 1 Umumiy ma'lumot card (superscript charges)

# ---------------- source page 75
blk += [rf.heading(2, "Nomlanishi"), rawx(75, (52, 110, 528, 244))]
blk += [rf.heading(3, "Olinishi"),
        duo([dict(label="Peroksidlar:", items=[("t", "metallni kislorodda yondirish"), "2Na + O2 → Na2O2", "Ba + O2 → BaO2",
                                               ("t", "Metall oksidini oksidlash:"), "2BaO + O2 → 2BaO2"]),
             dict(label="Superoksidlar:", items=[("t", "ishqoriy metall + O2"), "K + O2 → KO2", "Rb + O2 → RbO2", "Cs + O2 → CsO2"])])]
blk += [rf.heading(4, "Sovuq va issiq suv bilan ta'siri"),
        duo([dict(label="Peroksidlar (sovuq suv):", items=["Na2O2 + 2H2O → 2NaOH + H2O2", "BaO2 + 2H2O → Ba(OH)2 + H2O2",
                                                           ("t", "Issiq suvda: H2O2 parchalanadi:"), "2Na2O2 + 2H2O → 4NaOH + O2↑"]),
             dict(label="Superoksidlar (sovuq suv):", items=["2KO2 + 2H2O → 2KOH + H2O2 + O2↑", ("t", "Issiq suvda:"),
                                                             "4KO2 + 2H2O → 4KOH + 3O2↑"])])]
blk += [rf.heading(5, "H2O2 ning parchalanishi (katalizator)"),
        rf.para([("Parchalanish MnO2 katalizator ishtirokida tez kechadi:", None)]),
        rf.cards(["2H2O2 →(MnO2) 2H2O + O2↑"], ncols=1),
        rf.note(["MnO2 reaksiyada sarflanmaydi, faqat parchalanish jarayonini tezlashtiradi."])]

fl.add(blk)
out = fl.finish()
out.save(OUT)
print("pages:", len(out))
