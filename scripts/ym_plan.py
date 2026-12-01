"""Pelan edit Yuran.my (talking head): caption ASS, teks besar, label, tag B-roll, zoom, SFX.

python3 ym_plan.py <edit_dir>
<edit_dir> mesti ada transcript.json + config.json (masa dalam config = masa SUMBER).
Tulis plan.json + captions.ass (masa ikut video OUTPUT: thumbnail 1 s di depan).
Gaya: Inter (ganti Acumin Pro), putih + outline gelap, kata kunci biru aksen #29ABE2,
label / tag dalam pil biru utama #2A3B8F. Safe zone TikTok: teks di atas 80% tinggi & kiri 85% lebar.
"""
import json, sys, re
from PIL import ImageFont

ED = sys.argv[1]
C = json.load(open(f"{ED}/config.json"))
T = json.load(open(f"{ED}/transcript.json"))
OFF = 1.0
SRC = C["src_dur"]; END = C.get("end_card", 1.5)
BLUE, ACC = "&H008F3B2A", "&H00E2AB29"     # #2A3B8F, #29ABE2 (BGR)
FB = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 100)

FIX_AT = {round(float(k), 2): v for k, v in C.get("fix_at", {}).items()}
words = []
for s in T:
    for w in s["words"]:
        raw = w["w"].strip(); k = round(w["s"], 2)
        if k in FIX_AT:
            core = re.sub(r"[^\w\-.,]", "", raw)
            raw = FIX_AT[k] + ("?" if raw.endswith("?") and not FIX_AT[k].endswith(("?", ".", ",")) and FIX_AT[k] else "")
        if not raw:
            continue
        if raw.startswith("-") and words:
            words[-1]["w"] += raw; words[-1]["e"] = w["e"]; continue
        words.append(dict(w=raw, s=w["s"], e=w["e"], fixed=k in FIX_AT))

KEY = set(C["key"])
def clean(s): return re.sub(r"[?!]|[,.](?=\s|$)", "", s).upper()

# chunk 1-3 perkataan ikut ritma: putus pada tanda baca / jeda > 0.25 s / > 16 aksara
chunks, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    txt = " ".join(x["w"] for x in cur)
    brk = (nxt is None or re.search(r"[.,?!]$", w["w"]) or nxt["s"] - w["e"] > 0.25 or len(cur) >= 3
           or len(txt + " " + nxt["w"]) > 16 or clean(nxt["w"]) in KEY
           or (clean(w["w"]) in KEY and len(clean(nxt["w"])) > 3))
    if brk:
        chunks.append(dict(text=clean(txt), s=cur[0]["s"], e=cur[-1]["e"])); cur = []
for k, c in enumerate(chunks):
    nxt = chunks[k + 1]["s"] if k + 1 < len(chunks) else c["e"] + 0.4
    c["e"] = nxt if nxt - c["e"] < 0.35 else c["e"] + 0.12

sents = [(s["start"], s["end"]) for s in T]
ZM = C.get("zoom_max", 1.12)
ZOOM = [dict(s=s, e=e, z0=1.0 if k % 2 == 0 else ZM, z1=ZM if k % 2 == 0 else 1.0) for k, (s, e) in enumerate(sents)]
NUMS, BROLL, TAGS, LABEL = C.get("nums", []), C["broll"], C.get("tags", []), C["label"]
SFX = [dict(t=n["s"], f="pop") for n in NUMS] + [dict(t=b["s"] - 0.12, f="whoosh") for b in BROLL]
ANIMS = C.get("anims", [])        # animasi wording (scripts/ym_anim.py); caption disembunyikan semasa anim
for a in ANIMS:
    SFX.append(dict(t=a["s"], f="pop"))
    for it in a.get("items", []): SFX.append(dict(t=it["at"], f="tick"))
    if a["type"] == "strike": SFX.append(dict(t=a["strike_at"], f="whoosh")); SFX.append(dict(t=a["new_at"], f="pop"))
    if a["type"] == "calendar": SFX.append(dict(t=a["flip_at"], f="whoosh"))
    if a["type"] == "pins": SFX += [dict(t=a["s"] + p[2] + 0.25, f="pop") for p in a["pins"][1:]]
    if a["type"] == "route": SFX += [dict(t=p["at"], f="tick") for p in a["pins"]]
HIDE = [(a["s"], a["e"]) for a in ANIMS if not a.get("keep_caps")] + [tuple(x) for x in C.get("no_caps", [])]

def ts(x):
    x = max(0, x); return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
def fit(text, base, maxw):
    w = FB.getlength(text) * base / 100 * 0.8
    return int(base if w <= maxw else base * maxw / w)

hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,96,&H00FFFFFF,&H00FFFFFF,&H00201F23,&H96000000,0,0,0,0,100,100,0,0,1,7,4,2,60,200,520,1
Style: CapKey,Inter Black,96,{ACC},&H00FFFFFF,&H00201F23,&H96000000,0,0,0,0,100,100,0,0,1,7,4,2,60,200,520,1
Style: Label,Inter SemiBold,40,&H00FFFFFF,&H00FFFFFF,{BLUE},&H00000000,0,0,0,0,100,100,0.5,0,3,14,0,7,70,200,250,1
Style: Tag,Inter SemiBold,34,&H00FFFFFF,&H00FFFFFF,{BLUE},&H00000000,0,0,0,0,100,100,0.3,0,3,11,0,7,70,200,250,1
Style: Num,Inter Black,170,&H00FFFFFF,&H00FFFFFF,{BLUE},&H64000000,0,0,0,0,100,100,0,0,1,16,6,5,60,200,0,1
Style: HookW,Inter Black,150,&H00FFFFFF,&H00FFFFFF,{BLUE},&H00000000,0,0,0,0,100,100,0,0,3,22,0,2,60,190,0,1
Style: HookK,Inter Black,170,&H00FFFFFF,&H00FFFFFF,{ACC},&H00000000,0,0,0,0,100,100,0,0,3,24,0,2,60,190,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
POP = r"{\fscx88\fscy88\t(0,90,\fscx100\fscy100)}"
ev = []
def covered(c):
    if any(h0 - 0.05 <= c["s"] < h1 for h0, h1 in HIDE): return True
    return any(n["s"] - 0.1 <= c["s"] < n["e"] for n in NUMS)
for c in chunks:
    if covered(c):
        continue
    key = any(k in c["text"].split() for k in KEY)
    fs = fit(c["text"], 96, 800)
    if key:   # kata kunci sahaja berwarna aksen, selebihnya putih
        parts = [f"{{\\c{ACC}&}}{w}{{\\c&H00FFFFFF&}}" if w in KEY else w for w in c["text"].split()]
        txt = " ".join(parts)
    else:
        txt = c["text"]
    ev.append(f"Dialogue: 2,{ts(c['s'] + OFF)},{ts(c['e'] + OFF)},Cap,,0,0,0,,{POP}{{\\fs{fs}}}{txt}")
ev.append(f"Dialogue: 3,{ts(LABEL['s'] + OFF)},{ts(LABEL['e'] + OFF)},Label,,0,0,0,,{{\\fad(200,250)}}{LABEL['text']}")
for tg in TAGS:
    ev.append(f"Dialogue: 3,{ts(tg['s'] + OFF)},{ts(tg['e'] + OFF)},Tag,,0,0,0,,{{\\an7\\pos(70,250)\\fad(150,150)}}{tg['text']}")
for n in NUMS:
    fs = fit(n["text"], 170, 820)
    ev.append(f"Dialogue: 4,{ts(n['s'] + OFF)},{ts(n['e'] + OFF)},Num,,0,0,0,,{{\\an5\\pos(470,1080)\\fs{fs}\\fad(80,150)\\fscx70\\fscy70\\t(0,120,\\fscx100\\fscy100)}}{n['text']}")
for hl in C["hook_lines"]:
    base = 150 if hl["style"] == "HookK" else 130
    fs = hl.get("fs") or fit(hl["text"], base, 720)
    ev.append(f"Dialogue: 5,{ts(0)},{ts(1.0)},{hl['style']},,0,0,0,,{{\\an2\\pos(470,{hl['y']})\\fs{fs}}}{hl['text']}")
open(f"{ED}/captions.ass", "w").write(hdr + "\n".join(ev) + "\n")

plan = dict(offset=OFF, thumb_t=C["thumb_t"], face=C["face"], src_dur=SRC, end_card=END, total=OFF + SRC + END,
            hook=" ".join(h["text"] for h in C["hook_lines"]), label=LABEL, nums=NUMS, broll=BROLL, tags=TAGS,
            zoom=ZOOM, sfx=SFX, chunks=chunks, cta=C["cta"], thumb_bg=C.get("thumb_bg"), anims=ANIMS, audio_src=C.get("audio_src", "a_src.wav"))
json.dump(plan, open(f"{ED}/plan.json", "w"), ensure_ascii=False, indent=1)
print(len(chunks), "chunks; total", round(plan["total"], 2))
for c in chunks: print(f"{c['s']+OFF:6.2f} {c['text']}")
