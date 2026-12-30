"""Albom (1280x720) "sahifa video": darslik sahifasi matni TO'LIQ (so'zma-so'z) ekranda yoziladi, ovozda aynan o'qiladi,
yonida 3D piktogrammalar. Slayd = bloklar (beats) ro'yxati, ular yuqoridan pastga avtomatik joylashadi."""
import math
import os
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import render as R
import render_anim
import render_icons
import render_reels as RR
from render_whiteboard import WbSlide, new

PW, PH = 1280, 720
WHITE = (255, 255, 255)
PALS = {k: v for k, v in RR.PALS.items()}
_YY = np.linspace(0, 1, PH, dtype=np.float32)[:, None]
_XX = np.arange(PW, dtype=np.float32)[None, :]
_YP = np.arange(PH, dtype=np.float32)[:, None]
_VIG = (1 - 0.30 * (((_XX - PW / 2) / (PW / 2)) ** 2 + ((_YP - PH / 2) / (PH / 2)) ** 2) / 2)[:, :, None]
_g = {}


def background(pal, t):
    c1, c2, _ = PALS[pal]
    if pal not in _g:
        a = np.array(c1, np.float32)[None, None, :]
        b = np.array(c2, np.float32)[None, None, :]
        _g[pal] = np.broadcast_to(a + (b - a) * _YY[:, :, None], (PH, PW, 3)).copy()
    arr = _g[pal].copy()
    cx = PW * 0.35 + math.sin(t * 0.6) * 120
    half = 40 + _YP * 0.5
    beam = np.clip(1 - np.abs(_XX - cx) / half, 0, 1) * np.clip(1 - _YP / (PH * 0.9), 0, 1) * 0.22
    arr += beam[:, :, None] * 255
    arr *= _VIG
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def parts(text):
    """'*kalit*' belgilari bilan so'zlar: [(so'z, kalit_mi)]"""
    out, inside = [], False
    for tok in text.split():
        key = inside or "*" in tok
        for _ in range(tok.count("*")):
            inside = not inside
        if tok.count("*") == 1 and not tok.startswith("*") and not inside:
            key = True
        out.append((tok.replace("*", ""), key))
    return out


def clean_say(text):
    return re.sub(r"[*▶]", "", text).replace("  ", " ").strip()


