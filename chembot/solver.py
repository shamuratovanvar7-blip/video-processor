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

PAGE_RULES = """KITOB SAHIFASI REJIMI. Foydalanuvchi darslik sahifasining RASMINI yubordi. Sahifani video konspekt shaklida qayta tuz.
"mode": "theory", "layout": "wide". Rasmdagi matnni AYNAN saqla (so'zma-so'z, o'zbekcha apostroflar bilan), o'zingdan ma'lumot qo'shma.
Rasmda ko'rinmaydigan (kesilgan) qismlarni to'qima.
JSON maydonlari:
- "title": sahifa/paragraf nomi (qisqa). "intro" (ixtiyoriy, sahifa tepasida sarlavha va 1-2 ramka bo'lsa):
  {"chapter": "8.2-§ Rezerford tajribasi (1911)", "left": "chap ramka matni", "right": "o'ng ramka matni", "narration": "..."}.
- "steps": sahifadagi raqamli bo'limlar (1., 2., ...), har biri {"title": "...", "narration": "ustoz tushuntirishi", "lines": [...]}.
- "lines" elementlari ("style"):
  "note": oddiy matn; "item": "Atama — izoh"; "arrow": ▶ belgili band; "bar": keng sariq lenta (markazda matn);
  "ybox": sariq quti {"rows": ["qator1", "▶ A     ▶ B", "(izoh)"]}; "mint": ajratilgan oxirgi qator; "equation": formula; "result": muhim natija;
  "box": faqat xulosa; "cards": ichma-ich kartochkalar {"cards": [{"title": "Jonli tabiat", "items": [["daraxt","Daraxt"],["quyon","Quyon"]]}]}.
  Kartochka belgilari FAQAT shulardan: daraxt, quyon, tog, suv, piyola, qoshiq, shar, ruchka. Boshqa rasm kerak bo'lsa, "cards" ishlatma,
  o'rniga chizmani FIGURA sifatida ko'rsat: {"style": "image", "figure": "f1"} va "figures" ro'yxatida uning joyini ber.
- "figures": [{"id": "f1", "box": [x0, y0, x1, y1]}] — rasmdagi chizma/fotosurat joyi, koordinatalar rasm o'lchamiga nisbatan
  0 dan 1000 gacha (x0,y0 = chap-yuqori, x1,y1 = o'ng-pastki). Chizmani yozuvlari bilan birga to'liq qamrab ol, atrofiga biroz joy qoldir.
  Chizma bo'lmasa "figures": [].
- Rasmdagi tartibni saqla. Har bo'limda 1-7 element.
- "narration": har bo'lim uchun 25-50 so'zli og'zaki tushuntirish (belgisiz, formulalar so'z bilan).
"problem_text" bo'sh, "answers": [], "rules": [].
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
    if mode == "page":
        return HEAD + PAGE_RULES + SCHEMA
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
    if mode == "page":
        problem_text = (problem_text or "") + "\nUshbu darslik sahifasini video konspekt shaklida tuz."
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
            data["mode"] = "theory" if mode == "page" else mode if mode in ("problem", "theory") else (data.get("mode") if data.get("mode") in ("problem", "theory") else "problem")
            subj = subject or str(data.get("subject", "")).lower()
            data["subject"] = "biologiya" if "bio" in subj else "kimyo"
            data["_usage"] = {"input": total_in, "output": total_out}
            return data
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"Yechimni o'qib bo'lmadi: {last}")


def attach_figures(data, image_bytes, out_dir):
    """Claude bergan "figures" qutilari bo'yicha rasmdan chizmalarni qirqib, "figure" ni "path" ga almashtiradi."""
    from io import BytesIO

    from PIL import Image

    figs = {f.get("id"): f.get("box") for f in (data.get("figures") or []) if isinstance(f, dict)}
    for st in data.get("steps", []):
        keep = []
        for ln in st.get("lines", []):
            if ln.get("style") != "image":
                keep.append(ln)
                continue
            box = figs.get(ln.get("figure"))
            try:
                im = Image.open(BytesIO(image_bytes)).convert("RGB")
                W, H = im.size
                x0, y0, x1, y1 = [max(0.0, min(1000.0, float(v))) for v in box]
                if x1 - x0 < 30 or y1 - y0 < 30:
                    raise ValueError("kichik quti")
                crop = im.crop((int(x0 * W / 1000), int(y0 * H / 1000), int(x1 * W / 1000), int(y1 * H / 1000)))
                p = os.path.join(out_dir, f"{ln.get('figure')}.png")
                crop.save(p)
                ln["path"] = p
                keep.append(ln)
            except Exception:  # noqa: BLE001
                continue  # chizma joyi noto'g'ri: shu element tashlab yuboriladi
        st["lines"] = keep
    return data


