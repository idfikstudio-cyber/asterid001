"""Muzik latar korporat ringan & tenang, dijana sendiri (bebas hak cipta) kerana Yuran.my MUSIC/ kosong.
python3 ym_music.py <out.wav> <saat>
Progresi I–V–vi–IV (D major), 84 bpm: pad lembut + arpeggio pluck + bass halus, fade in/out."""
import sys, wave, numpy as np
SR = 44100; out, dur = sys.argv[1], float(sys.argv[2])
N = int(SR * dur); t = np.arange(N) / SR
bpm = 84; beat = 60 / bpm; bar = 4 * beat
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [[62, 66, 69, 74], [57, 61, 64, 69], [59, 62, 66, 71], [55, 59, 62, 67]]   # D A Bm G
bass = [38, 33, 35, 31]
x = np.zeros(N); rng = np.random.default_rng(3)
def add(start, f, d, amp, kind):
    i0 = int(start * SR); n = min(int(d * SR), N - i0)
    if n <= 0: return
    tt = np.arange(n) / SR
    if kind == "pad":
        s = sum(np.sin(2 * np.pi * f * (1 + dt) * tt + rng.uniform(0, 6)) for dt in (-0.003, 0, 0.003)) / 3
        s += 0.25 * np.sin(2 * np.pi * 2 * f * tt)
        e = np.minimum(1, tt / 0.8) * np.minimum(1, (d - tt) / 0.9)
    elif kind == "pluck":
        s = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) + 0.1 * np.sin(2 * np.pi * 3 * f * tt)
        e = np.minimum(1, tt / 0.005) * np.exp(-tt * 3.2)
    else:
        s = np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(2 * np.pi * 2 * f * tt)
        e = np.minimum(1, tt / 0.02) * np.exp(-tt * 1.2)
    x[i0:i0 + n] += amp * s * e
k = 0; st = 0.0
while st < dur:
    ch = chords[k % 4]
    for f in ch[:3]: add(st, mid(f), bar + 0.6, 0.10, "pad")
    add(st, mid(bass[k % 4]), bar, 0.22, "bass")
    if k >= 1:   # arpeggio masuk selepas bar pertama
        pat = [0, 1, 2, 3, 2, 1, 2, 3]
        for j, p in enumerate(pat): add(st + j * beat / 2, mid(ch[p] + 12), beat * 1.5, 0.07, "pluck")
    k += 1; st += bar
# reverb ringkas (beberapa delay)
y = x.copy()
for dl, g in [(0.083, 0.35), (0.131, 0.28), (0.197, 0.22), (0.293, 0.15)]:
    d = int(dl * SR); y[d:] += g * x[:-d]
y *= np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 2.0)
y = y / np.max(np.abs(y)) * 0.8
st2 = np.stack([y, np.roll(y, 300)], 1)
with wave.open(out, "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st2 * 32767).astype(np.int16).tobytes())
print("ok", out, dur)
