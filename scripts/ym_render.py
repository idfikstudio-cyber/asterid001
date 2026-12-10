"""Render Yuran.my talking head: thumbnail 1 s + isi (bokeh, punch-in, B-roll kad, animasi) + end card 1.5 s,
kemudian caption ASS + audio (suara bersih, SFX lembut, -14 LUFS / -1 dBTP).

python3 ym_render.py <edit_dir> <work_dir> <out.mp4> <thumb.png> <WxH> <crf>
work_dir: bokeh.mp4 (atau base.mp4), base.wav, br/<clip>.mp4, logo_white.png
"""
import sys, os, json, subprocess, re, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ED, WD, OUT, THUMB, SIZE, CRF = sys.argv[1:7]
OW, OH = map(int, SIZE.split("x"))
C = json.load(open(f"{ED}/config.json")); P = json.load(open(f"{ED}/plan.json"))
W, H, FPS = 1080, 1920, 30
OFF, END, TOTAL, CD = P["offset"], P["end_card"], P["total"], P["content"]
NAVY, ACC, INK, GREY, WHITE = (42, 59, 143), (41, 171, 226), (35, 31, 32), (231, 232, 233), (255, 255, 255)
FD = "/usr/share/fonts/opentype/inter/"
def F(w, s): return ImageFont.truetype(FD + {"b": "Inter-Bold.otf", "x": "Inter-ExtraBold.otf", "k": "Inter-Black.otf", "s": "Inter-SemiBold.otf", "m": "Inter-Medium.otf"}[w], s)

