import sys, re, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf, reaction_style as rs
from reaction_style import card, pill_c, runs_of, ACCENT, PILL, TERM, BLACK, GRAY, X0, X1
W = X1 - X0
K = "/home/user/video-processor/kitob/q2/"
SRC, OUT = K + "src_flow.pdf", K + "parts_x/x2.pdf"
N, Y = "n", "y"
WHITE = (1, 1, 1)
FRAME = (0.80, 0.90, 0.88)

# ---------- helpers: text with superscript markers ^{..}, wrapping
def emit(cv, x, y, s, fs, col):
    for part in re.split(r"(\^\{[^}]*\})", s):
        if not part: continue
        if part.startswith("^{"):
            x = cv.text(x, y - fs * 0.38, [(part[2:-1], "n")], fs * 0.68, col)
        else:
            x = cv.text(x, y, runs_of(part), fs, col)
    return x

def wid(cv, s, fs):
    w = 0.0
    for part in re.split(r"(\^\{[^}]*\})", s):
        if not part: continue
        w += cv.width([(part[2:-1], "n")], fs * 0.68) if part.startswith("^{") else cv.width(runs_of(part), fs)
    return w

def wrap(cv, s, fs, maxw):
    lines, cur = [], ""
    for w_ in s.split(" "):
        t = (cur + " " + w_) if cur else w_
        if cur and wid(cv, t, fs) > maxw:
            lines.append(cur); cur = w_
        else:
            cur = t
    if cur: lines.append(cur)
    return lines

def lay(cv, s, fs, maxw, lh):
    return wrap(cv, s, fs, maxw)

# ---------- custom blocks
def group(blocks): return dict(kind="group", blocks=blocks)
def tri(cols): return dict(kind="tri", cols=cols)            # col = dict(label, terms, items)
def ecard(eq, note, imgs): return dict(kind="ecard", eq=eq, note=note, imgs=imgs)
def mtab(head, rows): return dict(kind="mtab", head=head, rows=rows)   # row = (label, cell, cell); cell = None | [str]
def ncards(items): return dict(kind="ncards", items=items)
def rawn(page_no, rect, num, ox, oy):
    """raw_aligned + the white duplicate of the section number (source has black + white copies; show_pdf_page keeps one)"""
    d = rf.raw_aligned(page_no, rect); d["num"] = (num, ox, oy); return d
def heading_dup(num, title): return dict(kind="heading", num=num, title=title, dup=True)

