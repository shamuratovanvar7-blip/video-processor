import sys, re, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf
import reaction_style as rs
SRC = "/home/user/video-processor/kitob/q2/src_flow.pdf"
OUT = "/home/user/video-processor/kitob/q2/parts_x/x4.pdf"
src = pymupdf.open(SRC)

# ---- local extensions (this script only): superscripts "^{2+}", wrapped bar, image-with-equations block
_orig_runs = rs.runs_of
def runs_of(s):
    out, pos = [], 0
    for m in re.finditer(r"\^\{([^}]*)\}", s):
        if m.start() > pos: out += _orig_runs(s[pos:m.start()])
        out.append((m.group(1), "sup")); pos = m.end()
    if pos < len(s): out += _orig_runs(s[pos:])
    return out
rf.runs_of = runs_of; rs.runs_of = runs_of

def _text(self, x, y, runs, size, color, bold=False):
    for text, st in runs:
        sz = size * (0.68 if st in ("sub", "sup") else 1.0)
        yy = y + (size * 0.20 if st == "sub" else (-size * 0.38 if st == "sup" else 0))
        for chunk, f in rs._pieces(text, bold):
            szc = sz * (0.92 if f in (rs.FALL, rs.FALLB) else 1.0)
            self.ops.append((color, (x, yy), chunk, f, szc))
            x += f.text_length(chunk, fontsize=szc)
    return x
def _width(self, runs, size, bold=False):
    w = 0.0
    for text, st in runs:
        sz = size * (0.68 if st in ("sub", "sup") else 1.0)
        for chunk, f in rs._pieces(text, bold):
            w += f.text_length(chunk, fontsize=sz * (0.92 if f in (rs.FALL, rs.FALLB) else 1.0))
    return w
rs.Canvas.text = _text; rs.Canvas.width = _width

