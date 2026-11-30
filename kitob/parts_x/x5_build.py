import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf, reaction_style as rs
SRC = "/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v17.pdf"
DX88 = 14.4   # page 88 is a mirrored (even) page: shift raw copies so they align with the card column (X0..X1)

_orig = rf.draw_block
def draw_block(page, cv, b, y, p, src=None):
    k = b["kind"]
    if k == "rawx":                       # raw copy with horizontal shift
        r = pymupdf.Rect(b["rect"]); dx = b["dx"]
        page.show_pdf_page(pymupdf.Rect(r.x0 + dx, y, r.x1 + dx, y + r.height), src, b["page"] - 1, clip=r)
        return y + r.height
    if k == "noteparts":                  # arrow-marked card; each item = parts list [(text, colour|None)], wrapped
        fs, lh = p["FS"] - 0.4, p["FS"] + 3.0
        items = [rf._wrap(cv, it, fs, rf.W - 24 - 12) for it in b["items"]]
        n = sum(len(i) for i in items)
        nh = 10 + lh * n + 4 * (len(items) - 1)
        rs.card(page, rf.X0, y, rf.W, nh)
        yy = y + 5
        for lines in items:
            rs.triangle(page, rf.X0 + 11, yy + 3.2, 7)
            for ln in lines:
                x = rf.X0 + 24
                for w_, col in ln:
                    x = cv.text(x, yy + 9.4, rs.runs_of(w_), fs, col)
                yy += lh
            yy += 4
        return y + nh
    return _orig(page, cv, b, y, p, src)
rf.draw_block = draw_block

def rawx(pg, rect, dx): return dict(kind="rawx", page=pg, rect=tuple(rect), dx=dx)

src = pymupdf.open(SRC)
fl = rf.Flow(src)
T = rs.TERM

# ---- page 87
fl.add(rf.section(4, "Ishqor + amfoter asos", cards_=[
    "Zn(OH)2 + 2NaOH → Na2[Zn(OH)4]", "Al(OH)3 + 3NaOH → Na3[Al(OH)6]",
    "Al(OH)3 + NaOH → NaAlO2 + 2H2O", "Be(OH)2 + 2KOH → K2BeO2 + 2H2O",
    "Al(OH)3 + NaOH → Na[Al(OH)4]", "Be(OH)2 + 2KOH → K2[Be(OH)4]",
    "Al(OH)3 + 3NaOH → Na3AlO3 + 3H2O", "Cr(OH)3 + NaOH → NaCrO2 + 2H2O",
    "Cr(OH)3 + 3NaOH → Na3[Cr(OH)6]"]))
fl.add(rf.section(5, "Asos + kislotali oksid → tuz + suv",
    pills_=[("Asos", "n"), ("kislotali oksid", "n"), ("tuz", "y"), ("suv", "n")], ops=["+", "=", "+"],
    cards_=["2NaOH + CO2 → Na2CO3 + H2O", "2KOH + SO3 → K2SO4 + H2O",
            "6NaOH + P2O5 → 2Na3PO4 + 3H2O", "Ca(OH)2 + N2O5 → Ca(NO3)2 + H2O",
            "2KOH + Cl2O7 → 2KClO4 + H2O", "Ba(OH)2 + N2O3 → Ba(NO2)2 + H2O",
            "CrO3 + 2NaOH → Na2CrO4 + H2O", "2KOH + Mn2O7 → 2KMnO4 + H2O"]))
fl.add(rf.section(6, "Asos + kislota → tuz + suv",
    pills_=[("Asos", "n"), ("kislota", "n"), ("tuz", "y"), ("suv", "n")], ops=["+", "=", "+"],
    cards_=["NaOH + HCl = NaCl + H2O", "Ca(OH)2 + H3PO4 = CaHPO4 + 2H2O",
            "Mg(OH)2 + HCl = Mg(OH)Cl + H2O", "2NaOH + H2SO4 = Na2SO4 + 2H2O"]))
fl.add(rf.section(7, "Ishqor + metallmas → tuz(lar) + suv",
    pills_=[("Ishqor", "n"), ("metallmas", "n"), ("tuz(lar)", "y"), ("suv", "n")], ops=["+", "=", "+"],
    general_=[("2NaOH (sovuq) + G2 = NaGO + NaG + H2O", "(G – galogen: Cl, Br, I)"),
              ("6NaOH (issiq) + 3G2 = NaGO3 + 5NaG + 3H2O", None),
              ("6KOH + 3S = K2SO3 + 2K2S + 3H2O", None),
              ("2KOH + Si + H2O = K2SiO3 + 2H2", None),
              ("KOH + C = reaksiyaga kirishmaydi", None)]))
fl.add(rf.section(8, "Metallmas + ishqor"))
fl.add(rf.para([("Metallmaslarning ishqor eritmalari bilan reaksiyalari (X – reaksiya bormaydi)", None)]))

# ---- page 88
fl.add(rawx(88, (50, 84, 530, 354), DX88))      # table: metallmas + ishqor (non-reaction table, raw)
fl.add(rf.heading(9, "Eslab qoling!"))
fl.add(dict(kind="noteparts", items=[
    [("Amfoter metall/oksid/asoslar ishqor bilan reaksiyaga kirishganda sharoitga qarab ", None), ("gidroksokompleks", T),
     (" yoki ", None), ("oddiy tuz", T), (" hosil bo‘lishi mumkin.", None)],
    [("Asos + kislota va Asos + kislotali oksid reaksiyalari ", None), ("neytrallanish", T), (" reaksiyalaridir.", None)]]))
fl.add(rawx(88, (56, 499, 525, 546), DX88))     # chapter title 3.6-§
fl.add(rawx(88, (43, 566, 539, 780), DX88))     # uses card (NaOH, KOH, Ca(OH)2)
out = fl.finish(); out.save("/home/user/video-processor/kitob/parts_x/x5.pdf"); print("pages", len(out))
