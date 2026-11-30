import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf, reaction_style as rs
from reaction_style import card, triangle, runs_of, X0, TERM, BLACK

H = "/home/user/video-processor/kitob/"
SRC = H + "Kimyo_1-qism_yakuniy_v17.pdf"
DX_EVEN = 57.5 - 43.1      # even source pages are mirrored (content starts at x=43.1): shift raw copies to the common x grid

_orig_draw = rf.draw_block
def draw_block(page, cv, b, y, p, src=None):
    k = b["kind"]
    if k == "rawx":            # raw copy, shifted horizontally by dx
        r = pymupdf.Rect(b["rect"])
        page.show_pdf_page(pymupdf.Rect(r.x0 + b["dx"], y, r.x1 + b["dx"], y + r.height), src, b["page"] - 1, clip=r)
        return y + r.height
    if k == "noteb":           # note card with all lines in the term colour
        lines = b["lines"]; nh = 8 + 13.5 * len(lines)
        card(page, X0, y, rf.W, nh); triangle(page, X0 + 11, y + 8.2, 7)
        for i, ln in enumerate(lines):
            cv.text(X0 + 24, y + 13.6 + 13.5 * i, runs_of(ln), p["FS"] - 0.4, TERM)
        return y + nh
    return _orig_draw(page, cv, b, y, p, src)
rf.draw_block = draw_block
def rawx(pg, rect, dx=0.0): return dict(kind="rawx", page=pg, rect=tuple(rect), dx=dx)
def noteb(lines): return dict(kind="noteb", lines=lines)
def pg_h(n, title): return rf.heading(n, title)

src = pymupdf.open(SRC)
fl = rf.Flow(src)

# ---- page 84: sections 1-4 (colour circle/icon schemes) and the 3.4-§ chapter title, copied as they are
fl.add(rawx(84, (43, 74, 539, 564), DX_EVEN))
fl.add(rawx(84, (43, 571, 539, 618), DX_EVEN))
fl.add(rf.callout([("Asoslar turli usullar bilan olinadi: ", None), ("faol metallar, ularning oksidlari, gidridlar, tuzlar", TERM),
                   (" ishtirokidagi reaksiyalar natijasida.", None)]))

# ---- 3.4-§ section 1 (84 + 85)
fl.add([rf.heading(1, "Faol metall + suv → ishqor + H2"),
        rf.pills([("Metall", "n"), ("suv", "n"), ("ishqor", "n"), ("H2↑", "y")], ["+", "=", "+"]),
        rf.general([("2Me + 2H2O → 2MeOH + H2", "(ishqoriy metall)"), ("Me + 2H2O → Me(OH)2 + H2", "(ishqoriy-yer metall)")]),
        rf.cards(["2Na + 2H2O → 2NaOH + H2", "2K + 2H2O → 2KOH + H2", "Ca + 2H2O → Ca(OH)2 + H2", "2Li + 2H2O → 2LiOH + H2",
                  "Ba + 2H2O → Ba(OH)2 + H2", "2Cs + 2H2O → 2CsOH + H2", "2Rb + 2H2O → 2RbOH + H2", "Sr + 2H2O → Sr(OH)2 + H2"])])
# ---- 85
fl.add(rf.section(2, "Metall gidridi + suv → asos + H2",
      pills_=[("Ishqoriy metall gidridi", "n"), ("suv", "n"), ("asos", "n"), ("H2↑", "y")], ops=["+", "=", "+"],
      general_=[("MeH2 + 2H2O → Me(OH)2 + 2H2", "(ishqoriy-yer metall gidridi)"), ("MeH + H2O → MeOH + H2", "(ishqoriy metall gidridi)")],
      cards_=["NaH + H2O → NaOH + H2", "KH + H2O → KOH + H2", "CaH2 + 2H2O → Ca(OH)2 + 2H2", "LiH + H2O → LiOH + H2",
              "BaH2 + 2H2O → Ba(OH)2 + 2H2", "CsH + H2O → CsOH + H2", "RbH + H2O → RbOH + H2", "SrH2 + 2H2O → Sr(OH)2 + 2H2"]))
