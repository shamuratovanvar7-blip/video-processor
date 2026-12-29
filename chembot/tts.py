"""Ovoz namunalari (TTS). Microsoft neyron ovozlari (edge-tts)."""
import asyncio
import os
import uuid
import re
import subprocess
import time

import edge_tts

import speech_prep

VOICES = {
    "neuron": "NeuronAI (API)",
    "muxlisa": "Muxlisa AI (API)",
    "eleven": "ElevenLabs (API)",
    "aisha": "Aisha AI (API)",
    "madina": "uz-UZ-MadinaNeural",  # ayol ovozi
    "sardor": "uz-UZ-SardorNeural",  # erkak ovozi
}

SAMPLE = ("Assalomu alaykum! Bugun biz mol tushunchasini o'rganamiz. "
          "Mol, modda miqdorining birligi. Bir mol modda olti nuqta nol ikki karra "
          "o'n yigirma uchinchi darajali zarrachani o'z ichiga oladi.")


async def synth(text, voice="madina", rate="-5%", pitch="+0Hz", script=None):
    """Matnni MP3 bayt ko'rinishida qaytaradi."""
    name = VOICES.get(voice, voice)
    if (script or os.getenv("TTS_SCRIPT", "latin")).lower().startswith("cyr"):
        text = to_cyrillic(text)
    out = bytearray()
    async for chunk in edge_tts.Communicate(text, name, rate=rate, pitch=pitch).stream():
        if chunk["type"] == "audio":
            out += chunk["data"]
    if not out:
        raise RuntimeError("Ovoz olinmadi")
    return bytes(out)


_SUBS = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹", "01234567890123456789")

# ---------------------------------------------------------------- talaffuz lug'ati
# Ovozga yuboriladigan matnda so'zlar "o'qiladigan shaklga" almashtiriladi (ekrandagi yozuv o'zgarmaydi).
# Qo'shimchalar ham hisobga olinadi: mol -> mo'l, molning -> mo'lning, atomlar -> ato'mlar.
PRONUNCIATION = {
    "mol": "mo'l",
    "atom": "ato'm",
}
_SUFFIXES = ("lar", "ning", "ni", "ga", "da", "dan", "dir", "i", "si", "ini", "lari", "larni", "larning",
             "larga", "larda", "lardan", "ing", "imiz", "iga", "ida", "idan", "ning", "dek", "day", "cha")


def _load_extra():
    """Railway Variables: PRONUNCIATION="kalit=talaffuz;kalit2=talaffuz2" (lug'atni to'ldiradi/o'zgartiradi)."""
    raw = os.getenv("PRONUNCIATION", "")
    for pair in re.split(r"[;\n]+", raw):
        if "=" in pair:
            k, v = pair.split("=", 1)
            k, v = k.strip().lower(), v.strip()
            if k and v:
                PRONUNCIATION[k] = v


_load_extra()


def _case_like(src, repl):
    if src.isupper() and len(src) > 1:
        return repl.upper()
    if src[:1].isupper():
        return repl[:1].upper() + repl[1:]
    return repl


def apply_pronunciation(text):
    """So'zlarni (qo'shimchalari bilan) talaffuz shakliga almashtiradi."""
    suf = "|".join(sorted(set(_SUFFIXES), key=len, reverse=True))
    for stem, repl in PRONUNCIATION.items():
        pat = re.compile(r"(?<![\w'’ʻ‘])(" + re.escape(stem) + r")((?:" + suf + r")?)(?![\w'’ʻ‘])", re.I)
        text = pat.sub(lambda m: _case_like(m.group(1), repl) + m.group(2), text)
    return text


