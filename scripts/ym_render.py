"""Render video Yuran.my (talking head) dari config: thumbnail 1 s + isi + end card 1.5 s.

python3 ym_render.py <edit_dir> <assets_dir> <out_dir> <WxH> <crf>
  edit_dir   : edit/YM-F-0xx (config.json, transcript.json)
  assets_dir : raw/<raw>, work/<bokeh>, work/<face>, work/sfx/*.wav, broll/*, brand/logo_white.png
  out_dir    : tulis <ID>_master.mp4 (1080, tanpa caption), captions.ass, audio.wav, preview/final mp4, THUMB.png, plan.json
Semua masa dalam config ialah masa SUMBER; masa output = sumber + 1.0 (thumbnail).
"""
import sys, os, json, re, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ED, AS, OD, SIZE, CRF = sys.argv[1:6]
OW, OH = map(int, SIZE.split("x"))
C = json.load(open(f"{ED}/config.json"))
TR = json.load(open(f"{ED}/transcript.json"))
os.makedirs(OD, exist_ok=True)
ID = C["id"]
W, H, FPS = 1080, 1920, 30
OFF, END = 1.0, 1.5
SRC = C["src_dur"]; TOTAL = OFF + SRC + END
BLUE, ACC, BLK, GREY, WHITE = (0x2A, 0x3B, 0x8F), (0x29, 0xAB, 0xE2), (0x23, 0x1F, 0x20), (0xE7, 0xE8, 0xE9), (255, 255, 255)
DARK = (11, 11, 20)
CX = int(W * 0.44)            # pusat teks: elak jalur kanan 15% (UI TikTok)
MAXW = int(W * 0.80)
BASE = 1.06                   # reframe asas: mata naik dari ~44% ke ~40% tinggi
F = "/usr/share/fonts/opentype/inter/"
FONTS = {"x": "Inter-ExtraBold.otf", "b": "Inter-Bold.otf", "s": "Inter-SemiBold.otf", "m": "Inter-Medium.otf", "k": "Inter-Black.otf"}
_fc = {}
def font(w, s):
    k = (w, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(F + FONTS[w], int(s))
    return _fc[k]
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

# ------------------------------------------------------------------ perkataan & caption
FIX_AT = {round(float(k), 1): v for k, v in C.get("fix_at", {}).items()}
words = []
for s in TR:
    for w in s["words"]:
        raw = w["w"].strip()
        if not raw: continue
        if (raw.startswith("-") or raw.startswith(".")) and words:
            words[-1]["w"] += raw; words[-1]["e"] = w["e"]; continue
        fx = FIX_AT.get(round(w["s"], 1))
        if fx is not None:
            core = re.sub(r"[^\w\-\.]", "", raw).rstrip(".")
            raw = raw.replace(core, fx.rstrip(".")) if core else fx
            if fx.endswith(".") and not raw.endswith("."): raw += "."
        words.append(dict(w=raw, s=w["s"], e=w["e"], fix=fx is not None))
KEY = set(k.upper() for k in C["key"])
def core(w): return re.sub(r"[^\w\-\.]", "", w).strip(".").upper()

chunks, grp = [], []
for i, w in enumerate(words):
    grp.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    txt = " ".join(g["w"] for g in grp)
    brk = (nxt is None or len(grp) >= 3 or len(txt) >= 15 or re.search(r"[.,?!]$", w["w"])
           or nxt["s"] - w["e"] > 0.3 or len(txt + " " + nxt["w"]) > 20)
    if brk:
        chunks.append(dict(ws=[g["w"] for g in grp], s=grp[0]["s"], e=grp[-1]["e"])); grp = []
for k, c in enumerate(chunks):
    nxt = chunks[k + 1]["s"] if k + 1 < len(chunks) else SRC
    c["e"] = nxt if nxt - c["e"] < 0.35 else c["e"] + 0.15
    c["e"] = min(c["e"], SRC)

def ts(x):
    x = max(0, x); return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
capf = font("x", 76)
ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Cap,Inter ExtraBold,76,&H00FFFFFF,&H00FFFFFF,&H00140B0B,&H90000000,0,0,0,0,100,100,0,0,1,7,3,5,0,0,0,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
ACC_ASS = "&HE2AB29&"
caps_out = []
for c in chunks:
    parts, plain = [], []
    for w in c["ws"]:
        disp = re.sub(r"[.,]+$", "", w)
        if not disp: continue
        if core(w) in KEY:
            parts.append(f"{{\\c{ACC_ASS}}}{disp.upper()}{{\\c&HFFFFFF&}}"); plain.append(disp.upper())
        else:
            parts.append(disp); plain.append(disp)
    tw = capf.getlength(" ".join(plain))
    fs = 76 if tw <= MAXW else int(76 * MAXW / tw)
    s, e = c["s"] + OFF, c["e"] + OFF
    ass.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\an5\\pos({CX},1450)\\fs{fs}\\fscx92\\fscy92\\t(0,80,\\fscx100\\fscy100)}}" + " ".join(parts))
    caps_out.append(dict(s=round(s, 2), e=round(e, 2), text=" ".join(plain)))