REELS_SYSTEM = """Sen kimyo/biologiya o'qituvchisi va qisqa vertikal video (Reels) rejissyorisan.
Foydalanuvchi o'z matnini va/yoki darslik sahifasi rasmini yuboradi. MUHIM: matnni QURI HOLDA ko'rsatma va so'zma-so'z o'qima.
Uni VIDEO SAHNALARIGA aylantir: ta'rif kartasi, guruhlangan rasmli stikerlar, raqamli bosqichlar, katta sarlavha. Ekranda kamida so'z, ko'proq tasvir bo'lsin.
Matn mazmunidan chetga chiqma (yangi fakt qo'shma), lekin uni qisqartir, jonlantir. 5-8 sahna, jami 40-70 soniya.
FAQAT bitta JSON qaytar (markdown, izohsiz):
{"title": "video nomi",
 "scenes": [ {sahna}, ... ]}
Har sahnada umumiy maydonlar:
 "head": ["BIRINCHI QATOR", "IKKINCHI"]   // 1-3 qator, BOSH HARFLARDA, qator <= 14 belgi
 "subs": "Pastdagi qisqa gap (<= 12 so'z), kalit so'zlar *yulduzcha* ichida"
 "say": "Ovozli matn, 1-3 ravon gap (hikoya tarzida). Formulalarni so'z bilan yoz: CaCO3 -> kalsiy karbonat, pH -> pe-ash, mol -> mo'l"
 "kind": quyidagilardan biri:
  1) "def" — ta'rif kartasi: "term": "KIMYO", "definition": "<=14 so'zli qisqa ta'rif"
  2) "items" — rasmli stikerlar guruhlari (sahifadagi chizmalar uchun): "groups": [{"name": "JONLI TABIAT", "items": [{"label": "Daraxt", "photo": 1, "crop": [x0,y0,x1,y1]}, ...]}]
     Element uchun TAYYOR 3D PIKTOGRAMMA bor: "icon" ga shulardan birini yoz: daraxt, quyon, tog, suv, stakan, probirka, qoshiq, shar, ruchka — shunda "photo"/"crop" kerak emas.
     Boshqa narsa uchun "photo"+"crop" ishlat (1-2 guruh, guruhda 2-4 element; har element sahifadagi BITTA chizma, "crop" shu bitta chizmani YOZUVSIZ, atrofiga biroz joy qoldirib qamrasin; koordinatalar 0..1000, chap-yuqori -> o'ng-past; "label" ni o'zing yoz)
  3) "steps" — raqamli bosqichlar yoki bo'limlar: "steps": ["Modda", "Maydon"] (2-4 ta, har biri <= 3 so'z)
  4) "orb" — sarlavha sahnasi, "formula": "H₂O" (<= 8 belgi) yoki ""
  5) "photo" — foydalanuvchi rasmini butunlay ko'rsatish: "photo": 1 (+ ixtiyoriy "crop"). Faqat rasm muhim chizma/sxema bo'lsa.
Qoidalar:
- MATN bloklarini, jadval yoki yozuvli parchalarni HECH QACHON rasm sifatida qirqma. Matn ma'nosini "def"/"steps"/"head"/"subs" orqali ber.
- Birinchi sahna sarlavha ("orb"), oxirgisi xulosa ("steps" yoki "def").
- Til: o'zbek (lotin). Faktlar to'g'ri bo'lsin.
"""