def speak_clean(text):
    """Ovozga mos matn: belgilar va markdown olib tashlanadi."""
    t = str(text).translate(_SUBS)
    t = t.replace("->", ", ").replace("→", ", ").replace("↑", "").replace("↓", "").replace("·", " ")
    t = t.replace("≈", " taxminan ").replace("%", " foiz ")
    t = re.sub(r"[*_`#\[\]{}<>|^~]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = speech_prep.fix_formula_case(t)    # na2co3 -> Na2CO3
    t = speech_prep.read_formulas(t)       # H2O, Fe2(SO4)3 -> so'z bilan
    t = speech_prep.numbers_to_words(t)    # 10 g, 0,2 mol -> so'z bilan
    t = re.sub(r"\s+", " ", t).strip()
    t = apply_pronunciation(t)
    return speech_prep.normalize_apostrophes(t, os.getenv("TTS_APOS", "ascii"))


# ---------------------------------------------------------------- lotin -> kirill
_LAT2CYR_SPECIAL = [
    ("o'", "ў"), ("o‘", "ў"), ("oʻ", "ў"), ("o’", "ў"), ("O'", "Ў"), ("O‘", "Ў"), ("Oʻ", "Ў"), ("O’", "Ў"),
    ("g'", "ғ"), ("g‘", "ғ"), ("gʻ", "ғ"), ("g’", "ғ"), ("G'", "Ғ"), ("G‘", "Ғ"), ("Gʻ", "Ғ"), ("G’", "Ғ"),
    ("o`", "ў"), ("o´", "ў"), ("O`", "Ў"), ("O´", "Ў"), ("g`", "ғ"), ("g´", "ғ"), ("G`", "Ғ"), ("G´", "Ғ"),
    ("sh", "ш"), ("Sh", "Ш"), ("SH", "Ш"), ("ch", "ч"), ("Ch", "Ч"), ("CH", "Ч"),
    ("yo", "ё"), ("Yo", "Ё"), ("yu", "ю"), ("Yu", "Ю"), ("ya", "я"), ("Ya", "Я"),
    ("ng", "нг"), ("Ng", "Нг"),
]
_LAT2CYR = {
    "a": "а", "b": "б", "d": "д", "e": "е", "f": "ф", "g": "г", "h": "ҳ", "i": "и", "j": "ж",
    "k": "к", "l": "л", "m": "м", "n": "н", "o": "о", "p": "п", "q": "қ", "r": "р", "s": "с",
    "t": "т", "u": "у", "v": "в", "x": "х", "y": "й", "z": "з", "c": "к", "w": "в",
}


def to_cyrillic(text):
    """O'zbek lotin yozuvini kirillga o'tkazadi (talaffuz tajribasi uchun)."""
    out, i, n = [], 0, len(text)
    while i < n:
        for lat, cyr in _LAT2CYR_SPECIAL:
            if text.startswith(lat, i):
                out.append(cyr)
                i += len(lat)
                break
        else:
            ch = text[i]
            low = ch.lower()
            if low == "e" and (i == 0 or not text[i - 1].isalpha()):
                c = "Э" if ch.isupper() else "э"              # so'z boshidagi e -> э
            elif low in _LAT2CYR:
                c = _LAT2CYR[low]
                c = c.upper() if ch.isupper() else c
            elif ch in "'’ʼʻ‘`´" and i > 0 and text[i - 1].isalpha() and i + 1 < n and text[i + 1].isalpha():
                c = "ъ"                                       # tutuq belgisi
            else:
                c = ch
            out.append(c)
            i += 1
    return "".join(out)


_OG_RE = re.compile(r"([oOgG])['’‘ʻʼ`´]")


def respell_og(text, o_rep, g_rep):
    """o' va g' ni yaqin tovushlar bilan almashtiradi (dvigatel bu harflarni bilmasa)."""
    def rep(m):
        base = m.group(1)
        r = o_rep if base in "oO" else g_rep
        if not r:
            return m.group(0)
        return r.upper() if base.isupper() and len(r) == 1 else (r[:1].upper() + r[1:] if base.isupper() else r)
    return _OG_RE.sub(rep, text)


def to_mp3(data):
    """Istalgan audio baytlarini mp3 ga o'tkazadi (Telegram uchun)."""
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "mp3", "-q:a", "4", "pipe:1"],
                       input=data, capture_output=True)
    if p.returncode != 0 or not p.stdout:
        raise RuntimeError("Audioni mp3 ga o'tkazib bo'lmadi")
    return p.stdout


# ---------------------------------------------------------------- Aisha AI (o'zbek kompaniyasi)
AISHA_BASE = os.getenv("AISHA_BASE", "https://back.aisha.group")
AISHA_MODEL = os.getenv("AISHA_VOICE", "Airport UZ V2")  # ovoz nomi (space.aisha.group dan ayol ovozini tanlang)


def _find_audio_url(obj):
    """Javob ichidan audio manzilini qidiradi (hujjatdagi aniq maydon nomi noma'lum)."""
    if isinstance(obj, str):
        if re.search(r"\.(wav|mp3|ogg|m4a)(\?|$)", obj, re.I) or obj.startswith(("http://", "https://", "/media")):
            return obj
        return None
    if isinstance(obj, dict):
        for k, v in obj.items():
            if any(x in k.lower() for x in ("audio", "url", "path", "file")):
                u = _find_audio_url(v)
                if u:
                    return u
        for v in obj.values():
            u = _find_audio_url(v)
            if u:
                return u
    if isinstance(obj, list):
        for v in obj:
            u = _find_audio_url(v)
            if u:
                return u
    return None