class Beat:
    """Bitta blok: matn kartasi / lenta / sariq quti / piktogrammalar."""

    def __init__(self, spec, y, acc, images=None):
        self.images = images or []
        self.spec = spec
        self.kind = spec.get("type", "text")
        self.acc = acc
        self.y = y
        self.say = spec.get("say") or clean_say(spec.get("text", "") or " ".join(spec.get("lines", [])) or self._icon_say())
        self.layout()

    def _icon_say(self):
        out = []
        for g in self.spec.get("groups", []):
            nm = g.get("name", "")
            labs = ", ".join(i.get("label", "") for i in g.get("items", []))
            out.append((nm.capitalize() + ": " if nm else "") + labs + ".")
        return " ".join(out)

    # ---- joylashuv
    def layout(self):
        sp = self.spec
        self.x0, self.x1 = sp.get("x0", 60), sp.get("x1", PW - 60)
        w = self.x1 - self.x0
        if self.kind in ("text", "yellow", "mint", "quote"):
            size = sp.get("size", 32)
            self.size = size
            f = RR.F("b" if self.kind != "quote" else "m", size)
            lines_src = sp.get("lines") or [sp.get("text", "")]
            self.lines = []
            for src in lines_src:
                toks = parts(src)
                cur, curw = [], 0
                sw = f.getlength(" ")
                for wd, key in toks:
                    ww = f.getlength(wd)
                    if cur and curw + sw + ww > w - 56:
                        self.lines.append(cur)
                        cur, curw = [], 0
                    curw += (sw if cur else 0) + ww
                    cur.append((wd, key, ww))
                if cur:
                    self.lines.append(cur)
            self.lh = size * 1.42
            self.h = int(len(self.lines) * self.lh + 36)
            self.nwords = sum(len(l) for l in self.lines)
        elif self.kind == "bar":
            self.size = sp.get("size", 30)
            self.h = 58
            self.nwords = len(sp.get("text", "").split())
        elif self.kind == "table":
            self.size = sp.get("size", 22)
            rows = sp.get("rows", [])
            self.rowh = self.size * 1.75
            self.h = int((len(rows) + 1) * self.rowh + 28)
            self.nrows = len(rows)
            f = RR.F("b", self.size)
            cols = max(len(sp.get("header", [])), max((len(r) for r in rows), default=0)) or 1
            wmax = [f.getlength(str((sp.get("header") or [""] * cols)[c] if c < len(sp.get("header") or []) else "")) for c in range(cols)]
            for r in rows:
                for c in range(min(cols, len(r))):
                    wmax[c] = max(wmax[c], f.getlength(str(r[c])))
            tot = sum(wmax) + cols * 34
            avail = w - 24
            if tot > avail:   # sig'maydi: shrift kichraytiriladi
                self.size = max(int(self.size * avail / tot), 13)
                self.rowh = self.size * 1.75
                self.h = int((len(rows) + 1) * self.rowh + 28)
                f = RR.F("b", self.size)
                wmax = [wm * avail / tot for wm in wmax]
                tot = avail
            self.colw = [wm + (avail - sum(wm_ for wm_ in wmax)) / cols for wm in wmax]
            self.tcols = cols
        elif self.kind == "figure":
            idx = sp.get("img")
            self.im = None
            if isinstance(idx, int) and 0 <= idx < len(self.images):
                from io import BytesIO
                self.im = Image.open(BytesIO(self.images[idx])).convert("RGB")
            maxh = sp.get("h", 330)
            if self.im is not None:
                k = min((w - 36) / self.im.width, (maxh - 28) / self.im.height)
                self.fw, self.fh = int(self.im.width * k), int(self.im.height * k)
                self.im = self.im.resize((self.fw, self.fh), Image.LANCZOS)
                self.h = self.fh + 28
            else:
                self.h = 40
        elif self.kind == "anim":
            self.h = sp.get("h", 330)
        elif self.kind == "icons":
            self.groups = sp.get("groups", [])
            self.h = sp.get("h", 300)
            self.nitems = sum(len(g.get("items", [])) for g in self.groups)

    # ---- chizish
    def draw(self, img, d, t_b, lp, acc):
        """t_b: blok boshlanganidan beri sekund; lp: matn o'tish ulushi 0..1."""
        sp = self.spec
        x0, x1, y, h = self.x0, self.x1, self.y, self.h
        if self.kind == "bar":
            p = RR.ease(t_b / 0.4)
            d.rounded_rectangle((x0, y, x1, y + h), 16, fill=(255, 244, 110, int(235 * p)))
            if p > 0.3:
                full = sp.get("text", "")
                txt = full[:max(1, int(len(full) * min(lp / 0.97, 1)))]
                d.text(((x0 + x1) / 2, y + h / 2), txt, font=RR.F("xb", self.size), fill=(40, 36, 20, 255), anchor="mm")
            return
        if self.kind in ("text", "yellow", "mint", "quote"):
            p = RR.ease(t_b / 0.35)
            if self.kind == "yellow":
                fill, outline, fg, kc = (255, 244, 110, int(240 * p)), (255, 255, 255, 0), (40, 36, 20), (150, 40, 20)
            elif self.kind == "mint":
                fill, outline, fg, kc = (214, 244, 240, int(235 * p)), (255, 255, 255, 0), (22, 50, 56), (10, 110, 100)
            else:
                fill, outline, fg, kc = (255, 255, 255, int(34 * p)), (255, 255, 255, int(120 * p)), WHITE, acc
            d.rounded_rectangle((x0, y, x1, y + h), 26, fill=fill, outline=outline, width=3)
            total = sum(len(wd) + 1 for ln in self.lines for wd, _, _ in ln)
            shown = int(total * min(lp / 0.97, 1)) + (1 if lp > 0 else 0)
            f = RR.F("b" if self.kind != "quote" else "m", self.size)
            sw = f.getlength(" ")
            cnt = 0
            cur_xy = None
            for li, ln in enumerate(self.lines):
                xx = x0 + 28
                for wd, key, ww in ln:
                    left = shown - cnt
                    cnt += len(wd) + 1
                    if left > 0:
                        part = wd[:left]
                        fo = RR.F("xb" if key else ("b" if self.kind != "quote" else "m"), self.size)
                        yy = y + 18 + li * self.lh + self.lh / 2 - 2
                        d.text((xx, yy), part, font=fo, fill=(kc if key else fg) + (255,), anchor="lm")
                        if left <= len(wd) + 1:
                            cur_xy = (xx + fo.getlength(part) + 3, yy)
                    xx += ww + sw
            if cur_xy and lp < 1 and int(t_b * 3) % 2 == 0:
                cxx, cyy = cur_xy
                d.rounded_rectangle((cxx, cyy - self.size * 0.55, cxx + 4, cyy + self.size * 0.55), 2, fill=(kc if self.kind != "quote" else acc) + (255,))
            return
        if self.kind == "table":
            hdr, rows = sp.get("header", []), sp.get("rows", [])
            shown = self.nrows * min(lp / 0.95, 1)
            pa = RR.ease(t_b / 0.4)
            d.rounded_rectangle((x0, y, x1, y + h), 22, fill=(255, 255, 255, int(26 * pa)), outline=(255, 255, 255, int(110 * pa)), width=3)
            f_h, f_c = RR.F("xb", self.size), RR.F("b", self.size)
            ty = y + 14
            d.rounded_rectangle((x0 + 12, ty, x1 - 12, ty + self.rowh), 10, fill=(acc[0], acc[1], acc[2], int(215 * pa)))
            xx = x0 + 12
            for c in range(self.tcols):
                if c < len(hdr):
                    d.text((xx + 17, ty + self.rowh / 2), str(hdr[c]), font=f_h, fill=(10, 20, 40, int(255 * pa)), anchor="lm")
                xx += self.colw[c]
            for ri, r in enumerate(rows):
                a_ = min(max(shown - ri, 0.0), 1.0)
                if a_ <= 0:
                    break
                ry = ty + self.rowh * (ri + 1)
                if ri % 2 == 0:
                    d.rectangle((x0 + 12, ry, x1 - 12, ry + self.rowh), fill=(255, 255, 255, int(20 * a_)))
                d.line((x0 + 12, ry + self.rowh, x1 - 12, ry + self.rowh), fill=(255, 255, 255, int(60 * a_)), width=1)
                xx = x0 + 12
                for c in range(min(self.tcols, len(r))):
                    d.text((xx + 17, ry + self.rowh / 2), str(r[c]), font=f_c if c else f_h, fill=(255, 255, 255, int(255 * a_)), anchor="lm")
                    xx += self.colw[c]
            return
        if self.kind == "figure":
            if self.im is None:
                return
            pa = RR.ease(t_b / 0.6)
            cx0 = (x0 + x1) / 2 - self.fw / 2 - 12
            d.rounded_rectangle((cx0, y, cx0 + self.fw + 24, y + h), 20, fill=(255, 255, 255, int(245 * pa)))
            if pa > 0.05:
                tmp = self.im.copy()
                if pa < 1:
                    tmp = Image.blend(Image.new("RGB", tmp.size, (255, 255, 255)), tmp, pa)
                img.paste(tmp, (int(cx0 + 12), int(y + 14)))
            return
        if self.kind == "anim":
            p = RR.ease(t_b / 0.5)
            d.rounded_rectangle((x0, y, x1, y + h), 26, fill=(8, 12, 30, int(150 * p)), outline=(255, 255, 255, int(110 * p)), width=3)
            fn = render_anim.ANIMS.get(str(sp.get("kind", "reaction")).lower(), render_anim.reaction)
            sub = img.crop((x0 + 6, y + 6, x1 - 6, y + h - 6))
            sd = ImageDraw.Draw(sub, "RGBA")
            fn(sub, sd, 0, 0, sub.width, sub.height, t_b, acc, sp)
            if p < 1:
                sub = Image.blend(img.crop((x0 + 6, y + 6, x1 - 6, y + h - 6)), sub, p)
            img.paste(sub, (x0 + 6, y + 6))
            return
        if self.kind == "icons":
            ng = len(self.groups)
            gw = (x1 - x0 - 30 * (ng - 1)) / ng
            k = 0
            for gi, g in enumerate(self.groups):
                gx0 = x0 + gi * (gw + 30)
                gp = RR.ease((t_b - gi * 0.2) / 0.4)
                d.rounded_rectangle((gx0, y + 26, gx0 + gw, y + h), 26, fill=(255, 255, 255, int(30 * gp)), outline=(255, 255, 255, int(110 * gp)), width=3)
                if g.get("name"):
                    RR.chip(img, d, gx0 + gw / 2, y + 26, g["name"], acc if gi % 2 == 0 else (255, 150, 150), 26, int(255 * gp))
                items = g.get("items", [])
                n = len(items)
                slot = gw / max(n, 1)
                ih = min(150, h - 150)
                for i, it in enumerate(items):
                    t0 = 0.35 + k * 0.55
                    k += 1
                    p = RR.back_out((t_b - t0) / 0.5)
                    if p <= 0:
                        continue
                    cx = gx0 + slot * (i + 0.5)
                    cy = y + 26 + 28 + (h - 26) / 2 - 14 + math.sin(t_b * 2 + k) * 5
                    st = render_icons.icon(it.get("icon", "")) if it.get("icon") else None
                    RR.glow(img, cx, cy, ih * 0.62, acc, 0.30 * min(p, 1))
                    if st is not None:
                        sc = min(ih / st.height, (slot * 0.84) / st.width) * p
                        if sc > 0.02:
                            stk = st.resize((max(int(st.width * sc), 1), max(int(st.height * sc), 1)), Image.LANCZOS)
                            sh = Image.new("RGBA", stk.size, (0, 0, 0, 0))
                            sh.putalpha(stk.getchannel("A").point(lambda v: int(v * 0.35)))
                            shb = sh.filter(ImageFilter.GaussianBlur(6))
                            img.paste(shb, (int(cx - stk.width / 2), int(cy - stk.height / 2 + 9)), shb)
                            img.paste(stk, (int(cx - stk.width / 2), int(cy - stk.height / 2)), stk)
                    if it.get("label") and p > 0.6:
                        RR.chip(img, d, cx, cy + ih / 2 + 34, it["label"], (30, 30, 62), 24, int(255 * min((p - 0.6) / 0.4, 1)))


