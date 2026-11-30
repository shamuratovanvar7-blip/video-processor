import sys, re
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf, reaction_style as rs
from reaction_style import card, runs_of, TERM, BLACK, X0, X1, RED_TEXT
W = X1 - X0

SRC = "/home/user/video-processor/kitob/q2/src_flow.pdf"
OUT = "/home/user/video-processor/kitob/q2/parts_x/x6.pdf"

_orig = rf.draw_block
def keep(blocks): return dict(kind="keep", blocks=blocks)
def ceq(items, ncols=2): return dict(kind="ceq", items=items, ncols=ncols)   # item = eq | (eq, [(tail, colour)]); eq may hold "→{label}"

def _draw_eq(cv, x, yb, eq, fs, tail):
    m = re.match(r"(.*?)→\{(.*?)\}(.*)", eq)
    if m:
        l, lab, r = m.groups()
        x1 = cv.text(x, yb, runs_of(l), fs, BLACK)
        aw = cv.width([("→", "n")], fs)
        lr = runs_of(lab); lw = cv.width(lr, fs - 1.6)
        cv.text(x1 + aw / 2 - lw / 2, yb - 11, lr, fs - 1.6, BLACK)
        x = cv.text(x1, yb, [("→", "n")], fs, BLACK)
        x = cv.text(x, yb, runs_of(r), fs, BLACK)
    else:
        x = cv.text(x, yb, runs_of(eq), fs, BLACK)
    for t, col in (tail or []):
        x = cv.text(x, yb, runs_of(t), fs, col or BLACK)
    return x

def draw(page, cv, b, y, p, src=None):
    k = b["kind"]
    if k == "ceq":
        nc = b["ncols"]; gap = 14; cw = (W - gap * (nc - 1)) / nc
        items = [(it, None) if isinstance(it, str) else it for it in b["items"]]
        lab = any("→{" in it[0] for it in items)
        CH, STEP, off = (p["CH"] + 8, p["STEP"] + 8, 19.5) if lab else (p["CH"], p["STEP"], p["CH"] / 2 + 3.6)
        for i in range(0, len(items), nc):
            for j in range(nc):
                if i + j < len(items):
                    x = X0 + j * (cw + gap)
                    eq, tail = items[i + j]
                    card(page, x, y, cw, CH)
                    _draw_eq(cv, x + 13, y + off, eq, p["FS"], tail)
            y += STEP
        return y - (STEP - CH)
    if k == "keep":     # blocks that must stay together on one page
        first = True
        for sb in b["blocks"]:
            y += 0 if first else rf._predgap(sb, p, False)
            y = draw(page, cv, sb, y, p, src); first = False
        return y
    r = _orig(page, cv, b, y, p, src)
    if k == "heading" and b["num"] != 7:   # source keeps a duplicated (hidden) text layer for the number
        num = str(b["num"]); cy = y + 11
        cv.text(X0 + 11 - cv.width([(num, "n")], 12) / 2, cy + 4.2, [(num, "n")], 12, (1, 1, 1))
    return r
rf.draw_block = draw

src = pymupdf.open(SRC)
fl = rf.Flow(src)
H, P, R, RA = rf.heading, rf.para, rf.raw, rf.raw_aligned
def red(t): return [(t, RED_TEXT)]
def blue(t): return P([(t, TERM)])
blk = []

# ---- p38 (even pdf page -> aligned)
blk += [ceq(["AlCl3 + NaOH = AlOHCl2 + NaCl", "AlOHCl2 + NaOH = Al(OH)2Cl + NaCl", "Al(OH)2Cl + NaOH = Al(OH)3↓ + NaCl"], 1),
        rf.note(["Asosli tuzlardan o'rta tuz olish uchun tegishli kislota qo'shiladi."]),
        ceq(["(CuOH)2SO4 + H2SO4 = 2CuSO4 + 2H2O", "MgOHCl + HCl = MgCl2 + H2O",
             "2FeOHSO4 + H2SO4 = Fe2(SO4)3 + 2H2O", "AlOHCl2 + HCl = AlCl3 + H2O"]),
        RA(38, (50, 228, 531, 391))]
