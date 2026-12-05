"""Draf frame-by-frame (storyboard) Yuran.my: satu PNG mockup 540x960 bagi setiap babak.

python3 ym_draft.py <draft.json> <raw_dir> <broll_dir> <brand_dir> <out_dir>
draft.json: senarai video -> babak (lihat edit/YM-F-017/draft.json).
Masa 'src' ialah masa video sumber; masa output = src + 1.0 (thumbnail 1 saat).
Ini mockup kasar untuk semakan susunan; bukan render preview.
"""
import json, os, subprocess, sys, io
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SPEC, RAW, BROLL, BRAND, OUT = sys.argv[1:6]
W, H = 540, 960
BLUE, ACC, BLK, GREY, WHITE = "#2A3B8F", "#29ABE2", "#231F20", "#E7E8E9", "#FFFFFF"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + {"b": "Inter-Bold.otf", "x": "Inter-ExtraBold.otf", "s": "Inter-SemiBold.otf", "m": "Inter-Medium.otf"}[w], s)

def grab(path, t, w=None):
    vf = "scale=%d:-2" % (w or W)
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGB")

EYE = 0.44      # paras mata dalam footage asal (pecahan tinggi)
BASE = 1.08     # reframe asas: naikkan mata ke ~38%
def talking(src_file, t, zoom):
    """Reframe + punch-in: pilih crop supaya mata naik ke arah sepertiga atas."""
    im = grab(src_file, t)
    z = max(zoom, BASE)
    cw, ch = W / z, H / z
    y0 = EYE * H - 0.36 * H / z
    y0 = min(max(0, y0), H - ch)
    x0 = (W - cw) / 2
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)

CX, MAXW = W * 0.44, W * 0.80   # pusat teks & lebar maks: elak jalur kanan 15%
def fit(d, text, weight, size, maxw=MAXW):
    f = font(weight, size)
    while d.textlength(text, font=f) > maxw and size > 14:
        size -= 2; f = font(weight, size)
    return f

def outlined(d, xy, text, f, fill=WHITE, stroke=5, anchor="mm"):
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill="#0b0b14", anchor=anchor)

def caption(d, words, keys, y=0.755):
    """1-4 perkataan sebaris; kata kunci warna aksen. Safe zone: atas 80%, elak 15% kanan."""
    f = fit(d, words, "x", 34)
    parts = [(w, ACC if w.strip(",.?!").upper() in keys else WHITE) for w in words.split()]
    widths = [d.textlength(w + " ", font=f) for w, _ in parts]
    x = CX - sum(widths) / 2
    for (w, c), wd in zip(parts, widths):
        outlined(d, (x, H * y), w, f, fill=c, stroke=4, anchor="lm"); x += wd

def pill(d, text, xy, size=22, bg=BLUE, fg=WHITE, anchor="center"):
    f = font("b", size); tw = d.textlength(text, font=f); pw, ph = tw + size * 1.4, size * 1.9
    x, y = xy
    if anchor == "center": x -= pw / 2
    d.rounded_rectangle((x, y, x + pw, y + ph), radius=ph / 2, fill=bg)
    d.text((x + pw / 2, y + ph / 2), text, font=f, fill=fg, anchor="mm")

def card(im, lines, y, title=None, ticks=None):
    """Kad putih ringkas (senarai/chat)."""
    d = ImageDraw.Draw(im, "RGBA"); f = font("s", 22); ft = font("b", 20)
    h = 34 * len(lines) + (40 if title else 0) + 24; x0, x1 = 30, int(W * 0.84)
    d.rounded_rectangle((x0, y, x1, y + h), radius=18, fill=(255, 255, 255, 235))
    yy = y + 14
    if title: d.text((x0 + 18, yy), title, font=ft, fill=BLUE); yy += 40
    for i, ln in enumerate(lines):
        mark = (ticks[i] if ticks else "")
        if mark: d.text((x0 + 18, yy), mark, font=f, fill=ACC)
        d.text((x0 + (50 if ticks else 18), yy), ln, font=f, fill=BLK); yy += 34

def big(d, text, y=0.47, color=WHITE, size=64, sub=None, strike=None):
    lines = text.split("\\n")
    f = fit(d, max(lines, key=len), "x", size); size = f.size
    for i, ln in enumerate(lines):
        outlined(d, (CX, H * y + i * size * 1.08), ln, f, fill=color, stroke=6)
    if strike:
        tw = d.textlength(strike, font=f); cx, cy = CX, H * y
        d.line((cx - tw / 2 - 6, cy + 4, cx + tw / 2 + 6, cy - 4), fill="#E5484D", width=9)
    if sub: outlined(d, (CX, H * y + size * 1.1 * len(text.split("\\n"))), sub, font("b", 30), fill=ACC, stroke=4)

