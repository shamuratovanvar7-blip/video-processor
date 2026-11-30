import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf

H = "/home/user/video-processor/kitob/"
SRC = H + "q2/src_flow.pdf"
src = pymupdf.open(SRC)
fl = rf.Flow(src)


DX = {20: 14.4, 21: 0.0, 22: 14.4, 23: 0.0, 24: 14.4, 25: 0.0}   # frames start at x=43.1 on pages 20/22/24, 57.4 on 21/23/25
_orig_draw = rf.draw_block
def draw_block(page, cv, b, y, p, src=None):
    if b["kind"] == "rawx":
        r = pymupdf.Rect(b["rect"]); dx = b["dx"]
        page.show_pdf_page(pymupdf.Rect(r.x0 + dx, y, r.x1 + dx, y + r.height), src, b["page"] - 1, clip=r)
        return y + r.height
    return _orig_draw(page, cv, b, y, p, src)
rf.draw_block = draw_block

def R(pg, y0, y1, x0=40, x1=557):
    """raw copy of the whole body width of source page pg, y0..y1, shifted to the flow's x grid (57.5)"""
    fl.add(dict(kind="rawx", page=pg, rect=(x0, y0, x1, y1), dx=DX[pg]))


# ---- p20: V-bob title, sections 1-3, 5.1-§ title and its section 1 (all non-reaction -> raw)
R(20, 73, 121.5)
R(20, 146, 223)
R(20, 238.5, 362)
R(20, 378, 534.5)
R(20, 550, 656)
R(20, 662.5, 781)
# ---- p21
R(21, 73.5, 207.5)
R(21, 220.5, 450.5)
R(21, 462.5, 692.5)
R(21, 705.5, 781)
# ---- p22
R(22, 73.5, 263)
R(22, 272.5, 546.5)
R(22, 555.5, 781)
# ---- p23: end of the acid-residue table, 7-section (cross method) and examples 1-6
R(23, 73.5, 169)
R(23, 195.5, 508)
R(23, 520, 760)
# ---- p24: examples 7-15, 5.2-§ title
R(24, 64, 421)
R(24, 435, 486)

def method(num, title, eqs, text):
    fl.add([rf.heading(num, title), rf.cards(eqs, 2), rf.note([text])])

# ---- 5.2-§ Tuz olish usullari (p24 + p25): reaction sections in the card style
method(1, "Metall + metallmas = tuz", ["2Na + Cl2 = 2NaCl", "Cu + Cl2 = CuCl2"],
       "Metall va metallmas birikib tuz hosil qiladi.")
method(2, "Asos + kislota = tuz + suv", ["KOH + HCl = KCl + H2O", "3NaOH + H3PO4 = Na3PO4 + 3H2O"],
       "Asos va kislota neytrallanib tuz va suv hosil qiladi.")
# p25: complete neutralisation scheme with molecule drawing (raw)
R(25, 73, 204, 56, 556)
method(3, "Metall + kislota = tuz + H2", ["Zn + 2HCl = ZnCl2 + H2", "Mg + H2SO4 = MgSO4 + H2"],
       "Metall kislota bilan ta'sirlashib tuz va vodorod ajratadi.")
method(4, "Asosli oksid + kislota = tuz + suv", ["CuO + H2SO4 = CuSO4 + H2O", "MgO + 2HCl = MgCl2 + H2O"],
       "Asosli oksid kislota bilan ta'sirlashib tuz va suv hosil qiladi.")
method(5, "Asosli oksid + kislotali oksid = tuz", ["CaO + SiO2 = CaSiO3", "Na2O + SO2 = Na2SO3"],
       "Asosli va kislotali oksid o'zaro ta'sirlashib tuz hosil qiladi.")
method(6, "Asos + kislotali oksid = tuz + suv", ["P2O5 + 6NaOH = 2Na3PO4 + 3H2O", "SiO2 + 2NaOH = Na2SiO3 + H2O"],
       "Asos va kislotali oksid ta'sirlashib tuz va suv hosil qiladi.")

out = fl.finish()
out.save(H + "q2/parts_x/x3.pdf"); print("flow pages:", len(out))
if len(sys.argv) > 1:
    for i, pg in enumerate(out): pg.get_pixmap(dpi=110).save("%s/x3_%d.png" % (sys.argv[1], i + 1))