# ---- p39: interaction table (not a reaction) -> raw
blk += [R(39, (56, 74, 553, 531))]
# ---- p40: 5.5 colours of salts with photos -> raw
blk += [RA(40, (42, 73, 539, 580)), RA(40, (42, 602, 539, 781))]
# ---- p41
blk += [keep([H(3, "Ammoniy dixromatning termik parchalanishi"),
        ceq(["(NH4)2Cr2O7 →{t} Cr2O3 + N2 + 4H2O"], 1),
        blue("«Kimyoviy vulqon»"),
        R(41, (414, 112, 501, 192))]),
        R(41, (56, 224, 553, 442)), R(41, (56, 463, 553, 568)), R(41, (56, 589, 553, 781))]
# ---- p42 (aligned raw)
blk += [keep([RA(42, (42, 73, 539, 152)),
        H(1, "Gidroksidlar"),
        blue("1)"),
        P([("Suvda erimaydigan kislotalar, erimaydigan asoslar (LiOH dan tashqari) va amfoter gidroksidlar qizdirilganda "
            "oksidlanish darajalari o'zgarmasdan tegishli oksid va suvga parchalanadi:", None)])]),
        ceq(["Erimaydigan gidroksid →{t} Oksid + H2O"], 1),
        ceq(["H2SiO3 →{t} SiO2 + H2O", "Mg(OH)2 →{t} MgO + H2O",
             ("2LiOH →{t} Li2O + H2O", red(" (istisno)")), "2Al(OH)3 →{t} Al2O3 + 3H2O"]),
        blue("2)"),
        P([("Beqaror gidroksidlar (reaksiyalarda gidroksid o'rniga oksid va suv yoziladi!):", None)]),
        ceq(["[H2CO3] → CO2 + H2O", "[2AgOH] → Ag2O + H2O", "[H2SO3] → SO2 + H2O", "[2CuOH] → Cu2O + H2O",
             "[NH4OH] → NH3 + H2O", "[Hg(OH)2] → HgO + H2O"]),
        H(2, "Karbonatlar va gidrokarbonatlar"),
        blue("1)"),
        P([("Natriy, kaliy, rubidiy va seziy karbonatlaridan tashqari barcha karbonatlar qizdirilganda oksidlanish darajalari "
            "o'zgarmasdan tegishli oksid va karbonat angidridga parchalanadi:", None)]),
        ceq([("MeCO3 →{t} MeO + CO2", red(" (Na2CO3, K2CO3, Rb2CO3, Cs2CO3 dan tashqari)"))], 1),
        ceq(["CaCO3 →{t} CaO + CO2", "Li2CO3 →{t} Li2O + CO2"]),
        blue("2)"),
        P([("Barcha gidrokarbonatlar qizdirilganda oksidlanish darajalari o'zgarmasdan karbonat, karbonat angidrid va suvga "
            "parchalanadi:", None)])]
