"""Bina video Yuran.my dari rakaman MENTAH (talking head): potong ikut transkrip, reframe 9:16, caption, B-roll, end card.

python3 ym_build.py <edit_dir> <work_dir> <out.mp4> <thumb.png> <WxH> <crf>

<edit_dir> (cth. edit/YM-F-022): config.json, transcript.json (Whisper, masa SUMBER).
<work_dir>: raw/<src>, br/<fail B-roll>, brand/logo_white.png. SFX dari edit/sfx (dijana sendiri, scripts/sfx.py).
Tulis ke <edit_dir>: plan.json (semua masa ikut video OUTPUT), captions.ass.
Peraturan: thumbnail 1 s di depan, isi, end card 1.5 s. Senyap > 0.3 s dibuang, padding 0.1 s.
"""
import sys, os, re, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ED, WD, OUT, THUMB, SIZE, CRF = sys.argv[1:7]
OW, OH = map(int, SIZE.split("x"))
C = json.load(open(f"{ED}/config.json"))
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFXD = f"{REPO}/edit/sfx"
FPS, W, H = 30, 1080, 1920
OFF, END = 1.0, 1.5
BLUE, ACC = (0x2A, 0x3B, 0x8F), (0x29, 0xAB, 0xE2)
FONT = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
REUSE = os.environ.get("REUSE") == "1"
TMP = f"{WD}/tmp"; os.makedirs(TMP, exist_ok=True)

# ---------- 1. perkataan + pembetulan ejaan ----------
tr = json.load(open(f"{ED}/transcript.json"))
FIX = C.get("fix", {})
FIX_AT = {round(float(k), 2): v for k, v in C.get("fix_at", {}).items()}
words = []
for s in tr:
    for w in s["words"]:
        raw = w["w"].strip(); orig = raw
        core = re.sub(r"[^\w\-]", "", raw)
        if round(w["s"], 2) in FIX_AT:
            raw = FIX_AT[round(w["s"], 2)]          # ganti token penuh ("" = buang)
        elif core.lower() in FIX:
            raw = raw.replace(core, FIX[core.lower()])
        if raw.startswith("-") and words and abs(w["s"] - words[-1]["e"]) < 1.2:
            words[-1]["t"] += raw; words[-1]["e"] = w["e"]; continue
        words.append(dict(t=raw, s=w["s"], e=w["e"], orig=orig if raw != orig else None))
words = [w for w in words if w["t"]]

# ---------- 2. EDL: perkataan dalam julat, pecah pada senyap > 0.3 s ----------
RANGES = C["ranges"]
def rng_of(w):
    for k, (a, b) in enumerate(RANGES):
        if a <= w["s"] < b:
            return k
    return None
kept = [dict(w, r=rng_of(w)) for w in words if rng_of(w) is not None]
pieces = []
for w in kept:
    if pieces and pieces[-1]["r"] == w["r"] and w["s"] - pieces[-1]["w"][-1]["e"] <= 0.3:
        pieces[-1]["w"].append(w)
    else:
        pieces.append(dict(r=w["r"], w=[w]))
allw = sorted(words, key=lambda x: x["s"])
for p in pieces:
    a, b = p["w"][0]["s"] - 0.1, p["w"][-1]["e"] + 0.12
    prev = [x["e"] for x in allw if x["e"] <= p["w"][0]["s"] + 1e-3 and x not in p["w"]]
    nxt = [x["s"] for x in allw if x["s"] >= p["w"][-1]["e"] - 1e-3 and x not in p["w"]]
    if prev: a = max(a, prev[-1] + 0.02)
    if nxt: b = min(b, nxt[0] - 0.02)
    p["a"], p["b"] = round(max(0, a), 3), round(b, 3)
t = 0.0
for p in pieces:
    p["o"] = t; t += p["b"] - p["a"]
SRC_DUR = round(t, 3)
TOTAL = OFF + SRC_DUR + END

