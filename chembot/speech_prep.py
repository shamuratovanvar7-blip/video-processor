"""Ovozga tayyorlash: raqamlar, birliklar va kimyoviy formulalarni o'zbekcha so'zlarga aylantirish,
gaplarga bo'lish va ovoz bo'laklarini tanaffus bilan birlashtirish."""
import re
import subprocess

# ---------------------------------------------------------------- raqamlar
_UNITS = ["nol", "bir", "ikki", "uch", "to'rt", "besh", "olti", "yetti", "sakkiz", "to'qqiz"]
_TENS = ["", "o'n", "yigirma", "o'ttiz", "qirq", "ellik", "oltmish", "yetmish", "sakson", "to'qson"]


def int_words(n):
    if n == 0:
        return "nol"
    parts = []
    if n >= 10 ** 9:
        parts.append(int_words(n // 10 ** 9) + " milliard")
        n %= 10 ** 9
    if n >= 10 ** 6:
        parts.append(int_words(n // 10 ** 6) + " million")
        n %= 10 ** 6
    if n >= 1000:
        k = n // 1000
        parts.append(("ming" if k == 1 else int_words(k) + " ming"))
        n %= 1000
    if n >= 100:
        h = n // 100
        parts.append("yuz" if h == 1 else _UNITS[h] + " yuz")
        n %= 100
    if n >= 10:
        parts.append(_TENS[n // 10])
        n %= 10
    if n > 0:
        parts.append(_UNITS[n])
    return " ".join(parts)


def number_words(s):
    """'17,6' -> 'o'n yetti butun o'ndan olti'; '10' -> 'o'n'."""
    s = s.strip()
    m = re.fullmatch(r"(\d+)[,.](\d+)", s)
    if not m:
        digits = re.sub(r"\D", "", s)
        return int_words(int(digits)) if digits and len(digits) <= 12 else s
    whole, frac = m.group(1), m.group(2)
    w = int_words(int(whole)) + " butun"
    if len(frac) == 1:
        return w + " o'ndan " + int_words(int(frac))
    if len(frac) == 2:
        return w + " yuzdan " + int_words(int(frac))
    if len(frac) == 3:
        return w + " mingdan " + int_words(int(frac))
    return w + " nuqta " + " ".join(_UNITS[int(c)] for c in frac)


_UNIT_WORDS = {"kg": "kilogramm", "mg": "milligramm", "g": "gramm", "ml": "millilitr", "l": "litr",
               "mol": "mol", "°C": "daraja Selsiy"}


def numbers_to_words(text):
    # raqam + birlik
    def with_unit(m):
        return number_words(m.group(1)) + " " + _UNIT_WORDS[m.group(2)]

    text = re.sub(r"(\d+(?:[,.]\d+)?)\s*(kg|mg|ml|g|l|mol|°C)(?![A-Za-z'’ʻ])", with_unit, text)
    # qolgan raqamlar
    return re.sub(r"\d+(?:[,.]\d+)?", lambda m: number_words(m.group(0)), text)


# ---------------------------------------------------------------- kimyoviy formulalar
_ELEMENTS = {
    "H": "ash", "He": "geliy", "Li": "litiy", "Be": "berilliy", "B": "bor", "C": "se", "N": "en", "O": "o",
    "F": "ftor", "Ne": "neon", "Na": "natriy", "Mg": "magniy", "Al": "alyuminiy", "Si": "kremniy",
    "P": "fosfor", "S": "es", "Cl": "xlor", "Ar": "argon", "K": "kaliy", "Ca": "kalsiy", "Ti": "titan",
    "Cr": "xrom", "Mn": "marganes", "Fe": "temir", "Co": "kobalt", "Ni": "nikel", "Cu": "mis", "Zn": "rux",
    "Br": "brom", "Ag": "kumush", "Sn": "qalay", "I": "yod", "Ba": "bariy", "W": "volfram", "Pt": "platina",
    "Au": "oltin", "Hg": "simob", "Pb": "qo'rg'oshin", "U": "uran", "Se": "selen", "As": "mishyak",
    "Sr": "stronsiy", "Rb": "rubidiy", "Cs": "seziy", "Li": "litiy",
}
_TOKEN = re.compile(r"[A-Z][a-z]?|\d+|\(|\)")
_CAND = re.compile(r"(?<![A-Za-z0-9'’ʻ‘])(\d+)?((?:[A-Z][a-z]?|\()(?:[A-Z][a-z]?|\d+|\(|\))*)(?![A-Za-z'’ʻ‘])")

# Moddalarning o'zbekcha nomlari (formula -> nom). Env FORMULAS="CaCO3=kalsiy karbonat;..." bilan to'ldiriladi.
_NAMES = {
    "H2O": "suv", "H2O2": "vodorod peroksid", "H2": "vodorod", "O2": "kislorod", "N2": "azot", "Cl2": "xlor",
    "O3": "ozon", "CO2": "karbonat angidrid", "CO": "uglerod ikki oksidi", "SO2": "oltingugurt to'rt oksidi",
    "SO3": "oltingugurt olti oksidi", "NO": "azot ikki oksidi", "NO2": "azot to'rt oksidi", "N2O": "azot bir oksidi",
    "N2O5": "azot besh oksidi", "P2O5": "fosfor besh oksidi", "SiO2": "kremniy to'rt oksidi",
    "NH3": "ammiak", "CH4": "metan", "C2H4": "etilen", "C2H2": "atsetilen", "C2H6": "etan", "C3H8": "propan",
    "C6H6": "benzol", "C2H5OH": "etil spirt", "CH3OH": "metil spirt", "CH3COOH": "sirka kislota",
    "C6H12O6": "glyukoza", "C12H22O11": "saxaroza", "HCl": "xlorid kislota", "H2SO4": "sulfat kislota",
    "HNO3": "nitrat kislota", "H3PO4": "fosfat kislota", "H2CO3": "karbonat kislota", "H2SO3": "sulfit kislota",
    "H2S": "vodorod sulfid", "HF": "ftorid kislota", "HBr": "bromid kislota", "HI": "yodid kislota",
    "NaOH": "natriy gidroksid", "KOH": "kaliy gidroksid", "NH4OH": "ammoniy gidroksid",
    "Fe3O4": "temir ikki uch oksidi", "NH4Cl": "ammoniy xlorid", "NH4NO3": "ammoniy nitrat",
    "(NH4)2SO4": "ammoniy sulfat", "(NH4)2CO3": "ammoniy karbonat", "NaHCO3": "natriy gidrokarbonat",
    "KMnO4": "kaliy permanganat", "K2Cr2O7": "kaliy bixromat", "K2CrO4": "kaliy xromat",
    "Ca(HCO3)2": "kalsiy gidrokarbonat", "NaHSO4": "natriy gidrosulfat", "CuSO4": "mis ikki sulfat",
}
_ANIONS = {
    "CO3": ("karbonat", 2), "HCO3": ("gidrokarbonat", 1), "SO4": ("sulfat", 2), "SO3": ("sulfit", 2),
    "HSO4": ("gidrosulfat", 1), "NO3": ("nitrat", 1), "NO2": ("nitrit", 1), "PO4": ("fosfat", 3),
    "OH": ("gidroksid", 1), "SiO3": ("silikat", 2), "MnO4": ("permanganat", 1), "CrO4": ("xromat", 2),
    "Cr2O7": ("bixromat", 2), "ClO3": ("xlorat", 1), "ClO4": ("perxlorat", 1), "ClO": ("gipoxlorit", 1),
}
_SIMPLE = {"O": ("oksidi", 2), "S": ("sulfid", 2), "Cl": ("xlorid", 1), "Br": ("bromid", 1), "I": ("yodid", 1),
           "F": ("ftorid", 1), "N": ("nitrid", 3)}
_FIXED = {"Na", "K", "Li", "Ca", "Mg", "Ba", "Sr", "Al", "Zn", "Ag", "Rb", "Cs", "Be", "H"}
_FULL = {"S": "oltingugurt", "C": "uglerod", "N": "azot", "P": "fosfor", "H": "vodorod", "O": "kislorod",
         "Si": "kremniy", "B": "bor", "Cl": "xlor"}
_PARTS = re.compile(r"(\([A-Za-z0-9]+\)|[A-Z][a-z]?)(\d*)")


def _load_formulas():
    import os
    for pair in re.split(r"[;\n]+", os.getenv("FORMULAS", "")):
        if "=" in pair:
            k, v = pair.split("=", 1)
            if k.strip() and v.strip():
                _NAMES[k.strip()] = v.strip()


_load_formulas()


def _split_top(formula):
    out, pos = [], 0
    while pos < len(formula):
        m = _PARTS.match(formula, pos)
        if not m:
            return None
        out.append((m.group(1), int(m.group(2) or 1)))
        pos = m.end()
    return out


def _el_name(sym):
    return _FULL.get(sym) or _ELEMENTS.get(sym, sym)


def formula_name(tok):
    """CaCO3 -> 'kalsiy karbonat', Fe2O3 -> 'temir uch oksidi'. Topilmasa None."""
    if tok in _NAMES:
        return _NAMES[tok]
    parts = _split_top(tok)
    if not parts or len(parts) < 2:
        return None
    first, x = parts[0]
    if first.startswith("(") or first not in _ELEMENTS:
        return None
    # ikki elementli birikma: M(x) A(y)
    if len(parts) == 2 and parts[1][0] in _SIMPLE:
        aname, ch = _SIMPLE[parts[1][0]]
        y = parts[1][1]
        num = y * ch
        if num % x:
            return None
        v = num // x
    else:
        rest = parts[1:]
        if len(rest) == 1 and rest[0][0].startswith("("):
            anion, y = rest[0][0][1:-1], rest[0][1]
        else:
            anion, y = "".join(g + (str(c) if c > 1 else "") for g, c in rest), 1
        if anion not in _ANIONS:
            return None
        aname, ch = _ANIONS[anion]
        num = y * ch
        if num % x:
            return None
        v = num // x
    if v < 1 or v > 8:
        return None
    mname = _el_name(first)
    return f"{mname} {aname}" if first in _FIXED else f"{mname} {int_words(v)} {aname}"


def _formula_words(tok):
    parts = _TOKEN.findall(tok)
    if "".join(parts) != tok or tok.count("(") != tok.count(")"):
        return None
    syms = [p for p in parts if p[0].isalpha()]
    if not syms or any(s not in _ELEMENTS for s in syms):
        return None
    has_digit = any(p.isdigit() for p in parts)
    if not has_digit and len(syms) < 2:
        return None
    named = formula_name(tok)
    if named:
        return named
    out = []
    for p in parts:
        if p.isdigit():
            out.append(int_words(int(p)))
        elif p in "()":
            out.append(",")
        else:
            out.append(_ELEMENTS[p])
    s = " ".join(out)
    return re.sub(r"\s*,\s*(,\s*)*", ", ", s).strip(", ")


_SAFE_SYMBOLS = ("Cu", "Fe", "Na", "Mg", "Al", "Zn", "Ca", "Ag", "Ba", "Pb", "Hg", "Mn", "Cr", "Ni", "Co", "Sn",
                 "Au", "Pt", "Br", "Cl", "Li", "Rb", "Cs", "Sr")
_SINGLE = re.compile(r"(?<![A-Za-z0-9'’ʻ‘])(\d+)?(" + "|".join(_SAFE_SYMBOLS) + r")(?![A-Za-z0-9'’ʻ‘(])")


_NOTATION = {"n": "miqdori", "m": "massasi", "V": "hajmi", "M": "molyar massasi", "w": "massa ulushi",
             "Ar": "nisbiy atom massasi", "Mr": "nisbiy molekulyar massasi"}
_NOTE_RE = re.compile(r"(?<![A-Za-z0-9])(n|m|V|M|w|Ar|Mr)\s?\(((?:[^()]|\([^()]*\))+)\)")
_NM = "\x01"  # "ning" qo'shimchasi uchun vaqtinchalik belgi (formula nomidan keyin yopishtiriladi)
_COEF_SINGLE = re.compile(r"(?<![A-Za-z0-9'’ʻ‘])(\d+)(C|S|H|O|N|P)(?![A-Za-z0-9'’ʻ‘(])")
_SINGLE_FULL = {"C": "uglerod", "S": "oltingugurt", "H": "vodorod", "O": "kislorod", "N": "azot", "P": "fosfor"}


def read_formulas(text):
    """CaCO3, Fe2O3, H2O, Fe2(SO4)3 kabi formulalarni moddaning o'zbekcha nomi (yoki harflari) bilan yozadi.
    n(X), m(X), V(X), M(X), Ar(X) belgilarini ham so'z bilan yozadi."""
    # 0) valentlik: Temir(II), Fe(III) -> "temir ikki", "Fe uch"
    roman = {"I": "bir", "II": "ikki", "III": "uch", "IV": "to'rt", "V": "besh", "VI": "olti", "VII": "yetti", "VIII": "sakkiz"}
    text = re.sub(r"\((VIII|VII|VI|IV|III|II|V|I)\)", lambda m: " " + roman[m.group(1)], text)
    # 1) n(X), m(X) ... belgilari: X ni qoldirib, "ning ..." qo'shimchasi belgi bilan biriktiriladi
    text = _NOTE_RE.sub(lambda m: f"{m.group(2).strip()}{_NM} {_NOTATION[m.group(1)]}", text)

    def rep(m):
        coef, tok = m.group(1), m.group(2)
        prefix = suffix = ""
        if tok.startswith("(") and tok.endswith(")") and tok.count("(") == tok.count(")"):
            prefix, tok, suffix = "(", tok[1:-1], ")"
        while tok.endswith(")") and tok.count(")") > tok.count("("):
            suffix = ")" + suffix
            tok = tok[:-1]
        w = _formula_words(tok) if tok else None
        if not w:
            return m.group(0)
        return (int_words(int(coef)) + " " if coef else "") + prefix + w + suffix

    text = _CAND.sub(rep, text)
    text = _SINGLE.sub(lambda m: (int_words(int(m.group(1))) + " " if m.group(1) else "") + _ELEMENTS[m.group(2)], text)
    text = _COEF_SINGLE.sub(lambda m: int_words(int(m.group(1))) + " " + _SINGLE_FULL[m.group(2)], text)
    return text.replace(_NM, "ning")


# ---------------------------------------------------------------- gaplarga bo'lish va birlashtirish
def split_sentences(text, min_len=25, max_len=230):
    parts = [p.strip() for p in re.split(r"(?<=[.!?…])\s+", text) if p.strip()]
    merged = []
    for p in parts:
        if merged and len(merged[-1]) < min_len:
            merged[-1] += " " + p
        else:
            merged.append(p)
    out = []
    for p in merged:
        while len(p) > max_len:
            cut = p.rfind(",", 0, max_len)
            if cut < 60:
                cut = p.rfind(" ", 0, max_len)
            if cut < 1:
                break
            out.append(p[:cut + 1].strip())
            p = p[cut + 1:].strip()
        if p:
            out.append(p)
    return out or [text]


def join_audio(chunks, pause_ms=280, sr=24000):
    """MP3 bo'laklarini tanaffus bilan bitta MP3 ga birlashtiradi."""
    silence = b"\x00\x00" * int(sr * pause_ms / 1000)
    raw = []
    for c in chunks:
        p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "s16le", "-ar", str(sr), "-ac", "1", "pipe:1"],
                           input=c, capture_output=True)
        if p.returncode != 0 or not p.stdout:
            raise RuntimeError("Audioni o'qib bo'lmadi")
        raw.append(p.stdout)
    pcm = silence.join(raw)
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0",
                        "-f", "mp3", "-q:a", "3", "pipe:1"], input=pcm, capture_output=True)
    if p.returncode != 0 or not p.stdout:
        raise RuntimeError("Audioni birlashtirib bo'lmadi")
    return p.stdout


# ---------------------------------------------------------------- apostrof (o', g' harflari)
_APOS_ALL = "'’‘ʻʼ`´"
_APOS_MODES = {"ascii": "'", "modifier": "\u02bb", "right": "\u2019", "left": "\u2018", "grave": "`"}


def normalize_apostrophes(text, mode="ascii"):
    """o', g', ma'lumot kabi so'zlardagi turli apostrof belgilarini bitta turga keltiradi."""
    ch = _APOS_MODES.get(mode, "'")
    return re.sub(r"(?<=[A-Za-z])[" + re.escape(_APOS_ALL) + r"](?=[A-Za-z]|\b)", ch, text)

_SCHOOL_SYMBOLS = {"H", "Li", "Be", "B", "C", "N", "O", "F", "Na", "Mg", "Al", "Si", "P", "S", "Cl", "K", "Ca", "Ti",
                   "Cr", "Mn", "Fe", "Ni", "Cu", "Zn", "Br", "Ag", "Sn", "I", "Ba", "Au", "Hg", "Pb", "Ne", "He", "Ar"}
_LOWER_FORMULAS = {"hcl", "naoh", "koh", "nacl", "kcl", "cacl2", "mgcl2", "alcl3", "fecl3", "fecl2", "cuo", "cao", "mgo", "zno",
                   "feo", "nh3", "co2", "so2", "so3", "h2o", "na2o", "k2o", "agno3"}


def _parse_symbols(w, syms):
    """w kichik harfli token: element belgilari ketma-ketligiga bo'linadimi (raqamlar/qavslar bilan)."""
    if not w:
        return []
    if w[0].isdigit() or w[0] in "()":
        r = _parse_symbols(w[1:], syms)
        return None if r is None else [w[0]] + r
    for n in (2, 1):
        if w[:n].isalpha() and len(w[:n]) == n and w[:n].capitalize() in syms:
            r = _parse_symbols(w[n:], syms)
            if r is not None:
                return [w[:n].capitalize()] + r
    return None


def fix_formula_case(text):
    """Kichik harf bilan yozilgan formulalarni (na2co3, caco3, hcl) to'g'ri yozilishga keltiradi: Na2CO3."""
    syms = _SCHOOL_SYMBOLS   # Co (kobalt) kiritilmagan: 'co3' -> CO3 (C+O), kobalt kam uchraydi

    def fix(m):
        w = m.group(0)
        if w != w.lower() or not (any(c.isdigit() for c in w) or w in _LOWER_FORMULAS):
            return w
        parts = _parse_symbols(w, syms)
        return "".join(parts) if parts else w

    return re.sub(r"(?<![\w'’])[a-z][a-z0-9()]*(?![\w'’])", fix, text)
