import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf
import reaction_style as rs
SRC = "/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v17.pdf"
OUT = "/home/user/video-processor/kitob/parts_x/x1.pdf"
src = pymupdf.open(SRC)

def raw(pg, rect, dx=0):
    return rf.raw_aligned(pg, rect)
DX = 14.4
T = rs.TERM
H, P, C, N, B, G, PA = rf.heading, rf.pills, rf.cards, rf.note, rf.bar, rf.general, rf.para

fl = rf.Flow(src)
A = fl.add
# ---------------- page 69
A(raw(69, (43, 74, 539, 174), DX))                                   # 1: Asosli oksidlarga mos asoslar (schema table)
A([H(2, "Olinishi: metall + O2 = asosli oksid"), P([("Metall", "n"), ("O2", "n"), ("asosli oksid", "n")], ["+", "="]),
   C(["2Cu + O2 = 2CuO", "2Mg + O2 = 2MgO", "2Ca + O2 = 2CaO", "2Ba + O2 = 2BaO", "2Fe + O2 = 2FeO", "4Li + O2 = 2Li2O"], 3),
   PA([("Ba‘zi metallarga kislorod ta‘sir ettirilganda avval peroksidlar hosil bo‘ladi: 2Na + O2 = Na2O2 ; K + O2 = KO2", None)]),
   PA([("So‘ngra bu peroksidlarga metall ta‘sir etganda oksidlarga aylantiriladi: Na2O2 + 2Na = 2Na2O ; KO2 + 3K = 2K2O", None)])])
A([H(3, "Asoslarni parchalab: asos = asosli oksid + suv"), P([("Asos", "n"), ("asosli oksid", "n"), ("suv", "y")], ["=", "+"]),
   C(["Ca(OH)2 = CaO + H2O", "Cu(OH)2 = CuO + H2O", "Fe(OH)2 = FeO + H2O", "2CuOH = Cu2O + H2O", "Ba(OH)2 = BaO + H2O", "Mg(OH)2 = MgO + H2O"]),
   PA([("KOH = X ; NaOH = X – ishqorlar parchalanmaydi.", None)])])
A([H(4, "Tuzlarni parchalab asosli oksid olish"),
   C(["CaCO3 = CaO + CO2", "MgCO3 = MgO + CO2", "Ca3(PO4)2 = 3CaO + P2O5", "2Cu(NO3)2 = 2CuO + 4NO2 + O2"]),
   PA([("Ishqoriy metall karbonatlari parchalanmaydi: Na2CO3 = X ; K2CO3 = X", None)])])
pass  # natural pagination
A([H(5, "Asosli oksidlar — Kimyoviy xossalari"), rf.subhead("Suv bilan ta‘sirlashishi"),
   rf.callout([("I va II guruh asosiy guruh elementlari metallarining oksidlari (BeO va MgO dan tashqari) suv bilan ta‘sirlashganda ", None),
               ("asoslar", T), (" hosil bo‘ladi. Qolgan guruhlardagi metallarning oksidlari suv bilan ta‘sirlashmaydi.", None)]),
   rf.triple([dict(label="Suv bilan ta‘sirlashadi", items=["K2O + H2O = 2KOH", "Cs2O + H2O = 2CsOH", "Li2O + H2O = 2LiOH", "CaO + H2O = Ca(OH)2"]),
              dict(label="Suv bilan ta‘sirlashadi", items=["Na2O + H2O = 2NaOH", "BaO + H2O = Ba(OH)2", "Rb2O + H2O = 2RbOH", "SrO + H2O = Sr(OH)2"]),
              dict(label="Suv bilan ta‘sirlashmaydi", no=True, items=["CuO + H2O = X", "MnO + H2O = X", "FeO + H2O = X", "CrO + H2O = X"])])])
# ---------------- page 70
A([H(6, "Asosli oksid + kislotali oksid = tuz"), P([("Asosli oksid", "n"), ("Kislotali oksid", "n"), ("tuz", "n")], ["+", "="]),
   C(["CaO + CO2 = CaCO3", "Na2O + SO3 = Na2SO4", "CuO + SO3 = CuSO4", "3MgO + P2O5 = Mg3(PO4)2", "K2O + Cl2O5 = 2KClO3", "Li2O + N2O5 = 2LiNO3"])])
A([H(7, "Asosli oksid + kislota = tuz + suv"), P([("Asosli oksid", "n"), ("kislota", "n"), ("tuz", "n"), ("suv", "y")], ["+", "=", "+"]),
   C(["CuO + H2SO4 = CuSO4 + H2O", "CaO + 2HCl = CaCl2 + H2O", "K2O + H2SO4 = K2SO4 + H2O", "Na2O + 2HNO3 = 2NaNO3 + H2O",
      "MgO + 2HNO3 = Mg(NO3)2 + H2O", "3Li2O + 2H3PO4 = 2Li3PO4 + 3H2O"])])
A([H(8, "Kislotali oksidlar va mos kislotalar"),
   rf.callout([("▶ Kislotalarga mos keladigan oksidlar ", None), ("kislotali oksidlar", T),
               (" deyiladi. Ular metallmaslarning oksidlari va ba‘zi metallarning yuqori valentli oksidlari bo‘ladi.", None)]),
   raw(70, (66, 503, 543, 593))])
A(raw(70, (100, 617, 510, 682)))                                    # 2.2-§ chapter title + subtitle
A([H(1, "Metallmas + O2 = kislotali oksid"), P([("Metallmas", "n"), ("O2", "n"), ("kislotali oksid", "n")], ["+", "="]),
   C(["S + O2 = SO2", "C + O2 = CO2", "4P + 5O2 = 2P2O5"], 3)])