_orig = rf.draw_block
def draw(page, cv, b, y, p, src=None):
    k = b["kind"]
    FS = p["FS"]
    if k == "group":
        first = True
        for sb in b["blocks"]:
            if not first: y += rf._predgap(sb, p, False)
            y = draw(page, cv, sb, y, p, src); first = False
        return y
    if k == "tri":
        fw = (W - 20) / 3
        fs, lh, tgap = FS - 0.7, 12.0, 4.0
        iw = fw - 20
        prep = []
        for c in b["cols"]:
            tl = wrap(cv, c["terms"], fs - 0.2, fw - 20) if c.get("terms") else []
            its = []
            for it in c["items"]:
                ls = wrap(cv, it, fs, iw - 14)
                its.append((ls, max(p["CH"], 7 + lh * len(ls))))
            h = 10 + 17.5 + 8 + (len(tl) * 11.8 + 5 if tl else 0) + sum(h_ for _, h_ in its) + tgap * (len(its) - 1) + 10
            prep.append((tl, its, h))
        fh = max(h for _, _, h in prep)
        for ci, c in enumerate(b["cols"]):
            fx = X0 + ci * (fw + 10)
            sh = page.new_shape()
            sh.draw_rect(pymupdf.Rect(fx, y, fx + fw, y + fh), radius=0.07)
            sh.finish(color=FRAME, fill=WHITE, width=0.8); sh.commit()
            lab = runs_of(c["label"]); lw = cv.width(lab, 9.6) + 20
            pill_c(page, fx + 10, y + 10, lw, 17.5, ACCENT, PILL)
            cv.text(fx + 20, y + 10 + 8.75 + 3.4, lab, 9.6, TERM)
            yy = y + 10 + 17.5 + 8
            tl, its, _ = prep[ci]
            for t in tl:
                emit(cv, fx + 10, yy + 9, t, fs - 0.2, TERM); yy += 11.8
            if tl: yy += 5
            for ls, h_ in its:
                card(page, fx + 10, yy, iw, h_)
                ty = yy + (h_ - lh * len(ls)) / 2 + lh * 0.78
                for ln in ls:
                    emit(cv, fx + 10 + 7, ty, ln, fs, BLACK); ty += lh
                yy += h_ + tgap
        return y + fh
    if k == "ecard":
        h = 44.0
        card(page, X0, y, W, h, fill=WHITE)
        emit(cv, X0 + 13, y + 18, b["eq"], FS, BLACK)
        emit(cv, X0 + 13, y + 33, b["note"], FS - 0.4, TERM)
        for i, r in enumerate(b["imgs"]):
            r = pymupdf.Rect(r)
            x0 = X1 - 12 - (len(b["imgs"]) - i) * 40 + 4
            page.show_pdf_page(pymupdf.Rect(x0, y + (h - r.height) / 2, x0 + r.width, y + (h - r.height) / 2 + r.height), src, 15, clip=r)
        return y + h
    if k == "ncards":
        for num, eq in b["items"]:
            card(page, X0, y, W, p["CH"])
            x = cv.text(X0 + 13, y + p["CH"] / 2 + 3.6, [(num, "n")], FS, TERM)
            cv.text(x, y + p["CH"] / 2 + 3.6, runs_of(" " + eq), FS, BLACK)
            y += p["STEP"]
        return y - (p["STEP"] - p["CH"])
    if k == "mtab":
        fs, lh, gap = FS - 0.6, 12.0, 4.0
        lw_, cg = 66.0, 6.0
        cw = (W - lw_ - 2 * cg) / 2
        xs = [X0, X0 + lw_ + cg, X0 + lw_ + 2 * cg + cw]
        ws = [lw_, cw, cw]
        for i, t in enumerate(b["head"]):
            lab = runs_of(t); w_ = cv.width(lab, 9.8) + 22
            pill_c(page, xs[i + 1] + (cw - w_) / 2, y, w_, 18, ACCENT, PILL)
            cv.text(xs[i + 1] + (cw - w_) / 2 + 11, y + 9 + 3.4, lab, 9.8, TERM)
        y += 18 + 6
        for row in b["rows"]:
            cells = []
            for ci, c in enumerate(row):
                if c is None:
                    cells.append([("X",)])
                    continue
                if isinstance(c, str): c = [c]
                ls = []
                for eq in c:
                    ls += wrap(cv, eq, fs, ws[ci] - 14)
                cells.append(ls)
            nl = max(len(c) for c in cells)
            h = max(p["CH"], 7 + lh * nl)
            for ci, ls in enumerate(cells):
                card(page, xs[ci], y, ws[ci], h)
                if ls == [("X",)]:
                    xw = cv.width([("X", "n")], FS)
                    cv.text(xs[ci] + (ws[ci] - xw) / 2, y + h / 2 + 3.8, [("X", "n")], FS, TERM)
                    continue
                ty = y + (h - lh * len(ls)) / 2 + lh * 0.78
                for ln in ls:
                    emit(cv, xs[ci] + 7, ty, ln, fs, BLACK); ty += lh
            y += h + gap
        return y - gap
    r = _orig(page, cv, b, y, p, src)
    if k == "raw" and b.get("num"):
        num, ox, oy = b["num"]
        bx = rf.body_x(src[b["page"] - 1]); dx = (X0 - bx) if bx is not None else 0.0
        page.insert_text((ox + dx + 14, y + (oy - b["rect"][1])), num, fontsize=11, render_mode=3)   # invisible duplicate layer
    if k == "heading" and b.get("dup"):          # source keeps a duplicate (hidden) text layer of the section number
        num = str(b["num"]); cy = y + 11
        cv.text(X0 + 11 - cv.width([(num, "n")], 12) / 2, cy + 4.2, [(num, "n")], 12, (1, 1, 1))
    return r
rf.draw_block = draw
_pg = rf._predgap
def _predgap2(b, p, first):
    if not first and b["kind"] == "group": return p["SEC_GAP"] + 6
    return _pg(b, p, first)
rf._predgap = _predgap2

src = pymupdf.open(SRC)
fl = rf.Flow(src)
A = fl.add
H, P, C, NT, B, PA = rf.heading, rf.pills, rf.cards, rf.note, rf.bar, rf.para
RA = rf.raw_aligned

