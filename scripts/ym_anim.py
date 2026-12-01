"""Animasi wording & ikon ringkas Yuran.my (kemas, profesional; tiada glitch/shake).

Setiap anim dalam config: {"type", "s", "e", ...} (masa SUMBER). draw(anim, t) pulang RGBA 1080x1920 atau None,
t = saat sejak anim mula. Warna brand: biru utama #2A3B8F, biru aksen #29ABE2, hitam #231F20, kelabu #E7E8E9, putih.
Semua teks dalam safe zone TikTok: x <= 918 (bukan jalur kanan 15%), y <= 1536 (bukan bawah 20%).

Jenis:
  bigtext   {lines:[{text, color:"w"|"a"}], y}                       teks besar pop masuk
  pins      {text, y, pins:[[x,y,delay],...]}                        pin lokasi jatuh + teks
  gear      {lines, y, gx, gy}                                       gear berputar + teks
  checklist {items:[{text, at}], footer, footer_at, y}               kad senarai, tanda ✓ ikut masa disebut
  clock     {lines, y, cx, cy}                                       jam, jarum berputar + teks
  strike    {old, new, strike_at, new_at, y}                         perkataan lama dipotong, perkataan baru masuk
  calendar  {old, new, flip_at, sub, sub_at, cx, cy}                 kalendar flip tahun
  route     {pins:[{x,y,label,at,ldx}], face, texts:[{lines,s,e,y}]}  jalan raya antara checkpoint; wajah
                                                                     bergerak dari pin ke pin (tiba pada 'at')
  pill      {text, fs, y}                                            pil biru teks putih (nota santai)
"""
import os
ASSET_DIR = "."     # ditetapkan oleh ym_render (work_dir) untuk fail seperti face.png
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BLUE, ACC, INK, GREY, WHITE = (42, 59, 143), (41, 171, 226), (35, 31, 32), (231, 232, 233), (255, 255, 255)
CX = 470            # pusat teks: tengah kawasan selamat (0..918 + margin)
F = "/usr/share/fonts/opentype/inter/Inter-{}.otf"

@lru_cache(None)
def font(w, s): return ImageFont.truetype(F.format(w), s)

def ease_out_back(x):
    x = min(max(x, 0.0), 1.0); c = 1.6
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def smooth(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

@lru_cache(None)
def text_img(text, size, color="w", weight="Black"):
    fill = {"w": WHITE, "a": ACC, "b": BLUE, "g": GREY}[color]
    f = font(weight, size); sw = max(6, size // 14)
    l, t, r, b = f.getbbox(text, stroke_width=sw)
    im = Image.new("RGBA", (r - l + 24, b - t + 36), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((12 - l, 12 - t + 10), text, font=f, fill=(0, 0, 0, 90), stroke_width=sw, stroke_fill=(0, 0, 0, 90))  # bayang
    d.text((12 - l, 12 - t), text, font=f, fill=fill, stroke_width=sw, stroke_fill=INK)
    return im

def fit_size(text, base, maxw=820):
    w = font("Black", base).getlength(text)
    return base if w <= maxw else int(base * maxw / w)

def paste_c(canvas, im, cx, cy, sc=1.0, alpha=1.0):
    if sc <= 0.01 or alpha <= 0.01: return
    if abs(sc - 1) > 0.01:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda a: int(a * alpha)))
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def fade_out(a, t):
    return min(1.0, max(0.0, (a["e"] - a["s"] - t) / 0.2))

def lines_block(cv, lines, y, t, a, step=0.12, base=120, gap=1.08):
    yy = y
    for k, ln in enumerate(lines):
        fs = ln.get("fs") or fit_size(ln["text"], base)
        im = text_img(ln["text"], fs, ln.get("color", "w"))
        tk = t - k * step - ln.get("delay", 0)
        if tk > 0:
            paste_c(cv, im, CX, yy + im.height / 2, 0.6 + 0.4 * ease_out_back(tk / 0.28), fade_out(a, t) * min(1, tk / 0.12))
        yy += im.height * gap - 30

def pin_img(r):
    im = Image.new("RGBA", (r * 2 + 20, int(r * 3.0) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = r + 10, r + 10
    d.ellipse((cx - r * 0.7, int(r * 2.75), cx + r * 0.7, int(r * 2.75) + r * 0.35), fill=(0, 0, 0, 70))
    d.polygon([(cx - r * 0.82, cy + r * 0.55), (cx + r * 0.82, cy + r * 0.55), (cx, cy + r * 1.95)], fill=BLUE)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BLUE, outline=WHITE, width=max(4, r // 8))
    d.ellipse((cx - r * 0.38, cy - r * 0.38, cx + r * 0.38, cy + r * 0.38), fill=WHITE)
    return im

def gear_img(r, ang):
    s = r * 2 + 8; im = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = s; n = 8; pts = []
    for k in range(n * 4):
        th = math.radians(ang) + k * math.pi * 2 / (n * 4)
        rr = (r if (k % 4) in (0, 1) else r * 0.78) * 2
        pts.append((c + rr * math.cos(th), c + rr * math.sin(th)))
    d.polygon(pts, fill=ACC, outline=WHITE)
    d.ellipse((c - r * 1.1, c - r * 1.1, c + r * 1.1, c + r * 1.1), fill=ACC)
    d.ellipse((c - r * 0.55, c - r * 0.55, c + r * 0.55, c + r * 0.55), fill=WHITE)
    return im.resize((s, s), Image.LANCZOS)

ROAD, ROAD_EDGE = (74, 79, 92), (255, 255, 255)

def _bez(p0, c, p1, n=60):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1]) for u in [k / n for k in range(n + 1)]]

@lru_cache(None)
def _route_path(key):
    pts = [tuple(p) for p in key]; path = [pts[0]]; idx = [0]
    for k in range(len(pts) - 1):
        p0, p1 = pts[k], pts[k + 1]
        if abs(p1[0] - p0[0]) > abs(p1[1] - p0[1]):   # mendatar: lengkung ke atas
            c = ((p0[0] + p1[0]) / 2, min(p0[1], p1[1]) - 90)
        else:                                          # menegak: lengkung ke luar
            c = (max(p0[0], p1[0]) + 70, (p0[1] + p1[1]) / 2)
        seg = _bez(p0, c, p1)[1:]; path += seg; idx.append(len(path) - 1)
    L = [0.0]
    for k in range(1, len(path)): L.append(L[-1] + math.dist(path[k - 1], path[k]))
    return path, idx, L

def _point_at(path, L, d):
    d = min(max(d, 0), L[-1])
    for k in range(1, len(L)):
        if L[k] >= d:
            f = (d - L[k - 1]) / max(1e-6, L[k] - L[k - 1])
            return (path[k - 1][0] + (path[k][0] - path[k - 1][0]) * f, path[k - 1][1] + (path[k][1] - path[k - 1][1]) * f)
    return path[-1]

@lru_cache(None)
def _face(path_, size):
    im = Image.open(os.path.join(ASSET_DIR, path_)).convert("RGBA").resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size + 20, size + 28), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.ellipse((6, 14, size + 14, size + 22), fill=(0, 0, 0, 70))
    d.ellipse((0, 0, size + 19, size + 19), fill=WHITE)
    out.alpha_composite(im, (10, 10)); return out

