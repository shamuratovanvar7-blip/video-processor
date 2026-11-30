import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, textfix as tf
import reaction_style as rs
K = "/home/user/video-processor/kitob/q2/"
d = pymupdf.open(K + "s4.pdf")                      # apostrophes still straight: patterns use '
e = tf.Edits(d); R = e.replace
R(3, "Gipoxlorid", "Gipoxlorit")
R(1, ["Vodorod atomlari soni kamayib", "ko'payib"], ["Kislorod atomlari soni ko'payib", "kamayib"])
R(1, "Xlorning valentligi", "Xlorning oksidlanish darajasi", align="center")
R(9, "gidrofosfat (birlamchi", "digidrofosfat (birlamchi")
R(22, "aluminiy nitrat", "alyuminiy nitrat")
R(31, "Aluminiy gidrokarbonat", "Alyuminiy gidrokarbonat")
R(31, "Aluminiy gidrosulfid", "Alyuminiy gidrosulfid")
e.equation(38, "AlCl3 + NaOH = AlOHCl2 + H2O", "AlCl3 + NaOH = AlOHCl2 + NaCl")
e.equation(38, "AlOHCl2 + NaOH = Al(OH)2Cl + H2O", "AlOHCl2 + NaOH = Al(OH)2Cl + NaCl")
e.equation(38, "Al(OH)2Cl + NaOH = Al(OH)3 + H2O", "Al(OH)2Cl + NaOH = Al(OH)3↓ + NaCl")
R(38, "gidroksixlorid", "gidroksoxlorid")
R(45, "CuO + CO", "2CuO + CO")
R(56, "11,19", "11,11")
for old, new in (("99,5", "116"), ("49,75", "58"), ("141,5", "142,5"), ("70,75", "71,25")):
    R(73, old, new, count_all=True)
for old, new in (("236", "234"), ("118", "117"), ("220", "218"), ("110", "109")):
    R(74, old, new, count_all=True)
R(104, "O'zgarmas bo'lganda, ma'lum miqdordagi", "Harorat va modda miqdori o'zgarmas bo'lganda,")
R(16, "(suyult.)", "(suyul.)", count_all=True)
R(96, "proporsional", "proportsional")

import re
# ---- 2nd batch (medium confidence) ----
R(5, "Bir asosli kislota", "Bir negizli kislota"); R(5, "Ikki asosli kislota", "Ikki negizli kislota"); R(5, "Uch asosli kislota", "Uch negizli kislota")
R(5, "(asosliligini)", "(negizliligini)")
R(33, "Ko'p asosli kislotalarning", "Ko'p negizli kislotalarning")
R(37, "Kuchsiz va ko'p negizli asoslarga", "Kuchsiz va ko'p kislotali asoslarga", fit=True)
R(26, "aktivroq", "faolroq"); R(27, "aktivlik qatorida", "faollik qatorida")
R(29, "Aralashma tuz olish", "Tuz + tuz reaksiyasi")
for a_, b_ in (("11.1%", "11,1%"), ("88.9%", "88,9%"), ("27.3%", "27,3%"), ("72.7%", "72,7%")):
    R(54, a_, b_)
R(62, "Bir valentli metalldan 7,8 g suv bilan", "7,8 g bir valentli metall suv bilan")
R(67, "1820-yil", "1814-yil")
R(88, "Hajm (mL)", "Hajm (L)")
R(89, "foizlarni", "foizlar", count_all=True)
for pn_ in (68, 69, 70):
    R(pn_, "molar", "molyar", count_all=True)
R(69, "62 / (1 · 2)", "62 / (2 · 1)")
R(102, "1 ml", "1 mL", count_all=True)
R(112, ", litr, sm", ", litr, cm")
R(31, "Temir (", "Temir(", count_all=True)
def lit(t):
    t = re.sub(r"(?<=\d) l(?![a-zA-Z])", " L", t)
    return re.sub(r"^l\.$", "L.", t)
for pn_ in (96, 97, 98):
    e.map_lines(pn_, lit)
rep = e.apply()
for r in rep:
    if "ok" not in r[3]: print("!!", r)
# p39: amfoter gidroksid x amfoter oksid cell -> "—"
pg = d[38]
pg.add_redact_annot(pymupdf.Rect(258, 384, 305, 414))
pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE, text=pymupdf.PDF_REDACT_TEXT_REMOVE)
F = tf.FONT; w = F.text_length("—", fontsize=11)
tw = pymupdf.TextWriter(pg.rect, color=(0, 0, 0)); tw.append((281.5 - w / 2, 398.5), "—", font=F, fontsize=11); tw.write_text(pg)
# p30: coefficients 2 in front of H+ and CO3 2-
pg = d[29]
tw = pymupdf.TextWriter(pg.rect, color=tuple(((0x14206a >> s) & 255) / 255 for s in (16, 8, 0)))
tw.append((194.2, 425.25), "2", font=F, fontsize=13.5); tw.append((304.6, 425.25), "2", font=F, fontsize=13.5); tw.write_text(pg)
d.save(K + "tmp_f1.pdf", garbage=4, deflate=True, clean=True)
d2 = pymupdf.open(K + "tmp_f1.pdf")
e2 = tf.Edits(d2); n = e2.apostrophes(); e2.apply()
print("apostrophes", n)
print(len(rep),"edits")
d2.save(K + "s6.pdf", garbage=4, deflate=True, clean=True)