def s2o(x):
    """masa sumber -> masa isi (tanpa OFF)."""
    for p in pieces:
        if p["a"] - 0.05 <= x <= p["b"] + 0.05:
            return p["o"] + min(max(x, p["a"]), p["b"]) - p["a"]
    best = min(pieces, key=lambda p: min(abs(x - p["a"]), abs(x - p["b"])))
    return best["o"] + (0 if x < best["a"] else best["b"] - best["a"])

for w in kept:
    w["os"], w["oe"] = s2o(w["s"]), s2o(w["e"])

# ---------- 3. potong video + audio sumber ----------
SRC = f"{WD}/raw/{C['src']}"
cutv, cuta = f"{TMP}/cut.mp4", f"{TMP}/cut.wav"
if not REUSE:
    fc, cat = [], ""
    for k, p in enumerate(pieces):
        d = p["b"] - p["a"]
        fc.append(f"[0:v]trim={p['a']}:{p['b']},setpts=PTS-STARTPTS,fps={FPS}[v{k}]")
        fc.append(f"[0:a]atrim={p['a']}:{p['b']},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.015:.3f}:d=0.015[a{k}]")
        cat += f"[v{k}][a{k}]"
    fc.append(f"{cat}concat=n={len(pieces)}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", ";".join(fc), "-map", "[v]",
                    "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-an", cutv,
                    "-map", "[a]", "-ar", "48000", "-ac", "1", cuta], check=True)

# ---------- 4. jejak kepala (warna tudung) per frame, licin dalam setiap potongan ----------
cap = cv2.VideoCapture(cutv)
frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
N = len(frames); SH, SW = frames[0].shape[:2]
fx, fy = np.zeros(N), np.zeros(N)
for i, f in enumerate(frames):
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] > 135) & (hsv[..., 0] < 175) & (hsv[..., 1] > 110) & (hsv[..., 2] > 60)).astype(np.uint8)
    m[:, :int(SW * .22)] = 0; m[:, int(SW * .8):] = 0; m[:int(SH * .2)] = 0; m[int(SH * .75):] = 0
    rows = np.where(m.sum(1) > 15)[0]
    if len(rows):
        top = rows[0]; ys, xs = np.nonzero(m[top:top + int(SH * .08)])
        fx[i], fy[i] = xs.mean(), top + SH * .07
    else:
        fx[i], fy[i] = (fx[i - 1], fy[i - 1]) if i else (SW / 2, SH * .42)
