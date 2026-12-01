"""Jana halaman preview Artifact + RINGKASAN untuk satu video Yuran.my.

python3 ym_page.py <edit_dir> <out_index.html> <out_ringkasan.txt>
<edit_dir>: transcript.json, config.json, plan.json (ym_plan.py), page.json
  page.json: id, topik, tag, ver, status, tarikh, edit_intro, seg [[s,e,nama,isi]] (masa OUTPUT),
             done [[tajuk,isi,(masa)]], todo [[tajuk,isi,(masa)]], tt, hs, ga (HTML tab Warna & audio), ga_txt
Templat: scripts/ym_preview_tpl.html
"""
import json, sys, re, os

ED, OUT_HTML, OUT_TXT = sys.argv[1:4]
TPL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ym_preview_tpl.html")
p = json.load(open(f"{ED}/plan.json")); O = p["offset"]; D = round(p["total"], 2)
t = json.load(open(f"{ED}/transcript.json"))
C = json.load(open(f"{ED}/config.json"))
G = json.load(open(f"{ED}/page.json"))
FIX_AT = {round(float(k), 2): v for k, v in C.get("fix_at", {}).items()}
KEY = {k.lower() for k in C["key"]}

caps = []
for s in t:
    ws = []
    for w in s["words"]:
        raw = w["w"].strip(); k = round(w["s"], 2)
        if k in FIX_AT:
            new = FIX_AT[k]
            if not new:
                continue
            if new.startswith("-") and ws:
                ws[-1]["t"] += new; ws[-1]["fix"] = (ws[-1]["fix"] or "") + raw; continue
            ws.append({"t": new, "hl": False, "fix": raw}); continue
        if raw.startswith("-") and ws:
            ws[-1]["t"] += raw; continue
        ws.append({"t": raw, "hl": False, "fix": None})
    for w in ws:
        if re.sub(r"[^\w\-.]", "", w["t"]).rstrip(".").lower() in KEY:
            w["hl"] = True
    caps.append({"s": round(s["start"] + O, 2), "e": round(s["end"] + O, 2), "w": ws})

hook = " / ".join(h["text"] for h in C["hook_lines"])
def tsm(x): return f"{int(x // 60)}:{x % 60:04.1f}"
mg = [[0, 1.0, "Thumbnail", f"Hook “{hook}” atas frame Farhan (sumber {tsm(C['thumb_t'])}), latar bokeh"],
      [p["label"]["s"] + O, p["label"]["e"] + O, "Label", f"Pil biru “{p['label']['text']}”"]]
for n in p["nums"]: mg.append([n["s"] + O, n["e"] + O, "Teks besar", f"“{n['text']}” (putih, stroke biru #2A3B8F)"])
for b in p["broll"]:
    kind = {"image": "gambar, kad + zoom perlahan", "video": "rakaman skrin, kad + zoom"}.get(b.get("type"), "")
    mg.append([b["s"] + O, b["e"] + O, "B-roll", f"{b['src']} ({kind}, {b['e'] - b['s']:.1f} s) pada {b['why']}"])
DESC = {"pins": lambda a: f"Pin lokasi jatuh satu-satu + “{a['text']}”",
        "gear": lambda a: "Gear berputar + “" + " ".join(l['text'] for l in a['lines']) + "”",
        "checklist": lambda a: "Kad senarai: " + ", ".join(i['text'] + " ✓" for i in a['items']) + (f" → “{a['footer']}”" if a.get('footer') else ""),
        "clock": lambda a: "Jam, jarum berputar + “" + " ".join(l['text'] for l in a['lines']) + "”",
        "bigtext": lambda a: "Teks besar “" + " ".join(l['text'] for l in a['lines']) + "”",
        "strike": lambda a: f"“{a['old']}” dicoret → “{a['new']}” masuk",
        "route": lambda a: "Jalan raya " + " → ".join(p['label'] for p in a['pins']) + ": wajah bergerak antara checkpoint (✓ bila tiba); teks " + " / ".join(" ".join(l['text'] for l in x['lines']) for x in a.get('texts', [])),
        "pill": lambda a: f"Pil biru besar “{a['text']}”",
        "calendar": lambda a: f"Kalendar flip {a['old']} → {a['new']}" + (f" + “{a['sub']}”" if a.get('sub') else "")}