VOICELAB_BASE = os.getenv("VOICELAB_BASE", "https://api.voicelab.uz")
_VL_VOICES = {}


def _vl_headers():
    key = (os.getenv("VOICELAB_API_KEY") or os.environ["AISHA_API_KEY"]).strip()
    return {"Authorization": f"Bearer {key}"}


def _vl_check(r, what):
    if r.status_code in (401, 403):
        raise RuntimeError(f"VoiceLab: API kalit noto'g'ri yoki ruxsat yo'q ({what}, HTTP {r.status_code}: {r.text[:160]})")
    if r.status_code == 402:
        raise RuntimeError("VoiceLab: hisobda mablag' yetarli emas")
    if r.status_code >= 400:
        raise RuntimeError(f"VoiceLab {what}: HTTP {r.status_code}: {r.text[:200]}")


def _vl_voice_id(c, name, lang="uz"):
    """Ovoz nomini ('Airport UZ V2') VoiceLab ovoz ID siga ('voice_...') aylantiradi."""
    name = (name or "").strip()
    if name.startswith("voice_"):
        return name
    key = (name.lower(), lang)
    if key in _VL_VOICES:
        return _VL_VOICES[key]
    norm = lambda x: re.sub(r"[^a-z0-9]+", "", str(x).lower())
    page, found, names = 1, None, []
    while page < 20:
        r = c.get(f"{VOICELAB_BASE}/v1/voices", headers=_vl_headers(),
                  params={"language": lang, "page_size": 100, "page": page})
        _vl_check(r, "ovozlar ro'yxati")
        body = r.json()
        for v in body.get("data", []):
            names.append(v.get("display_name") or v.get("name"))
            if norm(v.get("display_name") or v.get("name")) == norm(name) or v.get("id") == name:
                found = v["id"]
        if found or not (body.get("pagination") or {}).get("has_next"):
            break
        page = (body["pagination"].get("next_page") or page + 1)
    if not found:
        raise RuntimeError(f"VoiceLab: '{name}' nomli ovoz topilmadi. Mavjudlari: " + ", ".join(map(str, names[:15])))
    _VL_VOICES[key] = found
    return found


def vl_list_voices(lang="uz"):
    """VoiceLab ovozlari: [(nom, id)]"""
    import httpx
    out, page = [], 1
    with httpx.Client(timeout=40) as c:
        while page < 10:
            r = c.get(f"{VOICELAB_BASE}/v1/voices", headers=_vl_headers(), params={"language": lang, "page_size": 100, "page": page})
            _vl_check(r, "ovozlar ro'yxati")
            b = r.json()
            out += [(v.get("display_name") or v.get("name"), v["id"]) for v in b.get("data", [])]
            if not (b.get("pagination") or {}).get("has_next"):
                break
            page += 1
    return out


def synth_aisha(text, model=None, mood="Neutral", speed="1.0", timeout=120):
    """VoiceLab (voicelab.uz) API: matn -> WAV. Nom 'aisha' eski; endi api.voicelab.uz ishlatiladi."""
    import httpx

    lang = os.getenv("VOICELAB_LANG", "uz")
    with httpx.Client(timeout=timeout, follow_redirects=True) as c:
        vid = _vl_voice_id(c, model or AISHA_MODEL, lang)
        body = {"text": text, "language": lang, "voice_id": vid, "speed": float(speed)}
        mid = os.getenv("VOICELAB_MODEL")
        if mid:
            body["model_id"] = mid
        r = c.post(f"{VOICELAB_BASE}/v1/tts", headers={**_vl_headers(), "Idempotency-Key": str(uuid.uuid4())}, json=body)
        _vl_check(r, "TTS")
        if r.status_code == 200 and r.content:
            return r.content
        job = r.json()
        deadline = time.time() + timeout
        delay = float(r.headers.get("Retry-After", 1))
        while time.time() < deadline:
            time.sleep(delay)
            pj = c.get(f"{VOICELAB_BASE}{job['status_url']}", headers=_vl_headers())
            _vl_check(pj, "holat")
            job = pj.json()
            st = job.get("status")
            if st == "failed":
                raise RuntimeError("VoiceLab: ovoz yaratish muvaffaqiyatsiz: " + str(job.get("error"))[:200])
            if st == "completed":
                a = c.get(job["audio_url"])
                a.raise_for_status()
                return a.content
            delay = min(delay * 1.5, 4)
        raise RuntimeError("VoiceLab: ovoz kutish vaqti tugadi")


