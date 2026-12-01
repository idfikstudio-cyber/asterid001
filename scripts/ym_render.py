"""Render video Yuran.my: thumbnail 1 s + isi (bokeh, punch-in, B-roll) + end card 1.5 s, caption ASS + audio.

python3 ym_render.py <work_dir> <edit_dir> <out.mp4> <thumb.png> <WxH> <crf>
work_dir: bokeh_full.mp4, a_src.wav (audio asal), br/<clip>.mp4, music.wav, sfx/{pop,whoosh}.wav,
          logo_white.png (BRAND/Logo Yuran White.png)
"""
import sys, os, json, re, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ym_anim
from PIL import Image, ImageDraw, ImageFont

WD, ED, OUT, THUMB, SIZE, CRF = sys.argv[1:7]
OW, OH = map(int, SIZE.split("x"))
P = json.load(open(f"{ED}/plan.json"))
ym_anim.ASSET_DIR = WD
FPS, W, H = 30, 1080, 1920
OFF, END = P["offset"], P["end_card"]
FX, FY = P["face"]
BLUE, ACC = (0x2A, 0x3B, 0x8F), (0x29, 0xAB, 0xE2)
FONT = "/usr/share/fonts/opentype/inter/Inter-{}.otf"

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def zoom_at(t):
    for z in P["zoom"]:
        if z["s"] <= t < z["e"]:
            return z["z0"] + (z["z1"] - z["z0"]) * ease((t - z["s"]) / max(0.3, z["e"] - z["s"]))
    prev = [z for z in P["zoom"] if z["e"] <= t]
    return prev[-1]["z1"] if prev else 1.0

def punch(f, z):
    if z <= 1.001: return f
    w, h = W / z, H / z
    x0 = min(max(FX - 0.5 * w, 0), W - w); y0 = min(max(FY - 0.36 * h, 0), H - h)
    return cv2.warpAffine(f, np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]]), (W, H), flags=cv2.INTER_CUBIC)

def grade(f):
    # jelas & cerah sedikit; tiada anjakan hue (warna kulit asli kekal)
    x = f.astype(np.float32) / 255
    x = np.clip((x - 0.5) * 1.04 + 0.5 + 0.015, 0, 1)
    g = x.mean(axis=2, keepdims=True)
    x = np.clip(g + (x - g) * 1.03, 0, 1)
    return (x * 255 + 0.5).astype(np.uint8)

def end_card():
    """Latar biru utama, logo PUTIH (ikut guideline: latar berwarna), tagline, CTA, e-mel. Tiada shadow pada logo."""
    im = Image.new("RGB", (W, H), BLUE); d = ImageDraw.Draw(im)
    logo = Image.open(f"{WD}/logo_white.png").convert("RGBA")
    lw = 600; lh = int(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    im.paste(logo, ((W - lw) // 2, 560), logo)
    y = 560 + lh + 70
    f1 = ImageFont.truetype(FONT.format("Bold"), 64)
    tag = "Cara MUDAH Urus Yuran"
    d.text(((W - d.textlength(tag, font=f1)) / 2, y), tag, font=f1, fill="white")
    y += 150
    f2 = ImageFont.truetype(FONT.format("ExtraBold"), 44)
    cta = P["cta"]; bw = d.textlength(cta, font=f2) + 90
    d.rounded_rectangle(((W - bw) / 2, y - 24, (W + bw) / 2, y + 78), 40, fill=ACC)
    d.text(((W - d.textlength(cta, font=f2)) / 2, y), cta, font=f2, fill="white")
    y += 170
    f3 = ImageFont.truetype(FONT.format("SemiBold"), 46)
    em = "hello@yuran.my"
    d.text(((W - d.textlength(em, font=f3)) / 2, y), em, font=f3, fill="white")
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

def thumb_bg(fr, cfg):
    """Gambar kecil (kad bucu bulat, bingkai putih) di BELAKANG spokesperson pada thumbnail.
    Topeng orang dari MediaPipe selfie multiclass (WD/selfie.tflite), jadi Farhan kekal di depan."""
    import mediapipe as mp
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision
    from PIL import ImageFilter
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=mpt.BaseOptions(model_asset_path=f"{WD}/selfie.tflite"), output_confidence_masks=True))
    rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
    m = 1.0 - seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))).confidence_masks[0].numpy_view()[..., 0]
    m = cv2.GaussianBlur(np.clip((cv2.resize(m, (W, H)) - 0.4) / 0.3, 0, 1), (0, 0), 2.5)[..., None]
    im = Image.open(f"{WD}/{cfg['img']}").convert("RGB")
    cw = cfg["w"]; ch = int(im.height * cw / im.width); B = 10
    card = Image.new("RGBA", (cw + 2 * B, ch + 2 * B), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, cw + 2 * B - 1, ch + 2 * B - 1), 26, fill=(255, 255, 255, 255))
    pm = Image.new("L", (cw, ch), 0); ImageDraw.Draw(pm).rounded_rectangle((0, 0, cw - 1, ch - 1), 18, fill=255)
    card.paste(im.resize((cw, ch), Image.LANCZOS), (B, B), pm)
    card = card.rotate(cfg.get("rot", 0), resample=Image.BICUBIC, expand=True)
    # QC: gambar mesti dalam zon crop feed paling ketat (1:1 tengah, y 420-1500) supaya tak terpotong di grid TikTok/IG
    x1, y1 = cfg["x"] + card.width, cfg["y"] + card.height
    assert cfg["x"] >= 40 and x1 <= 1040 and cfg["y"] >= 420 and y1 <= 1500, \
        f"QC GAGAL: gambar thumbnail ({cfg['x']},{cfg['y']})-({x1},{y1}) di luar zon crop feed 1:1 (x 40-1040, y 420-1500)"
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.putalpha(card.split()[3].point(lambda a: int(a * 0.45)))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (cfg["x"] + 8, cfg["y"] + 16))
    lay.alpha_composite(card, (cfg["x"], cfg["y"]))
    a = np.array(lay).astype(np.float32) / 255
    bg = fr.astype(np.float32) * (1 - a[..., 3:]) + cv2.cvtColor((a[..., :3] * 255).astype(np.uint8), cv2.COLOR_RGB2BGR) * a[..., 3:]
    return (bg * (1 - m) + fr.astype(np.float32) * m).astype(np.uint8)

