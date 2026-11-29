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
_CAND = re.compile(r"(?<![A-Za-z0-9'’ʻ‘])((?:[A-Z][a-z]?|\()(?:[A-Z][a-z]?|\d+|\(|\))*)(?![A-Za-z'’ʻ‘])")


def _formula_words(tok):
    parts = _TOKEN.findall(tok)
    if "".join(parts) != tok:
        return None
    syms = [p for p in parts if p[0].isalpha()]
    if not syms or any(s not in _ELEMENTS for s in syms):
        return None
    has_digit = any(p.isdigit() for p in parts)
    if not has_digit and len(syms) < 2:
        return None
    out = []
    for p in parts:
        if p.isdigit():
            out.append(int_words(int(p)))
        elif p == "(":
            out.append(",")
        elif p == ")":
            out.append(",")
        else:
            out.append(_ELEMENTS[p])
    s = " ".join(out)
    return re.sub(r"\s*,\s*(,\s*)*", ", ", s).strip(", ")


def read_formulas(text):
    """H2O, NaCl, Fe2(SO4)3 kabi formulalarni so'z bilan yozadi."""
    def rep(m):
        w = _formula_words(m.group(1))
        return w if w else m.group(0)

    return _CAND.sub(rep, text)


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
