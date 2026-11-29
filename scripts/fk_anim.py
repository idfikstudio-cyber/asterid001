"""Animasi ilustrasi struktur (Fi-k Studio, warna brand) -> klip B-roll 9:16, 30 fps.

python3 fk_anim.py <jenis> <out.mp4> <saat>
jenis: struktur | piling | groundbeam | mendap | ikutpelan

Gaya: latar putih susu, garis bersih, hijau #304945 untuk label/penekanan, Montserrat.
Kandungan dilukis dalam y 420-1300 (atas: tajuk poin/tag; bawah: caption ±73%).
Dilukis pada 2x kemudian dikecilkan (antialias). Ilustrasi sahaja -- tiada AI / stok.
"""
import sys, subprocess, math, random
from PIL import Image, ImageDraw, ImageFont

KIND, OUT, DUR = sys.argv[1], sys.argv[2], float(sys.argv[3])
W, H, FPS, S = 1080, 1920, 30, 2
N = int(round(DUR * FPS))
GREEN = (0x30, 0x49, 0x45); BG = (246, 243, 238); INK = (40, 44, 46)
CONC = (196, 196, 190); CONC_D = (150, 152, 148); STEEL = (120, 70, 50)
SOIL_TOP = (186, 160, 124); SOIL_SOFT = (160, 132, 98); SOIL_HARD = (118, 100, 82); SOIL_RIVER = (140, 128, 104)
F = lambda w, s: ImageFont.truetype(f"/root/.fonts/Montserrat-{w}.ttf", int(s * S))

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def seg(t, a, b):  # progres 0..1 antara masa a..b (saat)
    return ease((t - a) / max(1e-3, b - a))

def R(d, box, **k):
    d.rectangle([v * S for v in box], **k)

def label(d, x, y, txt, a=1.0, size=40, box=True, anchor="mm"):
    if a <= 0: return
    f = F("ExtraBold", size)
    l, tp, r, b = d.textbbox((x * S, y * S), txt, font=f, anchor=anchor)
    if box:
        pad = 18 * S
        d.rounded_rectangle((l - pad, tp - pad * 0.7, r + pad, b + pad * 0.7), 14 * S,
                            fill=GREEN + (int(255 * a),))
        d.text((x * S, y * S), txt, font=f, fill=(255, 255, 255, int(255 * a)), anchor=anchor)
    else:
        d.text((x * S, y * S), txt, font=f, fill=GREEN + (int(255 * a),), anchor=anchor)

def title(d, txt, a):
    f = F("Black", 64)
    d.text((540 * S, 470 * S), txt, font=f, fill=GREEN + (int(255 * a),), anchor="mm")

def soil(d, y0, layers):
    """layers: [(tinggi, warna, nama)] mula dari y0 ke bawah."""
    y = y0
    for h, c, nm in layers:
        R(d, (0, y, W, y + h), fill=c)
        # tekstur titik halus
        rnd = random.Random(int(y))
        for _ in range(int(h * 1.2)):
            x, yy = rnd.uniform(0, W), rnd.uniform(y + 4, y + h - 4)
            d.ellipse(((x - 2) * S, (yy - 2) * S, (x + 2) * S, (yy + 2) * S),
                      fill=tuple(max(0, v - 22) for v in c))
        if nm:
            d.text((40 * S, (y + 18) * S), nm, font=F("SemiBold", 30), fill=(255, 255, 255, 230))
        y += h
    return y

def arrow_v(d, x, y0, y1, a):
    if a <= 0: return
    c = GREEN + (int(255 * a),); w = 5 * S
    d.line((x * S, y0 * S, x * S, y1 * S), fill=c, width=w)
    for yy, s in ((y0, 1), (y1, -1)):
        d.polygon([(x * S, yy * S), ((x - 14) * S, (yy + 22 * s) * S), ((x + 14) * S, (yy + 22 * s) * S)], fill=c)

