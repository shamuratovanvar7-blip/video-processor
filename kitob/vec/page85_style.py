import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, reaction_style as rs

TOP = ["2Na + 2H2O → 2NaOH + H2", "2K + 2H2O → 2KOH + H2", "Ca + 2H2O → Ca(OH)2 + H2", "2Li + 2H2O → 2LiOH + H2",
       "Ba + 2H2O → Ba(OH)2 + H2", "2Cs + 2H2O → 2CsOH + H2", "2Rb + 2H2O → 2RbOH + H2", "Sr + 2H2O → Sr(OH)2 + H2"]
B = [
 dict(kind="cards2", items=TOP),
 dict(kind="section", num=2, title="Metall gidridi + suv → asos + H2",
      pills=[("Ishqoriy metall gidridi", "n"), ("suv", "n"), ("asos", "n"), ("H2↑", "y")], pill_ops=["+", "=", "+"],
      general=[("MeH2 + 2H2O → Me(OH)2 + 2H2", "(ishqoriy-yer metall gidridi)"), ("MeH + H2O → MeOH + H2", "(ishqoriy metall gidridi)")],
      cards=["NaH + H2O → NaOH + H2", "KH + H2O → KOH + H2", "CaH2 + 2H2O → Ca(OH)2 + 2H2", "LiH + H2O → LiOH + H2",
             "BaH2 + 2H2O → Ba(OH)2 + 2H2", "CsH + H2O → CsOH + H2", "RbH + H2O → RbOH + H2", "SrH2 + 2H2O → Sr(OH)2 + 2H2"]),
 dict(kind="section", num=3, title="Metall oksidi + suv → ishqor",
      pills=[("Metall oksidi", "n"), ("suv", "n"), ("ishqor", "n")], pill_ops=["+", "="],
      general=[("MeO + H2O → Me(OH)2", "(ishqoriy-yer metall oksidi)"), ("Me2O + H2O → 2MeOH", "(ishqoriy metall oksidi)")],
      cards=["Na2O + H2O → 2NaOH", "K2O + H2O → 2KOH", "CaO + H2O → Ca(OH)2", "Li2O + H2O → 2LiOH",
             "BaO + H2O → Ba(OH)2", "Cs2O + H2O → 2CsOH", "Rb2O + H2O → 2RbOH", "SrO + H2O → Sr(OH)2"]),
 dict(kind="section", num=4, title="Nitridlar, fosfidlar va sulfidlarning suv bilan ta’sirlashishi",
      note=["Nitrid, fosfid va sulfidlarning suv bilan ta’sirlashganida ham asoslar hosil bo‘ladi."],
      cards=["Na3P + 3H2O → 3NaOH + PH3↑", "AlP + 3H2O → Al(OH)3 + PH3↑", "Ca3P2 + 6H2O → 3Ca(OH)2 + 2PH3↑",
             "Al2S3 + 6H2O → 2Al(OH)3 + 3H2S↑", "AlN + 3H2O → Al(OH)3 + NH3↑", "Ca3N2 + 6H2O → 3Ca(OH)2 + 2NH3↑"]),
 dict(kind="section", num=5, title="Erimaydigan hamda amfoter asoslar olish",
      note=["Erimaydigan hamda amfoter asoslar olish uchun metallarning suvda eriydigan tuzlariga", "ishqorlar ta’sir ettiriladi."],
      note_term=True),
]
fits = None
for P in (dict(CH=22.0, STEP=27.0, FS=10.8, SEC_GAP=13.0, HEAD=27.0, PILL_H=18.0),
          dict(CH=21.0, STEP=25.5, FS=10.6, SEC_GAP=11.0, HEAD=26.0, PILL_H=17.5),
          dict(CH=20.0, STEP=24.0, FS=10.4, SEC_GAP=9.0, HEAD=25.0, PILL_H=17.0),
          dict(CH=19.0, STEP=22.5, FS=10.2, SEC_GAP=8.0, HEAD=24.0, PILL_H=16.5)):
    end = rs.measure(B, top=76, p=P)
    print("param", P["CH"], P["STEP"], "-> end y", round(end, 1))
    if end <= 772: fits = P; break
print("tanlangan:", fits)
d = pymupdf.open("/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v17.pdf")
pg = d[84]
rs.clear_body(pg)
end = rs.render(pg, B, top=76, bottom=772, p=fits or P)
print("natija end y:", end)
d.select([84]); d.save("/home/user/video-processor/kitob/vec/p85_new.pdf", garbage=3, deflate=True)
pymupdf.open("/home/user/video-processor/kitob/vec/p85_new.pdf")[0].get_pixmap(dpi=110).save("/home/user/video-processor/kitob/render/p85_new.png")
