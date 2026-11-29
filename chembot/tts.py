"""Ovoz namunalari (TTS). Microsoft neyron ovozlari (edge-tts)."""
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
