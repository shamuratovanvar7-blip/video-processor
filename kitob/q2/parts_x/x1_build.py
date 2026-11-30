import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf
import reaction_style as rs
SRC = "/home/user/video-processor/kitob/q2/src_flow.pdf"
OUT = "/home/user/video-processor/kitob/q2/parts_x/x1.pdf"
src = pymupdf.open(SRC)
RA = rf.raw_aligned
H, P, C, N, B, G, PA, CO = rf.heading, rf.pills, rf.cards, rf.note, rf.bar, rf.general, rf.para, rf.callout
fl = rf.Flow(src)
A = fl.add

# ---------------- manba bet 9 (kitob 100)
A(RA(9, (41, 73, 540, 177)))                       # 8: H3PO4 fosfat kislota (rangli ion jadvali, ramka bilan)
A(RA(9, (41, 203, 540, 326)))                      # 9: Xlorning kislorodli kislotalari (ion jadvali)
A(RA(9, (41, 350, 540, 417)))                      # 4.4-§ bob sarlavhasi + kichik sarlavha
A([H(1, "Kislotali oksidlar + suv → kislota"),
   CO([("Kremniy (IV) oksiddan boshqa deyarli barcha kislotali oksidlar suv ta’sirida mos kislotalarga aylanadi.", None)]),
   RA(9, (60, 514.6, 520, 595)),                     # molekulalar sxemasi H2O + SO3 -> H2SO4
   C(["CO2 + H2O = H2CO3", "SO2 + H2O = H2SO3", "SO3 + H2O = H2SO4", "P2O5 + 3H2O = 2H3PO4",
      "N2O5 + H2O = 2HNO3", "Cl2O7 + H2O = 2HClO4", "CrO3 + H2O = H2CrO4", "SiO2 + H2O = X"]),
   CO([("SiO2 suvda erimaydi, shuning uchun silikat kislotani olish uchun avval ishqorda eritiladi, so‘ngra kuchli kislota qo‘shiladi:", None)]),
   C(["SiO2 + 2NaOH = Na2SiO3 + H2O", "Na2SiO3 + 2HCl = 2NaCl + H2SiO3↓"])])

# ---------------- manba bet 10 (kitob 101)
fl.new_page()   # 2-bo'lim sarlavhasi/kapsulasi izohdan ajralib qolmasin
A([H(2, "Kislorodsiz kislotalar"),
   P([("H2", "y"), ("metallmas", "n"), ("kislorodsiz kislota", "n")], ["+", "="]),
   CO([("Kislorodsiz kislotalar vodorod va metallmaslar ta’siridan hosil bo‘lishi mumkin. Hosil bo‘ladigan moddalar gazlar, ular suvda eriganda kislotalar hosil bo‘ladi:", None)]),
   RA(10, (66, 168, 544, 302))])                   # 3 ustunli reaksiya jadvali
A([H(3, "Tuzlardan olinishi"),
   CO([("Tuzlarga kislotalar ta’sir ettirilganda ham kuchsiz kislotalar hosil bo‘ladi va kuchsiz uchuvchan kislotalarning hosil bo‘lishi yoki ularning parchalanishi kuzatiladi.", None)]),
   G([("Na2SiO3 + 2HCl = 2NaCl + H2SiO3↓", None), ("H2SO4(kons) + 2NaCl(q) = Na2SO4 + 2HCl↑", None),
      ("Na2CO3 + 2HCl = 2NaCl + CO2↑ + H2O", None), ("Na2SO3 + H2SO4 = Na2SO4 + SO2↑ + H2O", None),
      ("FeS + 2HCl = FeCl2 + H2S↑", None)]),
   N(["Kuchli kislota kuchsiz kislotani uning tuzidan siqib chiqaradi."]),
   N(["Uchuvchan HCl kons. H2SO4 ta’sirida NaCl dan ajraladi."])])
A([H(4, "H2SO4 sanoatda"), P([("FeS2", "n"), ("SO2", "n"), ("SO3", "y"), ("H2SO4", "n")], ["→", "→", "→"]),
   C(["4FeS2 + 11O2 → 2Fe2O3 + 8SO2", "2SO2 + O2 → 2SO3", "SO3 + H2O → H2SO4"], 1)])
fl.new_page()
A([H(5, "HNO3 sanoatda"), P([("NH3", "n"), ("NO", "n"), ("NO2", "y"), ("HNO3", "n")], ["→", "→", "→"]),
   C(["4NH3 + 5O2 → 4NO + 6H2O", "2NO + O2 → 2NO2", "4NO2 + O2 + 2H2O → 4HNO3"], 1)])

# ---------------- manba bet 11 (kitob 102)
A(RA(11, (41, 72, 540, 172)))                      # 4.5-§ bob sarlavhasi
A([H(1, "Agregat holati"),
   CO([("Kislotalar qattiq, suyuq bo‘lishi mumkin. Ularning ko‘pchiligi suvda yaxshi eriydi va ayrim gazlarning suvdagi eritmalari ham kislotalar hisoblanadi.", None)]),
   rf.triple([dict(label="Qattiq", items=["borat kislota H3BO3,", "ortofosfat kislota H3PO4"]),
              dict(label="Suyuq", items=["sulfat kislota H2SO4,", "nitrat kislota HNO3"]),
              dict(label="Gazlarning eritmalari", items=["HCl (vodorod xlorid),", "HBr (vodorod bromid),", "H2S (vodorod sulfid)"])])])
