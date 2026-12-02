"""Masala matni/rasmi -> Claude API -> yechim JSON."""
import base64
import json
import os
import re

import anthropic

MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")

HEAD = """Sen tajribali kimyo va biologiya o'qituvchisan. Foydalanuvchi kimyo yoki biologiya bo'yicha masala
yoki nazariy mavzu yuboradi. Avval fanni aniqla ("subject": "kimyo" yoki "biologiya").
Hech narsa so'ramasdan, darhol bajar va FAQAT bitta JSON obyekt qaytar (markdown, izoh, ``` belgilarisiz).

Til: o'zbek (lotin). Kimyoda formulalarda Unicode indekslarni ishlat: H₂O, Cu(NO₃)₂, Fe²⁺, SO₂↑, →.
Biologiyada (genetika masalalari, hujayra, ekologiya va h.k.) sahna "none" bo'lsin, kimyoviy sahnalarni ishlatma.
"""

PROBLEM_RULES = """MASALA (hisoblash talab qilinadi) bo'lsa: "mode": "problem".
Masalani to'liq va to'g'ri yech, hisob-kitoblarni ikki marta tekshir. 3-7 ta qadam ("1-QADAM", ...),
"problem_text" ga masala matnini yoz, "answers" ga yakuniy javoblarni yoz.

KO'RINISH: yechim kitob konspekti shaklida chiqadi: "steps" = qadamlar, "title" = qadam nomi (2-4 so'z), "lines" =
1-4 qisqa qator ("note": nima uchun, "equation": hisob, "result": qadam natijasi). "diagram"/"flow"/"scene" ni
ishlatma. "problem_text" ni bo'sh qoldir (masala sharti videoda ko'rsatilmaydi). Javobni "answers" ga yoz.

USLUB: QIYIN MASALANI OSON USULDA YECH (olimpiada va abituriyent o'qituvchisi usuli).
Tenglama tuzib, noma'lumlar kiritib uzoq hisoblashdan qoch. Avval eng QISQA yo'lni qidir:
1. QULAY MASSA TANLASH: massa ulushi a/b berilsa, eritma (yoki aralashma) massasini b gramm deb ol,
   shunda komponent a gramm bo'ladi (masalan, 31/74 -> eritma 74 g, nitrat 31 g). Massa/hajm berilmasa ham
   shunday qulay son tanla, natija nisbatga bog'liq bo'lsa.
2. SODDA MUNOSABATLAR: "teng massa" bo'lsa yarmini ol; qolgan massa = umumiy - ma'lum qism.
3. EKVIVALENTLAR QONUNI: metall va anion (yoki kislota/asos) massalarini ekvivalent massalar bilan bog'la:
   m(1)/E(1) = m(2)/E(2). E = molyar massa / valentlik (zaryad). Noma'lum metall uchun E ni topib, so'ng
   A = E * valentlik bilan metallni aniqla (masalan E=12 -> Mg, chunki 24/2).
4. PROPORSIYA va NISBAT, mol nisbati, massa balansi, o'rtacha molyar massa, "xoch" (diagonal) usuli.
5. Hisob ketma-ketligi aniq zanjir bo'lsa (g -> mol -> mol -> g, massa -> ekvivalent -> metall, ...), uni "flow"
   maydonida ber (3-4 quti, o'q ustida amal): bu qadamni tushunarli qiladi.
BATAFSIL tushuntir: odatda 5-7 qadam, har qadamda nima uchun shunday qilinayotganini 1-2 qisqa izoh bilan ayt
   (qoida yoki sabab), keyin hisobni yoz. Oxirida albatta TEKSHIRUV qadami va alohida javob bo'lsin.
6. Oxirida javobni tez tekshir.
Misol (qisqa yo'l): "Metall nitrati tuzi o'z massasiga teng suvda eritilganda NO3- massa ulushi 31/74. Tuz?"
-> eritma 74 g => NO3- 31 g; tuz va suv 37 g dan; metall 37-31=6 g; NO3- 31 g = 0,5 ekv, metall ham 0,5 ekv
=> E(Me)=12 => Mg. Tuz Mg(NO3)2.
"""