open(f"{OD}/captions.ass", "w").write("\n".join(ass) + "\n")

# ------------------------------------------------------------------ muka & zoom
fj = json.load(open(f"{AS}/work/{C['face']}"))
fp = np.array(fj["pts"], float); fi = np.arange(fj["n"])
FX = np.interp(fi, fp[:, 0], fp[:, 1]); FY = np.interp(fi, fp[:, 0], fp[:, 2])
k31 = np.ones(31) / 31
FX = np.convolve(np.pad(FX, 15, mode="edge"), k31, "valid"); FY = np.convolve(np.pad(FY, 15, mode="edge"), k31, "valid")
ZK = [(z[0], z[1], z[2] if len(z) > 2 else 0.22) for z in C["zoom"]]
def zoom_at(t):
    cur = ZK[0][1]
    for s, z, d in ZK:
        if t < s: break
        prev = cur; cur = prev + (z - prev) * ease((t - s) / d)
    return cur
def punch(f, z, i):
    z = BASE * z
    fx, fy = FX[min(i, len(FX) - 1)], FY[min(i, len(FY) - 1)]
    w, h = W / z, H / z
    x0 = min(max(fx - 0.5 * w, 0), W - w); y0 = min(max(fy - 0.36 * h, 0), H - h)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
LUT = None
def grade(f):
    # jernih & cerah sedikit; kekal warna kulit (tiada anjakan hue)
    global LUT
    if LUT is None:
        x = np.arange(256) / 255.0
        LUT = (np.clip((x - 0.5) * 1.04 + 0.5 + 0.015, 0, 1) * 255 + 0.5).astype(np.uint8)
    f = cv2.LUT(f, LUT)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=1.03)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

# ------------------------------------------------------------------ lukisan overlay (RGBA sprite)
def text_sprite(lines, f, fill, stroke=12, gap=1.08, strike=None, strike_p=0.0):
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    ws = [d0.textlength(l, font=f) for l in lines]; lh = f.size * gap
    sw, sh = int(max(ws) + stroke * 4), int(lh * len(lines) + stroke * 4)
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((sw / 2 + 4, sh / 2 + 6), "\n".join(lines), font=f, fill=(0, 0, 0, 90), anchor="mm", align="center", spacing=lh - f.size, stroke_width=stroke)
    d.text((sw / 2, sh / 2), "\n".join(lines), font=f, fill=fill + (255,), anchor="mm", align="center", spacing=lh - f.size, stroke_width=stroke, stroke_fill=DARK + (255,))
    if strike and strike_p > 0:
        x0, x1 = sw / 2 - ws[0] / 2 - 10, sw / 2 + ws[0] / 2 + 10
        xe = x0 + (x1 - x0) * strike_p
        d.line((x0, sh / 2 + 10, xe, sh / 2 + 10 - 16 * strike_p), fill=(0xE5, 0x48, 0x4D, 255), width=18)
    return im

def fit_font(w, size, lines, maxw=MAXW):
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    while size > 30 and max(d0.textlength(l, font=font(w, size)) for l in lines) > maxw: size -= 4
    return font(w, size)

def pill_sprite(text, size, bg=BLUE, fg=WHITE):
    f = font("b", size); d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    tw = d0.textlength(text, font=f); pw, ph = int(tw + size * 1.5), int(size * 2.0)
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=ph // 2, fill=bg + (255,))
    d.text((pw / 2, ph / 2), text, font=f, fill=fg + (255,), anchor="mm")
    return im

def panel(w, h, fill=(255, 255, 255, 240), r=34):
    im = Image.new("RGBA", (w + 24, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 20, w + 12, h + 20), radius=r, fill=(0, 0, 0, 60))
    im = im.filter(ImageFilter.GaussianBlur(8)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, w + 12, h + 12), radius=r, fill=fill)
    return im, d, 12