def arrow_h(d, x0, x1, y, a):
    if a <= 0: return
    c = GREEN + (int(255 * a),); w = 5 * S
    d.line((x0 * S, y * S, x1 * S, y * S), fill=c, width=w)
    for xx, s in ((x0, 1), (x1, -1)):
        d.polygon([(xx * S, y * S), ((xx + 20 * s) * S, (y - 12) * S), ((xx + 20 * s) * S, (y + 12) * S)], fill=c)

def house(d, x0, x1, gy, wall_h, prog=1.0, roof=True, tilt=0.0, drop=0.0):
    """Dinding + bumbung ringkas. tilt/drop untuk bahagian yang mendap."""
    if prog <= 0: return
    top = gy - wall_h * prog
    pts = [(x0, gy + drop), (x1, gy + drop + tilt), (x1, top + drop + tilt), (x0, top + drop)]
    d.polygon([(px * S, py * S) for px, py in pts], fill=(255, 255, 255), outline=INK, width=4 * S)
    if roof and prog >= 1:
        rh = 110
        d.polygon([((x0 - 30) * S, (top + drop) * S), ((x1 + 30) * S, (top + drop + tilt) * S),
                   (((x0 + x1) / 2) * S, (top - rh + drop + tilt / 2) * S)], fill=GREEN, outline=INK, width=3 * S)

def piles(d, xs, y0, depth, prog, w=34):
    for x in xs:
        yb = y0 + depth * prog
        R(d, (x - w / 2, y0, x + w / 2, yb), fill=CONC, outline=CONC_D, width=3 * S)
        if prog > 0.05:   # hujung tirus
            d.polygon([((x - w / 2) * S, yb * S), ((x + w / 2) * S, yb * S), (x * S, (yb + 20) * S)], fill=CONC_D)

def crack(d, x, y0, y1, prog, seed=3, w=6):
    if prog <= 0: return
    rnd = random.Random(seed); pts = [(x, y0)]; n = 9
    for i in range(1, n + 1):
        pts.append((x + rnd.uniform(-22, 22), y0 + (y1 - y0) * i / n))
    k = max(2, int(len(pts) * prog))
    d.line([(px * S, py * S) for px, py in pts[:k]], fill=(30, 30, 30), width=w * S, joint="curve")

