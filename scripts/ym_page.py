"""Jana halaman preview Artifact + RINGKASAN + baris log untuk satu video Yuran.my (dari ym_build.py).

python3 ym_page.py <edit_dir> <out_index.html> <out_ringkasan.txt>

<edit_dir>: config.json, plan.json (ym_build.py), page.json:
  ver, status, tarikh, spokesperson, edit_intro, zoom_intro,
  groups [[range_idx_dari, range_idx_hingga, nama, isi]...]  (indeks julat dalam config.ranges),
  done [[tajuk, isi, (masa)]...], todo [[tajuk, isi, (masa)]...], tt, hs, ga [[tajuk, [[langkah, nilai, kesan]...]]...],
  log_note
Templat: scripts/ym_preview_tpl.html
"""
import json, sys, re, os

ED, OUT_HTML, OUT_TXT = sys.argv[1:4]
TPL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ym_preview_tpl.html")
P = json.load(open(f"{ED}/plan.json")); C = json.load(open(f"{ED}/config.json")); G = json.load(open(f"{ED}/page.json"))
O, D = P["offset"], P["total"]
KEY = {k.upper() for k in C["key"]}
RANGES = C["ranges"]
def ridx(src):
    return next(k for k, (a, b) in enumerate(RANGES) if a - 0.2 <= src < b + 0.2)
def fmt(x): return f"{int(x // 60)}:{x % 60:04.1f}"
def ts(x): return f"{int(x // 60)}:{x % 60:05.2f}"

# transkrip: satu baris setiap potongan (masa OUTPUT)
caps, pi = [], P["pieces"]
for k, p in enumerate(pi):
    ws = [w for w in P["words"] if p["src_a"] - 0.05 <= w["src"] <= p["src_b"]]
    e = pi[k + 1]["out"] if k + 1 < len(pi) else O + P["src_dur"]
    caps.append({"s": p["out"], "e": round(e, 2), "w": [{"t": w["t"], "fix": w["orig"],
                 "hl": not w["orig"] and re.sub(r"[,.?!]", "", w["t"]).upper() in KEY} for w in ws]})

# babak
SEG = [[0, O, "Thumbnail", f"Hook “{P['hook']}” atas frame ketua guru (sumber {fmt(P['thumb_src'])})"]]
for a, b, name, isi in G["groups"]:
    ps = [p for p in pi if a <= ridx(p["src_a"]) <= b]
    last = pi.index(ps[-1])
    e = pi[last + 1]["out"] if last + 1 < len(pi) else O + P["src_dur"]
    SEG.append([ps[0]["out"], round(e, 2), name, isi])
SEG.append([round(D - P["end_card"], 2), D, "End card", f"Logo Yuran White + “{C['tagline']}” + “{C['cta']}” + {C['email']}"])

mg = [[0, O, "Thumbnail", f"Hook {P['hook']} (kotak biru #2A3B8F, baris akhir biru aksen #29ABE2)"],
      [P["label"]["s"], P["label"]["e"], "Label", f"Pil biru “{P['label']['text']}”"]]
for n in P["nums"]: mg.append([n["s"], n["e"], "Teks besar", f"“{n['text']}” (biru aksen, tepat seperti disebut)"])
for a in P.get("anims", []): mg.append([a["s"], a["e"], "Animasi", f"{a['why']} ({a['e'] - a['s']:.1f} s)"])
for b in P["broll"]: mg.append([b["s"], b["e"], "B-roll", f"{b['src']} ({b['e'] - b['s']:.1f} s): {b['why']}"])
mg.append([round(D - P["end_card"], 2), D, "End card", f"Latar biru #2A3B8F, logo putih, “{C['tagline']}”, pil “{C['cta']}”, {C['email']}"])
mg = sorted([[round(a, 2), round(b, 2), c, d] for a, b, c, d in mg])
SFXN = {"whoosh": "whoosh lembut", "pop": "pop lembut", "ding": "ding lembut", "click": "klik", "tick": "tick", "swoosh_down": "swoosh turun"}
sfx = sorted([[s["t"], f"{SFXN.get(s['f'], s['f'])} ({s['why']})"] for s in P["sfx"]])
zoom = [{"t": p["out"], "m": f"sumber {fmt(p['src_a'])}–{fmt(p['src_b'])} · zoom {int(round(p['z'] * 100))}%{' (punch-in)' if p['z'] > C['zoom']['base'] else ''}"} for p in pi]