def broll_frame(spec):
    path = os.path.join(BROLL, spec["file"])
    if spec["file"].endswith((".jpg", ".png")):
        b = Image.open(path).convert("RGB")
    else:
        b = grab(path, spec["t"], 1080)
    bg = b.resize((W, int(W * b.height / b.width))).resize((W, H)).filter(ImageFilter.GaussianBlur(30))
    bw = int(W * spec.get("scale", 0.78)); bh = int(bw * b.height / b.width)
    if bh > H * 0.66: bh = int(H * 0.66); bw = int(bh * b.width / b.height)
    fg = b.resize((bw, bh), Image.LANCZOS)
    for (x0, y0, x1, y1) in spec.get("blur", []):   # kawasan blur (pecahan 0-1 dari frame B-roll)
        box = (int(x0 * bw), int(y0 * bh), int(x1 * bw), int(y1 * bh))
        fg.paste(fg.crop(box).filter(ImageFilter.GaussianBlur(9)), box)
    m = Image.new("L", fg.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw, bh), radius=22, fill=255)
    bx, by = (W - bw) // 2 - 20, int(H * 0.08)
    bg.paste(fg, (bx, by), m)
    d = ImageDraw.Draw(bg, "RGBA")
    for c in spec.get("callout", []):   # bulatan/kotak callout aksen
        x0, y0, x1, y1 = c
        d.rounded_rectangle((bx + x0 * bw, by + y0 * bh, bx + x1 * bw, by + y1 * bh), radius=10, outline=ACC, width=5)
    return bg

def endcard(cta):
    im = Image.new("RGB", (W, H), BLUE); d = ImageDraw.Draw(im)
    logo = Image.open(os.path.join(BRAND, "logo_white.png")).convert("RGBA")
    lw = 260; logo = logo.resize((lw, int(lw * logo.height / logo.width)), Image.LANCZOS)
    im.paste(logo, ((W - lw) // 2 - 20, int(H * 0.25)), logo)
    d.text((W / 2 - 20, H * 0.47), "Cara MUDAH Urus Yuran", font=font("b", 30), fill=WHITE, anchor="mm")
    pill(d, cta, (W / 2 - 20, H * 0.54), size=19, bg=ACC)
    d.text((W / 2 - 20, H * 0.66), "hello@yuran.my", font=font("s", 24), fill=GREY, anchor="mm")
    return im

def thumb(src_file, t, lines, keys):
    im = talking(src_file, t, 1.0)
    d = ImageDraw.Draw(im, "RGBA")
    # hook di ruang kosong atas kepala (kekal dalam potongan 3:4 grid profil TikTok)
    f = fit(d, max(lines, key=len), "x", 62); sz = f.size
    for i, ln in enumerate(lines):
        outlined(d, (CX, H * 0.17 + i * sz * 1.12), ln, f, fill=ACC if ln in keys else WHITE, stroke=7)
    return im

def safezone(d):
    d.rectangle((0, H * 0.8, W, H), fill=(255, 0, 0, 28)); d.rectangle((W * 0.85, 0, W, H * 0.8), fill=(255, 0, 0, 18))

def main():
    S = json.load(open(SPEC))
    for v in S:
        vid = v["id"]; src = os.path.join(RAW, v["raw"]); os.makedirs(os.path.join(OUT, vid), exist_ok=True)
        keys = set(k.upper() for k in v.get("keys", []))
        for i, b in enumerate(v["beats"]):
            kind = b.get("kind", "talk")
            if kind == "thumb": im = thumb(src, b["src"], b["hook"], b.get("hook_key", []))
            elif kind == "end": im = endcard(b["cta"])
            elif kind == "broll": im = broll_frame(b["broll"])
            else: im = talking(src, b["src"], b.get("zoom", 1.0))
            d = ImageDraw.Draw(im, "RGBA")
            for o in b.get("ov", []):
                t = o["t"]
                if t == "pill": pill(d, o["text"], (o.get("x", 30), H * o.get("y", 0.05)), size=o.get("size", 20), anchor="left")
                elif t == "big": big(d, o["text"], o.get("y", 0.47), color=o.get("color", WHITE), size=o.get("size", 64), sub=o.get("sub"), strike=o.get("strike"))
                elif t == "card": card(im, o["lines"], H * o.get("y", 0.42), o.get("title"), o.get("ticks"))
            if b.get("cap"): caption(d, b["cap"], keys, y=b.get("cap_y", 0.755))
            safezone(d)
            fn = os.path.join(OUT, vid, "f%02d.png" % i); im.save(fn)
            b["png"] = "%s/f%02d.png" % (vid, i)
    json.dump(S, open(os.path.join(OUT, "draft_out.json"), "w"), ensure_ascii=False, indent=1)

main()