def ease(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def env(t, s, e, fi=0.22, fo=0.2):
    return min(ease((t - s) / fi), ease((e - t) / fo)) if s <= t < e else 0.0

# ---------- kamera: punch-in pada muka, mata di sepertiga atas ----------
FX, FY = C["face"]
ZS = P["zoom"]
def zoom_at(t):
    z = C["z_base"]
    for k, q in enumerate(ZS):
        if q["t"] <= t:
            prev = ZS[k - 1]["z"] if k else C["z_base"]
            z = prev + (q["z"] - prev) * ease((t - q["t"]) / 0.18)   # punch cepat & licin
    return z
def frame_cam(f, z):
    w, h = W / z, H / z
    x0 = min(max(FX - 0.5 * w, 0), W - w); y0 = min(max(FY - 0.36 * h, 0), H - h)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def grade(f):   # cerah & jelas sedikit, tiada anjakan hue (kulit asli)
    x = f.astype(np.float32) / 255
    x = np.clip((x - 0.5) * 1.05 + 0.5 + 0.02, 0, 1)
    g = x.mean(axis=2, keepdims=True); x = np.clip(g + (x - g) * 1.04, 0, 1)
    return (x * 255 + 0.5).astype(np.uint8)

# ---------- lukisan ----------
def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def shadow_box(im, box, r, alpha=70, blur=14, dy=8):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    x0, y0, x1, y1 = box; d.rounded_rectangle((x0, y0 + dy, x1, y1 + dy), r, fill=(10, 15, 40, alpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
def check_icon(d, cx, cy, r, bg=ACC, fg=WHITE, k=1.0):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=bg)
    if k > 0:
        pts = [(cx - r * .45, cy + r * .02), (cx - r * .1, cy + r * .36), (cx + r * .5, cy - r * .34)]
        d.line(pts, fill=fg, width=max(4, int(r * .22)), joint="curve")
def x_icon(d, cx, cy, r, bg=INK):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=bg); q = r * .38; w = max(4, int(r * .2))
    d.line((cx - q, cy - q, cx + q, cy + q), fill=WHITE, width=w); d.line((cx - q, cy + q, cx + q, cy - q), fill=WHITE, width=w)
def star(d, cx, cy, r, fill):
    import math
    pts = [(cx + (r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5), cy - (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5)) for i in range(10)]
    d.polygon(pts, fill=fill)
def user_icon(d, cx, cy, r, col):
    d.ellipse((cx - r * .38, cy - r * .7, cx + r * .38, cy + r * .05), fill=col)
    d.pieslice((cx - r * .75, cy + r * .1, cx + r * .75, cy + r * 1.5), 180, 360, fill=col)
def lock_icon(d, cx, cy, r, col):
    d.rounded_rectangle((cx - r * .62, cy - r * .1, cx + r * .62, cy + r * .75), int(r * .15), fill=col)
    d.arc((cx - r * .42, cy - r * .75, cx + r * .42, cy + r * .1), 180, 360, fill=col, width=max(5, int(r * .16)))
    d.line((cx - r * .42, cy - r * .32, cx - r * .42, cy - r * .05), fill=col, width=max(5, int(r * .16)))
    d.line((cx + r * .42, cy - r * .32, cx + r * .42, cy - r * .05), fill=col, width=max(5, int(r * .16)))
def doc_icon(d, cx, cy, r, col):
    d.rounded_rectangle((cx - r * .55, cy - r * .7, cx + r * .55, cy + r * .7), int(r * .12), fill=col)
    for k in range(3): d.line((cx - r * .3, cy - r * .3 + k * r * .3, cx + r * .3, cy - r * .3 + k * r * .3), fill=WHITE, width=max(3, int(r * .1)))
def fit_font(txt, w, maxw, size):
    f = F(w, size)
    while f.getlength(txt) > maxw and size > 20:
        size -= 2; f = F(w, size)
    return f
def apply_alpha(im, a):
    if a >= 0.999: return im
    r = im.copy(); al = r.getchannel("A").point(lambda v: int(v * a)); r.putalpha(al); return r
def scaled(im, s, cx, cy):
    if abs(s - 1) < 0.003: return im
    sm = im.resize((int(W * s), int(H * s)), Image.BILINEAR); out = layer()
    out.alpha_composite(sm, (int(cx - cx * s), int(cy - cy * s))) if s <= 1 else out.paste(sm.crop((int(cx * s - cx), int(cy * s - cy), int(cx * s - cx) + W, int(cy * s - cy) + H)), (0, 0))
    return out

L, R = 60, 900     # kiri / kanan kawasan selamat (jalur kanan 15% kosong)
def draw_anim(a, t):
    k = a["k"]; al = env(t, a["s"], a["e"]); p = ease((t - a["s"]) / 0.35)
    if al <= 0: return None
    im = layer(); d = ImageDraw.Draw(im)
    if k == "label":
        f = F("s", 40); tw = f.getlength(a["text"]); x = L - 40 * (1 - p); y = 250
        shadow_box(im, (x, y, x + tw + 100, y + 76), 38, 60)
        d.rounded_rectangle((x, y, x + tw + 100, y + 76), 38, fill=NAVY)
        d.ellipse((x + 28, y + 28, x + 48, y + 48), fill=ACC)
        d.text((x + 66, y + 38), a["text"], font=f, fill=WHITE, anchor="lm")
    elif k == "header":
        f1, f2 = F("x", 30), fit_font(a["text"], "x", R - L - 80, 56)
        tw = max(f2.getlength(a["text"]), 200); y = 205 - 30 * (1 - p); x = L
        shadow_box(im, (x, y, x + tw + 80, y + 150), 26, 60)
        d.rounded_rectangle((x, y, x + tw + 80, y + 150), 26, fill=WHITE)
        d.rounded_rectangle((x, y, x + 14, y + 150), 7, fill=ACC)
        cw = f1.getlength(a["n"]) + 36
        d.rounded_rectangle((x + 40, y + 22, x + 40 + cw, y + 66), 22, fill=NAVY)
        d.text((x + 40 + cw / 2, y + 44), a["n"], font=f1, fill=WHITE, anchor="mm")
        d.text((x + 40, y + 108), a["text"], font=f2, fill=NAVY, anchor="lm")
    elif k == "progress":
        y = 960 + 30 * (1 - p); bw = R - L
        shadow_box(im, (L, y, R, y + 200), 30); d.rounded_rectangle((L, y, R, y + 200), 30, fill=WHITE)
        d.text((L + 40, y + 60), a["text"], font=fit_font(a["text"], "x", bw - 80, 50), fill=NAVY, anchor="lm")
        d.rounded_rectangle((L + 40, y + 120, R - 40, y + 156), 18, fill=GREY)
        fill = a["fill"] * ease((t - a["s"] - 0.3) / 0.9)
        if fill > 0.02: d.rounded_rectangle((L + 40, y + 120, L + 40 + (bw - 80) * fill, y + 156), 18, fill=ACC)
        if fill > 0.3: d.text((L + 40 + (bw - 80) * fill - 16, y + 138), "SEPARUH", font=F("x", 22), fill=WHITE, anchor="rm")
    elif k == "stars":
        cy = 1060
        for i in range(5):
            q = ease((t - a["s"] - 0.08 * i) / 0.25)
            if q > 0: star(d, 470 + (i - 2) * 120, cy, 52 * (0.6 + 0.4 * q) if q < 1 else 52, ACC + (int(255 * q),))
        f = F("k", 92); d.text((470, cy + 130), a["text"], font=f, fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=NAVY)
    elif k == "big":
        f = fit_font(a["text"], "k", 780, 130); tw = f.getlength(a["text"])
        cx, cy = 470, 1040
        shadow_box(im, (cx - tw / 2 - 50, cy - 105, cx + tw / 2 + 50, cy + 105), 36)
        d.rounded_rectangle((cx - tw / 2 - 50, cy - 105, cx + tw / 2 + 50, cy + 105), 36, fill=NAVY)
        d.text((cx, cy + 4), a["text"], font=f, fill=WHITE, anchor="mm")
        d.rounded_rectangle((cx - 70, cy + 70, cx + 70, cy + 82), 6, fill=ACC)
        im = scaled(im, 0.7 + 0.3 * ease((t - a["s"]) / 0.18), cx, cy)
    elif k == "quote":
        cx, cy = 470, 1030; f = F("k", 96)
        shadow_box(im, (L, cy - 150, R, cy + 150), 34); d.rounded_rectangle((L, cy - 150, R, cy + 150), 34, fill=WHITE)
        d.text((L + 44, cy - 100), a["by"], font=F("x", 34), fill=ACC, anchor="lm")
        d.text((cx, cy + 30), a["text"], font=fit_font(a["text"], "k", R - L - 80, 96), fill=NAVY, anchor="mm")
        im = scaled(im, 0.85 + 0.15 * p, cx, cy)
    elif k in ("check", "lock", "cta"):
        f = fit_font(a["text"], "x", R - L - 150, 46); tw = f.getlength(a["text"]); y = 1030 + 30 * (1 - p)
        x0, x1 = L, L + tw + 150
        bg = ACC if k == "cta" else WHITE; fg = WHITE if k == "cta" else NAVY
        shadow_box(im, (x0, y, x1, y + 110), 55); d.rounded_rectangle((x0, y, x1, y + 110), 55, fill=bg)
        if k == "check": check_icon(d, x0 + 60, y + 55, 34, k=ease((t - a["s"] - 0.15) / 0.2))
        elif k == "lock": d.ellipse((x0 + 26, y + 21, x0 + 94, y + 89), fill=NAVY); lock_icon(d, x0 + 60, y + 57, 30, WHITE)
        else: d.ellipse((x0 + 30, y + 25, x0 + 90, y + 85), fill=WHITE); d.polygon([(x0 + 52, y + 40), (x0 + 52, y + 70), (x0 + 76, y + 55)], fill=ACC)
        d.text((x0 + 115, y + 57), a["text"], font=f, fill=fg, anchor="lm")
    elif k == "ids":
        f = F("x", 46)
        for i, (ts_, who, txt) in enumerate(a["items"]):
            q = ease((t - ts_) / 0.3)
            if t < ts_: continue
            y = 960 + i * 140; x = L - 40 * (1 - q)
            row = layer(); rd = ImageDraw.Draw(row)
            shadow_box(row, (x, y, x + 600, y + 115), 30); rd.rounded_rectangle((x, y, x + 600, y + 115), 30, fill=WHITE)
            rd.ellipse((x + 22, y + 18, x + 100, y + 96), fill=GREY); user_icon(rd, x + 61, y + 58, 40, NAVY)
            rd.text((x + 125, y + 58), who, font=f, fill=NAVY, anchor="lm")
            cx = x + 125 + f.getlength(who) + 30
            rd.rounded_rectangle((cx, y + 32, cx + F("x", 30).getlength(txt) + 40, y + 84), 26, fill=ACC)
            rd.text((cx + 20, y + 58), txt, font=F("x", 30), fill=WHITE, anchor="lm")
            im.alpha_composite(apply_alpha(row, q))
    elif k == "compare":
        y0 = 900; f = F("x", 48)
        for i, (ts_, txt) in enumerate(a["items"]):
            if t < ts_: continue
            q = ease((t - ts_) / 0.3); y = y0 + i * 130; x = L - 40 * (1 - q)
            row = layer(); rd = ImageDraw.Draw(row)
            shadow_box(row, (x, y, x + 560, y + 110), 30); rd.rounded_rectangle((x, y, x + 560, y + 110), 30, fill=WHITE)
            doc_icon(rd, x + 62, y + 55, 40, ACC if i == 0 else NAVY)
            rd.text((x + 120, y + 55), txt, font=f, fill=INK, anchor="lm")
            if t >= a["x_at"]: x_icon(rd, x + 505, y + 55, 30)
            im.alpha_composite(apply_alpha(row, q))
        if t >= a["x_at"]:
            q = ease((t - a["x_at"]) / 0.3); y = y0 + 280
            fx = fit_font(a["x_text"], "x", R - L - 60, 42); tw = fx.getlength(a["x_text"])
            row = layer(); rd = ImageDraw.Draw(row)
            shadow_box(row, (L, y, L + tw + 60, y + 96), 26); rd.rounded_rectangle((L, y, L + tw + 60, y + 96), 26, fill=NAVY)
            rd.text((L + 30, y + 48), a["x_text"], font=fx, fill=WHITE, anchor="lm")
            im.alpha_composite(apply_alpha(scaled(row, 0.85 + 0.15 * q, L + tw / 2, y + 48), q))
    elif k == "checklist":
        n = len(a["items"]); top = 760; rowh = 92; hgt = 110 + n * rowh + 90
        x = L; y = top + 30 * (1 - p)
        shadow_box(im, (x, y, R, y + hgt), 34); d.rounded_rectangle((x, y, R, y + hgt), 34, fill=WHITE)
        d.rounded_rectangle((x, y, R, y + 96), 34, fill=NAVY); d.rectangle((x, y + 60, R, y + 96), fill=NAVY)
        d.text((x + 40, y + 50), a["title"], font=fit_font(a["title"], "x", R - L - 80, 42), fill=WHITE, anchor="lm")
        for i, (ts_, txt) in enumerate(a["items"]):
            yy = y + 110 + i * rowh + rowh / 2; on = t >= ts_; q = ease((t - ts_) / 0.25)
            if on: check_icon(d, x + 70, yy, 30, k=q)
            else: d.ellipse((x + 40, yy - 30, x + 100, yy + 30), outline=GREY, width=5)
            d.text((x + 125, yy), txt, font=F("b", 44), fill=NAVY if on else (170, 174, 186), anchor="lm")
        ft, ftxt = a["foot"]
        if t >= ft:
            q = ease((t - ft) / 0.3); yy = y + 110 + n * rowh + 40
            d.text((x + 40, yy), "⟳  " + ftxt if False else ftxt, font=F("x", 40), fill=ACC + (int(255 * q),), anchor="lm")
    return apply_alpha(im, al)

# ---------- B-roll: kad rakaman skrin (zoom perlahan) + tag ----------
def broll_frame(b, t, bg, cap):
    ok, f = cap.read()
    if not ok: return bg
    a = env(t, b["s"], b["e"], 0.15, 0.15)
    h, w = f.shape[:2]
    portrait = h > w
    if portrait:   # rakaman telefon: penuh skrin
        s = 1.0 + 0.04 * (t - b["s"]) / (b["e"] - b["s"])
        card = cv2.resize(f, (int(W * s), int(H * s)))
        oy, ox = (card.shape[0] - H) // 2, (card.shape[1] - W) // 2
        out = card[oy:oy + H, ox:ox + W]
    else:
        dim = cv2.GaussianBlur(bg, (0, 0), 18); dim = (dim.astype(np.float32) * 0.45 + np.array([143, 59, 42], np.float32) * 0.25).astype(np.uint8)
        cw = 1000; s = 1.0 + 0.05 * (t - b["s"]) / (b["e"] - b["s"])
        ch = int(h * cw / w)
        card = cv2.resize(f, (int(cw * s), int(ch * s)), interpolation=cv2.INTER_AREA)
        card = card[(card.shape[0] - ch) // 2:(card.shape[0] - ch) // 2 + ch, (card.shape[1] - cw) // 2:(card.shape[1] - cw) // 2 + cw]
        out = dim.copy(); x0, y0 = 40, 1000 - ch // 2
        m = np.zeros((ch, cw), np.uint8); cv2.rectangle(m, (0, 0), (cw - 1, ch - 1), 255, -1)
        r = 28
        for (cx, cy) in [(r, r), (cw - r - 1, r), (r, ch - r - 1), (cw - r - 1, ch - r - 1)]:
            m[max(0, cy - r):cy + r + 1, max(0, cx - r):cx + r + 1] = 0; cv2.circle(m, (cx, cy), r, 255, -1)
        m[r:ch - r, :] = 255; m[:, r:cw - r] = 255
        mf = (m.astype(np.float32) / 255)[..., None]
        reg = out[y0:y0 + ch, x0:x0 + cw].astype(np.float32)
        out[y0:y0 + ch, x0:x0 + cw] = (reg * (1 - mf) + card.astype(np.float32) * mf).astype(np.uint8)
    # tag kecil
    tg = layer(); d = ImageDraw.Draw(tg); f = F("s", 36); tw = f.getlength(b["tag"])
    yy = (1000 - ch // 2 - 60) if not portrait else 1310   # atas kad / atas caption (tidak bertindih caption)
    d.rounded_rectangle((L, yy - 40, L + tw + 70, yy + 40), 40, fill=NAVY + (235,)); d.ellipse((L + 24, yy - 9, L + 42, yy + 9), fill=ACC)
    d.text((L + 54, yy), b["tag"], font=f, fill=WHITE, anchor="lm")
    out = comp(out, tg)
    return cv2.addWeighted(out, a, bg, 1 - a, 0) if a < 1 else out

def comp(bgr, rgba_img):
    a = np.asarray(rgba_img, dtype=np.float32)
    al = a[..., 3:4] / 255
    if al.max() == 0: return bgr
    rgb = a[..., [2, 1, 0]]
    return (bgr.astype(np.float32) * (1 - al) + rgb * al).astype(np.uint8)

# ---------- thumbnail & end card ----------
def hook_layer():
    im = layer(); d = ImageDraw.Draw(im); hk = C["hook"]
    # gelapkan bahagian bawah sedikit supaya teks jelas
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for y in range(800, H): gd.line((0, y, W, y), fill=(10, 15, 40, int(min(150, (y - 800) * 0.35))))
    im.alpha_composite(g)
    f1 = fit_font(hk["l1"], "k", 820, 120); f2 = fit_font(hk["l2"], "k", 760, 112); fc = F("x", 40)
    y = 1010
    cw = fc.getlength(hk["chip"]) + 60
    d.rounded_rectangle((L, y - 120, L + cw, y - 52), 34, fill=ACC); d.text((L + 30, y - 86), hk["chip"], font=fc, fill=WHITE, anchor="lm")
    d.text((L, y + 10), hk["l1"], font=f1, fill=WHITE, anchor="lm", stroke_width=8, stroke_fill=INK)
    tw = f2.getlength(hk["l2"]); y2 = y + 160
    d.rounded_rectangle((L - 10, y2 - 78, L + tw + 40, y2 + 78), 24, fill=NAVY)
    d.text((L + 15, y2 + 4), hk["l2"], font=f2, fill=WHITE, anchor="lm")
    return im
def end_card():
    im = Image.new("RGBA", (W, H), NAVY + (255,)); d = ImageDraw.Draw(im)
    lg = Image.open(f"{WD}/logo_white.png").convert("RGBA"); lg = lg.crop(lg.getbbox())
    s = 560 / lg.width; lg = lg.resize((560, int(lg.height * s)), Image.LANCZOS)
    im.alpha_composite(lg, ((W - 560) // 2, 640))
    y = 640 + lg.height + 90
    d.text((W // 2, y), C["tagline"], font=F("b", 54), fill=WHITE, anchor="mm")
    f = fit_font(C["cta"], "x", 860, 40); tw = f.getlength(C["cta"])
    d.rounded_rectangle((W / 2 - tw / 2 - 45, y + 90, W / 2 + tw / 2 + 45, y + 190), 50, fill=ACC)
    d.text((W // 2, y + 140), C["cta"], font=f, fill=WHITE, anchor="mm")
    d.text((W // 2, y + 270), C["email"], font=F("m", 44), fill=WHITE, anchor="mm")
    return cv2.cvtColor(np.asarray(im)[..., :3], cv2.COLOR_RGB2BGR)

SRC = os.environ.get("SRC", "bokeh.mp4")
if os.environ.get("TEST"):   # QC: tulis frame pada masa output tertentu sahaja
    cap = cv2.VideoCapture(f"{WD}/{SRC}"); outs = []
    for tt in map(float, os.environ["TEST"].split(",")):
        if tt < OFF:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(C["thumb_o"] * FPS)); ok, f = cap.read(); out = comp(grade(frame_cam(f, 1.16)), hook_layer())
        elif tt >= TOTAL - END:
            out = end_card()
        else:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int((tt - OFF) * FPS)); ok, f = cap.read(); out = grade(frame_cam(f, zoom_at(tt)))
            for b in C["broll"]:
                if b["s"] <= tt < b["e"]:
                    bc = cv2.VideoCapture(f"{WD}/br/{b['clip']}.mp4"); bc.set(cv2.CAP_PROP_POS_FRAMES, int((tt - b["s"]) * FPS)); out = broll_frame(b, tt, out, bc)
            for a in C["anim"]:
                if a["s"] <= tt < a["e"]:
                    im = draw_anim(a, tt)
                    if im is not None: out = comp(out, im)
        outs.append(cv2.resize(out, (360, 640)))
    rows = [np.hstack(outs[i:i + 6] + [np.zeros((640, 360, 3), np.uint8)] * (6 - len(outs[i:i + 6]))) for i in range(0, len(outs), 6)]
    cv2.imwrite(OUT, np.vstack(rows)); sys.exit(0)
REUSE = os.environ.get("REUSE") == "1" and os.path.exists(OUT + ".noass.mp4")
tmp = OUT + ".noass.mp4"
if not REUSE:
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    # thumbnail (frame terbaik dari masa isi thumb_o)
    c2 = cv2.VideoCapture(f"{WD}/{SRC}"); c2.set(cv2.CAP_PROP_POS_FRAMES, int(C["thumb_o"] * FPS)); ok, th = c2.read()
    th = grade(frame_cam(th, 1.16)); th = comp(th, hook_layer())
    cv2.imwrite(THUMB, th)
    for _ in range(int(OFF * FPS)): enc.stdin.write(th.tobytes())
    cap = cv2.VideoCapture(f"{WD}/{SRC}")
    caps = {b["clip"]: None for b in C["broll"]}
    n = int(round(CD * FPS)); last = th
    for i in range(n):
        ok, f = cap.read()
        if not ok: f = last
        t = OFF + i / FPS
        out = grade(frame_cam(f, zoom_at(t)))
        for b in C["broll"]:
            if b["s"] <= t < b["e"]:
                if caps[b["clip"]] is None: caps[b["clip"]] = cv2.VideoCapture(f"{WD}/br/{b['clip']}.mp4")
                out = broll_frame(b, t, out, caps[b["clip"]])
        for a in C["anim"]:
            if a["s"] <= t < a["e"]:
                im = draw_anim(a, t)
                if im is not None: out = comp(out, im)
        last = out; enc.stdin.write(out.tobytes())
        if i % 300 == 0: print("frame", i, "/", n, flush=True)
    ec = end_card()
    for k in range(int(round(END * FPS))):
        xa = min(1.0, k / 6.0); enc.stdin.write((cv2.addWeighted(ec, xa, last, 1 - xa, 0) if xa < 1 else ec).tobytes())
    enc.stdin.close(); enc.wait()

# ---------- audio ----------
inputs = ["-i", f"{WD}/base.wav"]
flt = [f"[0:a]adelay={int(OFF*1000)}|{int(OFF*1000)},apad=whole_dur={TOTAL}[v]"]; mix = ["[v]"]
VOL = {"pop": 0.16, "whoosh": 0.12, "click": 0.22, "ding": 0.12, "bonk": 0.16}
SFXD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "edit", "sfx")
for k, s in enumerate(P["sfx"]):
    inputs += ["-i", f"{SFXD}/{s['f']}.wav"]; dl = int(s["t"] * 1000)
    flt.append(f"[{k+1}:a]aformat=channel_layouts=stereo,aresample=48000,volume={VOL.get(s['f'],0.15)},adelay={dl}|{dl}[s{k}]"); mix.append(f"[s{k}]")
flt.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,aresample=48000[a]")
ap = OUT + ".a.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(flt), "-map", "[a]", "-t", str(TOTAL), "-ar", "48000", ap + ".1.wav"], check=True)
meas = subprocess.run(["ffmpeg", "-nostats", "-i", ap + ".1.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", meas)[-1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ap + ".1.wav", "-af", f"volume={-14.0 - I:.2f}dB,alimiter=limit=0.84:attack=2:release=60:level=false",
                "-ar", "48000", ap], check=True)
os.remove(ap + ".1.wav")
vf = f"ass={ED}/captions.ass"
if (OW, OH) != (W, H): vf += f",scale={OW}:{OH}:flags=lanczos"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", ap, "-vf", vf, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
                "-crf", CRF, "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
m = subprocess.run(["ffmpeg", "-nostats", "-i", OUT, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print("LUFS", re.findall(r"I:\s+(-?[0-9.]+) LUFS", m)[-1], "TP", re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", m)[-1])
print("ok", OUT)
