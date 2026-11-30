import sys; sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf
src = pymupdf.open("/home/user/video-processor/kitob/Kimyo_1-qism_yakuniy_v17.pdf")
fl = rf.Flow(src)
# davomi: a) Metallardan olish (sarlavhasi 76-betda) tenglamalari
fl.add(rf.cards(["3Fe + 2O2 →(t°) Fe3O4", "3Pb + 2O2 →(t°) Pb3O4", "3Mn + 2O2 →(t°) Mn3O4"], ncols=2))
fl.add(rf.bar("b) Oddiy oksidlarni qo'shib qizdirish orqali"))
fl.add(rf.cards(["FeO + Fe2O3 →(t°) Fe3O4", "2PbO + PbO2 →(t°) Pb3O4", "MnO + Mn2O3 →(t°) Mn3O4"], ncols=2))
fl.add([rf.heading(6, "Eslab qoling!"),
        rf.note(["Qo'sh oksidlar murakkab tuzilishga ega.",
                 "Ularni oddiy oksidlarning yig'indisi sifatida qarash mumkin.",
                 "Tarkibida bir elementning ikki xil oksidlanish darajasi yoki ikki xil metall mavjud bo'ladi."])])
fl.add([rf.heading(7, "Kimyoviy xossalari"),
        rf.bar("a) Kislotalar bilan reaksiyasi"),
        rf.cards(["Fe3O4 + 8HCl → FeCl2 + 2FeCl3 + 4H2O", "Pb3O4 + 4HNO3 → 2Pb(NO3)2 + PbO2 + 2H2O"], ncols=1),
        rf.bar("b) Qaytarilish reaksiyasi"),
        rf.cards(["Fe3O4 + 4H2 →(t°) 3Fe + 4H2O", "Pb3O4 + 4CO →(t°) 3Pb + 4CO2"], ncols=2)])
fl.add([rf.heading(8, "Ba'zi muhim oksidlarning ishlatilishi"),
        rf.para([("Oksidlar sanoat va kundalik hayotda keng qo'llaniladi; tabiat, sanoat, tibbiyot va qishloq xo'jaligida muhim ahamiyatga ega.", None)])])
out = fl.finish()
out.save("/home/user/video-processor/kitob/parts_x/x3.pdf")
print(len(out))