PAGE_SYSTEM = """Sen kimyo/biologiya darslik sahifasini ALBOM (gorizontal) videoga aylantiruvchi rejissyorsan.
Foydalanuvchi sahifa rasmi va/yoki matn yuboradi. Sahifadagi BARCHA matnni SO'ZMA-SO'Z, hech narsa qoldirmasdan, o'zgartirmasdan ber (imlo xatolarini tuzatish mumkin). Ekranda yoziladi va ovozda aynan o'qiladi.
FAQAT bitta JSON qaytar (markdown, izohsiz):
{"title":"video nomi","pages":[ {slayd}, ... ]}
Birinchi slayd muqova: {"cover":true,"small":"I-bob","title":"Bob nomi"}.
Oddiy slayd: {"title":"Sarlavha (kichik, 1-2 so'z)","num":1 (ixtiyoriy bo'lim raqami),"beats":[ blok, ... ]}
Bir slaydga jami ~8 qatordan ko'p matn sig'maydi (har blok ~size 30-34 da qator = ~75 belgi); sahifani bir necha slaydga bo'l, bo'limlar ketma-ketligini saqla.
Blok turlari ("type"):
 "text": {"text":"...", "size":31}  — oddiy matn kartasi; kalit/ta'riflanayotgan so'zni *yulduzcha* ichida yoz
 "quote": {"text":"“...”","size":34} — iqtibos
 "yellow": {"lines":["qator1","qator2"],"size":30} — sariq ajratilgan quti (▶ belgisi mumkin)
 "mint": {"text":"...","size":30} — xulosa qutisi
 "bar": {"text":"Sarlavha lentasi:"} — sariq qisqa lenta
 "anim": {"kind":"combustion|heating|electrolysis|atom|reaction","h":330,"left":"CH₄ + 2O₂","right":"CO₂ + 2H₂O","reagents":["CH4","O2","O2"],"products":["CO2","H2O","H2O"],"label":"qisqa yozuv"} — HARAKATDAGI sahna (slayd oxirigacha to'xtamaydi):
     combustion = YONISH (alanga yonadi; "left"/"right" — reaksiya chap/o'ng tomoni, "reagents"/"products" — molekulalar: H2, O2, N2, CH4, CO2, H2O), heating = QIZDIRISH (olov, qaynash, termometr), electrolysis = ELEKTROLIZ (suv, H₂/O₂ pufakchalari), atom = ATOM (yadro va aylanuvchi elektronlar), reaction = umumiy reaksiya (molekulalar to'qnashib mahsulot hosil qiladi), decomposition = QIZDIRILGANDA PARCHALANISH (probirka olovda, gaz chiqadi; \"left\":\"CaCO₃\",\"right\":\"CaO + CO₂\",\"gas\":\"CO2\"), rate = REAKSIYA TEZLIGI (ikki idish: past va yuqori harorat/konsentratsiya, zarralar to'qnashuvi; \"left\":\"20 °C\",\"right\":\"60 °C\"), dissolve = ERITMALAR (kristall suvda ionlarga ajraladi; \"label\":\"NaCl suvda eriydi\").
     Mavzu yonish, qizdirish, elektroliz, atom tuzilishi yoki reaksiya haqida bo'lsa, MAVJUD slaydlarning kamida birida mos "anim" blokini qo'y (matn blokidan keyin, "h" 300-380).
 "table": {"header":["Xususiyat","C–C","C=C"],"rows":[["Gibridlanish","sp³","sp²"],...],"size":22,"say":"jadval mazmunini ovozli, so'zma-so'z o'qiladigan matn"} — sahifadagi JADVAL (qatorlar ketma-ket chiziladi). Jadval hujayralari so'zma-so'z; "say" da jadvalni qator-qator o'qib ber (formulalarni so'z bilan). 8 qatordan ko'p bo'lsa, ikkiga bo'l.
 "figure": {"photo":2,"crop":[x0,y0,x1,y1],"h":300,"say":"chizma haqida bir-ikki gap"} — sahifadagi CHIZMA/SXEMA/tuzilish formulasi rasmini sahifa rasmidan qirqib ko'rsatadi ("photo" — foydalanuvchi yuborgan rasm/sahifaning raqami, 1 dan; "crop" 0..1000, chap-yuqori -> o'ng-past). Faqat chizmani qirq, matn bloklarini va jadvallarni qirqma (ular uchun text/table). Chizma sarlavhasini (sariq lenta) "bar" bilan ber.
 "icons": {"h":250,"groups":[{"name":"Guruh nomi yoki \"\"","items":[{"label":"Daraxt","icon":"daraxt"}]}]} — rasmlar. "icon" faqat shulardan: daraxt, quyon, tog, suv, stakan, kolba, probirka, qoshiq, shar, ruchka, yer, quyosh, havo. Sahifadagi chizmaga mos kelmasa icons blokini qo'yma.
Slayd balandligi 720: sarlavha 150 gacha band; bloklar balandligi yig'indisi <= 540. "icons" h: 200-270; matn bloki 1 qator ~ 80, 2 qator ~ 120, 3 qator ~ 165.
Ovozli matn matndan avtomatik olinadi (yulduzchalarsiz). Til: o'zbek (lotin).
AGAR foydalanuvchi faqat MAVZU NOMINI yozsa (sahifa matni ham, rasm ham yo'q): o'zing o'quv-darslik uslubida aniq, to'g'ri, ravon matn yoz (ta'rif, asosiy xossalar, reaksiya tenglamalari so'z bilan, misollar) — 4-8 slayd, har slaydda 2-4 qisqa blok; formulalarni ekranda yoz (H₂, CaCO₃), lekin ovoz uchun "say" maydonida so'z bilan ("kalsiy karbonat") yoz: har blokka ixtiyoriy "say" qo'sh.
"""


