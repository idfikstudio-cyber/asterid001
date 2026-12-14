"""YM-F-021 Penerangan Taklimat Sistem Yuran.my Untuk Institusi TVET.

Gabung 5 klip majlis (tanpa audio asal) + animasi 4 fungsi + B-roll skrin Yuran.my + muzik + SFX.

python3 ym_tvet_render.py <work_dir> <plan.json> <out.mp4> <thumb.png> <WxH> <crf>
work_dir: raw/IMG_98xx.MOV, br/*, brand/logo_white.png, sfx/*.wav, music.wav
"""
import sys, json, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WD, PLAN, OUT, THUMB, SIZE, CRF = sys.argv[1:7]
OW, OH = map(int, SIZE.split("x"))
P = json.load(open(PLAN))
W, H, FPS = 1080, 1920, 30
NAVY, ACC, INK, GREY, WHITE = (0x2A, 0x3B, 0x8F), (0x29, 0xAB, 0xE2), (0x23, 0x1F, 0x20), (0xE7, 0xE8, 0xE9), (255, 255, 255)
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def F(sz, w="Bold"):
    k = (sz, w)
    if k not in _fc: _fc[k] = ImageFont.truetype(f"{FD}Inter-{w}.otf", sz)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return min(max(x, a), b)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eback(x):
    x = clamp(x); c1 = 1.4; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)

# ---------- asas grafik ----------
def shadow_card(w, h, r=36, fill=WHITE, sh=28, alpha=90):
    pad = sh * 2
    im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    s = Image.new("L", im.size, 0); ImageDraw.Draw(s).rounded_rectangle([pad, pad + 10, pad + w, pad + h + 10], r, fill=alpha)
    s = s.filter(ImageFilter.GaussianBlur(sh * 0.6))
    im.paste((10, 16, 50, 255), (0, 0), s)
    ImageDraw.Draw(im).rounded_rectangle([pad, pad, pad + w, pad + h], r, fill=fill + (255,))
    return im, pad

def text_w(d, s, f): return d.textlength(s, font=f)

