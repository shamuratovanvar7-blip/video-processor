import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf
src = pymupdf.open("/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v18_namuna85.pdf")
fl = rf.Flow(src)
SEC6 = ["CaO + CO2 = CaCO3", "Na2O + SO3 = Na2SO4", "CuO + SO3 = CuSO4", "3MgO + P2O5 = Mg3(PO4)2", "K2O + Cl2O5 = 2KClO3", "Li2O + N2O5 = 2LiNO3"]
fl.add(rf.section(5, "Asosli oksidlar — Kimyoviy xossalari"))
fl.add(rf.subhead("Suv bilan ta‘sirlashishi"))
fl.add(rf.callout([("I va II guruh asosiy guruh elementlari metallarining oksidlari (BeO va MgO dan tashqari) suv bilan ta‘sirlashganda ", None), ("asoslar", rs_term := __import__("reaction_style").TERM), (" hosil bo‘ladi.", None)]))
fl.add(rf.triple([dict(label="Suv bilan ta‘sirlashadi", items=["K2O + H2O = 2KOH", "Cs2O + H2O = 2CsOH", "Li2O + H2O = 2LiOH", "CaO + H2O = Ca(OH)2"]),
                  dict(label="Suv bilan ta‘sirlashmaydi", no=True, items=["CuO + H2O = X", "MnO + H2O = X", "FeO + H2O = X", "CrO + H2O = X"])][:2] + [dict(label="Suv bilan ta‘sirlashadi", items=["Na2O + H2O = 2NaOH", "BaO + H2O = Ba(OH)2", "Rb2O + H2O = 2RbOH", "SrO + H2O = Sr(OH)2"])]))
fl.add(rf.section(6, "Asosli oksid + kislotali oksid = tuz", dashed_="Asosli oksid + Kislotali oksid = tuz", cards_=SEC6))
for i in range(4):
    fl.add(rf.section(7 + i, "Sinov bo'limi %d" % i, pills_=[("Asosli oksid", "n"), ("kislota", "n"), ("tuz", "n"), ("suv", "y")], ops=["+", "=", "+"], cards_=SEC6 + SEC6))
fl.add(rf.raw(70, (57, 540, 553, 670)))                    # a region of a source page
out = fl.finish(); out.save("/home/user/video-processor/kitob/parts_x/flow_test.pdf"); print("flow pages:", len(out))
json.dump({"base": "/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v18_namuna85.pdf",
           "segments": [{"type": "orig", "from": 1, "to": 68}, {"type": "flow", "pdf": "/home/user/video-processor/kitob/parts_x/flow_test.pdf", "chapter": 2},
                        {"type": "orig", "from": 69, "to": 90}]}, open("/home/user/video-processor/kitob/parts_x/test_cfg.json", "w"))