class PageSlide(WbSlide):
    size = (PW, PH)
    fps = 24
    sync_full = True

    def __init__(self, pal, title, num, beats_spec, dur=None, images=None):
        self.pal, self.title, self.num = pal, title, num
        acc = PALS[pal][2]
        for shrink in (1.0, 0.88, 0.78, 0.68):
            y = 150
            self.beats = []
            for spec in beats_spec:
                sp = dict(spec)
                if "size" in sp:
                    sp["size"] = max(int(sp["size"] * shrink), 20)
                if "h" in sp:
                    sp["h"] = int(sp["h"] * shrink)
                b = Beat(sp, y, acc, images)
                self.beats.append(b)
                y += b.h + 18
            self.overflow = y - 18 > PH - 20
            if not self.overflow:
                break
        say = " ".join(b.say for b in self.beats)
        d = dur or max(5.0, min(26.0, len(say) * 0.072))
        super().__init__([(new(), d)], say=say, hold=1.2)
        self.size = (PW, PH)
        tot = float(sum(max(len(b.say), 8) for b in self.beats if b.kind != "anim")) or 1.0
        acc_ = 0.0
        self.spans = []
        for b in self.beats:
            if b.kind == "anim":   # harakatdagi sahna slayd boshidan (matn boshlangach) oxirigacha to'xtamay ishlaydi
                self.spans.append((0.08, 1.0))
                continue
            w = max(len(b.say), 8) / tot
            self.spans.append((acc_, acc_ + w))
            acc_ += w

    def frames(self):
        fps = self.fps
        D = max(self.reveal[0], 1.0)
        acc = PALS[self.pal][2]
        n = int((D + self.hold) * fps)
        f_t = RR.F("xb", 54)
        for j in range(n):
            t = j / fps
            u = min(t / D, 1.0)
            img = background(self.pal, t)
            d = ImageDraw.Draw(img, "RGBA")
            for i in range(14):
                rr_ = (i * 977) % 1000 / 1000
                x = (rr_ * PW + math.sin(t * 0.7 + i) * 20) % PW
                y = (((i * 613) % 1000) / 1000 * PH - t * (8 + i % 5 * 4)) % PH
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=acc + (90,))
            # sarlavha
            tp = RR.ease(t / 0.5)
            ox = 60 - (1 - tp) * 40
            if self.num:
                d.ellipse((ox, 44, ox + 70, 114), fill=(122, 20, 40, int(255 * tp)), outline=WHITE + (int(220 * tp),), width=3)
                d.text((ox + 35, 79), str(self.num), font=RR.F("xb", 40), fill=WHITE + (int(255 * tp),), anchor="mm")
                tx = ox + 92
            else:
                tx = ox
            d.text((tx, 80), self.title, font=f_t, fill=WHITE + (int(255 * tp),), anchor="lm")
            tw = f_t.getlength(self.title)
            d.line((tx, 116, tx + tw * tp, 116), fill=(255, 214, 60, 255), width=6)
            d.text((PW - 40, 30), "ANVAR DOMLA KIMYO", font=RR.F("b", 20), fill=(255, 255, 255, 150), anchor="rm")
            for b, (a, c) in zip(self.beats, self.spans):
                if u >= a:
                    t_b = (u - a) * D
                    lp = min(max((u - a) / max(c - a, 1e-3), 0), 1)
                    b.draw(img, d, t_b, lp, acc)
            if t < 0.3:
                img = Image.blend(img, Image.new("RGB", (PW, PH), WHITE), 0.5 * (1 - t / 0.3))
            yield img


