"""YM: betulkan perkataan (fix_at) + EDL buang senyap > 0.3 s (padding 0.1 s).

python3 ym_edl.py <edit_dir>   -> words.json (masa sumber + masa output), edl.json
config.json: fix_at {masa_mula: ganti}, start (masa sumber mula)
"""
import json, sys, re
ED = sys.argv[1]
C = json.load(open(f"{ED}/config.json")); T = json.load(open(f"{ED}/transcript.json"))
FIX = {round(float(k), 2): v for k, v in C["fix_at"].items()}
words = []
for s in T:
    for k, w in enumerate(s["words"]):
        raw = w["w"].strip(); core = re.sub(r"[^\w\-]", "", raw)
        v = FIX.get(round(w["s"], 2))
        if v is not None:
            raw = raw.replace(core, v) if core else v
        if raw:
            words.append(dict(w=raw, s=w["s"], e=w["e"], fixed=v is not None, sent_end=k == len(s["words"]) - 1))
PAD, GAP = 0.1, 0.3
# senyap dikesan dari tenaga audio bersih (bukan masa perkataan Whisper yang meleret melepasi jeda)
import numpy as np, soundfile as sf
x, sr = sf.read(C["audio"]); x = x.mean(1) if x.ndim > 1 else x
hop = int(0.02 * sr); n = len(x) // hop
db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
thr = C.get("sil_db", -45)
voiced = db > thr
t0, t1 = C["start"], C["end"]
# topeng 1: perkataan. Perkataan Whisper yang meleret > LONG s biasanya ulangan/gagap yang tidak ditranskrip
# ("sistem... sistem pengurusan"): kekalkan hanya KEEP s terakhir (sebutan terakhir sebelum perkataan seterusnya).
LONG, KEEP = C.get("long_word", 1.2), C.get("long_keep", 0.8)
wm = np.zeros(n, bool); stretched = []
for w in words:
    a, b = w["s"], w["e"]
    if b - a > LONG and round(a, 2) in C.get("long_keep_first", []):
        stretched.append((round(a + KEEP, 2), round(b, 2), w["w"])); b = a + KEEP   # sebutan di awal, ulangan selepasnya
    elif b - a > LONG:
        stretched.append((round(a, 2), round(b - KEEP, 2), w["w"])); a = b - KEEP
    wm[max(0, int((a - PAD) / 0.02)):min(n, int((b + PAD) / 0.02) + 1)] = True
# topeng 2: suara (tenaga), celah <= GAP disambung
vm = voiced.copy(); i = 0
while i < n:
    if not vm[i]:
        j = i
        while j < n and not vm[j]: j += 1
        if (j - i) * 0.02 <= GAP and i > 0: vm[i:j] = True
        i = j
    else: i += 1
pad = int(PAD / 0.02); vv = vm.copy()
for k in np.flatnonzero(vm): vv[max(0, k - pad):k + pad + 1] = True
keep = wm & vv
for a, b in C.get("force_cut", []): keep[int(a / 0.02):int(b / 0.02)] = False     # ulangan disahkan dengan Whisper tingkap pendek
for a, b in C.get("force_keep", []): keep[int(a / 0.02):int(b / 0.02)] = True
keep[:int(t0 / 0.02)] = False; keep[int(t1 / 0.02):] = False
segs = []; i = 0
while i < n:
    if keep[i]:
        j = i
        while j < n and keep[j]: j += 1
        a, b = i * 0.02, j * 0.02
        if segs and a - segs[-1][1] <= 0.06: segs[-1][1] = b
        elif b - a > 0.12: segs.append([a, b])
        i = j
    else: i += 1
json.dump(stretched, open(f"{ED}/stretched.json", "w"), ensure_ascii=False)
print("dibuang (ulangan/gagap?):", stretched)
out = 0; edl = []
for a, b in segs:
    edl.append(dict(s=round(a, 3), e=round(b, 3), o=round(out, 3))); out += b - a
def s2o(t):
    for x in edl:
        if t < x["e"] + 1e-6:
            return x["o"] + max(0, t - x["s"])
    return out
for w in words:
    w["os"], w["oe"] = round(s2o(w["s"]), 3), round(s2o(w["e"]), 3)
json.dump(edl, open(f"{ED}/edl.json", "w"), indent=1)
json.dump(words, open(f"{ED}/words.json", "w"), ensure_ascii=False, indent=1)
print(len(edl), "segmen; isi", round(out, 2), "s")
