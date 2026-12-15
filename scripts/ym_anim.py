"""Animasi ilustrasi Yuran.my (lukisan sendiri, flat 2D) untuk video pain factor.

render(name, t, dur) -> frame BGR 1080x1920: latar biru brand + kad putih dengan ilustrasi beranimasi.
EVENTS[name] = [(masa_relatif, sfx)] untuk bunyi.
Ujian: python3 ym_anim.py <out_dir>  (tulis contact sheet setiap animasi)
"""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BLUE, ACC, INK, GREY = (0x2A, 0x3B, 0x8F), (0x29, 0xAB, 0xE2), (0x23, 0x1F, 0x20), (0xE7, 0xE8, 0xE9)
FONT = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
S = 2                                   # supersampling
CX0, CY0, CW, CH = 70, 250, 860, 980   # kad: elak jalur kanan 15% & bawah 20%; caption di bawah kad
_fonts = {}
def F(w, size):
    k = (w, size)
    if k not in _fonts: _fonts[k] = ImageFont.truetype(FONT.format(w), int(size * S))
    return _fonts[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):                             # overshoot pop
    x = clamp(x); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def seg(t, a, b): return clamp((t - a) / (b - a))

def _bg():
    yy = np.linspace(0, 1, H)[:, None, None]
    c1, c2 = np.array(BLUE, np.float32), np.array((0x1E, 0x2B, 0x6E), np.float32)
    return Image.fromarray(np.broadcast_to(c1 * (1 - yy) + c2 * yy, (H, W, 3)).astype(np.uint8).copy())
BG = _bg()

