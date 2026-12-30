"""Telegram bot: kimyo masalasi -> video yechim."""
import asyncio
import logging
import os
import re
import tempfile
import time
from collections import defaultdict, deque


def _fix_env():
    """Railway'da nom yoki qiymat oxirida bo'sh joy/yangi qator, kichik harf yoki 'Variable' kabi xatolar bo'lsa ham ishlashi uchun."""
    known = ("TELEGRAM_BOT_TOKEN", "ANTHROPIC_API_KEY", "ALLOWED_USERS", "NEURON_API_KEY", "NEURON_VOICE", "VOICE",
             "NARRATION", "THEME", "VOICE_FALLBACK", "AISHA_API_KEY", "AISHA_VOICE")
    for k, v in list(os.environ.items()):
        nk = k.strip().upper().replace("-", "_").replace(" ", "_")
        if nk in known and (nk not in os.environ or not os.environ[nk].strip()):
            os.environ[nk] = v.strip()
    if not os.environ.get("TELEGRAM_BOT_TOKEN", "").strip():
        for k, v in os.environ.items():  # TELEGRAM_TOKEN, BOT_TOKEN kabi nomlar
            if "TELEGRAM" in k.upper() and "TOKEN" in k.upper() and v.strip():
                os.environ["TELEGRAM_BOT_TOKEN"] = v.strip()
                break


_fix_env()

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

import render
import solver
import tts

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("chembot")
# httpx so'rov manzilini (ichida bot tokeni bor) logga yozmasin
for _n in ("httpx", "httpcore"):
    logging.getLogger(_n).setLevel(logging.WARNING)

# Kredit himoyasi
ALLOWED = {int(x) for x in re.findall(r"\d+", os.getenv("ALLOWED_USERS", ""))}
VOICE_ON = os.getenv("VOICE_ENABLED", "1") == "1"
VOICE_FALLBACK = os.getenv("VOICE_FALLBACK", "sardor").strip().lower()  # asosiy ovoz xato bersa, shu ishlatiladi
VOICE = (os.getenv("VOICE") or ("neuron" if os.getenv("NEURON_API_KEY") else "sardor")).strip().lower()  # kalit bo'lsa NeuronAI, bo'lmasa Sardor (bepul)
MAX_PER_HOUR = int(os.getenv("MAX_PER_HOUR", "10"))
_hist = defaultdict(deque)
_stat = {"requests": 0, "input": 0, "output": 0}
_users = {}  # id -> {"name", "username", "count"}
_sem = asyncio.Semaphore(int(os.getenv("MAX_PARALLEL", "2")))

HELP = ("Salom! Men kimyo va biologiya nazariyasi hamda masalalarini video darsga aylantiraman.\n\n"
        "Xabar boshiga kalit so'z yozing:\n"
        "• «mavzu: Mol nima?»: nazariyani tushuntirib video qilaman.\n"
        "• «masala: 10 g CaCO3 parchalansa, necha l CO2 hosil bo'ladi?»: masalani yechib, tushuntirib video qilaman.\n"
        "• Fan: «biologiya mavzu: Mitoz» yoki «kimyo masala: ...». Fan yozilmasa, o'zim aniqlayman.\n\n"
        "Rasm yuborsangiz: izohiga «masala» desangiz, masalani yechaman; «mavzu» desangiz, kitob sahifasini konspekt videoga aylantiraman (chizmalarni rasmdan qirqib qo'yaman).\n\n"
        "🎬 Reels (vertikal video): «reels» deb yozing, qo'llanma chiqadi (darslik sahifasi rasmi yoki o'z matningiz bilan).\n\n"
        "Video ~1-2 daqiqada tayyor bo'ladi.")


def rate_ok(uid):
    now, q = time.time(), _hist[uid]
    while q and now - q[0] > 3600:
        q.popleft()
    if len(q) >= MAX_PER_HOUR:
        return False
    q.append(now)
    return True


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if ALLOWED and update.effective_user.id not in ALLOWED:
        return  # ruxsatsiz foydalanuvchiga jim turamiz
    await update.message.reply_text(HELP)


