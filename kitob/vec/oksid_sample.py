import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs
SEC6 = ["CaO + CO2 = CaCO3", "Na2O + SO3 = Na2SO4", "CuO + SO3 = CuSO4", "3MgO + P2O5 = Mg3(PO4)2", "K2O + Cl2O5 = 2KClO3", "Li2O + N2O5 = 2LiNO3"]
SEC7 = ["CuO + H2SO4 = CuSO4 + H2O", "CaO + 2HCl = CaCl2 + H2O", "K2O + H2SO4 = K2SO4 + H2O", "Na2O + 2HNO3 = 2NaNO3 + H2O",
        "MgO + 2HNO3 = Mg(NO3)2 + H2O", "3Li2O + 2H3PO4 = 2Li3PO4 + 3H2O"]
B = [
 dict(kind="section", num=5, title="Asosli oksidlar — Kimyoviy xossalari"),
 dict(kind="subhead", text="Suv bilan ta‘sirlashishi"),
 dict(kind="callout", parts=[("I va II guruh asosiy guruh elementlari metallarining oksidlari (BeO va MgO dan tashqari) suv bilan ta‘sirlashganda ", None),
                             ("asoslar", rs.TERM), (" hosil bo‘ladi. Qolgan guruhlardagi metallarning oksidlari suv bilan ta‘sirlashmaydi.", None)]),
 dict(kind="triple", cols=[
     dict(label="Suv bilan ta‘sirlashadi", items=["K2O + H2O = 2KOH", "Cs2O + H2O = 2CsOH", "Li2O + H2O = 2LiOH", "CaO + H2O = Ca(OH)2"]),
     dict(label="Suv bilan ta‘sirlashadi", items=["Na2O + H2O = 2NaOH", "BaO + H2O = Ba(OH)2", "Rb2O + H2O = 2RbOH", "SrO + H2O = Sr(OH)2"]),
     dict(label="Suv bilan ta‘sirlashmaydi", no=True, items=["CuO + H2O = X", "MnO + H2O = X", "FeO + H2O = X", "CrO + H2O = X"])]),
 dict(kind="section", num=6, title="Asosli oksid + kislotali oksid = tuz", dashed="Asosli oksid + Kislotali oksid = tuz", cards=SEC6),
 dict(kind="section", num=7, title="Asosli oksid + kislota = tuz + suv", dashed="Asosli oksid + kislota = tuz + suv", cards=SEC7),
]
d = pymupdf.open("/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v18_namuna85.pdf")
pg = d[68]; rs.clear_body(pg)
P = dict(CH=22.0, STEP=27.0, FS=10.8, SEC_GAP=15.0, HEAD=27.0, PILL_H=18.0)
end = rs.render(pg, B, top=78, bottom=772, p=P)
print("end y:", end)
d.select([68]); d.save("/home/user/video-processor/kitob/vec/oksid_namuna.pdf", garbage=3, deflate=True)
pymupdf.open("/home/user/video-processor/kitob/vec/oksid_namuna.pdf")[0].get_pixmap(dpi=110).save("/home/user/video-processor/kitob/render/oksid_namuna.png")