def frame(t):
    im = Image.new("RGBA", (W * S, H * S), BG + (255,)); d = ImageDraw.Draw(im, "RGBA")
    if KIND == "struktur":
        gy = 1000
        soil(d, gy, [(110, SOIL_TOP, ""), (140, SOIL_SOFT, ""), (200, SOIL_HARD, "tanah keras")])
        xs = [250, 540, 830]
        p_pile = seg(t, 0.15, 0.8); piles(d, xs, gy + 30, 300, p_pile)
        label(d, 900, 1200, "PILING", seg(t, 0.5, 0.75), 36)
        p_gb = seg(t, 0.8, 1.2)
        if p_gb > 0:
            R(d, (200, gy - 10, 200 + 680 * p_gb, gy + 40), fill=CONC_D, outline=INK, width=3 * S)
        label(d, 540, gy + 90, "GROUND BEAM", seg(t, 1.0, 1.25), 36)
        p_col = seg(t, 1.25, 1.8)
        for x in xs:
            R(d, (x - 20, gy - 10 - 340 * p_col, x + 20, gy - 10), fill=CONC, outline=INK, width=3 * S)
        p_bm = seg(t, 1.75, 2.15)
        if p_bm > 0:
            R(d, (200, 640, 200 + 680 * p_bm, 680), fill=CONC_D, outline=INK, width=3 * S)
        p_rf = seg(t, 2.05, 2.45)
        if p_rf > 0:
            d.polygon([(170 * S, 640 * S), (910 * S, 640 * S), (540 * S, (640 - 130 * p_rf) * S)], fill=GREEN)
        label(d, 540, 820, "TIANG + BEAM", seg(t, 1.6, 1.9), 34)
        title(d, "STRUKTUR RUMAH", seg(t, 0.0, 0.3))
    elif KIND == "piling":
        gy = 640
        soil(d, gy, [(160, SOIL_TOP, "tanah atas"), (300, SOIL_SOFT, "tanah lembut"), (240, SOIL_HARD, "tanah keras")])
        R(d, (120, gy - 60, 960, gy), fill=CONC_D, outline=INK, width=3 * S)   # tapak / pile cap
        xs = [340, 490, 640, 790]
        tgt = 640 + 160 + 300 + 70 - gy
        for k, x in enumerate(xs):
            p = seg(t, 0.2 + 0.25 * k, 0.9 + 0.25 * k)
            piles(d, [x], gy, tgt * p, 1.0, w=46)
            if 0 < p < 1:   # hentakan kecil
                d.line(((x - 40) * S, (gy - 8) * S, (x + 40) * S, (gy - 8) * S), fill=GREEN + (200,), width=6 * S)
        arrow_v(d, 960, gy + 10, gy + tgt, seg(t, 1.7, 2.0))
        label(d, 960, gy + tgt / 2 + 40, "DALAM", seg(t, 1.8, 2.1), 30)
        arrow_h(d, 317, 363, gy + tgt + 55, seg(t, 2.0, 2.3))
        label(d, 560, gy + tgt + 55, "KETEBALAN", seg(t, 2.1, 2.4), 30)
        title(d, "BERAPA PILING?", seg(t, 0.0, 0.3))
    elif KIND == "groundbeam":
        gy = 820
        soil(d, gy, [(180, SOIL_TOP, ""), (300, SOIL_SOFT, "")])
        xs = [200, 540, 880]
        piles(d, xs, gy + 70, 380, 1.0, w=40)
        for x in xs:
            R(d, (x - 60, gy + 20, x + 60, gy + 90), fill=CONC_D, outline=INK, width=3 * S)
        # sangkar besi
        p_r = seg(t, 0.2, 1.0); x1 = 140 + 800 * p_r
        if p_r > 0:
            for yy in (gy - 70, gy - 10):
                d.line((140 * S, yy * S, x1 * S, yy * S), fill=STEEL, width=7 * S)
            xx = 160
            while xx < x1:
                d.rectangle((xx * S, (gy - 76) * S, (xx + 2) * S, (gy - 4) * S), outline=STEEL, width=5 * S); xx += 45
        # konkrit
        p_c = seg(t, 1.1, 1.7)
        if p_c > 0:
            R(d, (130, gy - 90, 130 + 820 * p_c, gy + 20), fill=CONC + (235,), outline=INK, width=3 * S)
        arrow_v(d, 1000, gy - 90, gy + 20, seg(t, 1.7, 2.0))
        label(d, 540, gy - 190, "BERAPA TEBAL?", seg(t, 1.8, 2.1), 44)
        title(d, "GROUND BEAM", seg(t, 0.0, 0.3))
    elif KIND == "extend":       # rumah landed + blok extend masuk dari kanan
        gy = 1080
        R(d, (0, gy, W, gy + 400), fill=SOIL_TOP)
        R(d, (0, gy - 14, W, gy), fill=(150, 170, 120))                       # rumput
        house(d, 140, 560, gy, 300 * seg(t, 0.0, 0.35) + 1e-3)
        label(d, 350, gy - 150, "RUMAH LANDED", seg(t, 0.3, 0.55), 28)
        p = seg(t, 0.7, 1.5); dx = (1 - p) * 520
        if p > 0:
            R(d, (560 + dx, gy - 220, 900 + dx, gy), fill=(255, 255, 255), outline=INK, width=4 * S)
            R(d, (560 + dx, gy - 250, 930 + dx, gy - 220), fill=GREEN)
        label(d, 730, gy - 110, "EXTEND", seg(t, 1.4, 1.7), 34)
        if seg(t, 1.6, 1.9) > 0:
            arrow_h(d, 600, 860, gy - 330, seg(t, 1.6, 1.9))
        title(d, "NAK EXTEND RUMAH", seg(t, 0.0, 0.3))
    elif KIND == "tambah":       # nak tambah kiri, nak tambah kanan
        gy = 1080
        R(d, (0, gy, W, gy + 400), fill=SOIL_TOP)
        R(d, (0, gy - 14, W, gy), fill=(150, 170, 120))
        house(d, 360, 720, gy, 280)
        for side, a, b in ((-1, 0.2, 0.9), (1, 0.8, 1.5)):
            p = seg(t, a, b)
            if p <= 0: continue
            x0 = 120 if side < 0 else 720; x1 = 360 if side < 0 else 960
            off = side * (1 - p) * 300
            R(d, (x0 + off, gy - 200, x1 + off, gy), fill=(255, 255, 255), outline=INK, width=4 * S)
            R(d, (x0 + off - (12 if side < 0 else 0), gy - 228, x1 + off + (12 if side > 0 else 0), gy - 200), fill=GREEN)
            label(d, (x0 + x1) / 2, gy - 100, "TAMBAH KIRI" if side < 0 else "TAMBAH KANAN", seg(t, b - 0.2, b + 0.1), 22)
        title(d, "NAK ITU, NAK INI", seg(t, 0.0, 0.3))
    elif KIND == "bulan":        # kalendar berjalan, crack mula muncul
        R(d, (0, 560, W, 1340), fill=(252, 251, 248))
        cx, cy = 540, 860; cw, ch = 560, 470
        d.rounded_rectangle(((cx - cw / 2) * S, (cy - ch / 2) * S, (cx + cw / 2) * S, (cy + ch / 2) * S), 24 * S,
                            fill=(255, 255, 255), outline=INK, width=4 * S)
        R(d, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy - ch / 2 + 90), fill=GREEN)
        mo = ["BULAN 1", "BULAN 2", "BULAN 3"][min(2, int(t / 0.6))]
        d.text((cx * S, (cy - ch / 2 + 45) * S), mo, font=F("Black", 46), fill=(255, 255, 255), anchor="mm")
        n_x = int(28 * ((t % 0.6) / 0.6)) if t < 1.8 else 28
        for k in range(28):
            gx, gyy = cx - 230 + (k % 7) * 76, cy - 110 + (k // 7) * 80
            d.rounded_rectangle(((gx - 26) * S, (gyy - 26) * S, (gx + 26) * S, (gyy + 26) * S), 8 * S, outline=CONC_D, width=3 * S)
            if k < n_x:
                d.line(((gx - 18) * S, (gyy - 18) * S, (gx + 18) * S, (gyy + 18) * S), fill=GREEN, width=6 * S)
                d.line(((gx + 18) * S, (gyy - 18) * S, (gx - 18) * S, (gyy + 18) * S), fill=GREEN, width=6 * S)
        crack(d, 960, 600, 1300, seg(t, 0.6, 1.9), seed=5, w=6)
        title(d, "BEBERAPA BULAN", seg(t, 0.0, 0.3))
    elif KIND == "tampal":       # crack -> ditampal -> crack balik
        R(d, (0, 560, W, 1340), fill=(240, 238, 232))
        rnd = random.Random(2)
        for _ in range(500):
            x, y = rnd.uniform(0, W), rnd.uniform(560, 1340)
            d.ellipse(((x - 2) * S, (y - 2) * S, (x + 2) * S, (y + 2) * S), fill=(225, 222, 215))
        crack(d, 540, 600, 1300, 1.0, seed=9, w=9)
        pa = seg(t, 0.3, 0.9)
        if pa > 0:   # tampalan simen
            d.rounded_rectangle((440 * S, 600 * S, 640 * S, (600 + 700 * pa) * S), 40 * S, fill=(214, 212, 205, 255))
        label(d, 540, 960, "TAMPAL", seg(t, 0.6, 0.9) * (1 - seg(t, 1.3, 1.5)), 50)
        crack(d, 545, 600, 1300, seg(t, 1.4, 2.2), seed=13, w=8)
        crack(d, 600, 760, 1050, seg(t, 1.7, 2.3), seed=21, w=5)
        label(d, 540, 960, "CRACK BALIK", seg(t, 1.9, 2.2), 50)
        title(d, "TAMPAL JE?", seg(t, 0.0, 0.3))
    elif KIND == "step1":        # salah vs betul
        title(d, "STEP PERTAMA", seg(t, 0.0, 0.3))
        for k, (txt, ok, a) in enumerate((("Panggil kontraktor terus", False, 0.2), ("Arkitek & engineer\ncek struktur tanah", True, 1.0))):
            p = seg(t, a, a + 0.4)
            if p <= 0: continue
            y0 = 620 + k * 330 + (1 - p) * 40
            fillc = (232, 230, 226) if not ok else GREEN
            d.rounded_rectangle((110 * S, y0 * S, 970 * S, (y0 + 250) * S), 30 * S, fill=fillc + (int(255 * p),))
            tc = (110, 110, 110) if not ok else (255, 255, 255)
            d.multiline_text((230 * S, (y0 + 125) * S), txt, font=F("ExtraBold", 44), fill=tc + (int(255 * p),), anchor="lm", spacing=10 * S)
            cx, cy = 170, y0 + 125
            if ok:
                d.line(((cx - 22) * S, cy * S, (cx - 5) * S, (cy + 22) * S, (cx + 28) * S, (cy - 24) * S), fill=(255, 255, 255, int(255 * p)), width=12 * S, joint="curve")
            else:
                for s1 in (1, -1):
                    d.line(((cx - 22) * S, (cy - 22 * s1) * S, (cx + 22) * S, (cy + 22 * s1) * S), fill=(110, 110, 110, int(255 * p)), width=10 * S)
                sp = seg(t, 0.6, 0.9)   # garis potong
                if sp > 0:
                    d.line((225 * S, cy * S, (225 + 690 * sp) * S, cy * S), fill=(110, 110, 110), width=6 * S)
    elif KIND == "siapa":        # rumah crack (kiri) -> SIAPA TANGGUNG? -> KITA (orang, kanan)
        gy = 1180
        R(d, (0, gy, W, gy + 300), fill=SOIL_TOP)
        R(d, (0, gy - 14, W, gy), fill=(150, 170, 120))
        house(d, 110, 560, gy, 300)
        crack(d, 330, gy - 290, gy - 10, 1.0, seed=4, w=8)
        crack(d, 470, gy - 230, gy - 90, 1.0, seed=8, w=5)
        label(d, 540, 620, "SIAPA TANGGUNG?", seg(t, 0.2, 0.5), 50)
        a = seg(t, 0.7, 1.1)   # orang (pemilik rumah) muncul
        if a > 0:
            px, c = 820, GREEN + (int(255 * a),)
            d.ellipse(((px - 55) * S, 880 * S, (px + 55) * S, 990 * S), fill=c)
            d.rounded_rectangle(((px - 95) * S, 1005 * S, (px + 95) * S, (gy - 2) * S), 60 * S, fill=c)
        label(d, 820, 760, "KITA", seg(t, 1.1, 1.4), 64)
        title(d, "TANGGUNG AKIBAT", seg(t, 0.0, 0.3))
    elif KIND == "chat":         # chat tak berjawab (ayat Farhan sendiri dari 0:25)
        px0, py0, px1, py1 = 190, 560, 890, 1320
        d.rounded_rectangle((px0 * S, py0 * S, px1 * S, py1 * S), 60 * S, fill=(30, 32, 33))
        d.rounded_rectangle(((px0 + 18) * S, (py0 + 18) * S, (px1 - 18) * S, (py1 - 18) * S), 46 * S, fill=(236, 229, 221))
        R(d, (px0 + 18, py0 + 60, px1 - 18, py0 + 150), fill=GREEN)
        d.ellipse(((px0 + 50) * S, (py0 + 78) * S, (px0 + 104) * S, (py0 + 132) * S), fill=(200, 205, 200))
        d.text(((px0 + 125) * S, (py0 + 105) * S), "Kontraktor", font=F("Bold", 40), fill=(255, 255, 255), anchor="lm")
        a = seg(t, 0.15, 0.45)
        if a > 0:   # bubble kita (hijau muda, kanan)
            y = py0 + 200 + (1 - a) * 30
            d.rounded_rectangle(((px0 + 120) * S, y * S, (px1 - 40) * S, (y + 175) * S), 24 * S, fill=(214, 236, 214, int(255 * a)))
            d.multiline_text(((px0 + 145) * S, (y + 24) * S), "Rumah saya crack lah,\nhari tu awak buat", font=F("SemiBold", 40),
                             fill=(30, 30, 30, int(255 * a)), spacing=8 * S)
        if a > 0:   # tanda tick: kelabu (dihantar) -> biru (seen) pada 0.8 s, tiada balasan
            y = py0 + 200
            seen = t >= 0.8
            tc = (52, 183, 241) if seen else (150, 150, 150)
            for dx in (0, 22):
                x0 = px1 - 120 + dx; yb = y + 148
                d.line(((x0) * S, (yb) * S, (x0 + 12) * S, (yb + 12) * S, (x0 + 34) * S, (yb - 14) * S), fill=tc + (int(255 * a),), width=6 * S, joint="curve")
            if seen:
                d.text(((px1 - 132) * S, (y + 146) * S), "Seen", font=F("SemiBold", 28), fill=(52, 140, 200), anchor="rm")
        label(d, 540, 1200, "tiada balasan…", seg(t, 1.3, 1.6), 44)
        title(d, "NAK GADUH PULA", seg(t, 0.0, 0.3))
    elif KIND == "loop":         # crack -> tampal -> crack -> tampal (tak berhenti)
        cx, cy, r = 540, 920, 300
        d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), outline=CONC_D, width=8 * S)
        ang = t * 300
        th = math.radians(-90 + ang)
        x, y = cx + r * math.cos(th), cy + r * math.sin(th)
        d.ellipse(((x - 18) * S, (y - 18) * S, (x + 18) * S, (y + 18) * S), fill=GREEN)
        for k, txt in enumerate(("CRACK", "TAMPAL", "CRACK", "TAMPAL")):
            th = math.radians(-90 + k * 90)
            x, y = cx + r * math.cos(th), cy + r * math.sin(th)
            act = int((ang % 360) // 90) == k
            f = F("ExtraBold", 40)
            l, tp, rr, b = d.textbbox((x * S, y * S), txt, font=f, anchor="mm")
            pad = 18 * S
            d.rounded_rectangle((l - pad, tp - pad, rr + pad, b + pad), 16 * S, fill=GREEN if act else (226, 223, 217))
            d.text((x * S, y * S), txt, font=f, fill=(255, 255, 255) if act else (100, 100, 100), anchor="mm")
        d.text((cx * S, cy * S), "∞", font=F("Black", 220), fill=GREEN + (int(255 * seg(t, 0.4, 0.8)),), anchor="mm")
        title(d, "CRACK SAMPAI BILA-BILA", seg(t, 0.0, 0.3))
    elif KIND == "cektanah":     # kanta pembesar menyusur lapisan tanah
        gy = 700
        soil(d, gy, [(170, SOIL_TOP, "tanah atas"), (260, SOIL_SOFT, "tanah lembut"), (200, SOIL_HARD, "tanah keras")])
        R(d, (0, gy - 14, W, gy), fill=(150, 170, 120))
        p = seg(t, 0.2, 1.8)
        mx, my = 300 + 480 * p, gy + 90 + 420 * p
        rr = 110
        d.ellipse(((mx - rr) * S, (my - rr) * S, (mx + rr) * S, (my + rr) * S), fill=(255, 255, 255, 70), outline=GREEN, width=14 * S)
        d.line(((mx + rr * 0.7) * S, (my + rr * 0.7) * S, (mx + rr * 1.5) * S, (my + rr * 1.5) * S), fill=GREEN, width=26 * S)
        d.text((mx * S, my * S), "?", font=F("Black", 110), fill=(255, 255, 255, 230), anchor="mm")
        label(d, 540, 590, "CEK STRUKTUR TANAH", seg(t, 0.3, 0.6), 40)
        title(d, "CEK DULU", seg(t, 0.0, 0.3))
    elif KIND in ("mendap", "ikutpelan"):
        gy = 1010; ok = KIND == "ikutpelan"
        y = gy
        R(d, (0, gy, 560, gy + 520), fill=SOIL_TOP)
        R(d, (560, gy, W, gy + 520), fill=SOIL_TOP if ok else SOIL_RIVER)
        R(d, (0, gy + 330, W, gy + 520), fill=SOIL_HARD)
        d.text((40 * S, (gy + 345) * S), "tanah keras", font=F("SemiBold", 30), fill=(255, 255, 255, 230))
        if not ok:
            label(d, 820, gy + 165, "TANAH APA YE?", seg(t, 0.2, 0.5), 30)
            d.text((820 * S, (gy + 215) * S), "bekas tanah sungai?\ntanah mendap?", font=F("SemiBold", 30),
                   fill=(255, 255, 255, int(235 * seg(t, 0.6, 0.9))), anchor="ma", align="center")
        # rumah asal atas piling
        piles(d, [150, 450], gy + 10, 330, 1.0, w=34)
        R(d, (110, gy - 10, 560, gy + 30), fill=CONC_D, outline=INK, width=3 * S)
        house(d, 120, 560, gy - 10, 270)
        label(d, 340, gy - 140, "RUMAH ASAL", 1.0, 30)
        if ok:
            p = seg(t, 0.2, 0.9); piles(d, [700, 920], gy + 10, 330 * p, 1.0, w=34)
            R(d, (560, gy - 10, 960, gy + 30), fill=CONC_D, outline=INK, width=3 * S)
            house(d, 560, 960, gy - 10, 230 * seg(t, 0.8, 1.4) + 1e-3, roof=False)
            label(d, 760, gy - 110, "EXTEND", seg(t, 1.0, 1.3), 30)
            a = seg(t, 1.6, 2.0)
            if a > 0:   # tanda betul
                c = GREEN + (int(255 * a),)
                cx, cy, r = 900, 700, 58
                d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=c)
                d.line(((cx - 26) * S, cy * S, (cx - 6) * S, (cy + 22) * S, (cx + 30) * S, (cy - 22) * S), fill=(255, 255, 255, int(255 * a)), width=12 * S, joint="curve")
            title(d, "IKUT PELAN ENGINEER", seg(t, 0.0, 0.3))
            label(d, 680, 700, "TAK CRACK", seg(t, 1.8, 2.1), 40)
        else:
            sink = 70 * seg(t, 0.6, 2.2)
            R(d, (560, gy - 10 + sink * 0.4, 960, gy + 30 + sink), fill=CONC_D, outline=INK, width=3 * S)
            house(d, 562, 960, gy - 10, 230, roof=False, tilt=sink * 0.6, drop=sink * 0.4)
            label(d, 760, gy - 110, "EXTEND (tiada piling)", 1.0, 24)
            crack(d, 566, gy - 300, gy + 10, seg(t, 1.2, 2.3), seed=7, w=7)
            crack(d, 600, gy - 230, gy - 120, seg(t, 1.6, 2.5), seed=11, w=4)
            title(d, "TANAH MENDAP", seg(t, 0.0, 0.3))
            label(d, 780, 690, "CRACK", seg(t, 1.9, 2.2), 44)
    # tanda kecil "Ilustrasi" diurus oleh tag ASS (fk_plan) -- bukan di sini
    return im.resize((W, H), Image.LANCZOS).convert("RGB")

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", OUT],
                       stdin=subprocess.PIPE)
for i in range(N):
    enc.stdin.write(frame(i / FPS).tobytes())
enc.stdin.close(); enc.wait()
print("ok", OUT, N)
