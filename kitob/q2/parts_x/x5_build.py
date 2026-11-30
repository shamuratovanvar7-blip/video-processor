import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/video-processor/kitob/tools")
import pymupdf, rflow as rf
import reaction_style as rs
SRC = "/home/user/video-processor/kitob/q2/src_flow.pdf"
OUT = "/home/user/video-processor/kitob/q2/parts_x/x5.pdf"
src = pymupdf.open(SRC)

# p34: the outer card frame (x=538) crosses the rotated "nordon tuz" label of the scheme -> drop that frame path in the in-memory copy
pg34 = src[33]
pg34.add_redact_annot(pymupdf.Rect(536, 440, 541, 790))
pg34.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,
                      text=pymupdf.PDF_REDACT_TEXT_NONE)

# ---- wrappers (rflow.py itself is untouched)
_orig_draw, _orig_gap, _orig_runs = rf.draw_block, rf._predgap, rf.runs_of
X0, X1, W = rs.X0, rs.X1, rf.W
DXE = 14.4                                    # even source pages (32,34,36) have the card column at x=43.1

def runs_of(s):                                # also a subscript digit after "]"
    out, prev = [], ""
    for ch in s:
        sub = ch.isdigit() and (prev.isalpha() or (prev and prev in ")]") or (out and out[-1][1] == "sub" and prev.isdigit()))
        st = "sub" if sub else "n"
        if out and out[-1][1] == st: out[-1] = (out[-1][0] + ch, st)
        else: out.append((ch, st))
        prev = ch
    return out
rf.runs_of = runs_of

def _rawx(page, b, y, src):
    r = pymupdf.Rect(b["rect"]); dx = b.get("dx", 0.0)
    page.show_pdf_page(pymupdf.Rect(r.x0 + dx, y, r.x1 + dx, y + r.height), src, b["page"] - 1, clip=r)
    return y + r.height

def draw(page, cv, b, y, p, src=None):
    k = b["kind"]
    if k == "rawx":
        return _rawx(page, b, y, src)
    if k == "stack":
        first = True
        for sb in b["blocks"]:
            y += 0.0 if first else gap(sb, p, False)
            y = draw(page, cv, sb, y, p, src); first = False
        return y
    if k == "parac":
        fs = b.get("size") or p["FS"] - 0.6
        r_ = runs_of(b["text"]); wd = cv.width(r_, fs)
        cv.text(X0 + (W - wd) / 2, y + fs + 1, r_, fs, b.get("color", rs.GRAY))
        return y + fs + 5
    if k == "cards_side":
        items, cw = b["items"], b["cw"]
        n = len(items)
        ch_ = n * p["STEP"] - (p["STEP"] - p["CH"])
        r = pymupdf.Rect(b["rect"]); H = max(ch_, r.height)
        yy = y + (H - ch_) / 2
        for it in items:
            rs.card(page, X0, yy, cw, p["CH"])
            cv.text(X0 + 13, yy + p["CH"] / 2 + 3.6, runs_of(it), p["FS"], rs.BLACK)
            yy += p["STEP"]
        dx = b.get("dx", 0.0)
        page.show_pdf_page(pymupdf.Rect(r.x0 + dx, y + (H - r.height) / 2, r.x1 + dx, y + (H + r.height) / 2), src, b["page"] - 1, clip=r)
        return y + H
    r = _orig_draw(page, cv, b, y, p, src)
    if k == "heading" and not b.get("nodup"):   # source keeps a hidden duplicate of the number in its text layer; reproduce it (same place, same look)
        num = str(b["num"]); cy = y + 11
        cv.text(X0 + 11 - cv.width([(num, "n")], 12) / 2, cy + 4.2, [(num, "n")], 12, (1, 1, 1))
    return r

def gap(b, p, first):
    if b["kind"] == "rawx" and not first:
        return 8.0
    return _orig_gap(b, p, first)
rf.draw_block, rf._predgap = draw, gap

def S(*bl): return dict(kind='stack', blocks=list(bl))
def RX(pg, rect, even=None):
    if even is None: even = pg % 2 == 0
    return dict(kind="rawx", page=pg, rect=tuple(rect), dx=DXE if even else 0.0)

_cv = rs.Canvas(pymupdf.open().new_page(width=595, height=842))
def C(items, ncols=None):
    """cards: 2 columns unless an equation is too long for a half-width card"""
    if ncols is None:
        cw = (W - 14) / 2
        ncols = 2 if all(_cv.width(runs_of(s), rf.DEFAULT["FS"]) <= cw - 28 for s in items) else 1
    return rf.cards(items, ncols)

