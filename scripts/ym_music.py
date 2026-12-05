"""Muzik latar korporat ringan & tenang (dijana sendiri, bebas hak cipta) untuk Yuran.my.

python3 ym_music.py <out.wav> <durasi_saat> [seed]
92 BPM, progresi I–V–vi–IV (C major): piano elektrik lembut + pad + bass halus + shaker perlahan.
Fade in 0.5 s, fade out pada 1.2 s terakhir.
"""
import sys, wave, numpy as np

OUT, DUR = sys.argv[1], float(sys.argv[2])
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 3)
SR = 44100
BPM = 92; BEAT = 60 / BPM; BAR = 4 * BEAT
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)

def hz(m): return 440 * 2 ** ((m - 69) / 12)
CH = [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]]   # C G Am F
BASS = [36, 43, 45, 41]

def add(sig, start, pan=0.0, g=1.0):
    i = int(start * SR)
    if i >= N: return
    sig = sig[: N - i] * g
    L[i:i + len(sig)] += sig * (1 - pan) * 0.5 * 2 ** 0.5 / 1.0
    R[i:i + len(sig)] += sig * (1 + pan) * 0.5 * 2 ** 0.5 / 1.0

def epiano(f, d):
    t = np.arange(int(SR * d)) / SR
    env = np.exp(-t * 2.2) * np.minimum(1, t / 0.004)
    s = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4))
    s += 0.18 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 6)
    return s * env

def pad(fs, d):
    t = np.arange(int(SR * d)) / SR
    env = np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8)
    s = sum(np.sin(2 * np.pi * f * t * (1 + dt)) for f in fs for dt in (-0.003, 0.003))
    return s * env / (2 * len(fs))

def bass(f, d):
    t = np.arange(int(SR * d)) / SR
    return np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.02) * np.exp(-t * 1.2)

def shaker(d=0.08):
    n = int(SR * d); x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))          # high-pass kasar
    return x * np.exp(-np.arange(n) / (SR * 0.018))

t0 = 0.0; k = 0
while t0 < DUR:
    c = CH[k % 4]
    add(pad([hz(m) for m in c[:3]], BAR + 0.6), t0, 0.0, 0.22)
    add(bass(hz(BASS[k % 4]), BAR), t0, 0.0, 0.30)
    # arpeggio lembut 8th note
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    for j, p in enumerate(pat):
        add(epiano(hz(c[p] + 12), 1.2), t0 + j * BEAT / 2, (-0.3 if j % 2 else 0.3), 0.16 if j % 4 else 0.22)
    for j in range(8):
        add(shaker(), t0 + j * BEAT / 2 + (0.02 if j % 2 else 0), 0.4, 0.05 if j % 2 else 0.03)
    t0 += BAR; k += 1

# reverb ringkas (beberapa gema)
for dl, g in [(0.083, 0.25), (0.137, 0.18), (0.211, 0.12), (0.29, 0.08)]:
    d = int(dl * SR); L[d:] += g * R[:-d].copy(); R[d:] += g * L[:-d].copy()
x = np.stack([L, R], 1)
t = np.arange(N) / SR
fade = np.minimum(1, t / 0.5) * np.clip((DUR - t) / 1.2, 0, 1)
x *= fade[:, None]
x = x / (np.abs(x).max() + 1e-9) * 0.7
with wave.open(OUT, "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
print("music", OUT, DUR)