for an in p.get("anims") or []: mg.append([an["s"] + O, an["e"] + O, "Animasi", DESC[an["type"]](an)])
for tg in p.get("tags", []): mg.append([tg["s"] + O, tg["e"] + O, "Tag", f"Pil kecil atas kiri “{tg['text']}”"])
mg.append([D - p["end_card"], D, "End card", f"Latar biru #2A3B8F + Logo Yuran White + “Cara MUDAH Urus Yuran” + butang “{p['cta']}” + hello@yuran.my"])
mg = sorted([[round(a, 2), round(b, 2), c, d] for a, b, c, d in mg])
sfx = sorted([[round(s["t"] + O, 2), "pop lembut" if s["f"] == "pop" else "whoosh lembut"] for s in p["sfx"]])
zoom = [{"t": round(z["s"] + O, 2), "m": f"{'zoom in' if z['z1'] > z['z0'] else 'zoom out'} perlahan {int(z['z0']*100)}% → {int(z['z1']*100)}%"} for z in p["zoom"]]
SEG = [[round(a, 2), round(b, 2), c, d] for a, b, c, d in G["seg"]]

js = ("const DATA=" + json.dumps(dict(caps=caps, mg=mg, sfx=sfx, zoom=zoom, dur=D), ensure_ascii=False)
      + ";\nconst SEG=" + json.dumps(SEG, ensure_ascii=False) + ";\nconst DONE=" + json.dumps(G["done"], ensure_ascii=False)
      + ";\nconst TODO=" + json.dumps(G["todo"], ensure_ascii=False) + ";\nconst TT=" + json.dumps(G["tt"], ensure_ascii=False)
      + ";\nconst HS=" + json.dumps(G["hs"], ensure_ascii=False) + ";")
meta = f"{G['tag']} · Farhan · {G['tarikh']} · 540×960 · {D:.1f} saat"
html = open(TPL).read().replace("/*DATA*/", js)
for k, v in {"ID": G["id"], "TOPIK": G["topik"], "STATUS": G["status"], "META": meta, "DUR": f"{D:.1f}",
             "EDIT_INTRO": G["edit_intro"], "GA": G["ga"]}.items():
    html = html.replace("{{" + k + "}}", v)
open(OUT_HTML, "w").write(html)

def ts(x): return f"{int(x // 60)}:{x % 60:05.2f}"
L = [f"RINGKASAN EDIT — {G['id']}_{G['topik']} (preview {G['ver']})",
     f"Brand: Yuran.my | Spokesperson: Farhan | Tag skrip: {G['tag']}",
     f"Durasi: {D:.1f} s (1 s thumbnail + {p['src_dur']:.1f} s isi + {p['end_card']:.1f} s end card)",
     "DNA: yuran-my/CLAUDE.md v2", "",
     "1) TEKS HOOK / THUMBNAIL", f"   \"{hook}\" atas frame Farhan (sumber {tsm(C['thumb_t'])}).", "",
     "2) CAPTION PENUH (ikut percakapan; masa ikut video preview)"]
for c in caps: L.append(f"   [{ts(c['s'])}] " + " ".join(w["t"] for w in c["w"]))
L += ["", "3) SFX, ANIMASI, B-ROLL, ZOOM (masa ikut video preview)", "   Bokeh halus pada latar; subjek dijernihkan sedikit."]
for m in mg: L.append(f"   {ts(m[0])}–{ts(m[1])}  {m[2]}: {m[3]}")
for x in sfx: L.append(f"   {ts(x[0])}  SFX {x[1]}")
L.append("   Punch-in/zoom: " + "; ".join(f"{ts(z['t'])} {z['m']}" for z in zoom))
L += ["", "   Warna & audio:"] + [f"   - {x}" for x in G["ga_txt"]]
L += ["", "4) CTA", f"   Disebut & end card: \"{p['cta']}\" + hello@yuran.my.", "",
      "5) PERLU SEMAK"] + [f"   - {d[0]}: {d[1]}" for d in G["todo"]] + ["",
      "6) CAPTION TIKTOK", "   " + G["tt"], "   " + G["hs"]]
open(OUT_TXT, "w").write("\n".join(L) + "\n")
print("ok", len(html))