THEORY_RULES = """NAZARIYA (mavzu, tushuncha, qoida tushuntirilishi so'ralsa, masalan "Mol nima", "Alkanlar",
"Oksidlanish-qaytarilish") bo'lsa: "mode": "theory".
Mavzuni o'quvchiga KONSPEKT (kitob sahifasi) shaklida tushuntir. "steps" = bo'limlar, har birining "title" i
qisqa sarlavha (masalan "Ta'rif", "Asosiy xossalari", "Misollar", "Qo'llanilishi"); "label" kerak emas.
Tuzilma: 1) Ta'rif (1 ta "note" qator), 2) Asosiy xossalari/tushunchalar (har biri "item"), 3) Formula yoki
qonun bo'lsa ("equation", muhim qoida "result"), 4) Misollar ("item"), oxirgi bo'lim "Xulosa" (1 ta "box" qator).
Jami 4-6 bo'lim. Qatorlar uslubi:
- "item": "Atama — izoh" (atama va izoh ' — ' bilan ajratilgan, atama 1-3 so'z, izoh qisqa, <= 60 belgi).
- "note": oddiy tushuntiruvchi gap (<= 90 belgi). "equation": formula/tenglama. "result": eng muhim qoida.
- "box": faqat oxirgi "Xulosa" bo'limida, 1 ta to'liq xulosa gap.
Har bo'limda 2-6 qator. Kimyoviy formulalarni Unicode indeks bilan yoz (H₂SO₄).
"diagram"/"flow"/"scene" ni ishlatma. "problem_text" bo'sh, "answers" va "rules" bo'sh ro'yxat.

AGAR foydalanuvchi o'zining nazariy MATNINI yuborgan bo'lsa (uzun matn): videoni aynan SHU MATN asosida tuz.
Matndagi ta'rif, qoida, formula, misol va raqamlarni saqla, o'zingdan ziddiyatli yoki yangi ma'lumot qo'shma.
Matnni mantiqiy bo'limlarga bo'l (matn uzunligiga qarab 5-12 bo'lim), ortiqcha takrorni qisqartir,
murakkab gaplarni qisqa, tushunarli qatorlarga aylantir. Matn tartibini imkon qadar saqla.
"""

SCHEMA = """JSON sxemasi:
{
 "mode": "problem | theory",
 "subject": "kimyo | biologiya",
 "title": "mavzu (2-5 so'z)",
 "problem_text": "masala matni (rasm bo'lsa, undan ko'chirib yoz)",
 "steps": [               // masala: 3-7 qadam; nazariya: 5-8 bo'lim
  {
   "label": "1-QADAM yoki 1-QISM",
   "title": "sarlavha (2-5 so'z)",
   "scene": "test_tube | beaker | electrolysis | none",
   "scene_params": {      // ixtiyoriy
     "caption": "qisqa izoh",
     "color": "blue|green|colorless|yellow|brown|red|orange|pink|purple",
     "gas": "SO₂",
     "gas_color": "#D9926B",
     "bubbles": true, "precipitate": "#CD6E3C", "solid": "#C85030",
     "heat": true, "progress": 0.6, "progress_label": "0,9 / 3 mol e"
   },
   "lines": [             // 2-5 qator, har biri qisqa (<= 45-50 belgi)
     {"text": "...", "style": "item | equation | note | result | badge | box"}
   ],
   "flow": [              // IXTIYORIY: hisob zanjiri chizmasi (qorong'i tema), 3-4 quti
     {"text": "31 g NO₃⁻", "op": "÷ 62 g/ekv"}, {"text": "0,5 ekv", "op": "× valentlik"}, {"text": "A = 24"}
   ],                     // op = shu qutidan keyingi o'q ustidagi amal (oxirgi qutida op bo'lmaydi)
   "narration": "shu qadamni ustoz ovozi bilan tushuntiruvchi og'zaki matn"
  }
 ],
 "rules": ["esda saqlash kerak bo'lgan 3-5 ta qoida/xulosa"],
 "rules_narration": "qoidalarni og'zaki aytib berish (1-3 gap)",
 "answers": [{"label": "so'ralgan kattalik", "value": "qiymat birligi bilan"}],
 "answers_narration": "javoblarni og'zaki aytib berish (1-2 gap)"
}

OG'ZAKI MATN ("narration", "rules_narration", "answers_narration") qoidalari:
- Haqiqiy ustoz sinfda tushuntirgandek, samimiy va tushunarli o'zbek tilida gapir ("Keling, ko'ramiz...", "Demak,...").
- Har qadam uchun 25-60 so'z. Ekrandagi qatorlarni so'zma-so'z takrorlama, mantiqini tushuntir.
- Ovoz o'qiydi, shuning uchun BELGILAR YOZMA: formulalarni so'z bilan yoz ("kalsiy karbonat", "es o ikki",
  "sulfat kislota"), strelka va indekslar o'rniga so'z ishlat ("hosil bo'ladi", "plyus", "teng").
- Raqamlarni so'z bilan yoz ("nol butun ikki mol", "yuz oltmish gramm", "olti nuqta nol ikki karra o'n yigirma uchinchi daraja").
- Birliklarni to'liq yoz ("gramm", "litr", "mol", "foiz").

Uslublar: item = "Atama — izoh" (nazariya), equation = reaksiya/formula (qalin), note = oddiy izoh, result = muhim natija (to'q sariq),
badge = ko'k yorliq (qisqa), box = to'q ko'k quti (ta'rif/xulosa).
Sahna: qizdirish -> test_tube; eritma/gaz/cho'kma -> beaker; elektroliz -> electrolysis; boshqasi -> none.
"""