def place(canvas, im, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.01: return
    if abs(scale - 1) > 0.002:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def env(t, s, e, fin=0.35, fout=0.25):
    """(progress_in, alpha) untuk elemen s..e"""
    if t < s or t >= e: return 0.0, 0.0
    pin = (t - s) / fin
    a = clamp(pin) * clamp((e - t) / fout)
    return pin, a

def chip(text, bg=ACC, fg=WHITE, sz=34, padx=26, pady=12, w="ExtraBold"):
    f = F(sz, w); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = int(text_w(d, text, f)); h = sz + pady * 2
    im = Image.new("RGBA", (tw + padx * 2, h), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, im.width - 1, h - 1], h // 2, fill=bg + (255,))
    dr.text((padx, pady + sz * 0.02), text, font=f, fill=fg)
    return im

# ---------- ikon ringkas ----------
def icon(kind, sz, col=WHITE, bg=None):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = sz / 100; lw = max(2, int(7 * s))
    if bg: d.rounded_rectangle([0, 0, sz - 1, sz - 1], int(26 * s), fill=bg + (255,))
    if kind == "pay":
        d.rounded_rectangle([18 * s, 28 * s, 82 * s, 72 * s], int(8 * s), outline=col, width=lw)
        d.rectangle([18 * s, 39 * s, 82 * s, 48 * s], fill=col)
        d.rectangle([28 * s, 58 * s, 46 * s, 63 * s], fill=col)
    elif kind == "receipt":
        pts = [(28 * s, 18 * s), (72 * s, 18 * s), (72 * s, 82 * s)]
        zz = [(72 * s - i * 8.8 * s, 82 * s - (i % 2) * 6 * s) for i in range(6)]
        d.line(pts + zz + [(28 * s, 82 * s), (28 * s, 18 * s)], fill=col, width=lw, joint="curve")
        for y in (34, 46, 58): d.line([38 * s, y * s, 62 * s, y * s], fill=col, width=lw)
    elif kind == "overdue":
        d.ellipse([20 * s, 20 * s, 80 * s, 80 * s], outline=col, width=lw)
        d.line([50 * s, 32 * s, 50 * s, 54 * s], fill=col, width=lw)
        d.ellipse([45 * s, 62 * s, 55 * s, 72 * s], fill=col)
    elif kind == "chart":
        for i, hh in enumerate((22, 36, 52)):
            x = 24 + i * 20; d.rounded_rectangle([x * s, (78 - hh) * s, (x + 12) * s, 78 * s], int(3 * s), fill=col)
        d.line([22 * s, 46 * s, 44 * s, 34 * s, 58 * s, 40 * s, 80 * s, 20 * s], fill=col, width=lw, joint="curve")
    elif kind == "check":
        d.line([24 * s, 52 * s, 42 * s, 70 * s, 78 * s, 32 * s], fill=col, width=int(lw * 1.5), joint="curve")
    elif kind == "download":
        d.line([50 * s, 18 * s, 50 * s, 62 * s], fill=col, width=lw)
        d.line([32 * s, 46 * s, 50 * s, 64 * s, 68 * s, 46 * s], fill=col, width=lw, joint="curve")
        d.line([24 * s, 80 * s, 76 * s, 80 * s], fill=col, width=lw)
    return im

FEAT_ICON = {1: "pay", 2: "receipt", 3: "overdue", 4: "chart"}

# ---------- elemen ----------
def header(n, title):
    c = chip(f"FUNGSI {n}", bg=ACC, sz=30)
    f = F(58, "ExtraBold"); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = int(text_w(d, title, f)); w = max(tw + 150 + 80, 560); h = 200
    card, pad = shadow_card(w, h, 34)
    dr = ImageDraw.Draw(card)
    card.alpha_composite(icon(FEAT_ICON[n], 96, WHITE, NAVY), (pad + 36, pad + (h - 96) // 2))
    card.alpha_composite(c, (pad + 156, pad + 30))
    dr.text((pad + 156, pad + 92), title, font=f, fill=NAVY)
    return card

def title_card():
    w, h = 900, 400
    card, pad = shadow_card(w, h, 40)
    dr = ImageDraw.Draw(card)
    c = chip("TAKLIMAT", sz=34); card.alpha_composite(c, (pad + (w - c.width) // 2, pad + 44))
    f1 = F(78, "ExtraBold"); s1 = "Sistem Yuran.my"
    dr.text((pad + (w - text_w(dr, s1, f1)) / 2, pad + 130), s1, font=f1, fill=NAVY)
    f2 = F(50, "Bold"); s2 = "untuk Institusi TVET"
    dr.text((pad + (w - text_w(dr, s2, f2)) / 2, pad + 250), s2, font=f2, fill=INK)
    return card

def label_pill(text):
    return chip(text, bg=NAVY, sz=36, padx=30, pady=16, w="Bold")

def four_tiles(t, s):
    """grid 2x2 fungsi, muncul satu-satu"""
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    names = ["Bayar yuran\nonline", "Resit\nonline", "Semak\ntunggakan", "Pantau\nprestasi yuran"]
    big = chip("4 FUNGSI UTAMA", bg=NAVY, sz=52, padx=40, pady=20)
    pi = (t - s) / 0.35
    place(canvas, big, W / 2, 420, 0.85 + 0.15 * eback(pi), clamp(pi))
    for i in range(4):
        st = s + 0.5 + i * 0.3; p = (t - st) / 0.35
        if p <= 0: continue
        card, pad = shadow_card(400, 330, 32)
        dr = ImageDraw.Draw(card)
        card.alpha_composite(icon(FEAT_ICON[i + 1], 120, WHITE, NAVY if i % 2 == 0 else ACC), (pad + 140, pad + 36))
        f = F(40, "ExtraBold")
        for j, ln in enumerate(names[i].split("\n")):
            dr.text((pad + (400 - text_w(dr, ln, f)) / 2, pad + 180 + j * 52), ln, font=f, fill=NAVY)
        cx = W / 2 + (-215 if i % 2 == 0 else 215); cy = 760 + (i // 2) * 370
        place(canvas, card, cx, cy, 0.8 + 0.2 * eback(p), clamp(p))
    return canvas

def anim_pay(t0):
    w, h = 820, 600
    card, pad = shadow_card(w, h, 36); d = ImageDraw.Draw(card); x0, y0 = pad, pad
    d.text((x0 + 50, y0 + 46), "Invois yuran", font=F(46, "ExtraBold"), fill=NAVY)
    chip_t = chip("BELUM BAYAR" if t0 < 2.2 else "DIBAYAR", bg=GREY if t0 < 2.2 else ACC, fg=INK if t0 < 2.2 else WHITE, sz=26)
    card.alpha_composite(chip_t, (x0 + w - 50 - chip_t.width, y0 + 50))
    for i, ww in enumerate((520, 420, 470)):
        y = y0 + 150 + i * 70
        d.rounded_rectangle([x0 + 50, y, x0 + 50 + ww * 0.6, y + 24], 12, fill=GREY)
        d.rounded_rectangle([x0 + w - 200, y, x0 + w - 50, y + 24], 12, fill=GREY)
    d.line([x0 + 50, y0 + 370, x0 + w - 50, y0 + 370], fill=GREY, width=3)
    # butang
    bx0, by0, bx1, by1 = x0 + 50, y0 + 420, x0 + w - 50, y0 + 540
    done = t0 >= 2.2
    press = 1 - 0.04 * math.sin(math.pi * clamp((t0 - 1.8) / 0.4)) if 1.8 <= t0 < 2.2 else 1
    cxm, cym = (bx0 + bx1) / 2, (by0 + by1) / 2; hw, hh = (bx1 - bx0) / 2 * press, (by1 - by0) / 2 * press
    d.rounded_rectangle([cxm - hw, cym - hh, cxm + hw, cym + hh], 60, fill=ACC if done else NAVY)
    lab = "Pembayaran berjaya" if done else "Bayar online"
    f = F(46, "ExtraBold"); tw = text_w(d, lab, f) + (70 if done else 0)
    tx = cxm - tw / 2
    if done:
        card.alpha_composite(icon("check", 60, WHITE), (int(tx - 4), int(cym - 30))); tx += 70
    d.text((tx, cym - 28), lab, font=f, fill=WHITE)
    # jari/tap
    if 1.4 <= t0 < 2.6:
        p = clamp((t0 - 1.8) / 0.5); r = 40 + 60 * p
        ov = Image.new("RGBA", card.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        fx, fy = cxm + 180, cym + 10
        if t0 >= 1.8: od.ellipse([fx - r, fy - r, fx + r, fy + r], outline=(255, 255, 255, int(200 * (1 - p))), width=6)
        od.ellipse([fx - 34, fy - 34, fx + 34, fy + 34], fill=(255, 255, 255, 150), outline=INK + (120,), width=3)
        card.alpha_composite(ov)
    return card

def anim_receipt(t0):
    w, h = 700, 720
    card, pad = shadow_card(w, h, 30); d = ImageDraw.Draw(card); x0, y0 = pad, pad
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 140], 30, fill=NAVY); d.rectangle([x0, y0 + 100, x0 + w, y0 + 140], fill=NAVY)
    card.alpha_composite(icon("receipt", 90, WHITE), (x0 + 40, y0 + 25))
    d.text((x0 + 150, y0 + 42), "RESIT", font=F(56, "ExtraBold"), fill=WHITE)
    for i in range(4):
        y = y0 + 190 + i * 70
        d.rounded_rectangle([x0 + 50, y, x0 + 300, y + 24], 12, fill=GREY)
        d.rounded_rectangle([x0 + w - 240, y, x0 + w - 50, y + 24], 12, fill=GREY)
    # cop DIBAYAR
    p = (t0 - 1.5) / 0.35
    if p > 0:
        st = Image.new("RGBA", (330, 330), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.ellipse([10, 10, 320, 320], outline=ACC + (255,), width=12)
        st.alpha_composite(icon("check", 140, ACC), (95, 50))
        fs = F(44, "ExtraBold"); sd.text(((330 - sd.textlength("DIBAYAR", font=fs)) / 2, 200), "DIBAYAR", font=fs, fill=ACC)
        st = st.rotate(-12, resample=Image.BICUBIC)
        place(card, st, x0 + w - 200, y0 + 470, 1.6 - 0.6 * eo(p), clamp(p))
    # butang muat turun
    q = (t0 - 2.4) / 0.3
    if q > 0:
        b = Image.new("RGBA", (w - 100, 100), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.rounded_rectangle([0, 0, w - 101, 99], 50, fill=ACC)
        b.alpha_composite(icon("download", 64, WHITE), (150, 18))
        bd.text((230, 22), "Muat turun resit", font=F(42, "ExtraBold"), fill=WHITE)
        place(card, b, x0 + w / 2, y0 + h - 90, 0.9 + 0.1 * eback(q), clamp(q))
    return card

def anim_overdue(t0):
    w, h = 840, 760
    card, pad = shadow_card(w, h, 34); d = ImageDraw.Draw(card); x0, y0 = pad, pad
    d.text((x0 + 50, y0 + 44), "Status bayaran", font=F(46, "ExtraBold"), fill=NAVY)
    st = ["ok", "due", "ok", "ok", "due"]
    for i, s_ in enumerate(st):
        y = y0 + 140 + i * 116
        d.rounded_rectangle([x0 + 40, y, x0 + w - 40, y + 96], 22, fill=(246, 247, 250))
        d.ellipse([x0 + 64, y + 22, x0 + 116, y + 74], fill=GREY)
        d.rounded_rectangle([x0 + 136, y + 26, x0 + 380, y + 46], 10, fill=GREY)
        d.rounded_rectangle([x0 + 136, y + 56, x0 + 290, y + 72], 8, fill=GREY)
        p = (t0 - (0.6 + i * 0.28)) / 0.3
        if p > 0:
            if s_ == "due":
                c = chip("TERTUNGGAK", bg=NAVY, sz=28)
            else:
                c = chip("SELESAI", bg=GREY, fg=(90, 96, 110), sz=28)
            place(card, c, x0 + w - 70 - c.width / 2, y + 48, 0.8 + 0.2 * eback(p), clamp(p))
    # sorot baris tertunggak
    q = (t0 - 2.4) / 0.4
    if q > 0:
        ov = Image.new("RGBA", card.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for i in (1, 4):
            y = y0 + 140 + i * 116
            od.rounded_rectangle([x0 + 34, y - 6, x0 + w - 34, y + 102], 26, outline=ACC + (int(255 * clamp(q)),), width=8)
        card.alpha_composite(ov)
    return card

def anim_chart(t0):
    w, h = 840, 700
    card, pad = shadow_card(w, h, 34); d = ImageDraw.Draw(card); x0, y0 = pad, pad
    d.text((x0 + 50, y0 + 44), "Prestasi kutipan yuran", font=F(46, "ExtraBold"), fill=NAVY)
    base = y0 + 600; hs = [0.38, 0.5, 0.46, 0.64, 0.74, 0.9]; bw = 82; gap = 40
    xs = [x0 + 70 + i * (bw + gap) for i in range(6)]
    d.line([x0 + 50, base, x0 + w - 50, base], fill=GREY, width=4)
    tops = []
    for i, hh in enumerate(hs):
        p = eo((t0 - (0.4 + i * 0.18)) / 0.5)
        top = base - 420 * hh * p
        if p > 0: d.rounded_rectangle([xs[i], top, xs[i] + bw, base], 14, fill=NAVY if i < 5 else ACC)
        tops.append((xs[i] + bw / 2, base - 420 * hh - 40))
    q = clamp((t0 - 1.8) / 0.9)
    if q > 0:
        n = 1 + q * 5; k = int(n); pts = tops[:k + 1] if k < 5 else tops
        if k < 5:
            fr_ = n - k; a, b = tops[k], tops[min(k + 1, 5)]
            pts = tops[:k + 1] + [(a[0] + (b[0] - a[0]) * fr_, a[1] + (b[1] - a[1]) * fr_)]
        d.line(pts, fill=ACC, width=10, joint="curve")
        for pnt in pts[:-1] if k < 5 else pts: d.ellipse([pnt[0] - 12, pnt[1] - 12, pnt[0] + 12, pnt[1] + 12], fill=WHITE, outline=ACC, width=6)
    return card

ANIM = {1: anim_pay, 2: anim_receipt, 3: anim_overdue, 4: anim_chart}

def recap(t, s):
    w, h = 860, 640
    card, pad = shadow_card(w, h, 36); d = ImageDraw.Draw(card); x0, y0 = pad, pad
    d.text((x0 + 50, y0 + 44), "Semua dalam Yuran.my", font=F(50, "ExtraBold"), fill=NAVY)
    names = ["Pembayaran yuran online", "Resit secara online", "Semak tunggakan", "Pantau prestasi yuran"]
    for i, nm in enumerate(names):
        y = y0 + 150 + i * 116
        card.alpha_composite(icon(FEAT_ICON[i + 1], 84, WHITE, NAVY), (x0 + 50, int(y)))
        d.text((x0 + 160, y + 18), nm, font=F(42, "Bold"), fill=INK)
        p = (t - (s + 0.5 + i * 0.35)) / 0.3
        if p > 0:
            ck = Image.new("RGBA", (72, 72), (0, 0, 0, 0)); ImageDraw.Draw(ck).ellipse([0, 0, 71, 71], fill=ACC)
            ck.alpha_composite(icon("check", 72, WHITE))
            place(card, ck, x0 + w - 90, y + 42, 0.6 + 0.4 * eback(p), clamp(p))
    return card

def cta_pill(text):
    return chip(text, bg=NAVY, sz=42, padx=40, pady=26, w="ExtraBold")

# ---------- caption ----------
def caption_img(text, sz=72):
    words = text.split(" "); f = F(sz, "ExtraBold"); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    parts = []; x = 0; sp = text_w(d, " ", f)
    for wd in words:
        hl = wd.startswith("*") or wd.endswith("*") or getattr(caption_img, "_on", False)
        if wd.startswith("*"): caption_img._on = True; hl = True
        if wd.endswith("*"): caption_img._on = False
        clean = wd.strip("*"); parts.append((x, clean, hl)); x += text_w(d, clean, f) + sp
    caption_img._on = False
    tw = int(x - sp); im = Image.new("RGBA", (tw + 40, sz + 50), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for x, wd, hl in parts:
        dr.text((x + 20, 18), wd, font=f, fill=ACC if hl else WHITE, stroke_width=9, stroke_fill=INK)
    return im

# ---------- sumber video ----------
def reader(path, ss_, dur, vf):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss_:.3f}", "-t", f"{dur + 0.2:.3f}", "-i", path, "-vf", vf + f",fps={FPS}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

def grade(f):
    x = f.astype(np.float32) / 255
    x = np.clip((x - 0.5) * 1.06 + 0.5 + 0.025, 0, 1)
    g = x.mean(axis=2, keepdims=True); x = np.clip(g + (x - g) * 1.06, 0, 1)
    return (x * 255 + 0.5).astype(np.uint8)

def kenburns(img, p, z0, z1, fx=0.5, fy=0.42):
    z = z0 + (z1 - z0) * p
    if z <= 1.001: return img
    w, h = W / z, H / z; x0 = clamp(fx * W - w / 2, 0, W - w); y0 = clamp(fy * H - h / 2, 0, H - h)
    import cv2
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def broll_bg():
    y = np.linspace(0, 1, H)[:, None, None]
    top = np.array(NAVY, np.float32); bot = np.array((0x16, 0x20, 0x55), np.float32)
    bg = (top * (1 - y) + bot * y).repeat(W, axis=1)
    im = Image.fromarray(bg.astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.ellipse([-300, 1100, 500, 1900], fill=ACC + (40,)); od.ellipse([700, -200, 1400, 500], fill=ACC + (30,))
    ov = ov.filter(ImageFilter.GaussianBlur(60)); im.alpha_composite(ov)
    return im

BG = broll_bg()

def screen_frame(fr_rgb, box_h=1120, cy=900):
    sc = Image.fromarray(fr_rgb); r = box_h / sc.height
    sc = sc.resize((int(sc.width * r), box_h), Image.BICUBIC)
    m = Image.new("L", sc.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, sc.width - 1, sc.height - 1], 40, fill=255)
    bez = 16; card, pad = shadow_card(sc.width + bez * 2, sc.height + bez * 2, 56, fill=(14, 18, 40), sh=30, alpha=140)
    card.paste(sc, (pad + bez, pad + bez), m)
    out = BG.copy(); out.alpha_composite(card, (int(W / 2 - card.width / 2), int(cy - card.height / 2)))
    return out

# ---------- render ----------
segs = P["segments"]; TOTAL = P["total"]; END_S = P["end_s"]
caps = [(c["s"], c["e"], caption_img(c["t"])) for c in P["captions"]]
HDR = {f["n"]: header(f["n"], f["title"]) for f in P["features"]}
TITLE = title_card(); LABEL = label_pill(P["label"]["text"]); CTA = cta_pill(P["cta"]["text"])
logo = Image.open(f"{WD}/brand/logo_white.png").convert("RGBA")

def end_card(t):
    im = Image.new("RGBA", (W, H), NAVY + (255,)); d = ImageDraw.Draw(im)
    p = eo((t - END_S) / 0.4)
    lg = logo.resize((560, 336), Image.LANCZOS)
    place(im, lg, W / 2, 640 - 30 * (1 - p), 1.0, clamp(p))
    f = F(64, "ExtraBold"); s1 = "Cara MUDAH Urus Yuran"
    tl = Image.new("RGBA", (W, 100), (0, 0, 0, 0)); ImageDraw.Draw(tl).text(((W - d.textlength(s1, font=f)) / 2, 10), s1, font=f, fill=WHITE)
    place(im, tl, W / 2, 900, 1, clamp((t - END_S - 0.15) / 0.3))
    b = chip(P["cta"]["text"], bg=ACC, sz=40, padx=40, pady=26, w="ExtraBold")
    place(im, b, W / 2, 1080, 0.9 + 0.1 * eback((t - END_S - 0.3) / 0.35), clamp((t - END_S - 0.3) / 0.3))
    e = chip("hello@yuran.my", bg=NAVY, sz=44, w="Bold")
    place(im, e, W / 2, 1230, 1, clamp((t - END_S - 0.45) / 0.3))
    return np.array(im.convert("RGB"))

def overlays(t, canvas):
    tt = P["title"]
    pi, a = env(t, tt["s"], tt["e"])
    if a > 0: place(canvas, TITLE, W / 2, 720, 0.85 + 0.15 * eback(pi), a)
    lb = P["label"]; pi, a = env(t, lb["s"], lb["e"])
    if a > 0: place(canvas, LABEL, 60 + LABEL.width / 2 - 40 * (1 - eo(pi)), 300, 1, a)
    g = P["grid"]
    if g["s"] <= t < g["e"]:
        lay = four_tiles(t, g["s"]); a = clamp((g["e"] - t) / 0.25)
        if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
        canvas.alpha_composite(lay)
    for f in P["features"]:
        pi, a = env(t, f["s"], f["e"], 0.4, 0.25)
        if a > 0: place(canvas, HDR[f["n"]], W / 2, 260 - 40 * (1 - eo(pi)), 1, a)
        pi, a = env(t, f["s"] + 0.35, f["broll_s"], 0.4, 0.2)
        if a > 0:
            card = ANIM[f["n"]](t - f["s"] - 0.35)
            place(canvas, card, W / 2, 860, 0.85 + 0.15 * eback(pi), a)
    r = P["recap"]; pi, a = env(t, r["s"], r["e"])
    if a > 0: place(canvas, recap(t, r["s"]), W / 2, 760, 0.85 + 0.15 * eback(pi), a)
    c = P["cta"]; pi, a = env(t, c["s"], c["e"], 0.3, 0.15)
    if a > 0: place(canvas, CTA, W / 2, 1210, 0.85 + 0.15 * eback(pi), a)
    for s, e, im in caps:
        if s <= t < e:
            p = clamp((t - s) / 0.12); place(canvas, im, W / 2, 1440, 0.9 + 0.1 * eo(p), 1)

def thumb_frame():
    th = P["thumb"]
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(th["t"]), "-i", f"{WD}/raw/{th['src']}", "-frames:v", "1",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    fr = kenburns(grade(fr), 1, 1, th["zoom"], th["fx"], th["fy"])
    im = Image.fromarray(fr).convert("RGBA")
    # gelapkan bawah sedikit supaya hook jelas
    gr = np.zeros((H, W, 4), np.uint8); yy = np.linspace(0, 1, H)
    gr[..., 3] = (np.clip((yy - 0.45) / 0.4, 0, 1) * 150)[:, None]; gr[..., :3] = (10, 14, 40)
    im.alpha_composite(Image.fromarray(gr))
    c = chip("TAKLIMAT", bg=ACC, sz=46, padx=34, pady=16); place(im, c, W / 2, 1010)
    for i, (txt, bg, fg) in enumerate(th["lines"]):
        f = F(96, "Black"); d = ImageDraw.Draw(im); tw = d.textlength(txt, font=f)
        box = Image.new("RGBA", (int(tw + 80), 140), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([0, 0, box.width - 1, 139], 26, fill=tuple(bg) + (255,))
        bd.text((40, 12), txt, font=f, fill=tuple(fg))
        place(im, box, W / 2, 1150 + i * 160)
    return im

TH = thumb_frame(); TH.convert("RGB").save(THUMB)
TH_ARR = np.array(TH.convert("RGB"))

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-vf", f"scale={OW}:{OH}:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", CRF, "-pix_fmt", "yuv420p",
                        f"{WD}/_video.mp4"], stdin=subprocess.PIPE)
NF = int(round(TOTAL * FPS))
fi = 0
def emit(arr):
    global fi
    enc.stdin.write(arr.tobytes()); fi += 1

for _ in range(int(round(P["thumb"]["dur"] * FPS))): emit(TH_ARR)
for sg in segs:
    n = int(round((sg["e"] - sg["s"]) * FPS)); path = f"{WD}/{sg['src']}"
    if sg["type"] == "event":
        pr = reader(path, sg["ss"], n / FPS, f"scale={W}:{H}")
        sz = W * H * 3
    else:
        crop = sg.get("crop")
        probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                           "-of", "json", path], capture_output=True, text=True).stdout)["streams"][0]
        sw, sh_ = probe["width"], probe["height"]
        if crop: sw, sh_ = map(int, crop.split(":")[:2])
        bw = int(round(sw * 1040 / sh_ / 2) * 2); sz = bw * 1040 * 3
        vf = (f"crop={crop}," if crop else "") + f"scale={bw}:1040"
        pr = reader(path, sg["ss"], n / FPS, vf)
        ins = sg.get("inset")   # callout: bahagian skrin dibesarkan dari resolusi asal
        if ins:
            iw_, ih_ = map(int, ins["crop"].split(":")[:2]); iw = ins["w"]; ih = int(round(ih_ * iw / iw_ / 2) * 2)
            pri = reader(path, sg["ss"], n / FPS, f"crop={ins['crop']},scale={iw}:{ih}:flags=lanczos"); isz = iw * ih * 3; ilast = None
    last = None
    for k in range(n):
        t = fi / FPS
        if sg["type"] == "event":
            buf = pr.stdout.read(sz)
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3) if len(buf) == sz else last
            last = fr
            base = kenburns(grade(fr), k / max(1, n - 1), sg.get("z0", 1.0), sg.get("z1", 1.07), sg.get("fx", 0.5), sg.get("fy", 0.42))
            canvas = Image.fromarray(base).convert("RGBA")
        else:
            buf = pr.stdout.read(sz)
            fr = np.frombuffer(buf, np.uint8).reshape(1040, bw, 3) if len(buf) == sz else last
            last = fr
            canvas = screen_frame(fr, 1040, 930)
            if ins:
                b2 = pri.stdout.read(isz)
                ifr = np.frombuffer(b2, np.uint8).reshape(ih, iw, 3) if len(b2) == isz else ilast
                ilast = ifr
                p = (t - sg["s"] - ins["after"]) / 0.35
                if p > 0 and ifr is not None:
                    card, pad = shadow_card(iw + 24, ih + 24, 24, sh=30, alpha=150)
                    m = Image.new("L", (iw, ih), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, iw - 1, ih - 1], 14, fill=255)
                    card.paste(Image.fromarray(ifr), (pad + 12, pad + 12), m)
                    ImageDraw.Draw(card).rounded_rectangle([pad, pad, pad + iw + 23, pad + ih + 23], 24, outline=ACC + (255,), width=6)
                    place(canvas, card, ins.get("cx", W / 2), ins["cy"], 0.8 + 0.2 * eback(p), clamp(p))
        overlays(t, canvas)
        emit(np.array(canvas.convert("RGB")))
    pr.stdout.close(); pr.wait()
while fi < int(round(END_S * FPS)): emit(np.array(canvas.convert("RGB")))
while fi < NF: emit(end_card(fi / FPS))
enc.stdin.close(); enc.wait()

# ---------- audio: muzik + SFX, -14 LUFS / -1 dBTP ----------
inputs = ["-i", f"{WD}/music.wav"]; flt = []; labs = ["[0:a]atrim=0:%.3f,volume=1.0[m]" % TOTAL]
for i, s in enumerate(P["sfx"]):
    inputs += ["-i", f"{WD}/sfx/{s['f']}.wav"]
    d = int(s["t"] * 1000)
    labs.append(f"[{i + 1}:a]volume={s.get('g', 0.35)},adelay={d}|{d}[s{i}]")
mix = "[m]" + "".join(f"[s{i}]" for i in range(len(P["sfx"]))) + f"amix=inputs={len(P['sfx']) + 1}:normalize=0:duration=first,loudnorm=I=-13.6:TP=-2:LRA=11,alimiter=limit=0.82:level=disabled:attack=2:release=60[a]"
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(labs + [mix]), "-map", "[a]", "-ar", "48000",
                "-c:a", "pcm_s16le", f"{WD}/_audio.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{WD}/_video.mp4", "-i", f"{WD}/_audio.wav", "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("ok", fi, "frames", OUT)