T = rs.TERM
def H(n, t, nodup=False):
    d = rf.heading(n, t); d["nodup"] = nodup; return d
P, N, B, PA =  rf.pills, rf.note, rf.bar, rf.para
def PAR(t, size=None): return PA([(t, None)], size)
def PC(t): return dict(kind="parac", text=t)
def CO(t): return rf.callout([(t, None)])

fl = rf.Flow(src)
A = fl.add

# ================= 32  (kitob 123)
A([H(6, "Nordon tuzlarning olinishi", True), PC("1–4-usullar")])
A([B("To'liq bo'lmagan neytrallanish"), PAR("to'liq bo'lmagan neytrallanish:"),
   P([("NaOH", "n"), ("H2SO3 (ortiqcha)", "n"), ("NaHSO3", "n"), ("H2O", "y")], ["+", "→", "+"])])
A(RX(32, (57, 196, 523, 465)))                                              # molecular scheme + legend
A(N(["1 ta kislotali vodorod ⇒ nordon tuz"], term=True))
A(C(["KOH + H2S (mo'l) = KHS + H2O", "NaOH + H2SO4 (mo'l) = NaHSO4 + H2O", "Ca(OH)2 + 2H3PO4 (mo'l) = Ca(H2PO4)2 + 2H2O",
     "Ca(H2PO4)2 + Ca(OH)2 = 2CaHPO4 + 2H2O", "KOH + H4P2O7 (mo'l) = KH3P2O7 + H2O", "KH3P2O7 + KOH = K2H2P2O7 + H2O",
     "K2H2P2O7 + KOH = K3HP2O7 + H2O"]))
# ================= 33  (kitob 124)
A([H(7, "Ko'p negizli kislotalar neytrallanishi"), S(B("Fosfat kislota va natriy gidroksid"), RX(33, (67, 133, 543, 221)))])
A([S(B("Mahsulotni miqdoriy nisbat belgilaydi"), RX(33, (67, 248, 543, 318))),
   PAR("Ishqor yetishmasa — nordon tuz, yetarli bo'lsa — o'rta tuz hosil bo'ladi: kislotadagi vodorod atomlari ishqor metali bilan bosqichma-bosqich almashadi.")])
A([CO("Ko'p negizli kislotalarning o'rta tuzlariga kislotalarning o'zini qo'shish orqali ham nordon tuzlar olish mumkin. Masalan:"),
   C(["K3PO4 + HCl = K2HPO4 + KCl", "K2HPO4 + HCl = KH2PO4 + KCl", "KH2PO4 + HCl = H3PO4 + KCl", "Ca3(PO4)2 + H2SO4 = 2CaHPO4 + CaSO4",
      "2CaHPO4 + H2SO4 = Ca(H2PO4)2 + CaSO4", "Ca(H2PO4)2 + H2SO4 = 2H3PO4 + CaSO4"])])
A([B("Kislota tuzlariga shu kislotani ta'sir qildirib nordon tuz olish:"),
   C(["Na2SO4 + H2SO4 = 2NaHSO4", "Na2CO3 + CO2 + H2O = 2NaHCO3", "Ca3(PO4)2 + H3PO4 = 3CaHPO4", "CaHPO4 + H3PO4 = Ca(H2PO4)2"])])
A([B("Nordon tuzlar asoslarga kislotali oksidlarning ta'sirida ham hosil bo'ladi:"),
   C(["CO2 + NaOH = NaHCO3", "KOH + SO2 = KHSO3", "P2O5 + 4KOH = 2K2HPO4 + H2O", "P2O5 + 2KOH + H2O = 2KH2PO4"])])
A([H(8, "Nordon tuzga tegishli asos qo'shib, o'rta tuz olish."),
   C(["KHS + KOH = K2S + H2O", "NaHSO4 + NaOH = Na2SO4 + H2O", "2CaHPO4 + Ca(OH)2 = Ca3(PO4)2 + 2H2O", "K3HP2O7 + KOH = K4P2O7 + H2O"])])
# ================= 34  (kitob 125)
A([H(9, "Nordon tuzga tegishli kislota qo'shib, o'rta tuz olish."),
   C(["Ca(HCO3)2 + 2HCl → CaCl2 + 2CO2 + 2H2O", "2NaHS (kam) + H2SO4 → Na2SO4 + 2H2S", "2KHS + H2SO4 → K2SO4 + 2H2S↑",
      "NaHS + H2SO4 (kam) → NaHSO4 + H2S", "NaHCO3 + HCl → NaCl + CO2 + H2O"])])