CARD_X0, CARD_X1 = 60, int(W * 0.84)
def card_sprite(title, items, alphas):
    fw = font("s", 44); ft = font("b", 38)
    w = CARD_X1 - CARD_X0; h = 36 + (64 if title else 0) + 70 * len(items) + 14
    im, d, o = panel(w, h)
    y = o + 30
    if title: d.text((o + 36, y), title, font=ft, fill=BLUE + (255,)); y += 64
    for it, a in zip(items, alphas):
        if a <= 0: continue
        A = int(255 * a)
        d.text((o + 36, y + 2), it.get("mark", "✓"), font=fw, fill=ACC + (A,))
        d.text((o + 100, y), it["text"], font=fw, fill=BLK + (A,)); y += 70
    return im

def chat_sprite(items, alphas, title=None):
    fw = font("s", 42); fl = font("m", 28)
    w = CARD_X1 - CARD_X0; rows = []
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    for it in items:
        who = it["who"]; txt = it["text"]
        if who == "komen":   # bungkus teks panjang
            words_, lines, cur = txt.split(), [], ""
            for wd in words_:
                if d0.textlength(cur + " " + wd, font=fw) > w - 180: lines.append(cur.strip()); cur = wd
                else: cur += " " + wd
            lines.append(cur.strip()); rows.append((who, lines, 60 * len(lines) + 150))
        else:
            rows.append((who, [txt], 120 if who in ("kita", "ibu") else 80))
    th = 70 if title else 0
    im = Image.new("RGBA", (w + 24, th + sum(r[2] for r in rows) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 12
    if title:
        d.rounded_rectangle((12, y, 12 + d0.textlength(title, font=font("b", 36)) + 110, y + 58), radius=29, fill=BLUE + (255,))
        # ikon gelembung komen ringkas
        d.ellipse((30, y + 13, 62, y + 43), outline=WHITE + (255,), width=5); d.polygon([(36, y + 38), (32, y + 52), (48, y + 41)], fill=WHITE + (255,))
        d.text((76, y + 29), title, font=font("b", 36), fill=WHITE + (255,), anchor="lm"); y += th
    for (who, lines, rh), a in zip(rows, alphas):
        if a <= 0: y += rh; continue
        A = int(255 * a); dy = int((1 - a) * 18)
        if who in ("kita", "ibu"):
            tw = d0.textlength(lines[0], font=fw); bw = int(tw + 70); bh = 84
            lab = "Kita" if who == "kita" else "Ibu bapa"
            if who == "kita":
                x1 = 12 + w; x0 = x1 - bw; col, fg = BLUE, WHITE
                d.text((x1 - 10, y + dy), lab, font=fl, fill=(255, 255, 255, A), anchor="ra", stroke_width=3, stroke_fill=DARK + (A,))
            else:
                x0 = 12; x1 = x0 + bw; col, fg = WHITE, BLK
                d.text((x0 + 10, y + dy), lab, font=fl, fill=(255, 255, 255, A), anchor="la", stroke_width=3, stroke_fill=DARK + (A,))
            yb = y + 34 + dy
            d.rounded_rectangle((x0, yb, x1, yb + bh), radius=30, fill=col + (A,))
            d.text(((x0 + x1) / 2, yb + bh / 2), lines[0], font=fw, fill=fg + (A,), anchor="mm")
        elif who == "status":
            fs = font("s", 36); tw = d0.textlength(lines[0], font=fs); bw = int(tw + 60)
            x0 = 12 + (w - bw) // 2
            d.rounded_rectangle((x0, y + dy, x0 + bw, y + 60 + dy), radius=30, fill=GREY + (int(A * 0.95),))
            d.text((x0 + bw / 2, y + 30 + dy), lines[0], font=fs, fill=(0x55, 0x5B, 0x6E, A), anchor="mm")
        else:   # komen
            d.rounded_rectangle((12, y + dy, 12 + w, y + rh - 20 + dy), radius=30, fill=(255, 255, 255, int(240 * a)))
            for j, ln in enumerate(lines): d.text((48, y + 30 + j * 60 + dy), ln, font=fw, fill=BLK + (A,))
            yi = y + 30 + len(lines) * 60 + 10 + dy
            d.rounded_rectangle((40, yi, w - 110, yi + 64), radius=32, fill=GREY + (A,))
            d.text((70, yi + 32), "Tulis komen…", font=font("m", 32), fill=(0x80, 0x86, 0x94, A), anchor="lm")
            d.ellipse((w - 92, yi, w - 28, yi + 64), fill=ACC + (A,))
            d.polygon([(w - 76, yi + 18), (w - 40, yi + 32), (w - 76, yi + 46)], fill=WHITE + (A,))
        y += rh
    return im

def week_sprite(p):
    days = ["Isn", "Sel", "Rab", "Kha", "Jum"]; w = CARD_X1 - CARD_X0
    im, d, o = panel(w, 230)
    d.text((o + 36, o + 26), "Seminggu", font=font("b", 38), fill=BLUE + (255,))
    cw = (w - 72 - 4 * 18) / 5
    for j, dn in enumerate(days):
        x0 = o + 36 + j * (cw + 18); y0 = o + 90
        fill = max(0.0, min(1.0, p * 5 - j))
        d.rounded_rectangle((x0, y0, x0 + cw, y0 + 110), radius=18, fill=GREY + (255,))
        if fill > 0:
            d.rounded_rectangle((x0, y0 + 110 * (1 - fill), x0 + cw, y0 + 110), radius=18, fill=ACC + (255,))
        d.text((x0 + cw / 2, y0 + 55), dn, font=font("b", 34), fill=(BLK if fill < 0.5 else WHITE) + (255,), anchor="mm")
    return im

def quote_sprite(lines):
    w = CARD_X1 - CARD_X0; fq = font("m", 42)
    im, d, o = panel(w, 70 * len(lines) + 56, fill=GREY + (245,))
    for j, ln in enumerate(lines): d.text((o + 40, o + 28 + j * 70), ln, font=fq, fill=BLK + (255,))
    return im

# ------------------------------------------------------------------ overlay pada masa t
OVS = C["ov"]
LABEL = C["label"]
_cache = {}
def ov_state(o, t):
    """Pulang (sprite PIL, anchor (x,y), mode anchor) untuk overlay o pada masa sumber t."""
    ty = o["type"]
    if ty == "big":
        col = ACC if o.get("color") == "acc" else WHITE
        lines = o["text"].split("\n")
        f = fit_font("x", o.get("size", 128), lines)
        sp = 0.0
        if "strike_t" in o: sp = round(ease((t - o["strike_t"]) / 0.22), 2)
        key = ("big", o["text"], sp)
        if key not in _cache:
            im = text_sprite(lines, f, col, strike=o.get("strike_t"), strike_p=sp)
            if o.get("sub"):
                sub = text_sprite([o["sub"]], font("x", 62), ACC if col == WHITE else WHITE, stroke=9)
                c2 = Image.new("RGBA", (max(im.width, sub.width), im.height + sub.height - 20), (0, 0, 0, 0))
                c2.alpha_composite(im, ((c2.width - im.width) // 2, 0)); c2.alpha_composite(sub, ((c2.width - sub.width) // 2, im.height - 20))
                im = c2
            _cache[key] = im
        return _cache[key], (CX, int(H * o["y"])), "c"
    if ty == "pill":
        key = ("pill", o["text"])
        if key not in _cache: _cache[key] = pill_sprite(o["text"], o.get("size", 40), bg=ACC)
        return _cache[key], (CX, int(H * o["y"])), "c"
    if ty == "timer":
        v = int((t - o["s"]) * o.get("speed", 20)); txt = f"MASA {v // 60:02d}:{v % 60:02d}"
        return pill_sprite(txt, 40, bg=BLUE), (CARD_X1, int(H * 0.06)), "tr"
    if ty in ("card", "chat"):
        al = tuple(round(ease((t - it["t"]) / 0.22), 2) for it in o["items"])
        key = (ty, id(o), al)
        if key not in _cache:
            _cache[key] = card_sprite(o.get("title"), o["items"], al) if ty == "card" else chat_sprite(o["items"], al, o.get("title"))
        return _cache[key], (CARD_X0 - 12, int(H * o["y"])), "tl"
    if ty == "week":
        p = round(ease((t - o["s"]) / max(0.3, o["e"] - o["s"] - 0.3)), 2)
        key = ("week", p)
        if key not in _cache: _cache[key] = week_sprite(p)
        return _cache[key], (CARD_X0 - 12, int(H * o["y"])), "tl"
    if ty == "quote":
        key = ("quote", id(o))
        if key not in _cache: _cache[key] = quote_sprite(o["lines"])
        return _cache[key], (CARD_X0 - 12, int(H * o["y"])), "tl"
    raise ValueError(ty)

def blend(frame, im, a, sc, anchor, mode):
    if a <= 0.01: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    x, y = anchor; w, h = im.size
    if mode == "c": x -= w // 2; y -= h // 2
    elif mode == "tr": x -= w
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    arr = np.asarray(im)[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    al = arr[..., 3:4] / 255 * a
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    rgb = arr[..., 2::-1]
    frame[y0:y1, x0:x1] = (roi * (1 - al) + rgb * al).astype(np.uint8)

def anim(t, s, e, pop=True):
    if t < s or t >= e: return 0, 1
    a = min(1.0, (t - s) / 0.15, (e - t) / 0.15)
    sc = 1.0 if not pop else 0.86 + 0.14 * ease((t - s) / 0.18)
    return a, sc

LABEL_SP = pill_sprite(LABEL["text"], 38)

# ------------------------------------------------------------------ B-roll
BR = C["broll"]
class Broll:
    def __init__(self, b):
        self.b = b; p = f"{AS}/broll/{b['file']}"
        if b["kind"] == "image":
            self.img = cv2.imread(p)
        else:
            self.cap = cv2.VideoCapture(p); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
            self.cap.set(cv2.CAP_PROP_POS_MSEC, b["t0"] * 1000); self.pos = b["t0"]; self.last = None
    def src(self, t):
        if self.b["kind"] == "image": return self.img
        want = self.b["t0"] + (t - self.b["s"])
        while self.last is None or self.pos < want:
            ok, f = self.cap.read()
            if not ok: break
            self.last = f; self.pos += 1 / self.fps
        return self.last
    def frame(self, t):
        b = self.b; s = self.src(t).copy(); sh, sw = s.shape[:2]
        for (x0, y0, x1, y1) in b.get("blur", []):     # blur RINGAN: sistem masih nampak
            X0, Y0, X1, Y1 = int(x0 * sw), int(y0 * sh), int(x1 * sw), int(y1 * sh)
            s[Y0:Y1, X0:X1] = cv2.GaussianBlur(s[Y0:Y1, X0:X1], (0, 0), max(2.5, sw / 300))
        # latar: versi kabur & gelap (cover)
        sc = max(W / sw, H / sh); bg = cv2.resize(s, (int(sw * sc) + 1, int(sh * sc) + 1))
        oy, ox = (bg.shape[0] - H) // 2, (bg.shape[1] - W) // 2
        bg = cv2.GaussianBlur(bg[oy:oy + H, ox:ox + W], (0, 0), 40)
        bg = (bg.astype(np.float32) * 0.55 + np.array(BLUE[::-1], np.float32) * 0.18).astype(np.uint8)
        prog = (t - b["s"]) / (b["e"] - b["s"])
        kb = 1.0 + (0.06 * prog if b["kind"] == "image" else 0.03 * prog)
        fw = int(W * b.get("scale", 0.70) * kb); fh = int(fw * sh / sw)
        if fh > H * 0.70 * kb: fh = int(H * 0.70 * kb); fw = int(fh * sw / sh)
        fg = cv2.resize(s, (fw, fh), interpolation=cv2.INTER_AREA)
        cx = int(W * 0.47); x0 = cx - fw // 2
        y0 = int(H * 0.07) if fh > H * 0.5 else int(H * 0.40) - fh // 2
        m = np.zeros((fh, fw), np.uint8); r = 36
        cv2.rectangle(m, (r, 0), (fw - r, fh), 255, -1); cv2.rectangle(m, (0, r), (fw, fh - r), 255, -1)
        for (px, py) in [(r, r), (fw - r, r), (r, fh - r), (fw - r, fh - r)]: cv2.circle(m, (px, py), r, 255, -1, cv2.LINE_AA)
        sh_ = cv2.GaussianBlur(np.pad(m, 30), (0, 0), 14).astype(np.float32) / 255 * 0.45
        X0, Y0 = x0 - 30, y0 - 18
        roi = bg[Y0:Y0 + sh_.shape[0], X0:X0 + sh_.shape[1]].astype(np.float32)
        bg[Y0:Y0 + sh_.shape[0], X0:X0 + sh_.shape[1]] = (roi * (1 - sh_[..., None][:roi.shape[0], :roi.shape[1]])).astype(np.uint8)
        mf = m.astype(np.float32)[..., None] / 255
        bg[y0:y0 + fh, x0:x0 + fw] = (bg[y0:y0 + fh, x0:x0 + fw] * (1 - mf) + fg * mf).astype(np.uint8)
        for co in b.get("callout", []):
            a = ease((t - b["s"] - co[4]) / 0.25)
            if a <= 0: continue
            ov = bg.copy()
            cv2.rectangle(ov, (x0 + int(co[0] * fw), y0 + int(co[1] * fh)), (x0 + int(co[2] * fw), y0 + int(co[3] * fh)), ACC[::-1], 9, cv2.LINE_AA)
            bg = cv2.addWeighted(ov, a, bg, 1 - a, 0)
        return bg
BRS = [Broll(b) for b in BR]

# ------------------------------------------------------------------ thumbnail & end card
VSRC = os.environ.get("SRCV", f"{AS}/work/{C['bokeh']}")   # SRCV: ujian tanpa bokeh
LOGO = Image.open(f"{AS}/brand/logo_white.png").convert("RGBA")
def bgr(im): return cv2.cvtColor(np.asarray(im.convert("RGB")), cv2.COLOR_RGB2BGR)

def thumb_frame():
    cap = cv2.VideoCapture(VSRC); cap.set(cv2.CAP_PROP_POS_MSEC, C["thumb_t"] * 1000)
    ok, f = cap.read(); i = int(C["thumb_t"] * FPS)
    f = grade(punch(f, 1.0, i))
    # hook di bawah paras hidung (komen Farhan: terlalu tinggi, terpotong di feed)
    y0 = int(H * C.get("thumb_y", 0.52))
    g = np.concatenate([np.linspace(0, 0.5, int(H * 0.08)), np.full(H - y0 + int(H * 0.04) - int(H * 0.08), 0.5)])[:, None, None]
    a0 = y0 - int(H * 0.04)
    f[a0:a0 + len(g)] = (f[a0:a0 + len(g)] * (1 - g[:H - a0])).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA")
    lines = C["hook"]; fh = fit_font("k", 124, lines, int(W * 0.82))
    y = y0
    for ln in lines:
        sp = text_sprite([ln], fh, ACC if ln in C["hook_key"] else WHITE, stroke=14, gap=1.0)
        im.alpha_composite(sp, (CX - sp.width // 2, y)); y += int(fh.size * 1.12)
    return bgr(im)

def end_frame(k):
    """k = saat sejak end card mula."""
    im = Image.new("RGBA", (W, H), BLUE + (255,)); d = ImageDraw.Draw(im)
    E = C["end"]; cx = int(W * 0.47)
    def fa(t0): return ease((k - t0) / 0.25)
    if E["type"] == "dm":
        lw = 520; lg = LOGO.resize((lw, int(lw * LOGO.height / LOGO.width)), Image.LANCZOS)
        a = fa(0); lg2 = lg.copy(); lg2.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(lg2, (cx - lw // 2, int(H * 0.25)))
        d.text((cx, int(H * 0.47)), "Cara MUDAH Urus Yuran", font=font("b", 62), fill=WHITE + (int(255 * fa(0.15)),), anchor="mm")
        p = pill_sprite(E["cta"], 44, bg=ACC); p.putalpha(p.getchannel("A").point(lambda v: int(v * fa(0.3))))
        im.alpha_composite(p, (cx - p.width // 2, int(H * 0.535)))
        d.text((cx, int(H * 0.66)), "hello@yuran.my", font=font("s", 48), fill=GREY + (int(255 * fa(0.4)),), anchor="mm")
    else:   # ruang komen
        lw = 380; lg = LOGO.resize((lw, int(lw * LOGO.height / LOGO.width)), Image.LANCZOS)
        im.alpha_composite(lg, (cx - lw // 2, int(H * 0.12)))
        d.text((cx, int(H * 0.285)), "Cara MUDAH Urus Yuran", font=font("b", 54), fill=WHITE + (255,), anchor="mm")
        pw, ph = 860, 520; x0, y0 = cx - pw // 2, int(H * 0.34)
        a = fa(0.1); A = int(255 * a)
        d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), radius=40, fill=(255, 255, 255, A))
        d.rounded_rectangle((x0 + 40, y0 + 40, x0 + 260, y0 + 100), radius=30, fill=BLUE + (A,))
        d.ellipse((x0 + 60, y0 + 54, x0 + 92, y0 + 84), outline=WHITE + (A,), width=5)
        d.polygon([(x0 + 66, y0 + 80), (x0 + 62, y0 + 94), (x0 + 78, y0 + 83)], fill=WHITE + (A,))
        d.text((x0 + 108, y0 + 70), "Komen", font=font("b", 38), fill=WHITE + (A,), anchor="lm")
        for j, ln in enumerate(["Berapa lama anda ambil masa", "untuk update payment?"]):
            d.text((x0 + 44, y0 + 140 + j * 64), ln, font=font("b", 50), fill=BLK + (A,))
        yi = y0 + 330
        d.rounded_rectangle((x0 + 40, yi, x0 + pw - 140, yi + 100), radius=50, fill=GREY + (A,))
        d.text((x0 + 80, yi + 50), "Tulis komen…", font=font("m", 42), fill=(0x80, 0x86, 0x94, A), anchor="lm")
        if int(k * 2.5) % 2 == 0:   # kursor berkelip: jemput penonton menulis komen
            d.line((x0 + 72, yi + 26, x0 + 72, yi + 74), fill=ACC + (A,), width=5)
        d.ellipse((x0 + pw - 120, yi, x0 + pw - 20, yi + 100), fill=ACC + (A,))
        d.polygon([(x0 + pw - 92, yi + 28), (x0 + pw - 42, yi + 50), (x0 + pw - 92, yi + 72)], fill=WHITE + (A,))
        d.text((cx, int(H * 0.69)), "hello@yuran.my", font=font("s", 46), fill=GREY + (int(255 * fa(0.3)),), anchor="mm")
    return bgr(im)

def compose(f, t, i):
    out = grade(punch(f, zoom_at(t), i))
    inb = False
    for B in BRS:
        b = B.b
        if b["s"] <= t < b["e"]:
            a = min(1.0, (t - b["s"]) / 0.15, (b["e"] - t) / 0.15); inb = True
            bf = B.frame(t); out = cv2.addWeighted(bf, a, out, 1 - a, 0) if a < 1 else bf
    a, sc = anim(t, LABEL["s"], LABEL["e"], pop=False)
    blend(out, LABEL_SP, a, 1, (60, int(H * 0.06)), "tl")
    for o in OVS:
        if not (o["s"] <= t < o["e"]): continue
        if inb and o["type"] != "timer": continue      # B-roll bersih: hanya caption (& jam randik)
        sp, anc, mode = ov_state(o, t)
        a, sc = anim(t, o["s"], o["e"], pop=o["type"] in ("big", "pill"))
        blend(out, sp, a, sc, anc, mode)
    return out

# ---- mod ujian: FRAMES="2.5,14.0,end0.5,thumb" -> PNG (tanpa caption) lalu keluar
if os.environ.get("FRAMES"):
    src_v = VSRC
    for tok in os.environ["FRAMES"].split(","):
        if tok == "thumb": im = thumb_frame()
        elif tok.startswith("end"): im = end_frame(float(tok[3:]))
        else:
            t = float(tok); cp = cv2.VideoCapture(src_v); cp.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cp.read()
            for B in BRS:     # B-roll video: mula semula dari t0
                if B.b["kind"] == "video": B.cap.set(cv2.CAP_PROP_POS_MSEC, (B.b["t0"] + max(0, t - B.b["s"])) * 1000); B.pos = B.b["t0"] + max(0, t - B.b["s"]); B.last = None
            im = compose(f, t, int(t * FPS))
        cv2.imwrite(f"{OD}/test_{tok}.png", cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA))
    sys.exit(0)

# ------------------------------------------------------------------ render video (master 1080, tanpa caption)
master = f"{OD}/{ID}_master.mp4"
if os.environ.get("REUSE") != "1" or not os.path.exists(master):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", master], stdin=subprocess.PIPE)
    th = thumb_frame(); cv2.imwrite(f"{OD}/{ID}_THUMB.png", th)
    for _ in range(int(OFF * FPS)): enc.stdin.write(th.tobytes())
    cap = cv2.VideoCapture(f"{AS}/work/{C['bokeh']}")
    n = int(round(SRC * FPS)); last = th
    for i in range(n):
        ok, f = cap.read()
        if not ok: f = prev_raw
        prev_raw = f
        t = i / FPS
        out = compose(f, t, i)
        last = out; enc.stdin.write(out.tobytes())
        if i % 300 == 0: print(ID, "frame", i, "/", n, flush=True)
    for j in range(int(round(END * FPS))):
        ef = end_frame(j / FPS); xa = min(1.0, j / 6)
        enc.stdin.write((cv2.addWeighted(ef, xa, last, 1 - xa, 0) if xa < 1 else ef).tobytes())
    enc.stdin.close(); enc.wait()

# ------------------------------------------------------------------ audio
def lufs(p):
    r = subprocess.run(["ffmpeg", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", r)[-1]); tp = re.findall(r"Peak:\s+(-?[0-9.inf]+) dBFS", r)
    return I, (float(tp[-1]) if tp else None)
voice = f"{OD}/voice.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{AS}/raw/{C['raw']}", "-af",
                f"highpass=f=70,afftdn=nr=10:nf=-40,adelay={int(OFF*1000)}|{int(OFF*1000)},apad=whole_dur={TOTAL}",
                "-ac", "2", "-ar", "48000", "-t", str(TOTAL), voice], check=True)
Iv, _ = lufs(voice)
music = f"{OD}/music.wav"
subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ym_music.py"), music, str(TOTAL), str(sum(map(ord, ID)) % 97)], check=True, capture_output=True)
Im, _ = lufs(music)
gm = (Iv - 24.0) - Im       # muzik ~24 dB bawah suara, + ducking semasa bercakap
inputs = ["-i", voice, "-i", music]
flt = ["[0:a]asplit=2[v][vsc]",
       f"[1:a]volume={gm:.2f}dB,volume='if(gte(t,{OFF+SRC:.2f}),2.0,1)':eval=frame,aresample=48000[m0]",
       "[m0][vsc]sidechaincompress=threshold=0.02:ratio=3:attack=30:release=500[m]"]
mix = ["[v]", "[m]"]
VOL = {"pop": 0.22, "whoosh": 0.16, "ding": 0.12, "tick": 0.16, "click": 0.3}
for k, (tt, nm) in enumerate(C["sfx"]):
    inputs += ["-i", f"{AS}/work/sfx/{nm}.wav"]; d = int((tt + OFF) * 1000)
    flt.append(f"[{k+2}:a]aformat=channel_layouts=stereo,aresample=48000,volume={VOL.get(nm, 0.2)},adelay={d}|{d}[s{k}]"); mix.append(f"[s{k}]")
k2 = len(C["sfx"]) + 2
inputs += ["-i", f"{AS}/work/sfx/whoosh.wav"]; d = int((OFF + SRC - 0.15) * 1000)
flt.append(f"[{k2}:a]aformat=channel_layouts=stereo,aresample=48000,volume=0.14,adelay={d}|{d}[se]"); mix.append("[se]")
flt.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first[a]")
pre = f"{OD}/audio_pre.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(flt), "-map", "[a]", "-t", str(TOTAL), "-ar", "48000", pre], check=True)
I1, _ = lufs(pre)
aud = f"{OD}/audio.wav"
lim, gain = 0.78, -14.0 - I1
for _ in range(6):   # ulang sehingga true peak <= -1.1 dBTP dan ~-14 LUFS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", f"volume={gain:.2f}dB,alimiter=limit={lim:.3f}:level=false:attack=0.5:release=80",
                    "-ar", "48000", aud], check=True)
    I2, TP = lufs(aud)
    if (TP is None or TP <= -1.1) and I2 >= -14.6: break
    if TP is not None and TP > -1.1: lim *= 10 ** ((-1.3 - TP) / 20)
    if I2 < -14.6: gain += (-14.0 - I2)
print(ID, f"audio I={I2} LUFS TP={TP} dBTP (voice {Iv:.1f}, music gain {gm:.1f} dB)")

# ------------------------------------------------------------------ output
outmp4 = f"{OD}/{ID}_{C['topik']}_{'PREVIEW' if OW < 1080 else 'FINAL'}.mp4"
vf = f"ass={OD}/captions.ass" + (f",scale={OW}:{OH}:flags=lanczos" if (OW, OH) != (W, H) else "")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", master, "-i", aud, "-vf", vf, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", CRF, "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", outmp4], check=True)

plan = dict(id=ID, offset=OFF, src_dur=SRC, end_card=END, total=round(TOTAL, 2), caps=caps_out,
            words=[dict(w=w["w"], s=round(w["s"] + OFF, 2), e=round(w["e"] + OFF, 2), fix=w["fix"]) for w in words],
            audio=dict(I=I2, TP=TP, voice_I=round(Iv, 1), music_gain=round(gm, 1)), out=os.path.basename(outmp4))
json.dump(plan, open(f"{OD}/plan.json", "w"), ensure_ascii=False, indent=1)
print("OK", outmp4, round(TOTAL, 2))
