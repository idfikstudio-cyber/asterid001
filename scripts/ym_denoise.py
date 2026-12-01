"""Kurangkan bunyi latar (cth. air kolam, angin) tanpa rosakkan suara: spectral gating (noisereduce, stationary: bunyi air/angin yang berterusan).
python3 ym_denoise.py <in.wav> <out.wav> [prop_decrease=0.8]"""
import sys, numpy as np, soundfile as sf, noisereduce as nr
x, sr = sf.read(sys.argv[1]); pd = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8
mono = x.mean(axis=1) if x.ndim > 1 else x
y = nr.reduce_noise(y=mono, sr=sr, stationary=True, prop_decrease=pd,
                    freq_mask_smooth_hz=300, time_mask_smooth_ms=80, n_fft=2048)
sf.write(sys.argv[2], np.stack([y, y], 1), sr); print("ok", sys.argv[2])