A([H(10, "Nordon tuzlarga doir boshqa reaksiyalar"),
   C(["Na2HPO4 + H3PO4 → 2NaH2PO4", "4NaOH + P2O5 → 2Na2HPO4 + H2O", "2NaOH + P2O5 + H2O → 2NaH2PO4"])])
A([H(11, "Nordon tuzlarning parchalanishi"), C(["Ca(HCO3)2 → CaCO3 + CO2 + H2O", "2KHCO3 → K2CO3 + H2O + CO2"])])
A([H(12, "Nordon tuzlar sxemalari"), S(B("Kislotadagi H atomlarining almashinishi"), RX(34, (53, 511, 550, 742)))])
# ================= 35  (kitob 126)
A([B("Nordon tuz + ishqor"), S(B("● Nordon tuz ortiqcha"),
   dict(kind="cards_side", cw=372, page=35, rect=(438, 92, 539, 166), dx=0.0,
        items=["3KH2PO4 (ortiqcha) + 3Ba(OH)2 → Ba3(PO4)2 + K3PO4 + 6H2O", "2KHCO3 + Ca(OH)2 (kam) → CaCO3↓ + K2CO3 + 2H2O"]))])
A(S(B("● Ishqor ortiqcha"),
   dict(kind="cards_side", cw=372, page=35, rect=(438, 175, 539, 249), dx=0.0,
        items=["2KH2PO4 + 3Ba(OH)2 (ortiqcha) → Ba3(PO4)2 + 2KOH + 4H2O", "KHCO3 + Ca(OH)2 (ortiqcha) → CaCO3↓ + KOH + H2O"])))
A(S(B("Fosfat kislota va uning natriyli tuzlari"), RX(35, (74, 294, 536, 432))))
A([H(13, "NH3 va NH4OH ning kislotalar bilan reaksiyalari"), PC("Ammoniy tuzlarining hosil bo'lishi"),
   S(B("Ammiak (NH3) ning kislotalar bilan reaksiyasi"), RX(35, (66, 551, 543, 768)))])
# ================= 36  (kitob 127)
A(RX(36, (52, 85, 529, 267)))                                              # table continuation (HNO3 etc.)
A(S(B("Ammoniy gidroksid (NH4OH) ning kislotalar bilan reaksiyasi"), RX(36, (52, 297, 529, 500))))
A(RX(36, (100, 527, 495, 600)))                                             # 5.4-§ chapter title + subtitle
A([H(1, "Asosli tuzlarning tarkibi", True), PAR("Bunday tuzlar tarkibida metall atomi, gidroksil guruhi va kislota qoldig'i bo'ladi."),
   N(["Asosli tuzlar bir valentli metall (yoki ammoniy) gidroksidlaridan hosil bo'lmaydi."]), RX(36, (110, 697, 470, 773))])
# ================= 37  (kitob 128)
A([H(2, "Asosli tuzlarning umumiy formulasi"), RX(37, (62, 106, 548, 164))])
A([H(3, "Asosli tuzlarning misollari"), RX(37, (66, 235, 543, 499))])
A([H(4, "Asosli tuzlarning olinishi"), PC("Asoslardan va o'rta tuzlardan"),
   CO("Kuchsiz va ko'p kislotali asoslarga kuchli kislotalar ta'sir ettiriladi va bu reaksiyalarda asoslar mo'l miqdorda olinadi:"),
   C(["2Cu(OH)2 (mo'l) + H2SO4 = (CuOH)2SO4 + 2H2O", "Mg(OH)2 (mo'l) + HCl = MgOHCl + H2O", "Al(OH)3 (mo'l) + HCl = Al(OH)2Cl + H2O",
      "Al(OH)2Cl + HCl = AlOHCl2 + H2O", "2Fe(OH)3 (mo'l) + H2SO4 = [Fe(OH)2]2SO4 + 2H2O", "[Fe(OH)2]2SO4 + H2SO4 = 2FeOHSO4 + 2H2O"]),
   CO("Ko'p kislotali asoslarning o'rta tuzlariga ishqor eritmalari ta'sir ettirib asosli tuzlar olinishi mumkin:")])
out = fl.finish(); out.save(OUT, garbage=3, deflate=True)
print("pages", len(out))