js = ("const DATA=" + json.dumps(dict(caps=caps, mg=mg, sfx=sfx, zoom=zoom, dur=D), ensure_ascii=False)
      + ";\nconst SEG=" + json.dumps(SEG, ensure_ascii=False) + ";\nconst DONE=" + json.dumps(G["done"], ensure_ascii=False)
      + ";\nconst TODO=" + json.dumps(G["todo"], ensure_ascii=False) + ";\nconst TT=" + json.dumps(G["tt"], ensure_ascii=False)
      + ";\nconst HS=" + json.dumps(G["hs"], ensure_ascii=False) + ";\nconst GA=" + json.dumps(G["ga"], ensure_ascii=False) + ";")
meta = f"{C['tag']} · {G['spokesperson']} · {G['tarikh']} · 540×960 · {D:.1f} saat"
html = open(TPL).read().replace("/*DATA*/", js)
for k, v in {"ID": C["id"], "TOPIK": C["topik"], "STATUS": G["status"], "META": meta, "DUR": f"{D:.1f}",
             "EDIT_INTRO": G["edit_intro"], "ZOOM_INTRO": G["zoom_intro"]}.items():
    html = html.replace("{{" + k + "}}", v)
open(OUT_HTML, "w").write(html)

L = [f"{C['id']}_{C['topik']} — RINGKASAN PREVIEW {G['ver']} ({G['tarikh']})",
     f"Brand: Yuran.my · Footage: 01_RAW/2026-12-2026_KAFARespon/{C['src']} · Spokesperson: {G['spokesperson']} · Tag: {C['tag']} · Durasi: {D:.1f} s · 540×960", "",
     "1. TEKS HOOK / THUMBNAIL", f"   {P['hook']} — frame ketua guru @{fmt(P['thumb_src'])} (sumber)", "",
     "2. CAPTION PENUH (ikut percakapan; *biru* = highlight)"]
for c in P["chunks"]:
    t = " ".join(f"*{w}*" if w.upper() in KEY else w for w in c["text"].split())
    L.append(f"   [{ts(c['s'])}] {t}")
L += ["", "3. ANIMASI, B-ROLL & SFX (masa video)"]
for m in mg: L.append(f"   {ts(m[0])}–{ts(m[1])} {m[2]}: {m[3]}")
L.append("   SFX: " + ", ".join(f"{ts(x[0])} {x[1]}" for x in sfx))
L.append("   Potongan: " + "; ".join(f"{ts(z['t'])} {z['m']}" for z in zoom))
L += ["", "   Warna & audio:"]
for title, rows in G["ga"]:
    for r in rows: L.append(f"   - {r[0]}: {r[1]} ({r[2]})")
L += ["", "4. CTA", f"   TOFU: end card logo putih, “{C['tagline']}”, “{C['cta']}”, {C['email']}.", "",
      "5. PERLU SEMAK"] + [f"   - {a}: {b}" for a, b, *_ in G["todo"]] + ["",
      "6. CAPTION TIKTOK + 5 HASHTAG", "   " + G["tt"], "   " + G["hs"], "",
      "7. BARIS LOG (tambah ke 03_LOG/edit-log.csv)",
      f"   {C['id']},{C['topik']},{G['spokesperson'].upper()},{C['tag']},{D:.1f},PREVIEW,\"{G['log_note']}\""]
if G.get("changes"):
    L += ["", f"Perubahan {G['ver']} (ikut komen Farhan):"] + [f"   - {x}" for x in G["changes"]]
open(OUT_TXT, "w").write("\n".join(L) + "\n")
print("ok", len(html))