tmp = OUT + ".noass.mp4"
if not (os.environ.get("REUSE") == "1" and os.path.exists(tmp)):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
                            "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    c2 = cv2.VideoCapture(f"{WD}/bokeh_full.mp4"); c2.set(cv2.CAP_PROP_POS_MSEC, P["thumb_t"] * 1000)
    ok, th = c2.read(); th = grade(punch(th, 1.06))
    if P.get("thumb_bg"):
        th = thumb_bg(th, P["thumb_bg"])
    for _ in range(int(OFF * FPS)): enc.stdin.write(th.tobytes())
    cap = cv2.VideoCapture(f"{WD}/bokeh_full.mp4")
    brs = {b["clip"]: cv2.VideoCapture(f"{WD}/br/{b['clip']}.mp4") for b in P["broll"]}
    last = th
    for i in range(int(round(P["src_dur"] * FPS))):
        ok, f = cap.read()
        if not ok: f = last
        t = i / FPS
        out = grade(punch(f, zoom_at(t)))
        for b in P["broll"]:
            if b["s"] <= t < b["e"]:
                ok2, bf = brs[b["clip"]].read()
                if ok2:
                    a = min(1.0, (t - b["s"]) / 0.15, (b["e"] - t) / 0.15)
                    out = cv2.addWeighted(bf, a, out, 1 - a, 0) if a < 1 else bf
        for an in P.get("anims") or []:
            if an["s"] <= t < an["e"]:
                ov = ym_anim.draw(an, t - an["s"])
                if ov is not None:
                    o = np.asarray(ov, dtype=np.float32); al = o[..., 3:] / 255
                    out = (out.astype(np.float32) * (1 - al) + o[..., 2::-1] * al).astype(np.uint8)
        last = out; enc.stdin.write(out.tobytes())
    ec = end_card()
    for k in range(int(round(END * FPS))):
        a = min(1.0, k / 8.0)
        enc.stdin.write((cv2.addWeighted(ec, a, last, 1 - a, 0) if a < 1 else ec).tobytes())
    enc.stdin.close(); enc.wait()

# ---- audio: denoise ringan, suara -14 LUFS / -1 dBTP, muzik ~23 dB bawah suara + ducking, SFX lembut ----
total = P["total"]; od = int(OFF * 1000)
ASRC = P.get("audio_src", "a_src.wav")   # cth. a_src_dn.wav (denoise kuat) jika ada
inputs = ["-i", f"{WD}/{ASRC}", "-i", f"{WD}/music.wav"]
flt = [f"[0:a]highpass=f=70,afftdn=nr=8:nf=-42,loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,aformat=channel_layouts=stereo,"
       f"adelay={od}|{od},apad=whole_dur={total},asplit=2[v][vk]",
       f"[1:a]aresample=48000,volume=-23dB,atrim=0:{total}[m0]",
       "[m0][vk]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[m]"]
mix = ["[v]", "[m]"]
for k, s in enumerate(P["sfx"]):
    inputs += ["-i", f"{WD}/sfx/{s['f']}.wav"]
    d = int((s["t"] + OFF) * 1000); vol = {"pop": 0.16, "whoosh": 0.12, "tick": 0.18}[s["f"]]
    flt.append(f"[{k+2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={d}|{d}[s{k}]"); mix.append(f"[s{k}]")
flt.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first[a]")
apath = OUT + ".a.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(flt), "-map", "[a]",
                "-t", str(total), "-ar", "48000", apath + ".1.wav"], check=True)
meas = subprocess.run(["ffmpeg", "-i", apath + ".1.wav", "-af", "ebur128=peak=true", "-f", "null", "-"],
                      capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", meas)[-1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", apath + ".1.wav", "-af",
                f"volume={-14.0 - I:.2f}dB,alimiter=limit=0.84:level=false", "-ar", "48000", apath], check=True)
os.remove(apath + ".1.wav")
vf = f"ass={ED}/captions.ass"
if (OW, OH) != (W, H): vf += f",scale={OW}:{OH}:flags=lanczos"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", apath, "-vf", vf, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", CRF, "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.5", "-i", tmp, "-frames:v", "1", "-vf", f"ass={ED}/captions.ass", THUMB], check=True)
m = subprocess.run(["ffmpeg", "-i", OUT, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print("loudness", re.findall(r"I:\s+(-?[0-9.]+) LUFS", m)[-1], "LUFS; true peak", re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", m)[-1], "dBTP")
print("ok", OUT)