bounds = [int(round(p["o"] * FPS)) for p in pieces] + [N]
for k in range(len(pieces)):
    a, b = bounds[k], min(bounds[k + 1], N)
    if b - a < 2: continue
    for arr in (fx, fy):   # median kuat + purata 0.5 s: kamera tenang, tiada lompat
        seg = arr[a:b].copy(); med = np.median(seg)
        seg = np.clip(seg, med - 40, med + 40)
        kk = min(15, (b - a) // 2 * 2 + 1)
        arr[a:b] = np.convolve(np.pad(seg, kk // 2, mode="edge"), np.ones(kk) / kk, "valid")

ZB, ZP = C["zoom"]["base"], C["zoom"]["punch"]
for k, p in enumerate(pieces):
    p["z"] = ZP if k % 3 == 2 else ZB          # punch-in setiap 3 potongan

def piece_at(i):
    for k in range(len(pieces)):
        if bounds[k] <= i < bounds[k + 1]: return pieces[k]
    return pieces[-1]

def grade(f):
    x = f.astype(np.float32) / 255
    x = np.clip((x - 0.5) * 1.05 + 0.5 + 0.02, 0, 1)
    g = x.mean(axis=2, keepdims=True)
    x = np.clip(g + (x - g) * 1.04, 0, 1)
    return (x * 255 + 0.5).astype(np.uint8)

def frame_out(i, z=None):
    f = frames[min(i, N - 1)]
    z = z or piece_at(i)["z"]
    w, h = SW / z, SH / z
    x0 = min(max(fx[i] - w / 2, 0), SW - w)
    y0 = min(max(fy[i] - 0.34 * h, 0), SH - h)
    M = np.float32([[W / w, 0, -x0 * W / w], [0, H / h, -y0 * H / h]])
    o = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    bl = cv2.GaussianBlur(o, (0, 0), 1.6)
    o = cv2.addWeighted(o, 1.45, bl, -0.45, 0)         # unsharp: lawan lembut dari upscale
    return grade(o)

# ---------- 5. B-roll ----------
BR = []
for b in C.get("broll", []):
    b = dict(b); b["os"], b["oe"] = s2o(b["s"]), s2o(b["e"]); BR.append(b)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ym_anim
AN = [dict(a, os=s2o(a["s"]), oe=s2o(a["e"])) for a in C.get("anims", [])]

def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    return np.array(m).astype(np.float32)[..., None] / 255

def bg_blue():
    yy = np.linspace(0, 1, H)[:, None, None]
    c1, c2 = np.array(BLUE[::-1], np.float32), np.array((0x1E, 0x2B, 0x6E)[::-1], np.float32)
    return np.broadcast_to(c1 * (1 - yy) + c2 * yy, (H, W, 3)).astype(np.uint8).copy()

BGB = bg_blue()
class Screen:
    def __init__(s, b):
        s.b = b; s.cap = cv2.VideoCapture(f"{WD}/br/{b['file']}"); s.cap.set(cv2.CAP_PROP_POS_MSEC, b["at"] * 1000)
        s.last = None
    def frame(s, tt):
        ok, f = s.cap.read()
        if not ok: f = s.last
        s.last = f
        f = f.copy()
        for x0, y0, x1, y1 in s.b.get("blur", []):
            f[y0:y1, x0:x1] = cv2.GaussianBlur(f[y0:y1, x0:x1], (0, 0), 14)
        f = f[s.b["crop_y"][0]:s.b["crop_y"][1]]               # buang jalur hitam rakaman skrin
        sh = 1240; sw = int(f.shape[1] * sh / f.shape[0])
        f = cv2.resize(f, (sw, sh), interpolation=cv2.INTER_AREA)
        o = BGB.copy(); bz = 18
        x0, y0 = (W - sw) // 2 - 80, 190                    # sedikit ke kiri: elak jalur kanan 15%
        ph = np.zeros((sh + 2 * bz, sw + 2 * bz, 3), np.uint8); ph[:] = (0x23, 0x1F, 0x20)[::-1]
        pm = rounded_mask(sw + 2 * bz, sh + 2 * bz, 56)
        reg = o[y0 - bz:y0 + sh + bz, x0 - bz:x0 + sw + bz].astype(np.float32)
        o[y0 - bz:y0 + sh + bz, x0 - bz:x0 + sw + bz] = (reg * (1 - pm) + ph * pm).astype(np.uint8)
        sm = rounded_mask(sw, sh, 40)
        reg = o[y0:y0 + sh, x0:x0 + sw].astype(np.float32)
        o[y0:y0 + sh, x0:x0 + sw] = (reg * (1 - sm) + f * sm).astype(np.uint8)
        return o

class Still:
    def __init__(s, b):
        im = cv2.imread(f"{WD}/br/{b['file']}"); x0, y0, x1, y1 = b["crop"]; s.im = im[y0:y1, x0:x1]; s.b = b
    def frame(s, tt):
        d = s.b["oe"] - s.b["os"]; z = 1.0 + 0.08 * tt / d          # Ken Burns perlahan
        ih, iw = s.im.shape[:2]; sc = max(W / iw, H / ih) * z
        r = cv2.resize(s.im, (int(iw * sc), int(ih * sc)), interpolation=cv2.INTER_CUBIC)
        y0 = (r.shape[0] - H) // 2; x0 = (r.shape[1] - W) // 2
        return grade(r[y0:y0 + H, x0:x0 + W])

# ---------- 6. end card ----------
def end_card():
    im = Image.fromarray(cv2.cvtColor(BGB, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    logo = Image.open(f"{WD}/brand/logo_white.png").convert("RGBA")
    lw = 520; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, ((W - lw) // 2, 560), logo)
    f1 = ImageFont.truetype(FONT.format("Bold"), 62)
    tg = C["tagline"]; d.text(((W - d.textlength(tg, font=f1)) / 2, 560 + logo.height + 60), tg, font=f1, fill="white")
    f2 = ImageFont.truetype(FONT.format("ExtraBold"), 50)
    l1, l2 = "Follow untuk tips", "urus yuran sekolah"
    bw = max(d.textlength(l1, font=f2), d.textlength(l2, font=f2)) + 110
    y = 560 + logo.height + 220
    d.rounded_rectangle(((W - bw) / 2, y, (W + bw) / 2, y + 170), 36, fill=ACC)
    for k, l in enumerate((l1, l2)):
        d.text(((W - d.textlength(l, font=f2)) / 2, y + 22 + k * 64), l, font=f2, fill="white")
    f3 = ImageFont.truetype(FONT.format("SemiBold"), 44)
    em = C["email"]; d.text(((W - d.textlength(em, font=f3)) / 2, y + 250), em, font=f3, fill="white")
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
ENDC = end_card()

# ---------- 7. render video (tanpa caption) ----------
noass = f"{TMP}/noass.mp4"
thumb_i = int(round(s2o(C["thumb_t"]) * FPS))
if not REUSE:
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", noass], stdin=subprocess.PIPE)
    th = frame_out(thumb_i, ZB)
    for _ in range(int(OFF * FPS)): enc.stdin.write(th.tobytes())
    objs = {id(b): (Screen(b) if b["kind"] == "screen" else Still(b)) for b in BR}
    last = th
    for i in range(N):
        tc = i / FPS; out = frame_out(i)
        for b in BR:
            if b["os"] <= tc < b["oe"]:
                bf = objs[id(b)].frame(tc - b["os"])
                a = min(1.0, (tc - b["os"]) / 0.15, (b["oe"] - tc) / 0.15)
                out = cv2.addWeighted(bf, a, out, 1 - a, 0) if a < 1 else bf
        for a in AN:
            if a["os"] <= tc < a["oe"]:
                af = ym_anim.render(a["name"], tc - a["os"], a["oe"] - a["os"])
                k = min(1.0, (tc - a["os"]) / 0.15, (a["oe"] - tc) / 0.15)
                out = cv2.addWeighted(af, k, out, 1 - k, 0) if k < 1 else af
        last = out; enc.stdin.write(out.tobytes())
    for k in range(int(END * FPS)):
        a = min(1.0, k / 6); enc.stdin.write((cv2.addWeighted(ENDC, a, last, 1 - a, 0) if a < 1 else ENDC).tobytes())
    enc.stdin.close(); enc.wait()

# ---------- 8. caption & grafik (ASS, masa OUTPUT) ----------
KEY = {k.upper() for k in C["key"]}
def clean(s): return re.sub(r"[,.?!]", "", s)
NUMS = [dict(n, os=s2o(n["s"]), oe=s2o(n["e"])) for n in C.get("nums", [])]
chunks = []
for k, w in enumerate(kept):
    brk = not chunks or len(chunks[-1]["w"]) >= 3 or len(" ".join(x["t"] for x in chunks[-1]["w"]) + w["t"]) > 17 \
        or re.search(r"[.,?!]$", chunks[-1]["w"][-1]["t"]) or w["os"] - chunks[-1]["w"][-1]["oe"] > 0.25 \
        or rng_of(w) != rng_of(chunks[-1]["w"][-1])
    if brk: chunks.append(dict(w=[w]))
    else: chunks[-1]["w"].append(w)
for c in chunks:
    c["s"], c["e"] = c["w"][0]["os"], c["w"][-1]["oe"]
    c["text"] = clean(" ".join(x["t"] for x in c["w"]))
for k, c in enumerate(chunks):
    nxt = chunks[k + 1]["s"] if k + 1 < len(chunks) else c["e"] + 0.3
    c["e"] = nxt if nxt - c["e"] < 0.4 else c["e"] + 0.15
    c["e"] = max(c["e"], min(c["s"] + 0.3, nxt))

def ts(x):
    x = max(0, x); return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
BL = "&H008F3B2A"; AC = "&H00E2AB29"; DK = "&H00201F23"
hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,96,&H00FFFFFF,&H00FFFFFF,{DK},&H96000000,0,0,0,0,100,100,0,0,1,8,3,2,60,220,500,1
Style: Label1,Inter Bold,58,&H00FFFFFF,&H00FFFFFF,{BL},&H00000000,0,0,0,0,100,100,0,0,3,14,0,7,70,220,240,1
Style: Label2,Inter SemiBold,42,&H00FFFFFF,&H00FFFFFF,{DK},&H00000000,0,0,0,0,100,100,0,0,3,10,0,7,70,220,240,1
Style: Tag,Inter SemiBold,40,&H00FFFFFF,&H00FFFFFF,{DK},&H00000000,0,0,0,0,100,100,0,0,3,10,0,7,70,220,240,1
Style: Num,Inter Black,230,{AC},&H00FFFFFF,&H00FFFFFF,&H64000000,0,0,0,0,100,100,0,0,1,12,5,5,60,220,0,1
Style: Hook,Inter Black,128,&H00FFFFFF,&H00FFFFFF,{BL},&H00000000,0,0,0,0,100,100,0,0,3,22,0,2,60,220,0,1
Style: HookK,Inter Black,128,&H00FFFFFF,&H00FFFFFF,{AC},&H00000000,0,0,0,0,100,100,0,0,3,22,0,2,60,220,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
CX = 470                                   # pusat teks: elak jalur kanan 15% (x > 918)
fnt = ImageFont.truetype(FONT.format("Black"), 100)
def fit(text, base, maxw):
    w = fnt.getlength(text) * base / 100
    return int(base if w <= maxw else base * maxw / w)
POP = r"{\fscx88\fscy88\t(0,90,\fscx100\fscy100)}"
ev = []
for c in chunks:
    if any(n["os"] - 0.1 <= c["s"] < n["oe"] and n["text"] in c["text"] for n in NUMS):
        continue
    parts = []
    for x in c["w"]:
        tx = clean(x["t"])
        on_anim = any(a["os"] - 0.05 <= c["s"] < a["oe"] for a in AN)
        if tx.upper() in KEY:   # atas latar biru animasi: putih + garis biru aksen supaya kekal jelas
            parts.append(f"{{\\3c{AC}}}{tx}{{\\3c{DK}}}" if on_anim else f"{{\\c{AC}}}{tx}{{\\c&H00FFFFFF&}}")
        else:
            parts.append(tx)
    fs = fit(c["text"], 96, 780)
    ev.append(f"Dialogue: 2,{ts(c['s'] + OFF)},{ts(c['e'] + OFF)},Cap,,0,0,0,,{{\\an2\\pos({CX},1460)\\fs{fs}}}{POP}{' '.join(parts)}")
L = C["label"]
ev.append(f"Dialogue: 3,{ts(L['s'] + OFF)},{ts(L['e'] + OFF)},Label1,,0,0,0,,{{\\an7\\pos(70,230)\\fad(200,250)}}{L['l1']}")
ev.append(f"Dialogue: 3,{ts(L['s'] + OFF)},{ts(L['e'] + OFF)},Label2,,0,0,0,,{{\\an7\\pos(70,336)\\fad(200,250)}}{L['l2']}")
for b in BR:
    if b.get("tag"):
        ev.append(f"Dialogue: 3,{ts(b['os'] + OFF)},{ts(b['oe'] + OFF)},Tag,,0,0,0,,{{\\an7\\pos(70,230)\\fad(150,150)}}{b['tag']}")
for n in NUMS:
    ev.append(f"Dialogue: 4,{ts(n['os'] + OFF)},{ts(n['oe'] + OFF)},Num,,0,0,0,,{{\\an5\\pos({CX},1150)\\fad(80,150)\\fscx70\\fscy70\\t(0,120,\\fscx100\\fscy100)}}{n['text']}")
HL = C["hook_lines"]; y = 1480 - (len(HL) - 1) * 170
for k, l in enumerate(HL):
    st = "HookK" if k == len(HL) - 1 else "Hook"
    ev.append(f"Dialogue: 5,{ts(0)},{ts(OFF)},{st},,0,0,0,,{{\\an2\\pos({CX},{y + k * 170})\\fs{fit(l, 128, 800)}}}{l}")
ASS = f"{ED}/captions.ass"
open(ASS, "w").write(hdr + "\n".join(ev) + "\n")

# ---------- 9. muzik latar (dijana sendiri, MUSIC/ kosong) ----------
SR = 48000
def music(dur):
    tt = np.arange(int(dur * SR)) / SR; y = np.zeros_like(tt)
    chords = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]   # C G Am F
    bar = 2.4
    for k in range(int(dur / bar) + 1):
        a, b = int(k * bar * SR), min(int((k + 1) * bar * SR + 0.6 * SR), len(tt))
        if a >= len(tt): break
        seg = tt[a:b] - tt[a]; env = np.minimum(1, seg / 0.5) * np.exp(-seg / 3.0)
        for nn in chords[k % 4]:
            fr = 440 * 2 ** ((nn - 69) / 12)
            y[a:b] += env * (np.sin(2 * np.pi * fr * seg) + 0.3 * np.sin(4 * np.pi * fr * seg)) * 0.18
        for j, nn in enumerate(chords[k % 4] * 2):                       # arpeggio lembut
            st = a + int(j * bar / 6 * SR); en = min(st + int(0.6 * SR), len(tt))
            if st >= len(tt): break
            sg = tt[st:en] - tt[st]; fr = 440 * 2 ** ((nn + 12 - 69) / 12)
            y[st:en] += np.exp(-sg / 0.25) * np.sin(2 * np.pi * fr * sg) * 0.08
    fade = np.minimum(1, np.minimum(tt / 0.6, (dur - tt) / 1.2)); y *= np.clip(fade, 0, 1)
    return y / (np.abs(y).max() + 1e-9) * 0.5
import wave
mw = f"{TMP}/music.wav"
with wave.open(mw, "w") as wf:
    m = music(TOTAL); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((m * 32767).astype(np.int16).tobytes())

# ---------- 10. audio: denoise ringan, SFX, muzik -23 dB bawah suara + ducking, -14 LUFS ----------
SFX = [dict(t=OFF - 0.05, f="whoosh", v=0.12, why="masuk isi")]
SFX += [dict(t=n["os"] + OFF, f="pop", v=0.18, why=f"teks besar {n['text']}") for n in NUMS]
SFX += [dict(t=b["os"] + OFF - 0.12, f="whoosh", v=0.14, why="B-roll") for b in BR]
SFXV = {"whoosh": 0.13, "pop": 0.17, "click": 0.22, "tick": 0.2, "swoosh_down": 0.13}
for a in AN:
    for et, f in ym_anim.EVENTS[a["name"]]:
        SFX.append(dict(t=round(a["os"] + OFF + et - (0.1 if f == "whoosh" and et == 0 else 0), 2), f=f, v=SFXV.get(f, 0.15), why=f"animasi {a['name']}"))
SFX += [dict(t=OFF + SRC_DUR + 0.05, f="ding", v=0.12, why="end card")]

def lufs(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[0-9.inf]+) dBFS", r)[-1])
od = int(OFF * 1000)
voice = f"{TMP}/voice.wav"
RNN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "std.rnnn")   # RNNoise (arnndn-models, BSD)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cuta, "-af",
                f"highpass=f=90,arnndn=m={RNN}:mix=0.9,afftdn=nr=6:nf=-45,equalizer=f=220:t=q:w=1.2:g=-3,"
                f"equalizer=f=3200:t=q:w=1.0:g=3.5,equalizer=f=6500:t=q:w=1.5:g=-1.5,"
                f"acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=4,lowpass=f=11000,adelay={od},apad=whole_dur={TOTAL}",
                "-ar", str(SR), "-ac", "1", voice], check=True)
vI, _ = lufs(voice); mI, _ = lufs(mw)
v_gain = -14.0 - vI; m_gain = (-14.0 - 23.0) - mI          # muzik ±23 dB bawah suara
inputs = ["-i", voice, "-i", mw]
flt = [f"[0:a]volume={v_gain:.2f}dB,asplit=2[v][sc]",
       f"[1:a]volume={m_gain:.2f}dB[m0]",
       "[m0][sc]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=400[m]"]
mix = ["[v]", "[m]"]
for k, s in enumerate(SFX):
    inputs += ["-i", f"{SFXD}/{s['f']}.wav"]; d = int(s["t"] * 1000)
    flt.append(f"[{k + 2}:a]aformat=channel_layouts=mono,aresample={SR},volume={s['v']},adelay={d}[s{k}]"); mix.append(f"[s{k}]")
flt.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first[mx]")
a1 = f"{TMP}/mix1.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(flt), "-map", "[mx]", "-t", f"{TOTAL}", "-ar", str(SR), a1], check=True)
I1, _ = lufs(a1)
afin = f"{TMP}/final.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a1, "-af", f"volume={-14.0 - I1:.2f}dB,alimiter=limit=0.84:level=false:attack=2:release=60",
                "-ar", str(SR), "-ac", "2", afin], check=True)