class Pen:
    """Lukis dalam koordinat kad (px @1x), simpan pada kanvas S kali ganda."""
    def __init__(s):
        s.im = Image.new("RGBA", (CW * S, CH * S), (255, 255, 255, 0)); s.d = ImageDraw.Draw(s.im)
    def P(s, pts): return [(x * S, y * S) for x, y in pts]
    def rect(s, x0, y0, x1, y1, r=0, fill=None, outline=None, w=0):
        s.d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), r * S, fill=fill, outline=outline, width=int(w * S))
    def ell(s, cx, cy, rx, ry, fill=None, outline=None, w=0):
        s.d.ellipse(((cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S), fill=fill, outline=outline, width=int(w * S))
    def poly(s, pts, fill=None, outline=None, w=0):
        s.d.polygon(s.P(pts), fill=fill, outline=outline, width=int(w * S) if outline else 0)
    def line(s, pts, fill, w):
        s.d.line(s.P(pts), fill=fill, width=int(w * S), joint="curve")
        for x, y in pts[:1] + pts[-1:]: s.ell(x, y, w / 2, w / 2, fill=fill)
    def arc(s, cx, cy, rx, ry, a0, a1, fill, w):
        s.d.arc(((cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S), a0, a1, fill=fill, width=int(w * S))
    def text(s, x, y, txt, font, fill, anchor="mm"):
        s.d.text((x * S, y * S), txt, font=font, fill=fill, anchor=anchor)
    def rot_rect(s, cx, cy, w, h, ang, fill, outline=None, ow=0):
        c, si = math.cos(ang), math.sin(ang)
        pts = [(cx + dx * c - dy * si, cy + dx * si + dy * c) for dx, dy in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]
        s.poly(pts, fill=fill, outline=outline, w=ow)
        return pts
    def paste(s, other, x, y, scale=1.0, alpha=1.0):
        """tampal Pen lain (bubble dll) berpusat di (x, y) dengan skala."""
        im = other.im
        if scale != 1.0:
            im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
        if alpha < 1:
            a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
        s.im.alpha_composite(im, (int(x * S - im.width / 2), int(y * S - im.height / 2)))

def bubble(text, size=56, fill=ACC, fg="white", tail=True):
    f = F("ExtraBold", size)
    tw = f.getlength(text) / S
    w, h = int(tw + 90), int(size * 1.9)
    p = Pen.__new__(Pen); p.im = Image.new("RGBA", ((w + 20) * S, (h + 50) * S), (0, 0, 0, 0)); p.d = ImageDraw.Draw(p.im)
    p.rect(10, 10, w + 10, h + 10, r=h / 2, fill=fill)
    if tail: p.poly([(w * 0.3, h + 4), (w * 0.3 + 46, h + 4), (w * 0.3 + 8, h + 44)], fill=fill)
    p.text(w / 2 + 10, h / 2 + 12, text, f, fg)
    return p

def qmark(size=90, fill=ACC):
    p = Pen.__new__(Pen); r = size
    p.im = Image.new("RGBA", (int(r * 2.2) * S, int(r * 2.2) * S), (0, 0, 0, 0)); p.d = ImageDraw.Draw(p.im)
    p.ell(r * 1.1, r * 1.1, r, r, fill=fill); p.text(r * 1.1, r * 1.12, "?", F("Black", r * 1.3), "white")
    return p

def money(p, cx, cy, ang=0.0, sc=1.0, col=(0x3F, 0xA3, 0x6B)):
    w, h = 170 * sc, 86 * sc
    p.rot_rect(cx, cy, w, h, ang, fill=col, outline=(0x2C, 0x7A, 0x4E), ow=4 * sc)
    p.rot_rect(cx, cy, w * 0.74, h * 0.62, ang, fill=None, outline=(0xD8, 0xF0, 0xE0), ow=3 * sc)
    c, s_ = math.cos(ang), math.sin(ang)
    p.ell(cx, cy, 20 * sc, 20 * sc, fill=(0xD8, 0xF0, 0xE0))
    p.text(cx - 50 * sc * c, cy - 50 * sc * s_, "RM", F("Black", 22 * sc), (0xD8, 0xF0, 0xE0))

def title(p, txt):
    p.text(CW / 2, 92, txt, F("Black", 60), BLUE)

# ---------------- 1. online bank transfer: ibu bapa -> sekolah, siapa bayar? ----------------
def a_transfer(p, t, dur):
    title(p, "Online bank transfer")
    # telefon ibu bapa (kiri)
    px, py = 200, 520
    p.rect(px - 105, py - 190, px + 105, py + 190, r=34, fill=INK)
    p.rect(px - 90, py - 165, px + 90, py + 165, r=22, fill="white")
    p.rect(px - 90, py - 165, px + 90, py - 105, r=22, fill=BLUE); p.rect(px - 90, py - 130, px + 90, py - 105, fill=BLUE)
    p.text(px, py - 135, "BANK", F("Black", 30), "white")
    p.rect(px - 65, py - 70, px + 65, py - 45, r=10, fill=GREY); p.rect(px - 65, py - 25, px + 30, py, r=10, fill=GREY)
    tap = seg(t, 0.15, 0.35)
    p.rect(px - 70, py + 40, px + 70, py + 105, r=28, fill=ACC if tap < 1 else (0x1E, 0x8E, 0xC0))
    p.text(px, py + 72, "Bayar", F("ExtraBold", 32), "white")
    p.text(px, py + 255, "Ibu bapa", F("Bold", 40), INK)
    # bangunan sekolah (kanan)
    sx, sy = 660, 560
    p.poly([(sx - 170, sy - 120), (sx, sy - 240), (sx + 170, sy - 120)], fill=BLUE)
    p.rect(sx - 150, sy - 120, sx + 150, sy + 150, fill=(0xF4, 0xF6, 0xFB), outline=BLUE, w=6)
    for k in range(3):
        for j in range(2):
            p.rect(sx - 115 + k * 85, sy - 90 + j * 90, sx - 65 + k * 85, sy - 40 + j * 90, r=6, fill=(0xB9, 0xE3, 0xF6))
    p.rect(sx - 35, sy + 70, sx + 35, sy + 150, r=6, fill=BLUE)
    p.ell(sx, sy - 165, 26, 26, fill="white"); p.text(sx, sy - 165, "RM", F("Black", 18), BLUE)
    p.text(sx, sy + 215, "Akaun sekolah", F("Bold", 40), INK)
    # duit terbang ikut lengkung
    for k in range(4):
        u = ease(seg(t, 0.35 + k * 0.28, 1.25 + k * 0.28))
        if 0 < u < 1:
            x = px + (sx - px) * u; y = py - 40 - math.sin(math.pi * u) * 260
            money(p, x, y, ang=math.sin(u * 6 + k) * 0.35, sc=0.75)
    # pop-up: siapa bayar?
    for k, (qx, qy) in enumerate(((sx + 140, sy - 250), (sx - 175, sy - 230), (sx + 120, sy + 50))):
        a = seg(t, 1.95 + k * 0.12, 2.15 + k * 0.12)
        if a > 0: p.paste(qmark(48), qx, qy, scale=back(a))
    a = seg(t, 1.75, 2.0)
    if a > 0:
        b = bubble("Siapa bayar?", 66)
        p.paste(b, CW / 2, 895, scale=back(a))
EV_TRANSFER = [(0.15, "click"), (0.45, "whoosh"), (1.8, "pop"), (2.0, "pop"), (2.12, "pop"), (2.24, "pop")]

# ---------------- 2. guru cuti lama: muslimah sakit di katil ----------------
SKIN, HIJ, HIJ2 = (0xF1, 0xC9, 0xA8), (0x2E, 0x8C, 0x8A), (0x25, 0x72, 0x70)
def a_sick(p, t, dur):
    title(p, "Guru cuti lama")
    # kepala katil
    p.rect(50, 250, 620, 820, r=90, fill=(0xC9, 0x9E, 0x7C))
    p.rect(80, 280, 590, 820, r=70, fill=(0xDD, 0xB8, 0x98))
    # kalendar di dinding: hari berganti (cuti lama)
    kx, ky = 735, 330
    p.rect(kx - 95, ky - 110, kx + 95, ky + 110, r=18, fill="white", outline=(0xC9, 0xCE, 0xDB), w=4)
    p.rect(kx - 95, ky - 110, kx + 95, ky - 50, r=18, fill=(0xE0, 0x4F, 0x5F)); p.rect(kx - 95, ky - 70, kx + 95, ky - 50, fill=(0xE0, 0x4F, 0x5F))
    p.text(kx, ky - 80, "CUTI", F("Black", 30), "white")
    day = 1 + int(13 * ease(seg(t, 0.3, dur - 0.6)))
    p.text(kx, ky + 35, str(day), F("Black", 92), INK)
    p.text(kx, ky + 150, "hari", F("Bold", 34), (0x56, 0x60, 0x79))
    # bantal
    p.rect(130, 380, 540, 560, r=70, fill="white", outline=(0xD5, 0xDC, 0xE8), w=4)
    bob = math.sin(t * 2.2) * 4
    cx, cy = 335, 470 + bob
    p.ell(cx, cy + 250, 210, 170, fill=(0xF4, 0xA2, 0x8E))
    p.poly([(cx - 165, cy + 10), (cx + 165, cy + 10), (cx + 215, cy + 230), (cx - 215, cy + 230)], fill=HIJ)
    p.ell(cx, cy - 10, 150, 165, fill=HIJ)
    p.ell(cx, cy + 15, 108, 122, fill=SKIN)
    p.arc(cx, cy - 18, 110, 70, 200, 340, HIJ2, 10)
    p.rect(cx - 70, cy - 85, cx + 70, cy - 45, r=18, fill=(0xA8, 0xDB, 0xF5), outline=(0x6F, 0xB9, 0xE0), w=4)
    p.ell(cx - 30, cy - 70, 10, 6, fill="white")
    for sgn in (-1, 1):
        ex = cx + sgn * 42
        p.arc(ex, cy + 12, 22, 14, 20, 160, INK, 6)
        p.line([(ex - sgn * 22, cy - 22), (ex + sgn * 18, cy - 30)], INK, 5)
        p.ell(ex + sgn * 8, cy + 52, 26, 15, fill=(0xF0, 0x8C, 0x8C))
    p.arc(cx - 6, cy + 86, 22, 12, 200, 340, (0x9A, 0x3B, 0x3B), 5)
    ang = 0.45 + math.sin(t * 3) * 0.04
    tx, ty = cx + 70, cy + 110
    p.rot_rect(tx, ty, 130, 22, ang, fill="white", outline=(0x9A, 0xA4, 0xB5), ow=3)
    p.ell(tx + math.cos(ang) * 62, ty + math.sin(ang) * 62, 14, 14, fill=(0xE0, 0x4F, 0x5F))
    dr = seg((t % 1.2), 0, 1.2)
    p.poly([(cx + 120, cy - 40 + dr * 40), (cx + 108, cy - 10 + dr * 40), (cx + 132, cy - 10 + dr * 40)], fill=(0x8C, 0xCF, 0xF2))
    p.ell(cx + 120, cy - 8 + dr * 40, 12, 12, fill=(0x8C, 0xCF, 0xF2))
    for k in range(3):
        a = 0.5 + 0.5 * math.sin(t * 5 + k)
        p.arc(cx - 190 - k * 14, cy - 30, 30 + k * 18, 40 + k * 18, 120, 240, (0xE0, 0x4F, 0x5F, int(120 + 120 * a)), 5)
    # selimut
    p.rect(40, 650, 640, 930, r=50, fill=(0x7E, 0x8C, 0xC8))
    p.rect(40, 650, 640, 720, r=40, fill=(0x9C, 0xA8, 0xDA))
    for hx in (cx - 95, cx + 95):
        p.ell(hx, 670, 38, 28, fill=SKIN)
EV_SICK = [(0.0, "whoosh")]

# ---------------- 3. data hilang: fail rekod kosong ----------------
def a_nodata(p, t, dur):
    title(p, "Rekod bayaran?")
    fx, fy = CW / 2, 560
    op = ease(seg(t, 0.25, 0.65))
    p.rect(fx - 260, fy - 150, fx - 60, fy - 95, r=20, fill=(0xE8, 0xA3, 0x3D))   # tab fail
    p.rect(fx - 260, fy - 120, fx + 260, fy + 230, r=28, fill=(0xE8, 0xA3, 0x3D))
    # kertas terbang keluar & hilang
    for k in range(4):
        u = seg(t, 0.55 + k * 0.15, 1.55 + k * 0.15)
        if 0 < u < 1:
            x = fx - 120 + k * 80 + (k - 1.5) * 140 * u; y = fy - 60 - 330 * ease(u)
            a = int(255 * (1 - u))
            pts = p.rot_rect(x, y, 120, 150, (k - 1.5) * 0.3 * u, fill=(255, 255, 255, a), outline=(0xC9, 0xCE, 0xDB, a), ow=3)
    p.poly([(fx - 260, fy - 40 + 60 * op), (fx + 260, fy - 40 + 60 * op), (fx + 230, fy + 230), (fx - 230, fy + 230)], fill=(0xF6, 0xBE, 0x5A))
    p.text(fx, fy + 120, "REKOD", F("Black", 52), (0xA8, 0x6A, 0x12))
    a = seg(t, 1.6, 1.85)
    if a > 0:
        p.paste(qmark(70), fx + 250, fy - 230, scale=back(a))
    a = seg(t, 1.9, 2.15)
    if a > 0:
        p.paste(bubble("Belum ada data", 62, fill=(0xE0, 0x4F, 0x5F)), CW / 2, 880, scale=back(a))
EV_NODATA = [(0.0, "whoosh"), (0.6, "swoosh_down"), (1.6, "pop"), (1.9, "pop")]

# ---------------- 4. duit diselit dalam buku: duit siapa ni ye? ----------------
def a_book(p, t, dur):
    # buku dari depan: kulit terbuka (perspektif dari tulang buku), duit diselit masuk, buku tutup, hujung duit terkeluar
    x0, y0, bw, bh = 250, 230, 380, 500
    open_ = ease(seg(t, 0.1, 0.5)) * (1 - ease(seg(t, 1.35, 1.65)))
    p.rect(x0 + 10, y0 + 14, x0 + bw + 22, y0 + bh + 14, r=18, fill=(0x1E, 0x2B, 0x6E))          # kulit belakang
    p.rect(x0 + 6, y0 + 6, x0 + bw + 10, y0 + bh + 4, r=12, fill="white", outline=(0xC9, 0xCE, 0xDB), w=3)  # muka surat
    for k in range(9):
        y = y0 + 70 + k * 44
        p.line([(x0 + 50, y), (x0 + bw - 30, y)], (0xDD, 0xE1, 0xEA), 4)
    u = ease(seg(t, 0.55, 1.25))
    if u > 0:
        mx = x0 + bw + 260 - (260 + 90) * u; my = y0 - 140 + (140 + 260) * u
        if t < 1.5:
            money(p, mx, my, ang=-0.6 * (1 - u), sc=1.25)
    if t >= 1.5:
        p.rect(x0 + bw - 10, y0 + 330, x0 + bw + 70, y0 + 400, r=8, fill=(0x3F, 0xA3, 0x6B), outline=(0x2C, 0x7A, 0x4E), w=4)  # hujung duit
        p.text(x0 + bw + 40, y0 + 365, "RM", F("Black", 24), (0xD8, 0xF0, 0xE0))
    # kulit depan: berengsel di kiri (tulang buku); tepi kanan bergerak ke kiri & membesar (rasa 3D)
    th = math.pi * 0.92 * open_
    xr = x0 + bw * math.cos(th) * (1 if math.cos(th) > 0 else 0.45)
    grow = 40 * math.sin(th)
    if math.cos(th) > -0.98:
        pts = [(x0, y0), (xr, y0 - grow), (xr, y0 + bh + grow), (x0, y0 + bh)]
        col = (0x34, 0x4A, 0xB0) if math.cos(th) > 0 else (0x22, 0x33, 0x88)
        p.poly(pts, fill=col)
        if math.cos(th) > 0.55:
            cxm = x0 + (xr - x0) / 2
            p.rect(cxm - 120 * math.cos(th), y0 + 120, cxm + 120 * math.cos(th), y0 + 210, r=10, fill="white")
            if math.cos(th) > 0.9:
                p.text(cxm, y0 + 165, "BUKU REKOD", F("Black", 34), BLUE)
    p.rect(x0 - 16, y0 - 4, x0 + 14, y0 + bh + 6, r=8, fill=(0x1E, 0x2B, 0x6E))                     # tulang buku
    a = seg(t, 1.75, 2.0)
    if a > 0: p.paste(qmark(80), x0 + bw + 70, y0 - 20, scale=back(a))
    a = seg(t, 2.0, 2.25)
    if a > 0: p.paste(bubble("Duit siapa ni ye?", 68), CW / 2, 870, scale=back(a))
EV_BOOK = [(0.1, "whoosh"), (1.25, "tick"), (1.6, "click"), (1.75, "pop"), (2.0, "pop")]

ANIMS = {"transfer": a_transfer, "sick": a_sick, "nodata": a_nodata, "book": a_book}
EVENTS = {"transfer": EV_TRANSFER, "sick": EV_SICK, "nodata": EV_NODATA, "book": EV_BOOK}

def render(name, t, dur):
    p = Pen(); p.rect(0, 0, CW, CH, r=56, fill="white")
    ANIMS[name](p, t, dur)
    card = p.im.resize((CW, CH), Image.LANCZOS)
    im = BG.copy(); im.paste(card, (CX0, CY0), card)
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

if __name__ == "__main__":
    import sys
    out = sys.argv[1]
    for n in ANIMS:
        ts = [0.2, 0.8, 1.4, 2.0, 2.6]
        fr = [cv2.resize(render(n, t, 3.0), (270, 480)) for t in ts]
        cv2.imwrite(f"{out}/anim_{n}.jpg", np.hstack(fr))
    print("ok")