OUTLINE_SYSTEM = """Sen darslik PDF fayli mazmunini MAVZULARGA bo'luvchi yordamchisan.
Foydalanuvchi sahifalarning matnini (yoki rasmlarini) yuboradi. Kitobdagi alohida MAVZULARni (bo'lim/paragraf sarlavhalari) ajrat va har biri qaysi sahifalarda ekanini yoz.
FAQAT bitta JSON qaytar: {"topics":[{"title":"Mavzu nomi (qisqa)","pages":[boshlanish_sahifa, tugash_sahifa]}, ...]}
Sahifa raqamlari 1 dan boshlanadi. Mavzular ketma-ket, o'zaro kesishmasin. Bir mavzu odatda 1-4 sahifa; uzunroq bo'lsa bir nechta mavzuga bo'l. Sarlavha sahifada qanday yozilgan bo'lsa shunday (o'zbek lotin).
"""


def apply_page_figs(d, images):
    """pages[].beats[] ichidagi {"type":"figure","photo":N,"crop":[x0,y0,x1,y1]} bo'yicha rasm bo'laklarini qirqadi."""
    from io import BytesIO
    from PIL import Image, ImageOps
    out = []
    for pg in d.get("pages", []):
        for bt in pg.get("beats", []) or []:
            if bt.get("type") != "figure":
                continue
            ph, box = bt.get("photo"), bt.get("crop")
            bt["img"] = None
            if not (isinstance(ph, int) and 1 <= ph <= len(images)):
                continue
            try:
                im = ImageOps.exif_transpose(Image.open(BytesIO(images[ph - 1]))).convert("RGB")
                if isinstance(box, list) and len(box) == 4:
                    w, h = im.size
                    x0, y0, x1, y1 = [max(0.0, min(1000.0, float(c))) for c in box]
                    if x1 - x0 > 10 and y1 - y0 > 10:
                        im = im.crop((int(x0 * w / 1000), int(y0 * h / 1000), int(x1 * w / 1000), int(y1 * h / 1000)))
                b = BytesIO()
                im.save(b, "JPEG", quality=92)
                out.append(b.getvalue())
                bt["img"] = len(out) - 1
            except Exception:  # noqa: BLE001
                bt["img"] = None
    return out


def pdf_outline(page_texts=None, images=None):
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"].strip())
    blocks = []
    if page_texts:
        for i, t in enumerate(page_texts, 1):
            blocks.append({"type": "text", "text": f"--- {i}-sahifa ---\n{(t or '').strip()[:700]}"})
    for i, raw_img in enumerate(images or [], 1):
        blocks.append({"type": "text", "text": f"{i}-sahifa:"})
        blocks.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                   "data": base64.b64encode(_jpeg(raw_img, 900)).decode()}})
    blocks.append({"type": "text", "text": "Mavzularga bo'l."})
    last = None
    for _ in range(2):
        msg = client.messages.create(model=MODEL, max_tokens=2500, system=OUTLINE_SYSTEM,
                                     messages=[{"role": "user", "content": blocks}])
        raw = "".join(b.text for b in msg.content if b.type == "text")
        try:
            d = _extract_json(raw)
            tp = [t for t in d.get("topics", []) if isinstance(t.get("pages"), list) and len(t["pages"]) == 2]
            if not tp:
                raise ValueError("mavzu yo'q")
            return tp, {"input": msg.usage.input_tokens, "output": msg.usage.output_tokens}
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"Mavzularni aniqlab bo'lmadi: {last}")