I2, TP = lufs(afin)

# ---------- 11. mux + caption ----------
vf = f"ass={ASS}" + (f",scale={OW}:{OH}:flags=lanczos" if (OW, OH) != (W, H) else "")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", noass, "-i", afin, "-vf", vf, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", CRF, "-pix_fmt", "yuv420p", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.5", "-i", noass, "-frames:v", "1", "-vf", f"ass={ASS}", THUMB], check=True)
fin_I, fin_TP = lufs(OUT)

# ---------- 12. plan.json (masa OUTPUT) ----------
plan = dict(offset=OFF, end_card=END, src_dur=SRC_DUR, total=round(TOTAL, 2),
            pieces=[dict(src_a=p["a"], src_b=p["b"], out=round(p["o"] + OFF, 2), z=p["z"], text=" ".join(w["t"] for w in p["w"])) for p in pieces],
            chunks=[dict(s=round(c["s"] + OFF, 2), e=round(c["e"] + OFF, 2), text=c["text"]) for c in chunks],
            words=[dict(t=w["t"], s=round(w["os"] + OFF, 2), e=round(w["oe"] + OFF, 2), orig=w["orig"], src=w["s"]) for w in kept],
            broll=[dict(s=round(b["os"] + OFF, 2), e=round(b["oe"] + OFF, 2), src=b["src"], why=b["why"]) for b in BR],
            anims=[dict(s=round(a["os"] + OFF, 2), e=round(a["oe"] + OFF, 2), name=a["name"], why=a["why"]) for a in AN],
            nums=[dict(s=round(n["os"] + OFF, 2), e=round(n["oe"] + OFF, 2), text=n["text"]) for n in NUMS],
            label=dict(s=L["s"] + OFF, e=L["e"] + OFF, text=f"{L['l1']} · {L['l2']}"),
            sfx=[dict(t=round(s["t"], 2), f=s["f"], why=s["why"]) for s in SFX],
            thumb_src=C["thumb_t"], hook=" / ".join(HL),
            audio=dict(voice_lufs_raw=round(vI, 1), music_gain_db=round(m_gain, 1), lufs=round(fin_I, 1), true_peak=round(fin_TP, 1)))
json.dump(plan, open(f"{ED}/plan.json", "w"), ensure_ascii=False, indent=1)
print(f"ok {OUT}  isi {SRC_DUR:.1f}s  total {TOTAL:.1f}s  {len(pieces)} potongan  {fin_I:.1f} LUFS  TP {fin_TP:.1f}")