# ---------------- page 71
A([H(2, "Murakkab moddalarni yondirib"),
   C(["2ZnS + 3O2 = 2ZnO + 2SO2", "4FeS2 + 11O2 = 2Fe2O3 + 8SO2", "2H2S + 3O2 = 2SO2 + 2H2O", "2FeS + 3O2 = 2FeO + 2SO2",
      "2CO + O2 = 2CO2", "2PH3 + 4O2 = P2O5 + 3H2O", "2NO + O2 = 2NO2", "2SO2 + O2 = 2SO3", "SiH4 + 2O2 = SiO2 + 2H2O", "CH4 + 2O2 = CO2 + 2H2O"])])
A([H(3, "Kislotalarni qizdirib suvsizlantirish"),
   C(["H2SO3 = H2O + SO2", "2H3PO4 = 3H2O + P2O5", "H2CO3 = H2O + CO2", "4HNO3 = 4NO2 + O2 + 2H2O"])])
A([H(4, "Metallarga va metallmaslarga kislotalar ta’sir ettirib"),
   C(["Cu + 2H2SO4 = CuSO4 + 2H2O + SO2", "Cu + 4HNO3 = Cu(NO3)2 + 2H2O + 2NO2", "S + 2H2SO4 = 3SO2 + 2H2O", "P + 5HNO3 = H3PO4 + 5NO2 + H2O"])])
A([H(5, "Kuchsiz kislotalar tuzlariga kuchli kislotalar ta’sir ettirib; tuzlarni parchalab"),
   C(["Na2CO3 + 2HCl = 2NaCl + CO2 + H2O", "Na2SiO3 + 2HCl = 2NaCl + H2SiO3", "Na2CO3 + H2SO4 = Na2SO4 + CO2 + H2O", "Na2SiO3 + H2SO4 = Na2SO4 + H2SiO3",
      "K2SO3 + 2HCl = 2KCl + SO2 + H2O", "K2SO3 + H2SO4 = K2SO4 + SO2 + H2O", "CaCO3 = CaO + CO2", "MgCO3 = MgO + CO2",
      "Ca3(PO4)2 = 3CaO + P2O5", "2Cu(NO3)2 = 2CuO + 4NO2 + O2"])])
pass  # natural pagination
A([H(6, "Kimyoviy xossalari"), N(["Kislotali oksid + suv = kislota (SiO2 suv bilan ta’sirlashmaydi):"]),
   C(["SO2 + H2O = H2SO3", "SO3 + H2O = H2SO4", "N2O5 + H2O = 2HNO3", "N2O3 + H2O = 2HNO2", "P2O5 + 3H2O = 2H3PO4", "P2O3 + 3H2O = 2H3PO3",
      "Cl2O7 + H2O = 2HClO4", "Mn2O7 + H2O = 2HMnO4", "SiO2 + H2O = X", "CrO3 + H2O = H2CrO4", "2NO2 + H2O = HNO3 + HNO2", "4NO2 + 2H2O + O2 = 4HNO3"]),
   N(["Ishqor + kislotali oksid = tuz + suv:"]),
   C(["2NaOH + SO2 = Na2SO3 + H2O", "6KOH + P2O5 = 2K3PO4 + 3H2O", "Ba(OH)2 + N2O5 = Ba(NO3)2 + H2O", "2NaOH + Cl2O7 = 2NaClO4 + H2O",
      "2KOH + Mn2O7 = 2KMnO4 + H2O", "2KOH + SiO2 = K2SiO3 + H2O", "2KOH + CO2 = K2CO3 + H2O", "2NaOH + CrO3 = Na2CrO4 + H2O"])])
# ---------------- page 72
A(raw(72, (100, 179, 510, 227)))                                    # 2.3-§ chapter title
A(PA([("Amfoter oksidlar bir paytning o‘zida ham kislota, ham asos hosil qiladi. Amfoter – «ikki yoqlama».", None)]))
A([H(1, "Amfoter oksidlar misollari"), raw(72, (66, 311, 543, 416))])
A([H(2, "Olinishi: amfoter metall + O2 = amfoter oksid"), P([("Amfoter metall", "n"), ("O2", "n"), ("amfoter oksid", "n")], ["+", "="]),
   C(["2Zn + O2 = 2ZnO", "2Be + O2 = 2BeO", "4Al + 3O2 = 2Al2O3"])])
pass  # natural pagination
A([H(3, "Amfoter asos = amfoter oksid + suv"), P([("Amfoter asos", "n"), ("amfoter oksid", "n"), ("suv", "y")], ["=", "+"]),
   C(["2Al(OH)3 = Al2O3 + 3H2O", "Zn(OH)2 = ZnO + H2O", "2Fe(OH)3 = Fe2O3 + 3H2O", "Be(OH)2 = BeO + H2O"])])
A([H(4, "Tuzlarni parchalab amfoter oksid olish"), C(["ZnCO3 = ZnO + CO2", "2Zn(NO3)2 = 2ZnO + 4NO2 + O2"]),
   PA([("Kimyoviy xossalari: amfoter oksidlar barchasi metall oksidlari bo‘lib, suvda erimaydi. Ham kislotalar, ham asoslar bilan o‘zaro ta’sirlashadi va mos kislotalarning tuzlarini hosil qiladi.", None)])])
out = fl.finish(); out.save(OUT, garbage=3, deflate=True)
print("pages", len(out))
