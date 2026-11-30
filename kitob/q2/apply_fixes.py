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
d2.save(K + "s6.pdf", garbage=4, deflate=True, clean=True)