fl.add(rf.section(3, "Metall oksidi + suv → ishqor",
      pills_=[("Metall oksidi", "n"), ("suv", "n"), ("ishqor", "n")], ops=["+", "="],
      general_=[("MeO + H2O → Me(OH)2", "(ishqoriy-yer metall oksidi)"), ("Me2O + H2O → 2MeOH", "(ishqoriy metall oksidi)")],
      cards_=["Na2O + H2O → 2NaOH", "K2O + H2O → 2KOH", "CaO + H2O → Ca(OH)2", "Li2O + H2O → 2LiOH",
              "BaO + H2O → Ba(OH)2", "Cs2O + H2O → 2CsOH", "Rb2O + H2O → 2RbOH", "SrO + H2O → Sr(OH)2"]))
fl.add(rf.section(4, "Nitridlar, fosfidlar va sulfidlarning suv bilan ta’sirlashishi",
      note_=["Nitrid, fosfid va sulfidlarning suv bilan ta’sirlashganida ham asoslar hosil bo‘ladi."],
      cards_=["Na3P + 3H2O → 3NaOH + PH3↑", "AlP + 3H2O → Al(OH)3 + PH3↑", "Ca3P2 + 6H2O → 3Ca(OH)2 + 2PH3↑",
              "Al2S3 + 6H2O → 2Al(OH)3 + 3H2S↑", "AlN + 3H2O → Al(OH)3 + NH3↑", "Ca3N2 + 6H2O → 3Ca(OH)2 + 2NH3↑"]))
# ---- 85 + 86: section 5
fl.add([rf.heading(5, "Erimaydigan hamda amfoter asoslar olish"),
        rf.note(["Erimaydigan hamda amfoter asoslar olish uchun metallarning suvda eriydigan tuzlariga", "ishqorlar ta’sir ettiriladi."], True),
        rf.pills([("Metall tuzi", "n"), ("ishqor", "n"), ("asos↓", "y"), ("yangi tuz", "n")], ["+", "=", "+"]),
        rf.cards(["CuSO4 + 2KOH → Cu(OH)2↓ + K2SO4", "FeCl3 + 3NaOH → Fe(OH)3↓ + 3NaCl",
                  "FeSO4 + 2KOH → Fe(OH)2↓ + K2SO4", "ZnSO4 + 2NaOH → Zn(OH)2↓ + Na2SO4",
                  "Al2(SO4)3 + 6NaOH → 2Al(OH)3↓ + 3Na2SO4", "AlCl3 + 3NaOH → Al(OH)3↓ + 3NaCl"])])
# ---- 86
fl.add([rf.heading(6, "Eslab qoling!"),
        noteb(["Faol metall + suv → ishqor + H2.", "Metall oksidi + suv → ishqor.",
               "Metall tuzlari + ishqor → erimaydigan (yoki amfoter) asos + yangi tuz."])])
fl.add(rawx(86, (43, 328, 539, 409), DX_EVEN))                       # 3.5-§ chapter title
fl.add([rf.heading(1, "Indikatorlarning muhitga munosabati"), rawx(86, (51, 454, 530, 549), DX_EVEN)])   # colour table
fl.add(rf.section(2, "Ishqor + amfoter metall", cards_=[
    "Zn + 2NaOH → Na2ZnO2 + H2", "2Al + 2NaOH + 6H2O → 2Na[Al(OH)4] + 3H2",
    "2Al + 2NaOH + 2H2O → 2NaAlO2 + 3H2", "2Al + 6NaOH → 2Na3AlO3 + 3H2",
    "2Al + 6H2O + 6NaOH → 2Na3[Al(OH)6] + 3H2", "Be + 2NaOH → Na2BeO2 + H2"]))
fl.add(rf.section(3, "Ishqor + amfoter oksid", cards_=[
    "ZnO + 2NaOH + H2O → Na2[Zn(OH)4]", "Al2O3 + 2NaOH → 2NaAlO2 + H2O",
    "2NaOH + ZnO → Na2ZnO2 + H2O", "Al2O3 + 2NaOH + 3H2O → 2Na[Al(OH)6]"]))
out = fl.finish()
out.save(H + "parts_x/x4.pdf"); print("flow pages:", len(out))
for i, pg in enumerate(out): pg.get_pixmap(dpi=110).save("/tmp/claude-0/s/x4_%d.png" % (i + 1))
