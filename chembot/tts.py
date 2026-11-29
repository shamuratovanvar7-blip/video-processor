"""Ovoz namunalari (TTS). Microsoft neyron ovozlari (edge-tts)."""
import asyncio
import re

import edge_tts

VOICES = {
    "madina": "uz-UZ-MadinaNeural",  # ayol ovozi
    "sardor": "uz-UZ-SardorNeural",  # erkak ovozi
}

SAMPLE = ("Assalomu alaykum! Bugun biz mol tushunchasini o'rganamiz. "
          "Mol, modda miqdorining birligi. Bir mol modda olti nuqta nol ikki karra "
          "o'n yigirma uchinchi darajali zarrachani o'z ichiga oladi.")


async def synth(text, voice="madina", rate="-5%", pitch="+0Hz"):
    """Matnni MP3 bayt ko'rinishida qaytaradi."""
    name = VOICES.get(voice, voice)
    out = bytearray()
    async for chunk in edge_tts.Communicate(text, name, rate=rate, pitch=pitch).stream():
        if chunk["type"] == "audio":
            out += chunk["data"]
    if not out:
        raise RuntimeError("Ovoz olinmadi")
    return bytes(out)


_SUBS = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹", "01234567890123456789")


def speak_clean(text):
    """Ovozga mos matn: belgilar va markdown olib tashlanadi."""
    t = str(text).translate(_SUBS)
    t = t.replace("→", ", ").replace("↑", "").replace("↓", "").replace("·", " ")
    t = t.replace("≈", " taxminan ").replace("%", " foiz ")
    t = re.sub(r"[*_`#\[\]{}<>|^~]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def synth_sync(text, voice="madina", rate="-5%"):
    """Oddiy (async bo'lmagan) oqimdan chaqirish uchun (video render oqimi)."""
    return asyncio.run(synth(speak_clean(text), voice, rate))