# source page 26 copy with the experiment equations removed (they are redrawn as cards)
tmp = pymupdf.open(SRC)
pg = tmp[25]
pg.add_redact_annot(pymupdf.Rect(262, 506, 545, 651), fill=(1, 1, 1))
pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE)
RED_T = rs.RED_TEXT
_draw = rf.draw_block
def draw_block(page, cv, b, y, p, srcdoc=None):
    k = b["kind"]
    if k == "barw":
        fs = 10.6
        lines = rf._wrap(cv, [(b["text"], None)], fs, rf.W - 26)
        h = 7 + 13.4 * len(lines)
        sh = page.new_shape()
        sh.draw_rect(pymupdf.Rect(rf.X0, y, rf.X1, y + h), radius=0.3)
        sh.finish(color=rs.ACCENT, fill=rs.PILL, width=0.9); sh.commit()
        for i, ln in enumerate(lines):
            x = rf.X0 + 12
            for w_, col in ln:
                x = cv.text(x, y + 6.5 + 13.4 * i + 7.2, runs_of(w_), fs, rs.TERM)
        return y + h
    if k == "combo":     # keep several blocks together (bar + raw table)
        for j, sb in enumerate(b["parts"]):
            if j: y += p["GAP"]
            y = draw_block(page, cv, sb, y, p, srcdoc)
        return y
    if k == "side":      # image of source p26 on the left, equation cards on the right
        h = 191.0
        dx = 6.0
        page.show_pdf_page(pymupdf.Rect(8 + dx, y, 310 + dx, y + h), tmp, 25, clip=pymupdf.Rect(8, 511, 310, 702))
        cx = 309.0; cw = rf.X1 - cx
        for i, (eq, red) in enumerate(b["items"]):
            yy = y + (i // 2) * 50 + (i % 2) * 21.5
            rs.card(page, cx, yy, cw, p["CH"])
            x = cv.text(cx + 13, yy + p["CH"] / 2 + 3.6, runs_of(eq), p["FS"] - 0.8, rs.BLACK)
            if red:
                cv.text(x + 4, yy + p["CH"] / 2 + 3.6, [(red, "n")], p["FS"] - 1.4, RED_T)
        return y + h
    return _draw(page, cv, b, y, p, srcdoc)
rf.draw_block = draw_block
def barw(t): return dict(kind="barw", text=t)

T = rs.TERM
H, P, C, N, B, G, PA, CO = rf.heading, rf.pills, rf.cards, rf.note, rf.bar, rf.general, rf.para, rf.callout
raw = rf.raw_aligned
fl = rf.Flow(src)
A = fl.add

# ---------------- p26
A([H(7, "Metallmaslarga ishqor ta'sir ettirish"),
   G([("Cl2 + 2KOH = KCl + KClO + H2O", "sovuq eritma"), ("3Cl2 + 6KOH = 5KCl + KClO3 + 3H2O", "issiq eritma"),
      ("3S + 6NaOH = 2Na2S + Na2SO3 + 3H2O", None)]),
   N(["Galogenlarga, oltingugurtga ishqor ta'sir ettirib,", "kislotalarning tuzlarini olish mumkin."])])
A([H(8, "Amfoter metall + ishqor = tuz + H2"),
   C(["Zn + 2NaOH = Na2ZnO2 + H2", "2Al + 6NaOH = 2Na3AlO3 + 3H2"], 1),
   N(["Amfoter metall ishqor bilan ta'sirlashib tuz va vodorod ajratadi."])])
A([H(9, "Metallga tuz ta'sir ettirib, yangi tuz olish"),
   CO([("Ta'sir etilayotgan metall tuz tarkibidagi metallga qaraganda ", None), ("faolroq", T), (" bo'lishi kerak. Aks holda reaksiya bormaydi.", None)]),
   P([("Metall", "n"), ("tuz", "n"), ("yangi tuz", "n"), ("yangi metall", "n")], ["+", "=", "+"]),
   C(["Fe + CuSO4 = Cu + FeSO4", "2AgNO3 + Cu = 2Ag + Cu(NO3)2"]),
   B("Tajriba va reaksiyalar"),
   dict(kind="side", items=[("2AlCl3 + 3Mg → 3MgCl2 + 2Al", None), ("3MgCl2 + 2Al →", "REAKSIYA KETMAYDI"),
                            ("CuSO4 + Fe → FeSO4 + Cu", None), ("FeSO4 + Cu →", "REAKSIYA KETMAYDI"),
                            ("FeSO4 + Zn → ZnSO4 + Fe", None), ("ZnSO4 + Fe →", "REAKSIYA KETMAYDI"),
                            ("2AgNO3 + Cu → Cu(NO3)2 + 2Ag", None), ("Cu(NO3)2 + Ag →", "REAKSIYA KETMAYDI")]),
   PA([("Temir mixini mis (II)-sulfat eritmasiga tushirganda, reaksiya natijasida hosil bo'lgan mis mix yuzasiga cho'kadi.", None)])])
# ---------------- p27
A([H(10, "Qoida: faolroq metall faolsizini tuzidan siqib chiqaradi"), raw(27, (62, 104, 548, 148))])
A([H(11, "Qisqartirilgan ion tenglamalar"),
   C(["Cu^{2+} + Fe → Fe^{2+} + Cu", "Fe^{2+} + Zn → Zn^{2+} + Fe", "2Ag^{+} + Cu → Cu^{2+} + 2Ag"], 1)])
A([H(12, "Izoh"),
   N(["Temir misga qaraganda faolroq metall (faollik qatorida misdan chapda turadi), shuning",
      "uchun u mis ionini eritmadan siqib chiqaradi:",
      "Fe^{0} + Cu^{2+} → Fe^{2+} + Cu^{0}",
      "Fe — qaytaruvchi (2e^{−} beradi), Cu^{2+} — oksidlovchi (2e^{−} oladi).",
      "Teskari reaksiya (Cu + FeSO4) bormaydi, chunki mis temirga nisbatan kam faol."])])
A([H(13, "Galogenlarning faolligi"), B("Galogenlarning faolligi quyidagi qatorda kamayadi:"),
   raw(27, (62, 516, 548, 681)),
   G([("Faollik tartibi: F2 > Cl2 > Br2 > I2", None)]),
   PA([("Ya'ni: ftor eng faol galogen, yod eng sust faol galogen hisoblanadi.", None)])])
# ---------------- p28
A(dict(kind="combo", parts=[B("Galogenlar siljitish tartibi"), raw(28, (49, 109, 532, 224))]))
A([H(14, "Kislota ta'sir ettirib, tuz olish"),
   CO([("Reaksiya borishi uchun olingan kislota ", None), ("kuchliroq", T), (" yoki ", None), ("kamroq uchuvchan", T), (" bo'lishi kerak.", None)]),
   C(["Ca3(PO4)2 + 6HCl = 3CaCl2 + 2H3PO4", "CaCO3 + 2HCl = CaCl2 + H2O + CO2"]),
   barw("Kuchli kislota kuchsiz kislotalardan kuchliroq bo'lsa, kuchsiz kislota tuzdan siqib chiqariladi."),
   C(["CH3COONa + HBr → NaBr + CH3COOH", "Ba3(PO4)2 + 3H2SO4 → 3BaSO4↓ + 2H3PO4", "Na2S + 2HCl → 2NaCl + H2S↑",
      "3Na2CO3 + 2H3PO4 → 2Na3PO4 + 3CO2↑ + 3H2O", "K2SO3 + 2HCl → 2KCl + SO2↑ + H2O",
      "Na2SiO3 + 2CO2 + 2H2O → H2SiO3↓ + 2NaHCO3", "Ca3(PO4)2 + 6HNO3 → 3Ca(NO3)2 + 2H3PO4"], 1),
   barw("Kuchli kislota kuchli kislota tuzidan siqib chiqarsa, cho'kma hosil bo'ladi."),
   C(["BaCl2 + H2SO4 → BaSO4↓ + 2HCl", "AgI + HCl → X (reaksiya bormaydi, chunki reaktivlarda allaqachon cho'kma bor)"], 1),
   barw("H2S kuchli kislotalarni siqib chiqaradi, agar erimaydigan sulfidlar (CuS, Ag2S, PbS, HgS) hosil bo'lsa."),
   C(["CuCl2 + H2S → CuS↓ + 2HCl", "CuS + 2HCl → X", "2AgNO3 + H2S → Ag2S↓ + 2HNO3", "Ag2S + 2HCl → X", "ZnSO4 + H2S → X"])])
A([H(15, "Ishqor ta'sir ettirib, tuz olish"),
   P([("Ishqor", "n"), ("Tuz", "n"), ("Yangi tuz", "y"), ("Asos", "n")], ["+", "→", "+"])])
# ---------------- p29
A(PA([("Bu reaksiya asosan asoslar olishda va nordon tuzlarni o'rta tuzlarga aylantirishda qo'llaniladi.", None)]))
A(C(["CuCl2 + 2NaOH = Cu(OH)2 + 2NaCl", "Ca(HCO3)2 + Ca(OH)2 = 2CaCO3 + 2H2O"]))
A([H(16, "Tuz + tuz reaksiyasi"),
   CO([("Reaksiya oxirigacha borishi uchun mahsulotlardan biri ", None), ("cho'kmaga", T), (" tushishi kerak.", None)]),
   G([("Ba(NO3)2 + K2SO4 → BaSO4↓ + 2KNO3", " (cho'kma)"), ("AgNO3 + KCl → AgCl↓ + KNO3", " (cho'kma)")])])
A([H(17, "Tuzga kislotali oksidlar ta'sir ettirib, boshqa tuz olish"),
   G([("CaCO3 + SiO2 → CaSiO3 + CO2↑", " (gaz ajraladi)")])])
A([H(18, "Metallmasning tuz bilan reaksiyasidan boshqa tuz olish"),
   C(["S + Na2SO3 → Na2S2O3", "2KClO3 + I2 → 2KIO3 + Cl2↑"])])
A([H(19, "Ba'zi tuzlarni termik parchalab boshqa tuz olish"),
   G([("2KNO3 → 2KNO2 + O2↑", " (qizdirish)"), ("2KClO3 → 2KCl + 3O2↑", " (qizdirish)")])])
A([H(20, "Ishqor + amfoter oksid"),
   C(["ZnO + 2NaOH + H2O → Na2[Zn(OH)4]", "2NaOH + ZnO → Na2ZnO2 + H2O",
      "Al2O3 + 2NaOH → 2NaAlO2 + H2O", "Al2O3 + 2NaOH + 3H2O → 2Na[Al(OH)4]"])])
A([H(21, "Ishqor + amfoter asos"),
   C(["Zn(OH)2 + 2NaOH → Na2[Zn(OH)4]", "Al(OH)3 + NaOH → NaAlO2 + 2H2O",
      "Al(OH)3 + NaOH → Na[Al(OH)4]", "Al(OH)3 + 3NaOH → Na3AlO3 + 3H2O"])])
# ---------------- p30
A(raw(30, (100, 70, 500, 138)))                                       # 5.3-§ chapter title + subtitle
A([H(1, "Nordon tuzlar ta'rifi"),
   CO([("Metall atomi kislota tarkibidagi vodorodning ", None), ("bir qismining", T),
       (" o'rnini olgan, metall atomi hamda vodorod va kislota qoldig'idan iborat murakkab moddalar «", None), ("nordon tuzlar", T),
       ("» deyiladi. Kislota tarkibidagi vodorodlar metallga chala almashgan holda hosil bo'ladi (misollar: natriy gidrokarbonat – NaHCO3, kaliy gidrosulfid – KHS, litiy gidrosulfat – LiHSO4).", None)])])
A(H(2, "Bir negizli kislotalar nordon tuz hosil qila olmaydi."))
A([H(3, "Hosil bo'lishi (misol)"), raw(30, (48, 408, 532, 468))])
A([H(4, "Nomlanishi"), P([("Metall nomi", "n"), ("«gidro» so'zi", "n"), ("kislota qoldig'i nomi", "n")], ["+", "+"])])
# ---------------- p31
A([H(5, "Asosiy nordon tuzlar"), raw(31, (62, 106, 547, 482))])
out = fl.finish(); out.save(OUT, garbage=3, deflate=True)
print("pages", len(out))