async def myid(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(f"Sizning Telegram ID raqamingiz: {uid}")


async def stat(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if ALLOWED and update.effective_user.id not in ALLOWED:
        return
    n = _stat["requests"]
    await update.message.reply_text(
        f"Bot qayta ishga tushganidan beri:\nSo'rovlar: {n}\n"
        f"Kirish tokenlari: {_stat['input']}\nChiqish tokenlari: {_stat['output']}\n"
        f"O'rtacha: {(_stat['input'] + _stat['output']) // max(n, 1)} token/masala\n\n"
        "Aniq narx: platform.claude.com → Расходы / Usage.")


async def cmd_theory(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    topic = " ".join(ctx.args).strip()
    if not topic:
        await update.message.reply_text("Mavzuni yozing, masalan:\n/nazariya Mol va Avogadro soni")
        return
    await handle(update, ctx, "theory", topic)


async def cmd_problem(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = " ".join(ctx.args).strip()
    if not text:
        await update.message.reply_text("Masala matnini yozing, masalan:\n/masala 10 g CaCO3 parchalansa, necha l CO2 hosil bo'ladi?")
        return
    await handle(update, ctx, "problem", text)


LETTER_SAMPLE = ("O'g'il bola g'oyani o'ylab, tog'da o'zbek tilida so'zlashdi. "
                 "Ma'lumot, qo'l, bo'ladi, g'alaba, o'rganamiz.")


async def _voice_letters(update: Update, voice="madina"):
    """o' va g' harflarini turli apostrof belgilari va kirilcha bilan solishtirish."""
    import speech_prep
    variants = [
        ("1) oddiy apostrof '", speech_prep.normalize_apostrophes(LETTER_SAMPLE, "ascii"), None),
        ("2) ʻ belgisi (ʻ)", speech_prep.normalize_apostrophes(LETTER_SAMPLE, "modifier"), None),
        ("3) ’ belgisi (’)", speech_prep.normalize_apostrophes(LETTER_SAMPLE, "right"), None),
        ("4) kirilcha (ў, ғ)", LETTER_SAMPLE, "cyrillic"),
    ]
    for label, txt, sc in variants:
        try:
            audio = await tts.synth(txt, voice, "-8%", "+0Hz", sc)
            await update.message.reply_voice(audio, caption=f"{voice}: {label}")
        except Exception as e:  # noqa: BLE001
            await update.message.reply_text(f"{label}: olinmadi: {type(e).__name__}: {str(e)[:150]}")


async def _voice_letters2(update: Update, voice="madina"):
    """o' va g' ni yaqin tovushlar bilan almashtirib solishtirish (Microsoft ovozi bu harflarni bilmasa)."""
    import re as _re
    variants = [("A) apostrofsiz: o, g", "o", "g"), ("B) ö va ğ", "ö", "ğ"),
                ("C) u va gh", "u", "gh"), ("D) ö va gh", "ö", "gh")]
    for label, o_rep, g_rep in variants:
        txt = tts.respell_og(LETTER_SAMPLE, o_rep, g_rep)
        try:
            audio = await tts.synth(txt, voice, "-8%", "+0Hz", "latin")
            await update.message.reply_voice(audio, caption=f"{voice}: {label}\n{txt[:80]}")
        except Exception as e:  # noqa: BLE001
            await update.message.reply_text(f"{label}: olinmadi: {type(e).__name__}: {str(e)[:150]}")


async def cmd_voice(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """ovoz [madina|sardor|aisha|eleven|muxlisa|neuron] [kirill] [xom] [matn]: ovoz namunasini yuboradi."""
    if ALLOWED and update.effective_user.id not in ALLOWED:
        return
    args = list(ctx.args)
    voice = args.pop(0).lower() if args and args[0].lower() in tts.VOICES else None
    script, raw = None, False
    while args and args[0].lower() in ("kirill", "kiril", "cyrillic", "xom"):
        a0 = args.pop(0).lower()
        if a0 == "xom":
            raw = True
        else:
            script = "cyrillic"
    spk = None
    if voice == "muxlisa" and args and args[0] in ("0", "1"):
        spk = int(args.pop(0))
    nid = None
    if voice == "aisha" and args and args[0].lower() in ("hamma", "barchasi", "list"):
        await _voice_all_vl(update, " ".join(args[1:]).strip() or tts.SAMPLE)
        return
    if voice == "aisha" and args and args[0].lower().startswith("id="):
        nid = args.pop(0)[3:].strip().replace("_", " ") or None
    if voice == "neuron" and args and args[0].lower().startswith("id="):
        nid = args.pop(0)[3:].strip() or None   # ovoz neuron id=saodat matn
    if args and args[0].lower() == "harf":
        await _voice_letters(update, voice or "madina")
        return
    if args and args[0].lower() == "harf2":
        await _voice_letters2(update, voice or "madina")
        return
    tmp = {}   # vaqtinchalik lug'at: so'z=talaffuz (faqat shu sinov uchun)
    rest = []
    for a in args:
        if "=" in a and not a.startswith("=") and not a.endswith("="):
            k, v = a.split("=", 1)
            tmp[k.strip().lower()] = v.strip().replace("_", " ")
        else:
            rest.append(a)
    args = rest
    text = " ".join(args).strip() or tts.SAMPLE
    if voice == "muxlisa" and spk is None:
        variants = [("muxlisa0", script, raw), ("muxlisa1", script, raw)]
    elif voice:
        variants = [(voice if spk is None else f"{voice}{spk}", script, raw)]
    else:  # solishtirish: xom, yaxshilangan, kirilcha, erkak ovozi
        variants = [("madina", "latin", True), ("madina", "latin", False),
                    ("madina", "cyrillic", False), ("sardor", "latin", False)]
    _old_pron = dict(tts.PRONUNCIATION)
    tts.PRONUNCIATION.update(tmp)
    try:
        await _voice_variants(update, variants, text, nid, tmp)
    finally:
        tts.PRONUNCIATION.clear()
        tts.PRONUNCIATION.update(_old_pron)


async def _voice_all_vl(update, text):
    try:
        voices = await asyncio.to_thread(tts.vl_list_voices)
    except Exception as e:  # noqa: BLE001
        await update.message.reply_text(f"Ovozlar ro'yxati olinmadi: {type(e).__name__}: {str(e)[:200]}")
        return
    await update.message.reply_text(f"VoiceLab: {len(voices)} ta o'zbekcha ovoz. Har birini yuboraman...")
    for name, vid in voices[:12]:
        try:
            raw_a = await asyncio.to_thread(tts.synth_aisha, tts.speak_clean(text), vid)
            audio = await asyncio.to_thread(tts.to_mp3, raw_a)
            await update.message.reply_voice(audio, caption=f"Ovoz: {name}")
        except Exception as e:  # noqa: BLE001
            await update.message.reply_text(f"{name}: {type(e).__name__}: {str(e)[:150]}")


async def _voice_variants(update, variants, text, nid, tmp):
    for v, sc, rw in variants:
        label = (f"muxlisa so'zlovchi {v[-1]}" if v.startswith("muxlisa") and v[-1] in "01" else f"{v}") + (" (xom matn)" if rw else " (yaxshilangan)") + (", kirill" if sc == "cyrillic" else "")
        try:
            if v in ("madina", "sardor"):
                if rw:
                    audio = await tts.synth(text, v, "-5%", "+0Hz", sc)
                else:
                    audio = await asyncio.to_thread(tts.synth_sync, text, v, None, sc)
            elif v == "aisha":
                raw_a = await asyncio.to_thread(tts.synth_aisha, tts.speak_clean(text), nid)
                audio = await asyncio.to_thread(tts.to_mp3, raw_a)
                label += " [ovoz: " + (nid or os.getenv("AISHA_VOICE", "Airport UZ V2")) + "]"
            elif v == "neuron":
                raw_a = await asyncio.to_thread(tts.synth_neuron, tts.speak_clean(text), nid)
                audio = await asyncio.to_thread(tts.to_mp3, raw_a)
                label += " [ovoz id: " + (nid or os.getenv("NEURON_VOICE", "kamron")) + "]"
            elif v == "eleven":
                audio = await asyncio.to_thread(tts.synth_eleven, tts.speak_clean(text))
            else:
                sp = int(v[-1]) if v.startswith("muxlisa") and v[-1] in "01" else None
                raw_a = await asyncio.to_thread(tts.synth_muxlisa, tts.speak_clean(text), sp)
                audio = await asyncio.to_thread(tts.to_mp3, raw_a)
            if tmp:
                label += " [lug'at: " + ", ".join(f"{k}→{x}" for k, x in tmp.items()) + "]"
            await update.message.reply_voice(audio, caption="Ovoz: " + label[:900])
        except Exception as e:  # noqa: BLE001
            log.exception("ovoz xatolik")
            await update.message.reply_text(f"Ovoz ({label}) olinmadi: {type(e).__name__}: {str(e)[:200]}")


async def users(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if ALLOWED and update.effective_user.id not in ALLOWED:
        return
    if not _users:
        await update.message.reply_text("Hali hech kim yozmagan (bot qayta ishga tushganidan beri).")
        return
    rows = [f"{i}. {r['name']} (@{r['username']}) id={uid}, xabar: {r['count']}"
            for i, (uid, r) in enumerate(sorted(_users.items(), key=lambda x: -x[1]["count"]), 1)]
    await update.message.reply_text("Foydalanuvchilar (qayta ishga tushganidan beri):\n" + "\n".join(rows[:40]))



_reels = {}  # uid -> {"t": vaqt, "imgs": [bytes], "caps": [str], "grp": media_group_id}
REELS_HELP = ("🎬 Reels (vertikal) video.\n\n"
              "1) Darslik sahifasi rasmini yuboring, izohiga «reels» deb yozing: o'zim matnni o'qib, rasmlarni qirqib, video qilaman.\n"
              "2) Bir nechta rasm: avval «reels» deb yozing, so'ng rasmlarni (xohlasangiz izoh bilan) yuboring, oxirida «reels tayyor» yoki "
              "«reels: matn...» deb yozing.\n"
              "3) Faqat matn: «reels: matningiz...».\n\n"
              "🖥 Albom (gorizontal) video, matn TO'LIQ so'zma-so'z: xuddi shunday, lekin «albom» deb yozing (masalan, rasm izohiga «albom»).")


def _make_voice_fn(fb_errors):
    def voice_fn(t):
        try:
            return tts.synth_sync(t, VOICE)
        except Exception as e:  # noqa: BLE001
            if VOICE_FALLBACK and VOICE_FALLBACK != VOICE:
                fb_errors.append(f"{type(e).__name__}: {str(e)[:160]}")
                return tts.synth_sync(t, VOICE_FALLBACK)
            raise
    return voice_fn


async def _reels_flow(update, ctx, body, text_is_kw, lay=None):
    msg, uid = update.message, update.effective_user.id
    now = time.time()
    sess = _reels.get(uid)
    active = bool(sess and now - sess["t"] < 1800)
    if active and lay is None:
        lay = sess.get("lay")
    if msg.photo:
        f = await msg.photo[-1].get_file()
        raw = bytes(await f.download_as_bytearray())
        if not active:
            sess = _reels[uid] = {"t": now, "imgs": [], "caps": [], "grp": None, "lay": lay}
        sess["t"] = now
        sess["imgs"].append(raw)
        sess["caps"].append(body)
        if text_is_kw and len(sess["imgs"]) == 1 and not msg.media_group_id and not active:
            _reels.pop(uid, None)
            await _reels_build(update, ctx, body, sess["imgs"], sess["caps"], lay)
            return
        if msg.media_group_id is None or sess["grp"] != msg.media_group_id:
            await msg.reply_text("✅ Rasm qabul qilindi. Yana rasm yuboring yoki «reels tayyor» deb yozing.")
        sess["grp"] = msg.media_group_id
        return
    low = body.lower().strip(" .!")
    if not body:
        _reels[uid] = {"t": now, "imgs": [], "caps": [], "grp": None, "lay": lay}
        await msg.reply_text(REELS_HELP)
        return
    imgs, caps = (sess["imgs"], sess["caps"]) if active else ([], [])
    _reels.pop(uid, None)
    if low in ("tayyor", "tamom", "ok", "boshla"):
        if not imgs:
            await msg.reply_text("Avval rasm yoki matn yuboring. " + REELS_HELP)
            return
        body = ""
    await _reels_build(update, ctx, body, imgs, caps, lay)


async def _reels_build(update, ctx, text, imgs, caps, lay=None, subject=None):
    msg, uid = update.message, update.effective_user.id
    if not rate_ok(uid):
        await msg.reply_text("Soatlik limitga yetdingiz, birozdan so'ng urinib ko'ring.")
        return
    status = await msg.reply_text("⏳ Ssenariy tayyorlanmoqda...")
    async with _sem:
        try:
            await ctx.bot.send_chat_action(msg.chat_id, ChatAction.TYPING)
            data = await (asyncio.to_thread(solver.page_plan, text, subject, caps, imgs) if lay == "land" else asyncio.to_thread(solver.reels_plan, text, len(imgs), None, caps, imgs))
            u = data.pop("_usage", {})
            _stat["requests"] += 1
            _stat["input"] += u.get("input", 0)
            _stat["output"] += u.get("output", 0)
            await status.edit_text("🎬 Video tayyorlanmoqda...")
            await ctx.bot.send_chat_action(msg.chat_id, ChatAction.UPLOAD_VIDEO)
            with tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "reels.mp4")
                fb_errors = []
                vf = _make_voice_fn(fb_errors) if VOICE_ON else None
                stats = {}
                await asyncio.to_thread(render.render_video, data, out, vf, stats)
                note = ""
                if VOICE_ON and stats.get("voiced", 0) == 0:
                    note = "\n(ovoz olinmadi, video ovozsiz: " + str(stats.get("voice_error"))[:200] + ")"
                elif fb_errors:
                    note = f"\n(asosiy ovoz ishlamadi, {VOICE_FALLBACK} ishlatildi)"
                with open(out, "rb") as fh:
                    await msg.reply_video(fh, width=1280 if lay == "land" else 720, height=720 if lay == "land" else 1280, supports_streaming=True,
                                          caption=str(data.get("title", "Video"))[:200] + note)
            await status.delete()
        except Exception as e:  # noqa: BLE001
            log.exception("reels xatolik")
            await status.edit_text(f"❌ Xatolik yuz berdi.\n\nTexnik sabab: {type(e).__name__}: {e}"[:400])



def _pdf_pages(raw, spec, maxn=4):
    """PDF dan sahifalarni JPEG ga aylantiradi. spec: '5', '5-7' yoki '' (birinchi sahifalar)."""
    import pymupdf as fitz  # PyMuPDF
    doc = fitz.open(stream=raw, filetype="pdf")
    n = doc.page_count
    a, c = 1, min(n, maxn)
    m = re.search(r"(\d+)\s*[-–]\s*(\d+)", spec or "")
    m1 = re.search(r"(?:bet|sahifa|page|b\.?)?\s*(\d+)", spec or "", re.I)
    if m:
        a, c = int(m.group(1)), int(m.group(2))
    elif m1:
        a = c = int(m1.group(1))
    a = max(1, min(a, n))
    c = max(a, min(c, n, a + maxn - 1))
    imgs = []
    for i in range(a - 1, c):
        pix = doc[i].get_pixmap(dpi=130)
        imgs.append(pix.tobytes("jpeg"))
    return imgs, a, c, n


_pdfs = {}  # uid -> {"t": vaqt, "raw": bytes, "topics": [...], "lay": ...}


def _pdf_render(raw, a, c, dpi=130):
    import pymupdf as fitz
    doc = fitz.open(stream=raw, filetype="pdf")
    return [doc[i].get_pixmap(dpi=dpi).tobytes("jpeg") for i in range(a - 1, min(c, doc.page_count))]


def _pdf_scan(raw, maxpages=60):
    import pymupdf as fitz
    doc = fitz.open(stream=raw, filetype="pdf")
    n = doc.page_count
    texts = [doc[i].get_text() for i in range(min(n, maxpages))]
    return n, texts


async def _pdf_flow(update, ctx):
    msg, uid = update.message, update.effective_user.id
    d = msg.document
    if d.file_size and d.file_size > 18 * 1024 * 1024:
        await msg.reply_text("PDF juda katta (18 MB dan oshmasin). Kerakli bo'limni ajratib yuboring.")
        return
    cap = (msg.caption or "").strip()
    mr = re.match(r"^\s*(reels|albom)\b[\s:.,\-–—]*(.*)$", cap, re.I | re.S)
    lay = None if (mr and mr.group(1).lower() == "reels") else "land"
    rest = mr.group(2).strip() if mr else cap
    status = await msg.reply_text("📄 PDF o'qilmoqda...")
    try:
        f = await d.get_file()
        raw = bytes(await f.download_as_bytearray())
        n, texts = await asyncio.to_thread(_pdf_scan, raw)
        if rest and re.search(r"\d", rest):      # sahifa raqami berilgan: mavzularga bo'lmasdan shu sahifalar
            imgs, a, c, n = await asyncio.to_thread(_pdf_pages, raw, rest)
            await status.edit_text(f"📄 PDF: {n} sahifadan {a}–{c} olindi. Video tayyorlanmoqda...")
            await _reels_build(update, ctx, "", imgs, [""] * len(imgs), lay)
            return
        has_text = sum(len((t or "").strip()) > 80 for t in texts) >= max(1, len(texts) // 2)
        if has_text:
            topics, u = await asyncio.to_thread(solver.pdf_outline, texts, None)
        else:
            sm = await asyncio.to_thread(_pdf_render, raw, 1, 14, 60)
            topics, u = await asyncio.to_thread(solver.pdf_outline, None, sm)
        _stat["requests"] += 1
        _stat["input"] += u.get("input", 0)
        _stat["output"] += u.get("output", 0)
    except Exception as e:  # noqa: BLE001
        log.exception("pdf xatolik")
        await status.edit_text(f"PDF ni o'qib bo'lmadi: {type(e).__name__}: {str(e)[:200]}")
        return
    topics = topics[:30]
    _pdfs[uid] = {"t": time.time(), "raw": raw, "topics": topics, "lay": lay, "n": n}
    lines = [f"{i}. {t['title']} ({t['pages'][0]}–{t['pages'][1]}-bet)" for i, t in enumerate(topics, 1)]
    await status.edit_text(f"📄 PDF: {n} sahifa, {len(topics)} ta mavzu topildi:\n\n" + "\n".join(lines)
                           + "\n\nQaysi mavzudan video yasaymiz? Raqam yozing (masalan: 2 yoki 1,3) yoki «hammasi».")


async def _pdf_pick(update, ctx, text):
    msg, uid = update.message, update.effective_user.id
    sess = _pdfs.get(uid)
    if not sess or time.time() - sess["t"] > 3600:
        return False
    low = text.lower().strip(" .!")
    if low in ("hammasi", "barchasi", "hamma"):
        idx = list(range(1, len(sess["topics"]) + 1))
    elif re.fullmatch(r"\d+(\s*[,; ]\s*\d+)*", low):
        idx = [int(x) for x in re.findall(r"\d+", low)]
    else:
        return False
    idx = [i for i in idx if 1 <= i <= len(sess["topics"])][:6]
    if not idx:
        await msg.reply_text("Bunday raqamli mavzu yo'q. Ro'yxatdagi raqamni yozing.")
        return True
    for i in idx:
        tp = sess["topics"][i - 1]
        a, c = int(tp["pages"][0]), int(tp["pages"][1])
        c = min(c, a + 3)
        imgs = await asyncio.to_thread(_pdf_render, sess["raw"], a, c)
        await msg.reply_text(f"🎬 {i}. {tp['title']} — video tayyorlanmoqda...")
        await _reels_build(update, ctx, f"Faqat shu mavzu: {tp['title']}", imgs, [""] * len(imgs), sess["lay"])
    return True


async def handle(update: Update, ctx: ContextTypes.DEFAULT_TYPE, mode="auto", text_override=None):
    msg, uid = update.message, update.effective_user.id
    u = update.effective_user
    rec = _users.setdefault(uid, {"name": u.full_name, "username": u.username or "-", "count": 0})
    rec["count"] += 1
    log.info("Foydalanuvchi: id=%s ism=%s username=@%s xabar#%s", uid, u.full_name, u.username, rec["count"])
    if ALLOWED and uid not in ALLOWED:
        # Ruxsatsiz foydalanuvchiga javob bermaymiz (jim turamiz), faqat logga yozamiz
        log.warning("RUXSATSIZ urinish: id=%s ism=%s username=@%s", uid, u.full_name, u.username)
        if os.getenv("SILENT_DENY", "1") != "1":
            await msg.reply_text(f"Kechirasiz, sizga ruxsat berilmagan. (ID: {uid})")
        return
    if msg.document and (msg.document.mime_type or "").lower() == "application/pdf":
        await _pdf_flow(update, ctx)
        return
    text = (text_override if text_override is not None else (msg.text or msg.caption or "")).strip()
    if mode == "auto" and text and not msg.photo and await _pdf_pick(update, ctx, text):
        return
    if mode == "auto":
        mr = re.match(r"^\s*(reels|albom)\b[\s:.,\-–—]*(.*)$", text, re.I | re.S)
        _s = _reels.get(uid)
        if mr or (msg.photo and _s and time.time() - _s["t"] < 1800):
            lay = "land" if (mr and mr.group(1).lower() == "albom") else None
            await _reels_flow(update, ctx, mr.group(2).strip() if mr else text, bool(mr), lay)
            return
    img = None
    if msg.photo:
        f = await msg.photo[-1].get_file()
        img = bytes(await f.download_as_bytearray())
    subject = None
    if mode == "auto" and not img:
        mv = re.match(r"^\s*ovoz\b[\s:.,\-–—]*(madina|sardor|aisha|eleven|muxlisa|neuron)?\b[\s:.,\-–—]*(.*)$", text, re.I | re.S)
        if mv and len(text) < 400:
            ctx.args = ([mv.group(1)] if mv.group(1) else []) + mv.group(2).split()
            await cmd_voice(update, ctx)
            return
    if mode == "auto":
        m = re.match(r"^\s*(?:(kimyo|biologiya|bio)\b[\s:.,\-–—]*)?(?:(mavzu|nazariya|masala)\b[\s:.\-–—]*)?", text, re.I)
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                subject = "biologiya" if m.group(1).lower().startswith("bio") else "kimyo"
            if m.group(2):
                mode = "problem" if m.group(2).lower() == "masala" else "theory"
            text = text[m.end():].strip()
    if mode == "auto" and text and not img:
        # oldiga kalit so'z yozilmagan: raqamli/hisoblash so'zli bo'lsa — masala, aks holda nazariya
        _prob = re.search(r"\d[\d.,]*\s*(g|gr|gramm|kg|mg|l|litr|ml|mol|mmol|%|m3|atm|°c)\b|hisoblang|toping|necha|qancha|aniqlang|yechib", text, re.I)
        if not _prob:
            mode = "theory"
    if img and mode == "theory":
        mode = "page"   # darslik sahifasi rasmi: konspekt (chizmalar rasmdan qirqiladi)
    if mode in ("theory", "page") and os.getenv("THEORY_STYLE", "albom").lower() == "albom" and (text or img):
        # yangi albom uslubi (matn harfma-harf, 3D rasmlar) — nazariya va sahifa rasmlari uchun standart
        await _reels_build(update, ctx, text, [img] if img else [], [""] if img else [], "land", subject)
        return
    if not text and not img:
        if mode != "auto":
            await msg.reply_text("Kalit so'zdan keyin matnni yozing.\nMasalan: «mavzu: Mol nima?» yoki «masala: 10 g CaCO3 parchalansa...»")
        return
    if not rate_ok(uid):
        await msg.reply_text("Soatlik limitga yetdingiz, birozdan so'ng urinib ko'ring.")
        return

    status = await msg.reply_text("⏳ Sahifa o'qilmoqda..." if mode == "page" else ("⏳ Mavzu tayyorlanmoqda..." if mode == "theory" else "⏳ Masala yechilmoqda..."))
    async with _sem:
        try:
            await ctx.bot.send_chat_action(msg.chat_id, ChatAction.TYPING)
            data = await asyncio.to_thread(solver.solve, text, img, mode, subject)
            u = data.pop("_usage", {})
            _stat["requests"] += 1
            _stat["input"] += u.get("input", 0)
            _stat["output"] += u.get("output", 0)
            log.info("Token: kirish=%s chiqish=%s (jami so'rov: %s)", u.get("input"), u.get("output"), _stat["requests"])
            await status.edit_text("🎬 Video tayyorlanmoqda...")
            await ctx.bot.send_chat_action(msg.chat_id, ChatAction.UPLOAD_VIDEO)
            with tempfile.TemporaryDirectory() as tmp:
                if mode == "page":
                    solver.attach_figures(data, img, tmp)
                out = os.path.join(tmp, "yechim.mp4")
                fb_errors = []

                def voice_fn(t):
                    try:
                        return tts.synth_sync(t, VOICE)
                    except Exception as e:  # noqa: BLE001
                        if VOICE_FALLBACK and VOICE_FALLBACK != VOICE:
                            fb_errors.append(f"{type(e).__name__}: {str(e)[:160]}")
                            return tts.synth_sync(t, VOICE_FALLBACK)
                        raise

                if not VOICE_ON:
                    voice_fn = None
                stats = {}
                await asyncio.to_thread(render.render_video, data, out, voice_fn, stats)
                if VOICE_ON and stats.get("voiced", 0) == 0:
                    log.warning("Ovoz qo'shilmadi: %s", stats.get("voice_error"))
                    note = "\n(ovoz olinmadi, video ovozsiz: " + str(stats.get("voice_error"))[:200] + ")"
                elif fb_errors:
                    log.warning("Asosiy ovoz (%s) ishlamadi, zaxira ishlatildi: %s", VOICE, fb_errors[0])
                    note = f"\n(asosiy ovoz {VOICE} ishlamadi, {VOICE_FALLBACK} ishlatildi: {fb_errors[0][:150]})"
                else:
                    note = ""
                with open(out, "rb") as fh:
                    await msg.reply_video(fh, width=render.W, height=render.H,
                                          supports_streaming=True,
                                          caption=data.get("title", "Video") + note)
            await status.delete()
        except Exception as e:  # noqa: BLE001
            log.exception("xatolik")
            detail = f"{type(e).__name__}: {e}"[:300]
            await status.edit_text(
                "❌ Xatolik yuz berdi. Masalani aniqroq yozib, qayta yuboring.\n\n"
                f"Texnik sabab: {detail}")


async def on_error(update, ctx: ContextTypes.DEFAULT_TYPE):
    """Telegram tarmoq xatolarini qisqa yozadi (to'liq Traceback o'rniga)."""
    err = ctx.error
    name = type(err).__name__
    if name == "Conflict":
        log.warning("Conflict: boshqa bot nusxasi ham ishlayapti (deploy paytida vaqtincha bo'lishi mumkin)")
    elif name in ("NetworkError", "TimedOut", "RetryAfter"):
        log.warning("Tarmoq xatosi (o'zi qayta uriniladi): %s: %s", name, str(err)[:150])
    else:
        log.error("Kutilmagan xato: %s: %s", name, str(err)[:300], exc_info=err)


def main():
    for name in ("TELEGRAM_BOT_TOKEN", "ANTHROPIC_API_KEY"):
        if not os.getenv(name):
            raise SystemExit(f"Muhit o'zgaruvchisi topilmadi: {name}")
    log.info("Bot ishga tushmoqda. Ruxsat berilgan ID lar: %s", sorted(ALLOWED) or "hamma")
    app = Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"].strip()).build()
    app.add_handler(CommandHandler(["start", "help"], start))
    app.add_handler(CommandHandler("stat", stat))
    app.add_handler(CommandHandler("id", myid))
    app.add_handler(CommandHandler("users", users))
    app.add_handler(CommandHandler("ovoz", cmd_voice))
    app.add_handler(CommandHandler(["nazariya", "theory"], cmd_theory))
    app.add_handler(CommandHandler(["masala", "problem"], cmd_problem))
    app.add_handler(MessageHandler((filters.TEXT & ~filters.COMMAND) | filters.PHOTO | filters.Document.PDF, handle))
    app.add_error_handler(on_error)
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