# ---- p43
blk += [ceq(["2MeHCO3 →{t} Me2CO3 + CO2 + H2O"], 1),
        ceq(["2NaHCO3 →{t} Na2CO3 + CO2 + H2O", "Ca(HCO3)2 →{100°C} CaCO3 + CO2 + H2O"]),
        P([("* Juda qattiq qizdirilganda ishqoriy-yer metallarning gidrokarbonatlari oksid, karbonat angidrid va suvgacha "
            "parchalanishi mumkin:", None)]),
        ceq(["Ca(HCO3)2 →{1200°C} CaO + 2CO2 + H2O"], 1),
        keep([H(3, "Metallarning nitratlari"),
        P([("Qizdirilganda turlicha parchalanadi: kislorod ajraladi va elementlarning oksidlanish darajalari o'zgaradi (bu OQR).", None)]),
        R(43, (66, 311, 544, 426))]),
        ceq(["2NaNO3 →{t} 2NaNO2 + O2", "Ca(NO3)2 →{t} Ca(NO2)2 + O2", "2Ca(NO3)2 →{t} 2CaO + 4NO2 + O2",
             "2Cu(NO3)2 →{t} 2CuO + 4NO2 + O2", "2AgNO3 →{t} 2Ag + 2NO2 + O2"]),
        P([("5) Muhim istisnolar:", RED_TEXT)]),
        ceq(["4LiNO3 →{t} 2Li2O + 4NO2 + O2", "4Fe(NO3)2 →{t} 2Fe2O3 + 8NO2 + O2"]),
        H(4, "Ammoniy tuzlari"),
        P([("Esda tuting: barcha ammoniy tuzlari qizdirilganda parchalanadi! Reaksiyalar elementlarning oksidlanish darajalari "
            "o'zgarishi bilan yoki o'zgarmasdan turlicha ketadi.", None)])]
# ---- p44 (aligned raw)
blk += [RA(44, (42, 74, 539, 279)),
        H(5, "Xloridlar"),
        P([("Ko'pchilik metallarning xloridlari qizdirilganda parchalanmaydi!", None)]),
        ceq(["NH4Cl →{t} NH3 + HCl"], 1),
        H(6, "Kaliy permanganat"),
        RA(44, (52, 435, 528, 471)),
        H(7, "Xloratlar va perxloratlar"),
        blue("1)"),
        P([("Xloratlar katalizatorsiz qizdirilganda perxlorat va xloridga parchalanadi:", None)]),
        ceq(["4KClO3 →{t} 3KClO4 + KCl"], 1),
        blue("2)"),
        P([("Xloratlar katalizator ishtirokida qizdirilganda xlorid va kislorodga parchalanadi:", None)]),
        ceq(["2KClO3 →{MnO2, t} 2KCl + 3O2"], 1),
        rf.note(["KClO3 – bertolet tuzi"]),
        blue("3)"),
        P([("Perxloratlar qizdirilganda xlorid va kislorodga parchalanadi:", None)])]
# ---- p45
blk += [keep([H(8, "Kristallogidratlarning parchalanishi"),
        P([("Kristallogidratlar qizdirilganda kristallanish suvini yo'qotadi va suvsiz tuz hosil qiladi (rangi ko'pincha o'zgaradi):", None)]),
        ceq(["MeA·nH2O →{t} MeA + nH2O"], 1)]),
        ceq(["CuSO4·5H2O →{t} CuSO4 + 5H2O", "Na2CO3·10H2O →{t} Na2CO3 + 10H2O",
             "Na2SO4·10H2O →{t} Na2SO4 + 10H2O", "MgSO4·7H2O →{t} MgSO4 + 7H2O"]),
        rf.callout([("Mis kuporosi: CuSO4·5H2O (", None), ("ko'k", RED_TEXT), (") → CuSO4 (oq). Qizdirilganda ko'k rang yo'qoladi.", None)]),
        rf.callout([("Gips CaSO4·2H2O qizdirilganda alebastr 2CaSO4·H2O ga aylanadi: 2(CaSO4·2H2O) → 2CaSO4·H2O + 3H2O", None)]),
        H(9, "Malaxit"),
        ceq(["(CuOH)2CO3 →{t} 2CuO + CO2 + H2O"], 1),
        H(10, "Vodorod peroksid"),
        P([("Xona haroratida ham parchalanadi, biroq jarayonni turli birikmalar katalizlashi mumkin.", None)]),
        ceq(["2H2O2 →{MnO2} 2H2O + O2"], 1)]
# ---- p46, p47: trivial-name tables -> raw
blk += [RA(46, (42, 73, 539, 489)), RA(46, (42, 516, 539, 673)),
        R(47, (56, 74, 553, 253)), R(47, (56, 260, 553, 634))]

fl.add(blk)
out = fl.finish()
out.save(OUT)
print("pages:", len(out))
