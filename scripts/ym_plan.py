"""Yuran.my: caption ASS + plan.json dari words.json (ym_edl.py) dan config.json.

python3 ym_plan.py <edit_dir> <content_dur>
Masa dalam config (anim, broll) = masa OUTPUT (termasuk thumbnail 1 s).
Caption: 1-4 perkataan, Inter ExtraBold putih + outline gelap, kata kunci biru aksen #29ABE2.
Safe zone TikTok: caption berpusat x=470, dasar y=1500 (atas 20% bawah, kiri jalur kanan 15%).
"""
import json, sys, re
ED, CD = sys.argv[1], float(sys.argv[2])
C = json.load(open(f"{ED}/config.json")); W = json.load(open(f"{ED}/words.json"))
OFF, END = 1.0, 1.5
TOTAL = round(OFF + CD + END, 3)
KEY = set(C["key"])
ACC = "&H00E2AB29&"   # #29ABE2 (BGR)

# ---- chunk 1-4 perkataan ikut jeda / tanda baca ----
words = [dict(w=w["w"], s=w["os"] + OFF, e=w["oe"] + OFF) for w in W]
chunks, cur = [], []
for k, w in enumerate(words):
    cur.append(w)
    nxt = words[k + 1] if k + 1 < len(words) else None
    txt = " ".join(x["w"] for x in cur)
    brk = (nxt is None or re.search(r"[.,?!]$", w["w"]) or len(cur) >= 4 or len(txt) >= 16
           or nxt["s"] - w["e"] > 0.25 or len(txt + " " + nxt["w"]) > 20)
    if brk:
        chunks.append(dict(text=txt, s=cur[0]["s"], e=w["e"], ws=[x["w"] for x in cur])); cur = []
for k, c in enumerate(chunks):
    nxt = chunks[k + 1]["s"] if k + 1 < len(chunks) else c["e"] + 0.4
    c["e"] = max(min(c["e"] + 0.15, nxt), c["s"] + 0.3)
    c["e"] = min(c["e"], nxt)

BIG = [a for a in C["anim"] if a["k"] in ("big", "quote")]
def hidden(c):   # teks besar / petikan sudah papar perkataan ini
    return any(min(c["e"], a["e"]) - max(c["s"], a["s"]) > 0.4 * (c["e"] - c["s"]) for a in BIG)

def ts(x):
    x = max(0, x); return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"

def clean(w):
    return re.sub(r"[,.?!]+$", "", w) if not w.endswith("Yuran.my.") else w[:-1]

hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,78,&H00FFFFFF,&H00FFFFFF,&H00201F23,&H96000000,0,0,0,0,100,100,0,0,1,7,3,2,60,190,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
POP = r"{\an2\pos(470,1500)\fscx88\fscy88\t(0,90,\fscx100\fscy100)}"
for c in chunks:
    if hidden(c) or c["s"] >= TOTAL - END:
        continue
    parts = []
    for w in c["ws"]:
        cw = clean(w)
        parts.append(f"{{\\c{ACC}}}{cw}{{\\c&H00FFFFFF&}}" if (w in KEY or cw in KEY) else cw)
    ev.append(f"Dialogue: 1,{ts(c['s'])},{ts(c['e'])},Cap,,0,0,0,,{POP}{' '.join(parts)}")
open(f"{ED}/captions.ass", "w").write(hdr + "\n".join(ev) + "\n")

# ---- zoom: punch-in setiap 2-3 potongan (selang-seli ikut ayat) ----
sents, st = [], None
for w in W:
    if st is None: st = w["os"] + OFF
    if w["sent_end"]: sents.append((st, w["oe"] + OFF)); st = None
zoom = []
for k, (s, e) in enumerate(sents):
    zoom.append(dict(t=round(s, 2), z=C["z_punch"] if k % 2 else C["z_base"]))

# ---- SFX lembut ----
sfx = []
for a in C["anim"]:
    f = {"header": "whoosh", "cta": "pop", "big": "pop", "stars": "pop", "quote": "pop"}.get(a["k"], "pop")
    sfx.append(dict(t=round(a["s"], 2), f=f))
    for it in a.get("items", []):
        if a["k"] in ("checklist", "ids", "compare") and it[0] > a["s"] + 0.2:
            sfx.append(dict(t=it[0], f="click"))
    if a.get("x_at"): sfx.append(dict(t=a["x_at"], f="bonk"))
    if a["text"] if "text" in a else False:
        if a["k"] == "big" and "MARKAH" in a["text"]: sfx.append(dict(t=a["s"] + 0.05, f="ding"))
for b in C["broll"]:
    sfx.append(dict(t=round(b["s"] - 0.12, 2), f="whoosh"))
sfx.append(dict(t=round(TOTAL - END - 0.1, 2), f="whoosh"))
sfx.sort(key=lambda x: x["t"])

plan = dict(offset=OFF, content=CD, end_card=END, total=TOTAL, zoom=zoom, sfx=sfx,
            chunks=[dict(text=c["text"], s=round(c["s"], 2), e=round(c["e"], 2)) for c in chunks],
            sents=[[round(a, 2), round(b, 2)] for a, b in sents])
json.dump(plan, open(f"{ED}/plan.json", "w"), ensure_ascii=False, indent=1)
print(len(ev), "caption;", len(sfx), "sfx; total", TOTAL)