# ================= source page 14 (105)
A(group([rf.subhead("Asosli oksid + kislota"),
         P([("Asosli oksid", N), ("kislota", N), ("tuz", N), ("suv", Y)], ["+", "=", "+"]),
         tri([dict(label="a) Me I valentli", terms="Na2O, K2O, Li2O, Rb2O, Cu2O",
                   items=["Me2O + 2HCl = 2MeCl + H2O", "Me2O + H2SO4 = Me2SO4 + H2O", "Me2O + 2HNO3 = 2MeNO3 + H2O",
                          "Me2O + 2HClO4 = 2MeClO4 + H2O", "3Me2O + 2H3PO4 = 2Me3PO4 + 3H2O"]),
              dict(label="b) Me II valentli", terms="CaO, MgO, BaO, SrO, CuO, FeO, BeO, ZnO",
                   items=["MeO + 2HCl = MeCl2 + H2O", "MeO + H2SO4 = MeSO4 + H2O", "MeO + 2HNO3 = Me(NO3)2 + H2O",
                          "MeO + 2HClO4 = Me(ClO4)2 + H2O", "3MeO + 2H3PO4 = Me3(PO4)2 + 3H2O"]),
              dict(label="c) Me III valentli", terms="Al2O3, Cr2O3, Fe2O3",
                   items=["Me2O3 + 6HCl = 2MeCl3 + 3H2O", "Me2O3 + 3H2SO4 = Me2(SO4)3 + 3H2O", "Me2O3 + 6HNO3 = 2Me(NO3)3 + 3H2O",
                          "Me2O3 + 6HClO4 = 2Me(ClO4)3 + 3H2O", "Me2O3 + 2H3PO4 = 2MePO4 + 3H2O"])])]))
A(group([rf.subhead("Asos + kislota"),
         P([("Asos", N), ("kislota", N), ("tuz", N), ("suv", Y)], ["+", "=", "+"]),
         tri([dict(label="a) Me I valentli", terms="NaOH, KOH, LiOH, CuOH, RbOH",
                   items=["MeOH + HCl = MeCl + H2O", "2MeOH + H2SO4 = Me2SO4 + 2H2O", "MeOH + HNO3 = MeNO3 + H2O",
                          "MeOH + HClO4 = MeClO4 + H2O", "3MeOH + H3PO4 = Me3PO4 + 3H2O"]),
              dict(label="b) Me II valentli", terms="Ca(OH)2, Mg(OH)2, Ba(OH)2, Zn(OH)2, Cu(OH)2",
                   items=["Me(OH)2 + 2HCl = MeCl2 + 2H2O", "Me(OH)2 + H2SO4 = MeSO4 + 2H2O", "Me(OH)2 + 2HNO3 = Me(NO3)2 + 2H2O",
                          "Me(OH)2 + 2HClO4 = Me(ClO4)2 + 2H2O", "3Me(OH)2 + 2H3PO4 = Me3(PO4)2 + 6H2O"]),
              dict(label="c) Me III valentli", terms="Al(OH)3, Fe(OH)3, Cr(OH)3",
                   items=["Me(OH)3 + 3HCl = MeCl3 + 3H2O", "2Me(OH)3 + 3H2SO4 = Me2(SO4)3 + 6H2O", "Me(OH)3 + 3HNO3 = Me(NO3)3 + 3H2O",
                          "Me(OH)3 + 3HClO4 = Me(ClO4)3 + 3H2O", "Me(OH)3 + H3PO4 = MePO4 + 3H2O"])])]))

# ================= source page 15 (106)
A(group([rf.subhead("Aniq misollar"),
         C(["CaO + 2HCl = CaCl2 + H2O", "Na2O + H2SO4 = Na2SO4 + H2O", "Fe2O3 + 6HCl = 2FeCl3 + 3H2O", "MgO + 2HNO3 = Mg(NO3)2 + H2O",
            "NaOH + HCl = NaCl + H2O", "Ca(OH)2 + 2HCl = CaCl2 + 2H2O", "Cu(OH)2 + H2SO4 = CuSO4 + 2H2O", "Al(OH)3 + 3HCl = AlCl3 + 3H2O"])]))
A(RA(15, (41.8, 236, 539.5, 336)))                       # chapter title 4.7-§ + subtitle
A([heading_dup(1, "Ba’zi kislotalarning parchalanishi"),
   C(["2H3PO4 → P2O5 + 3H2O", "H2SiO3 → SiO2 + H2O", "H2CO3 → CO2 + H2O", "H2SO3 → SO2 + H2O",
      "2HCl → H2 + Cl2 (elektroliz)", "4HNO3 → 4NO2 + O2 + 2H2O"]),
   NT(["H2CO3, H2SO3 va H2SiO3 beqaror: ular oson parchalanadi. HNO3 yorug‘lik ta’sirida va", "qizdirilganda parchalanadi."])])