def page_plan(text, subject=None, captions=None, images=None):
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"].strip())
    parts = []
    if subject:
        parts.append(f"Fan: {subject}.")
    for i, c in enumerate(captions or [], 1):
        if c:
            parts.append(f"Rasm {i} izohi: {c}")
    parts.append("Matn:\n" + (text or "(matn berilmagan, rasmdagi matndan foydalan)"))
    blocks = []
    for i, raw_img in enumerate(images or [], 1):
        blocks.append({"type": "text", "text": f"Rasm {i}:"})
        blocks.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                   "data": base64.b64encode(_jpeg(raw_img)).decode()}})
    blocks.append({"type": "text", "text": "\n".join(parts)})
    last = None
    tin = tout = 0
    for _ in range(2):
        msg = client.messages.create(model=MODEL, max_tokens=8000, system=PAGE_SYSTEM,
                                     messages=[{"role": "user", "content": blocks}])
        raw = "".join(b.text for b in msg.content if b.type == "text")
        tin += msg.usage.input_tokens
        tout += msg.usage.output_tokens
        try:
            d = _extract_json(raw)
            pg = d.get("pages")
            if not isinstance(pg, list) or not pg:
                raise ValueError("pages yo'q")
            d["theme"] = "whiteboard"
            d["mode"] = "theory"
            d["_images"] = apply_page_figs(d, images or [])
            d["_usage"] = {"input": tin, "output": tout}
            return d
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"Ssenariyni o'qib bo'lmadi: {last}")


def reels_plan(text, n_photos=0, subject=None, captions=None, images=None):
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"].strip())
    n_photos = len(images) if images else n_photos
    parts = []
    if subject:
        parts.append(f"Fan: {subject}.")
    parts.append(f"Foydalanuvchi {n_photos} ta rasm yubordi.")
    for i, c in enumerate(captions or [], 1):
        if c:
            parts.append(f"Rasm {i} izohi: {c}")
    parts.append("Matn:\n" + (text or "(matn berilmagan, rasmdagi matndan foydalan)"))
    blocks = []
    for i, raw_img in enumerate(images or [], 1):
        blocks.append({"type": "text", "text": f"Rasm {i}:"})
        blocks.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                   "data": base64.b64encode(_jpeg(raw_img)).decode()}})
    blocks.append({"type": "text", "text": "\n".join(parts)})
    last = None
    tin = tout = 0
    for _ in range(2):
        msg = client.messages.create(model=MODEL, max_tokens=5000, system=REELS_SYSTEM,
                                     messages=[{"role": "user", "content": blocks}])
        raw = "".join(b.text for b in msg.content if b.type == "text")
        tin += msg.usage.input_tokens
        tout += msg.usage.output_tokens
        try:
            raw = re.sub(r"//[^\n\"]*$", "", raw, flags=re.M)
            d = _extract_json(raw)
            sc = d.get("scenes")
            if not isinstance(sc, list) or not sc:
                raise ValueError("scenes yo'q")
            for s_ in sc:
                if not isinstance(s_.get("head"), list):
                    s_["head"] = [str(s_.get("head") or "")]
            d["theme"] = "whiteboard"
            d["mode"] = "theory"
            d["wb_topic"] = "reels_user"
            d["_images"] = apply_crops(d, images or [])
            d["_usage"] = {"input": tin, "output": tout}
            return d
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"Ssenariyni o'qib bo'lmadi: {last}")


def _jpeg(raw, maxside=1600):
    from io import BytesIO
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(BytesIO(raw))).convert("RGB")
    im.thumbnail((maxside, maxside))
    b = BytesIO()
    im.save(b, "JPEG", quality=88)
    return b.getvalue()


def apply_crops(d, images):
    """Sahnalardagi "photo"/"crop" va groups[].items[] bo'yicha rasmdan bo'laklar qirqadi. Natija: bo'laklar ro'yxati;
    "photo" / item["img"] shu ro'yxatdagi 0-dan boshlanadigan indekslarga aylanadi."""
    from io import BytesIO
    from PIL import Image, ImageOps
    out = []

    def cut(ph, box):
        if not (isinstance(ph, int) and 1 <= ph <= len(images)):
            return None
        raw = images[ph - 1]
        try:
            if isinstance(box, list) and len(box) == 4:
                im = ImageOps.exif_transpose(Image.open(BytesIO(raw))).convert("RGB")
                w, h = im.size
                x0, y0, x1, y1 = [max(0.0, min(1000.0, float(c))) for c in box]
                if x1 - x0 > 10 and y1 - y0 > 10:
                    im = im.crop((int(x0 * w / 1000), int(y0 * h / 1000), int(x1 * w / 1000), int(y1 * h / 1000)))
                    b = BytesIO()
                    im.save(b, "JPEG", quality=92)
                    raw = b.getvalue()
        except Exception:  # noqa: BLE001
            pass
        out.append(raw)
        return len(out) - 1

    for sc in d["scenes"]:
        sc["photo"] = cut(sc.get("photo"), sc.get("crop"))
        for gr in sc.get("groups") or []:
            for it in gr.get("items") or []:
                it["img"] = cut(it.get("photo"), it.get("crop"))
    return out