def cover(title_small, title_big, pal="teal"):
    s = PageSlide.__new__(PageSlide)
    acc = PALS[pal][2]

    class Cover(WbSlide):
        size = (PW, PH)
        fps = 24

        def __init__(self):
            super().__init__([(new(), 5.0)], say=f"{title_small}. {title_big}.", hold=1.0)
            self.size = (PW, PH)

        def frames(self):
            fps = self.fps
            D = max(self.reveal[0], 1.0)
            for j in range(int((D + self.hold) * fps)):
                t = j / fps
                img = background(pal, t)
                d = ImageDraw.Draw(img, "RGBA")
                for i, ic in enumerate(("kolba", "yer", "quyosh", "stakan")):
                    st = render_icons.icon(ic)
                    sc = 150 / st.height
                    stk = st.resize((int(st.width * sc), int(st.height * sc)), Image.LANCZOS)
                    p = RR.back_out((t - 0.4 - i * 0.25) / 0.6)
                    if p > 0:
                        cx = 220 + i * 280
                        cy = 560 + math.sin(t * 2 + i) * 10
                        RR.glow(img, cx, cy, 90, acc, 0.35)
                        s2 = stk.resize((max(int(stk.width * p), 1), max(int(stk.height * p), 1)))
                        img.paste(s2, (int(cx - s2.width / 2), int(cy - s2.height / 2)), s2)
                p = RR.ease(t / 0.5)
                d.text((PW / 2, 190), title_small, font=RR.F("b", 44), fill=(200, 235, 235, int(255 * p)), anchor="mm")
                lay = RR.word_layer(title_big, 84, WHITE)
                big = RR.F("xb", 84)
                words = title_big.split(" ")
                lines, cur = [], ""
                for w in words:
                    if big.getlength((cur + " " + w).strip()) > PW - 160 and cur:
                        lines.append(cur)
                        cur = w
                    else:
                        cur = (cur + " " + w).strip()
                lines.append(cur)
                for li, ln in enumerate(lines):
                    pp = RR.ease((t - 0.3 - li * 0.25) / 0.5)
                    d.text((PW / 2, 290 + li * 100), ln, font=big, fill=WHITE + (int(255 * pp),), anchor="mm")
                d.text((40, 30), "ANVAR DOMLA KIMYO", font=RR.F("b", 20), fill=(255, 255, 255, 150), anchor="lm")
                yield img
    return Cover()


def build_slides(data):
    pals = ["teal", "blue", "red", "green", "purple", "amber"]
    out = []
    for i, sl in enumerate(data["pages"]):
        if sl.get("cover"):
            out.append(cover(sl.get("small", ""), sl.get("title", ""), sl.get("pal", "teal")))
            continue
        pal = sl.get("pal") if sl.get("pal") in PALS else pals[i % len(pals)]
        out.append(PageSlide(pal, str(sl.get("title", "")).upper(), sl.get("num"), sl.get("beats", []), images=data.get("_images")))
    return out