A(RA(11, (41, 364, 540, 468)))                     # 4.6-§ bob sarlavhasi
A([H(1, "Indikatorlar rangini o‘zgartiradi"),
   CO([("Kislotalarning kimyoviy xossalari ularning ancha faol moddalar ekanligini ko‘rsatadi.", None)]),
   RA(11, (52, 546, 530, 637))])                   # indikatorlar rangli jadvali
A([H(2, "Kislotalar + metallar"), P([("Metall", "n"), ("kislota", "n"), ("tuz", "n"), ("H2", "y")], ["+", "=", "+"]),
   CO([("Kislotalar metallar bilan ta’sirlashadi va tuz hamda sharoitga qarab vodorod ajralib chiqadi yoki boshqa mahsulotlar hosil bo‘ladi.", None)])])

# ---------------- manba bet 12 (kitob 103)
A(C(["2Na + 2HCl → 2NaCl + H2↑", "2K + 2HCl → 2KCl + H2↑", "2Na + H2SO4 → Na2SO4 + H2↑", "Ca + H2SO4 → CaSO4 + H2↑",
     "6K + 2H3PO4 = 2K3PO4 + 3H2↑", "2CH3COOH + 2Na = 2CH3COONa + H2↑", "Mg + 2HCl = MgCl2 + H2↑", "Fe + 2HCl = FeCl2 + H2↑"]))
A([H(3, "Metallarning aktivlik qatori"),
   RA(12, (66, 245, 544, 300)),                    # aktivlik qatori (rangli kapsulalar + o'q)
   N(["Taqqoslash maqsadida qatorga metallardan tashqari vodorod ham kiritiladi."]),
   N(["Vodoroddan chapda turgan metallar uni kislotalardan siqib chiqaradi; o‘ngda turganlari esa",
      "siqib chiqarmaydi va boshqa mahsulotlar hosil bo‘ladi."]),
   N(["HCl, HBr, HI lar Cu, Ag, Hg, Au, Pt kabi metallar bilan ta’sirlashmaydi."])])
A([H(4, "Vodoroddan o‘ngdagi metallar"),
   C(["HCl + Cu → X", "HBr + Cu → X", "HI + Cu → X", "Cu + H2SO4(suyul.) → X"]),
   C(["Cu + 2H2SO4(kons.) → CuSO4 + SO2 + 2H2O", "Cu + 4HNO3(kons.) → Cu(NO3)2 + 2NO2 + 2H2O",
      "3Cu + 8HNO3(suyul.) → 3Cu(NO3)2 + 2NO + 4H2O", "Ag + 2HNO3(kons.) → AgNO3 + NO2 + H2O",
      "3Ag + 4HNO3(suyul.) → 3AgNO3 + NO + 2H2O", "Ag + H2SO4(suyul.) → X"], 1)])
A([H(5, "Passivlanish"), RA(12, (66, 664, 544, 740))])

# ---------------- manba bet 13 (kitob 104)
A([H(6, "Zn misolida"),
   G([("Zn + 4HNO3(kons.) = Zn(NO3)2 + 2NO2 + 2H2O", None), ("3Zn + 8HNO3(suyul.) = 3Zn(NO3)2 + 2NO + 4H2O", None),
      ("4Zn + 10HNO3(juda suyul.) = 4Zn(NO3)2 + NH4NO3 + 3H2O", None)])])
A([H(7, "Zar suvi"),
   CO([("Au va Pt hech qaysi kislotada erimaydi. Faqat zar suvida eriydi. Zar suvi = HNO3 + 3HCl", None)]),
   G([("Au + HNO3 + 3HCl = AuCl3 + NO + 2H2O", None), ("3Pt + 4HNO3 + 12HCl = 3PtCl4 + 4NO + 8H2O", None)])])
A([H(8, "H2S ning xususiyatlari"), PA([("Vodorod sulfid va tuz eritmalari", None)]), B("Reaksiya tenglamasi"),
   RA(13, (52, 424, 530, 591))])                   # zaryadli ionlar sxemasi + 4 ta rangli izoh qutisi
A([B("Misollar"),
   C(["CuSO4 + H2S = CuS↓ + H2SO4", "Pb(NO3)2 + H2S = PbS↓ + 2HNO3", "2AgNO3 + H2S = Ag2S↓ + 2HNO3", "HgCl2 + H2S = HgS↓ + 2HCl"])])
A([H(9, "Oksidlar va asoslarning kislotalar bilan ta’siri"), PA([("Tuz va suv hosil bo‘lishi", None)])])

out = fl.finish(); out.save(OUT, garbage=3, deflate=True)
print("pages", len(out))