SHORT_NOTE = """
QISQA REJIM: har bir "narration" 12-25 so'z bo'lsin (juda qisqa va aniq), "rules_narration" va "answers_narration" ni
bo'sh qoldir. Faqat eng muhim fikrni ayt, ortiqcha kirish so'zlarisiz.
"""


def _system(mode):
    base = _system_base(mode)
    return base + (SHORT_NOTE if os.getenv("NARRATION", "normal").lower() == "short" else "")


def _system_base(mode):
    if mode == "problem":
        return HEAD + PROBLEM_RULES + SCHEMA
    if mode == "theory":
        return HEAD + THEORY_RULES + SCHEMA
    return (HEAD + "Avval so'rov turini aniqla va mos qoidaga amal qil.\n\n"
            + PROBLEM_RULES + "\n" + THEORY_RULES + "\n" + SCHEMA)


def _extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < 0:
        raise ValueError("JSON topilmadi")
    return json.loads(text[a:b + 1])


def _validate(d):
    if not isinstance(d, dict) or not d.get("steps"):
        raise ValueError("steps yo'q")
    for st in d["steps"]:
        if not isinstance(st.get("lines"), list) or not st["lines"]:
            raise ValueError("qadamda lines yo'q")
    return d


def solve(problem_text="", image_bytes=None, mode="auto", subject=None, image_mime="image/jpeg"):
    """Sinxron chaqiruv (botda asyncio.to_thread orqali ishlatiladi)."""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"].strip())
    content = []
    if image_bytes:
        content.append({"type": "image", "source": {
            "type": "base64", "media_type": image_mime,
            "data": base64.b64encode(image_bytes).decode()}})
    if mode == "theory" and problem_text:
        if len(problem_text) > 250:
            problem_text = ("Quyidagi nazariy matn asosida video-dars tayyorla (matndan chetga chiqma):\n\n"
                            + problem_text)
        else:
            problem_text = "Nazariy mavzu (video-dars): " + problem_text
    if subject:
        problem_text = f"Fan: {subject}.\n" + problem_text
    content.append({"type": "text", "text": problem_text or "Rasmdagi masalani yech."})
    last = None
    total_in = total_out = 0
    for _ in range(2):
        msg = client.messages.create(
            model=MODEL, max_tokens=8000, system=_system(mode),
            messages=[{"role": "user", "content": content}])
        raw = "".join(b.text for b in msg.content if b.type == "text")
        total_in += msg.usage.input_tokens
        total_out += msg.usage.output_tokens
        try:
            data = _validate(_extract_json(raw))
            data["mode"] = mode if mode in ("problem", "theory") else (data.get("mode") if data.get("mode") in ("problem", "theory") else "problem")
            subj = subject or str(data.get("subject", "")).lower()
            data["subject"] = "biologiya" if "bio" in subj else "kimyo"
            data["_usage"] = {"input": total_in, "output": total_out}
            return data
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"Yechimni o'qib bo'lmadi: {last}")