A([heading_dup(2, "Kislotalarning metallmaslar bilan ta'siri"),
   NT(["Konsentrlangan H2SO4 va HNO3 kuchli oksidlovchilar: ular metallmaslarni oksidlaydi."]),
   C(["I2 + 10HNO3(kons.) → 10NO2 + 2HIO3 + 4H2O", "S + 2H2SO4(kons.) → 3SO2 + 2H2O", "S + 6HNO3(kons.) → 6NO2 + H2SO4 + 2H2O",
      "2P + 5H2SO4(kons.) → 5SO2 + 2H3PO4 + 2H2O", "P + 5HNO3(kons.) → 5NO2 + H3PO4 + H2O", "3P + 5HNO3(suyul.) + 2H2O → 5NO + 3H3PO4",
      "C + 2H2SO4(kons.) → 2SO2 + CO2 + 2H2O", "C + 4HNO3(kons.) → 4NO2 + CO2 + 2H2O"], ncols=1)])

# ================= source page 16 (107)
Q = "gaz o'tkir hidli ( «yonib o'chgan gugurt» hidi)"
A([H(3, "Kislota-oksidlovchilar bilan reaksiyalar"),
   group([B("1. Zn + H2SO4 (kons.) – qaytarilish mahsulotlari"),
   ecard("Zn + 2H2SO4 (kons.) → ZnSO4 + SO2↑ + 2H2O", Q, [(460, 140, 494, 175), (500, 140, 534, 175)]),
   ecard("3Zn + 4H2SO4 (kons.) → 3ZnSO4 + S↓ + 4H2O", "sariq (oq) cho'kma / oddiy modda", [(460, 190, 494, 225), (500, 190, 534, 225)]),
   ecard("4Zn + 5H2SO4 (kons.) → 4ZnSO4 + H2S↑ + 4H2O", "gaz yoqimsiz hidli ( «chirigan tuxum» hidi)", [(460, 240, 494, 274), (500, 240, 534, 274)])]),
   B("2. Metallmas + kislota-oksidlovchi"),
   mtab(["H2SO4(kons.)", "HNO3(kons.)"], [
       ("F2, Cl2, Br2", None, None),
       ("I2", None, "I2 + 10HNO3 (kons.) →^{t} 2HIO3 + 10NO2 + 4H2O"),
       ("H2", None, None),
       ("O2", None, None),
       ("S", "S + 2H2SO4 → 3SO2 + 2H2O", ["S + 6HNO3 (kons.) → H2SO4 + 6NO2 + 2H2O", "S + 2HNO3 (suyul.) → H2SO4 + 2NO"]),
       ("N2", None, None),
       ("P", "2P + 5H2SO4 → 2H3PO4 + 5SO2 + 2H2O", ["P + 5HNO3 (kons.) → H3PO4 + 5NO2 + H2O", "3P + 5HNO3 (suyul.) + 2H2O → 3H3PO4 + 5NO"]),
       ("C", "C + 2H2SO4 → CO2 + 2SO2 + 2H2O", "C + 4HNO3 (kons.) → CO2 + 4NO2 + 2H2O"),
       ("Si", None, None),
       ("B", None, "B + 3HNO3 (kons.) → H3BO3 + 3NO2↑")])])

# ================= source page 17 (108): chapter title + two non-reaction usage sections (copied as they are)
A(group([RA(17, (41.8, 73, 539.5, 172)),                 # 4.8-§ title + subtitle (HCl, HNO3 va H2SO4)
         rawn(17, (41.8, 195.5, 539.5, 400), '1', 60.57, 217.5)]))            # 1 Xlorid kislota (ishlatilishi)
A(rawn(17, (41.8, 426.5, 539.5, 638.5), '2', 60.57, 448.5))                   # 2 Nitrat kislota

# ================= source page 18 (109)
A(rawn(18, (56.0, 73.2, 553.8, 322), '3', 74.78, 95.25))                      # 3 Sulfat kislota
A([heading_dup(4, "Kislotali yomg'irlar"),
   B("1. Qanday hosil bo'ladi?"),
   RA(18, (66.5, 409, 543.0, 738)),                      # picture (acid rain scheme)
   group([B("2. Reaksiyalar"),
          ncards([("1.", "2SO2 + O2 ⇄ 2SO3"), ("2.", "SO3 + H2O → H2SO4"), ("3.", "4NO2 + O2 + 2H2O → 4HNO3")])]),
   B("3. Kislotali yomg'irning zarari"),
   NT(["o'rmonlar va o'simliklar nobud bo'ladi;"]), NT(["daryo va ko'llar suvining kislotaliligi ortadi, baliqlar halok bo'ladi;"]),
   NT(["marmar, ohaktosh binolar va metall konstruksiyalar yemiriladi;"]), NT(["tuproq unumdorligi kamayadi."])])

out = fl.finish()
out.save(OUT)
print("pages:", len(out))