# ---------------------------------------------------------------- ElevenLabs
ELEVEN_BASE = os.getenv("ELEVEN_BASE", "https://api.elevenlabs.io")
ELEVEN_MODEL = os.getenv("ELEVEN_MODEL", "eleven_v3")  # o'zbek tilini qo'llaydigan model (hujjatdan tekshiring)


def synth_eleven(text, voice_id=None, model=None, timeout=90):
    import httpx

    key = os.environ["ELEVENLABS_API_KEY"].strip()
    vid = (voice_id or os.environ.get("ELEVEN_VOICE_ID", "")).strip()
    if not vid:
        raise RuntimeError("ElevenLabs: ELEVEN_VOICE_ID kiritilmagan (ovoz kutubxonasidan ID oling)")
    r = httpx.post(f"{ELEVEN_BASE}/v1/text-to-speech/{vid}", timeout=timeout,
                   headers={"xi-api-key": key, "Accept": "audio/mpeg"},
                   json={"text": text, "model_id": model or ELEVEN_MODEL,
                         "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}})
    if r.status_code in (401, 403):
        raise RuntimeError("ElevenLabs: API kalit noto'g'ri yoki bu ovozga/modelga ruxsat yo'q (tarifni tekshiring): " + r.text[:150])
    if r.status_code == 402:
        raise RuntimeError("ElevenLabs: pullik tarif kerak yoki limit tugagan")
    if r.status_code >= 400:
        raise RuntimeError(f"ElevenLabs xato {r.status_code}: {r.text[:200]}")
    if not r.content:
        raise RuntimeError("ElevenLabs: bo'sh audio")
    return r.content


# ---------------------------------------------------------------- Muxlisa AI (service.muxlisa.uz)
MUXLISA_URL = os.getenv("MUXLISA_URL", "https://service.muxlisa.uz/api/v2/tts")


def _muxlisa_headers(key):
    """Avtorizatsiya sarlavhasi hujjatda ko'rinmagani uchun bir nechta usulni sinaydi."""
    custom = os.getenv("MUXLISA_AUTH_HEADER", "").strip()
    if custom:
        prefix = os.getenv("MUXLISA_AUTH_PREFIX", "")
        return [{custom: prefix + key}]
    return [{"x-api-key": key}, {"Authorization": "Bearer " + key}, {"Authorization": key}]


def _speaker_value(speaker=None):
    """Muxlisa so'zlovchisi raqam: 0 yoki 1 (qaysi biri qaysi ovoz ekanini eshitib aniqlang)."""
    v = speaker if speaker is not None else os.getenv("MUXLISA_SPEAKER", "1")
    try:
        return int(v)
    except (TypeError, ValueError):
        return 1


def synth_muxlisa(text, speaker=None, timeout=90):
    import base64
    import json as _json

    import httpx

    key = os.environ["MUXLISA_API_KEY"].strip()
    body = {os.getenv("MUXLISA_TEXT_FIELD", "text"): text,
            os.getenv("MUXLISA_SPEAKER_FIELD", "speaker"): _speaker_value(speaker)}
    extra = os.getenv("MUXLISA_EXTRA", "").strip()
    if extra:
        body.update(_json.loads(extra))
    if len(text) > 7500:
        raise RuntimeError("Muxlisa: matn juda uzun (8000 belgigacha)")
    last = None
    with httpx.Client(timeout=timeout, follow_redirects=True) as c:
        for h in _muxlisa_headers(key):
            r = c.post(MUXLISA_URL, headers={**h, "Content-Type": "application/json"}, json=body)
            low = r.text.lower()
            if r.status_code in (401, 403) or (r.status_code == 400 and ("api-key" in low or "api key" in low or "header" in low)):
                last = r
                continue
            break
        else:
            raise RuntimeError(f"Muxlisa: kalit qabul qilinmadi ({last.status_code}): {last.text[:150]}")
        if r.status_code == 402:
            raise RuntimeError("Muxlisa: balans yetarli emas")
        if r.status_code >= 400:
            raise RuntimeError(f"Muxlisa xato {r.status_code}: {r.text[:250]}")
        ct = r.headers.get("content-type", "")
        if ct.startswith("audio") or r.content[:4] == b"RIFF" or "octet-stream" in ct:
            return r.content
        try:
            j = r.json()
        except Exception:  # noqa: BLE001
            raise RuntimeError("Muxlisa: kutilmagan javob: " + r.text[:200])
        if isinstance(j, dict):
            for k in ("audio", "audio_base64", "data", "wav"):
                if isinstance(j.get(k), str) and len(j[k]) > 200:
                    return base64.b64decode(j[k])
        url = _find_audio_url(j)
        if url:
            if url.startswith("/"):
                url = MUXLISA_URL.split("/api/")[0] + url
            a = c.get(url)
            a.raise_for_status()
            return a.content
        raise RuntimeError("Muxlisa: javobda audio topilmadi: " + str(j)[:200])


# ---------------------------------------------------------------- NeuronAI (neuronai.uz)
NEURON_URL = os.getenv("NEURON_URL", "https://my.neuronai.uz/api/v1/tts/synthesize")


def synth_neuron(text, voice_id=None, timeout=90):
    """POST /api/v1/tts/synthesize, Authorization: Bearer <kalit>, JSON {text, voice_id, language}; javob: WAV."""
    import base64
    import json as _json

    import httpx

    key = os.environ["NEURON_API_KEY"].strip()
    body = {"text": text,
            "voice_id": voice_id or os.getenv("NEURON_VOICE", "kamron"),
            "language": os.getenv("NEURON_LANG", "uz")}
    extra = os.getenv("NEURON_EXTRA", "").strip()
    if extra:
        body.update(_json.loads(extra))
    with httpx.Client(timeout=timeout, follow_redirects=True) as c:
        r = c.post(NEURON_URL, headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"}, json=body)
        if r.status_code == 429:
            time.sleep(min(int(r.headers.get("Retry-After", "2") or 2), 10))
            r = c.post(NEURON_URL, headers={"Authorization": "Bearer " + key}, json=body)
        if r.status_code in (401, 403):
            raise RuntimeError("NeuronAI: API kalit noto'g'ri yoki ruxsat yo'q: " + r.text[:150])
        if r.status_code == 402:
            raise RuntimeError("NeuronAI: hisobda mablag' (kredit) yetarli emas")
        if r.status_code >= 400:
            raise RuntimeError(f"NeuronAI xato {r.status_code}: {r.text[:250]}")
        ct = r.headers.get("content-type", "")
        if ct.startswith("audio") or r.content[:4] == b"RIFF" or "octet-stream" in ct:
            return r.content
        try:
            j = r.json()
        except Exception:  # noqa: BLE001
            raise RuntimeError("NeuronAI: kutilmagan javob: " + r.text[:200])
        if isinstance(j, dict):
            for k in ("audio", "audio_base64", "data", "wav"):
                if isinstance(j.get(k), str) and len(j[k]) > 200:
                    return base64.b64decode(j[k])
        url = _find_audio_url(j)
        if url:
            if url.startswith("/"):
                url = "https://my.neuronai.uz" + url
            a = c.get(url, headers={"Authorization": "Bearer " + key})
            a.raise_for_status()
            return a.content
        raise RuntimeError("NeuronAI: javobda audio topilmadi: " + str(j)[:200])


_CACHE = {}
RATE = lambda: os.getenv("TTS_RATE", "-8%")      # sekinroq o'qish aniqroq talaffuz beradi
PITCH = lambda: os.getenv("TTS_PITCH", "+0Hz")
PAUSE_MS = lambda: int(os.getenv("TTS_PAUSE_MS", "280"))


def synth_sync(text, voice="madina", rate=None, script=None):
    """Kesh bilan: bir xil gap (masalan, yakuniy rahmat) qayta pulga yaratilmaydi."""
    key = (voice, text.strip(), script, rate)
    if key not in _CACHE:
        if len(_CACHE) > 200:
            _CACHE.clear()
        _CACHE[key] = _synth_sync(text, voice, rate, script)
    return _CACHE[key]


async def _edge_sentences(sentences, voice, rate, script):
    return [await synth(s, voice, rate, PITCH(), script) for s in sentences]


def _synth_sync(text, voice="madina", rate=None, script=None):
    """Oddiy (async bo'lmagan) oqimdan chaqirish uchun (video render oqimi)."""
    if voice == "aisha":
        return synth_aisha(speak_clean(text))
    if voice == "eleven":
        return synth_eleven(speak_clean(text))
    if voice == "muxlisa":
        return synth_muxlisa(speak_clean(text))
    if voice == "neuron":
        return synth_neuron(speak_clean(text))
    clean = speak_clean(text)
    if (os.getenv("TTS_O") or os.getenv("TTS_G")) and not (script or os.getenv("TTS_SCRIPT", "latin")).lower().startswith("cyr"):
        clean = respell_og(clean, os.getenv("TTS_O", ""), os.getenv("TTS_G", ""))
    sentences = speech_prep.split_sentences(clean) if os.getenv("TTS_SPLIT", "1") == "1" else [clean]
    chunks = asyncio.run(_edge_sentences(sentences, voice, rate or RATE(), script))
    return chunks[0] if len(chunks) == 1 else speech_prep.join_audio(chunks, PAUSE_MS())