def pin_check_img(r, done):
    im = pin_img(r)
    if done:
        d = ImageDraw.Draw(im); cx, cy = r + 10, r + 10
        d.polygon([(cx - r * 0.82, cy + r * 0.55), (cx + r * 0.82, cy + r * 0.55), (cx, cy + r * 1.95)], fill=ACC)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ACC, outline=WHITE, width=max(4, r // 8))
        d.line([(cx - r * 0.42, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.34), (cx + r * 0.45, cy - r * 0.3)], fill=WHITE, width=max(6, r // 5), joint="curve")
    return im

@lru_cache(None)
def label_img(text, fs=46):
    f = font("ExtraBold", fs); w = int(f.getlength(text)) + 44
    im = Image.new("RGBA", (w, fs + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, fs + 29), (fs + 30) // 2, fill=BLUE)
    d.text((22, 9), text, font=f, fill=WHITE); return im

def draw(a, t):
    if t < 0 or t > a["e"] - a["s"]: return None
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); typ = a["type"]; fo = fade_out(a, t)
    if typ == "bigtext":
        lines_block(cv, a["lines"], a.get("y", 1180), t, a, base=a.get("base", 130))
    elif typ == "pins":
        for k, (x, y, dl) in enumerate(a["pins"]):
            tk = t - dl
            if tk <= 0: continue
            drop = 1 - ease_out_back(tk / 0.35)
            paste_c(cv, pin_img(a.get("r", 46)), x, y - 160 * drop, 1.0, fo * min(1, tk / 0.1))
        lines_block(cv, [{"text": a["text"], "color": "w"}], a.get("y", 1250), t - 0.1, a, base=130)
    elif typ == "gear":
        paste_c(cv, gear_img(a.get("r", 110), t * 90), a.get("gx", 470), a.get("gy", 1110), 0.5 + 0.5 * ease_out_back(t / 0.3), fo)
        lines_block(cv, a["lines"], a.get("y", 1200), t - 0.1, a, base=112)
    elif typ == "checklist":
        x0, x1 = a.get("x0", 70), a.get("x1", 640); y0 = a.get("y", 1080); rowh = 104; n = len(a["items"])
        hh = 50 + rowh * n + (104 if a.get("footer") else 0)
        sc = 0.85 + 0.15 * ease_out_back(t / 0.3); al = fo * min(1, t / 0.15)
        card = Image.new("RGBA", (x1 - x0 + 40, hh + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle((20, 28, x1 - x0 + 20, hh + 28), 36, fill=(0, 0, 0, 60))
        d.rounded_rectangle((20, 20, x1 - x0 + 20, hh + 20), 36, fill=WHITE)
        for k, it in enumerate(a["items"]):
            yy = 20 + 30 + k * rowh; on = t >= it["at"] - a["s"]
            bx = 50; d.rounded_rectangle((bx, yy + 8, bx + 74, yy + 82), 18, fill=ACC if on else GREY)
            if on:
                p = min(1, (t - it["at"] + a["s"]) / 0.2)
                pts = [(bx + 17, yy + 46), (bx + 32, yy + 62), (bx + 59, yy + 28)]
                if p < 0.5: pts = [pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * p * 2, pts[0][1] + (pts[1][1] - pts[0][1]) * p * 2)]
                else: pts = [pts[0], pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * (p - .5) * 2, pts[1][1] + (pts[2][1] - pts[1][1]) * (p - .5) * 2)]
                d.line(pts, fill=WHITE, width=11, joint="curve")
            d.text((bx + 100, yy + 10), it["text"], font=font("ExtraBold", 62), fill=INK if on else (150, 152, 160))
        if a.get("footer") and t >= a["footer_at"] - a["s"]:
            fy = 20 + 30 + n * rowh + 4
            d.rounded_rectangle((44, fy, x1 - x0 - 4, fy + 84), 26, fill=BLUE)
            ft = a["footer"]; fw = d.textlength(ft, font=font("Black", 54))
            d.text(((x1 - x0 + 40 - fw) / 2, fy + 10), ft, font=font("Black", 54), fill=WHITE)
        paste_c(cv, card, (x0 + x1) / 2, y0 + hh / 2, sc, al)
    elif typ == "clock":
        cx, cy, r = a.get("cx", 470), a.get("cy", 1080), a.get("r", 130)
        im = Image.new("RGBA", (r * 2 + 40, r * 2 + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r + 20
        d.ellipse((c - r, c - r + 8, c + r, c + r + 8), fill=(0, 0, 0, 60))
        d.ellipse((c - r, c - r, c + r, c + r), fill=WHITE, outline=BLUE, width=12)
        for k in range(12):
            th = k * math.pi / 6; d.line((c + (r - 26) * math.cos(th), c + (r - 26) * math.sin(th), c + (r - 14) * math.cos(th), c + (r - 14) * math.sin(th)), fill=BLUE, width=5)
        hm = math.radians(t * 360 * 0.9 - 90); hh = math.radians(t * 30 * 0.9 + 120)
        d.line((c, c, c + (r - 32) * math.cos(hm), c + (r - 32) * math.sin(hm)), fill=ACC, width=9)
        d.line((c, c, c + (r - 52) * math.cos(hh), c + (r - 52) * math.sin(hh)), fill=BLUE, width=12)
        d.ellipse((c - 11, c - 11, c + 11, c + 11), fill=BLUE)
        paste_c(cv, im, cx, cy, 0.5 + 0.5 * ease_out_back(t / 0.3), fo)
        lines_block(cv, a["lines"], a.get("y", 1220), t - 0.12, a, base=120)
    elif typ == "strike":
        y = a.get("y", 1130)
        old = text_img(a["old"], 140, "g")
        o_a = fo * min(1, t / 0.12)
        paste_c(cv, old, CX, y, 0.6 + 0.4 * ease_out_back(t / 0.28), o_a)
        ts_ = t - (a["strike_at"] - a["s"])
        if ts_ > 0:
            p = smooth(ts_ / 0.25); d = ImageDraw.Draw(cv)
            lx0 = CX - old.width / 2 + 10; lx1 = lx0 + (old.width - 20) * p
            d.line((lx0, y + 4, lx1, y - 4), fill=INK + (int(255 * fo),), width=16)
        tn = t - (a["new_at"] - a["s"])
        if tn > 0:
            new = text_img(a["new"], 160, "a")
            paste_c(cv, new, CX, y + 175, 0.5 + 0.5 * ease_out_back(tn / 0.3), fo * min(1, tn / 0.1))
    elif typ == "calendar":
        cx, cy = a.get("cx", 470), a.get("cy", 1060); cw, ch = 380, 330
        card = Image.new("RGBA", (cw + 40, ch + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle((20, 30, cw + 20, ch + 30), 34, fill=(0, 0, 0, 60))
        d.rounded_rectangle((20, 20, cw + 20, ch + 20), 34, fill=WHITE)
        d.rounded_rectangle((20, 20, cw + 20, 100), 34, fill=BLUE); d.rectangle((20, 70, cw + 20, 100), fill=BLUE)
        for rx in (95, cw - 55): d.rounded_rectangle((rx, 6, rx + 22, 48), 10, fill=INK)
        tf = t - (a["flip_at"] - a["s"]); yr = a["old"] if tf < 0.15 else a["new"]
        sq = 1.0 if tf < 0 else abs(math.cos(min(tf / 0.3, 1) * math.pi))
        num = text_img(yr, 130, "b" if yr == a["old"] else "a", "Black")
        if sq > 0.03:
            num = num.resize((num.width, max(1, int(num.height * sq))), Image.BICUBIC)
            card.alpha_composite(num, (int(20 + cw / 2 - num.width / 2), int(20 + 80 + (ch - 80) / 2 - num.height / 2)))
        paste_c(cv, card, cx, cy, 0.6 + 0.4 * ease_out_back(t / 0.3), fo * min(1, t / 0.12))
        if a.get("sub") and t >= a["sub_at"] - a["s"]:
            lines_block(cv, [{"text": a["sub"], "color": "w"}], a.get("sub_y", cy + ch / 2 + 50), t - (a["sub_at"] - a["s"]), a, base=96)
    elif typ == "route":
        T0 = a["s"]; pins = a["pins"]; r = a.get("r", 52)
        path, idx, L = _route_path(tuple((p["x"], p["y"]) for p in pins))
        d = ImageDraw.Draw(cv)
        # jalan dilukis progresif 0-0.7 s
        rev = smooth(t / 0.7) * L[-1]
        pts = [path[0]] + [path[k] for k in range(1, len(path)) if L[k] <= rev] + [_point_at(path, L, rev)]
        al = int(255 * fo)
        if len(pts) > 1:
            d.line(pts, fill=(255, 255, 255, al), width=40, joint="curve")
            d.line(pts, fill=ROAD + (al,), width=30, joint="curve")
            for k in range(0, int(rev), 44):     # garis putus-putus tengah jalan
                q0, q1 = _point_at(path, L, k), _point_at(path, L, min(k + 22, rev))
                d.line([q0, q1], fill=(255, 255, 255, al), width=5)
        # pin checkpoint jatuh satu-satu, bertukar biru aksen + ✓ bila wajah tiba
        for k, p in enumerate(pins):
            tk = t - 0.15 - k * 0.25
            if tk <= 0: continue
            done = t >= p["at"] - T0
            im = pin_check_img(r, done)
            drop = 1 - ease_out_back(tk / 0.35)
            x0, y0 = p["x"] - (r + 10), p["y"] - (int(r * 2.95) + 10) - 140 * drop
            im2 = im.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * fo * min(1, tk / 0.1))))
            cv.alpha_composite(im2, (int(x0), int(y0)))
            lb = label_img(p["label"]); lx = p["x"] + p.get("ldx", 0) - lb.width / 2
            paste_c(cv, lb, lx + lb.width / 2, p["y"] + p.get("ldy", 70), 0.7 + 0.3 * ease_out_back(tk / 0.3), fo * min(1, tk / 0.15))
        # wajah: muncul di pin pertama, bergerak sepanjang jalan, tiba pada 'at' setiap pin
        ats = [p["at"] - T0 for p in pins]
        if t >= ats[0] - 0.35:
            if t <= ats[0]: dd = 0.0
            elif t >= ats[-1]: dd = L[-1]
            else:
                k = max(i for i in range(len(ats)) if ats[i] <= t)
                f = smooth((t - ats[k]) / (ats[k + 1] - ats[k]))
                dd = L[idx[k]] + (L[idx[k + 1]] - L[idx[k]]) * f
            fx, fy = _point_at(path, L, dd)
            fc = _face(a["face"], a.get("face_size", 150))
            sc = 0.5 + 0.5 * ease_out_back((t - ats[0] + 0.35) / 0.35)
            paste_c(cv, fc, fx, fy - 10, sc, fo)
        for tx in a.get("texts", []):
            if tx["s"] - T0 <= t < tx["e"] - T0:
                sub = dict(a, s=tx["s"], e=tx["e"])
                lines_block(cv, tx["lines"], tx.get("y", 1250), t - (tx["s"] - T0), sub, base=tx.get("base", 120))
    elif typ == "pill":
        f = font("ExtraBold", a.get("fs", 64)); w = int(f.getlength(a["text"])) + 80; h = a.get("fs", 64) + 50
        im = Image.new("RGBA", (w, h + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 10, w - 1, h + 9), h // 2, fill=(0, 0, 0, 70))
        d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=BLUE)
        d.text((40, 18), a["text"], font=f, fill=WHITE)
        paste_c(cv, im, a.get("x", CX), a.get("y", 1380), 0.7 + 0.3 * ease_out_back(t / 0.3), fo * min(1, t / 0.15))
    return cv
