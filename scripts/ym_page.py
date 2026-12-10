"""Halaman preview Artifact + RINGKASAN untuk satu video Yuran.my.

python3 ym_page.py <edit_dir> <out_index.html> <out_ringkasan.txt>
edit_dir: config.json, plan.json, words.json, transcript.json, page.json
page.json: tajuk, status, ver, tarikh, spokesperson, edit_intro, seg, beats_why{masa: sebutan}, aud, grd, done, todo, tt, hs, changes
"""
import json, sys, os, re
ED, OUT_HTML, OUT_TXT = sys.argv[1:4]
TPL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ym_preview_tpl.html")
C = json.load(open(f"{ED}/config.json")); P = json.load(open(f"{ED}/plan.json"))
Wd = json.load(open(f"{ED}/words.json")); T = json.load(open(f"{ED}/transcript.json")); G = json.load(open(f"{ED}/page.json"))
O, D = P["offset"], P["total"]
orig = {round(w["s"], 2): w["w"].strip() for s in T for w in s["words"]}
KEY = set(C["key"])

caps, cur = [], []
for w in Wd:
    o = orig.get(round(w["s"], 2), "")
    cur.append({"t": w["w"], "hl": (w["w"] in KEY or re.sub(r"[,.?!]+$", "", w["w"]) in KEY) and not w["fixed"],
                "fix": o if w["fixed"] else None})
    if w["sent_end"]:
        st = [x for x in Wd if x is w][0]
        caps.append({"s": None, "e": round(w["oe"] + O, 2), "w": cur}); cur = []
# masa mula ayat
k = 0
for c in caps:
    c["s"] = round(Wd[k]["os"] + O, 2); k += len(c["w"])

NAMES = {"label": "Label nama", "progress": "Bar progres", "stars": "Bintang star rating", "big": "Teks besar", "header": "Tajuk elemen",
         "ids": "Kad ID pengguna", "lock": "Chip kunci", "compare": "Kad perbandingan", "check": "Chip ✓", "quote": "Kad petikan",
         "checklist": "Senarai semak", "cta": "Pil CTA"}
def desc(a):
    k = a["k"]
    if k == "header": return f"Kad putih atas: “{a['n']}” + “{a['text']}”"
    if k == "ids": return "Kad muncul ikut sebutan: " + ", ".join(f"{w} · {t}" for _, w, t in a["items"])
    if k == "compare": return "Kad " + " / ".join(t for _, t in a["items"]) + f", kemudian ✗ + “{a['x_text']}”"
    if k == "checklist": return f"Kad “{a['title']}”: ✓ " + ", ✓ ".join(t for _, t in a["items"]) + f"; nota “{a['foot'][1]}”"
    if k == "quote": return f"{a['by']}: {a['text']}"
    if k == "progress": return f"Kad “{a['text']}”, bar biru aksen terisi separuh (label SEPARUH)"
    if k == "stars": return f"5 bintang biru aksen muncul satu-satu + “{a['text']}”"
    return f"“{a['text']}”"
mg = [[0, 1.0, "Thumbnail", f"Chip {C['hook']['chip']} + “{C['hook']['l1']}” / kotak biru “{C['hook']['l2']}” atas frame spokesperson (isi {C['thumb_o']:.1f} s), latar bokeh"]]
for a in C["anim"]: mg.append([a["s"], a["e"], NAMES[a["k"]], desc(a)])
for b in C["broll"]: mg.append([b["s"], b["e"], "B-roll", f"{b['src']} @{int(b['at']//60)}:{b['at']%60:04.1f} ({b['e']-b['s']:.1f} s) pada {b['why']} · tag “{b['tag']}”"])
mg.append([round(D - P["end_card"], 2), D, "End card", f"Latar biru #2A3B8F + Logo Yuran White + “{C['tagline']}” + butang “{C['cta']}” + {C['email']}"])
mg = sorted([[round(a, 2), round(b, 2), c, d] for a, b, c, d in mg])
sfx = [[s["t"], {"pop": "pop lembut", "whoosh": "whoosh lembut", "click": "klik lembut", "ding": "ding lembut", "bonk": "bonk lembut (✗)"}[s["f"]]] for s in P["sfx"]]
zoom = [{"t": z["t"], "m": f"{int(round(z['z']*100))}% " + ("punch-in" if z["z"] > C["z_base"] else "(asas)")} for z in P["zoom"]]
beats = [[a["s"], NAMES[a["k"]] + ": " + desc(a).split(":")[0][:70], G["beats_why"].get(f"{a['s']}", "")] for a in C["anim"]] + \
        [[b["s"], "B-roll: " + b["tag"], G["beats_why"].get(f"{b['s']}", "")] for b in C["broll"]]
beats.sort()

js = ("const DATA=" + json.dumps(dict(caps=caps, mg=mg, sfx=sfx, zoom=zoom, dur=D), ensure_ascii=False) + ";\n"
      + "".join(f"const {k}=" + json.dumps(v, ensure_ascii=False) + ";\n" for k, v in
                dict(SEG=G["seg"], BEATS=beats, AUD=G["aud"], GRD=G["grd"], DONE=G["done"], TODO=G["todo"], TT=G["tt"], HS=G["hs"]).items()))
meta = f"{C['tag']} · {G['spokesperson']} · {G['tarikh']} · 540×960 · {D:.1f} saat"
html = open(TPL).read().replace("/*DATA*/", js)
for k, v in {"ID": C["id"], "TOPIK": C["topik"], "TAJUK": G["tajuk"], "STATUS": G["status"], "META": meta, "DUR": f"{D:.1f}", "EDIT_INTRO": G["edit_intro"]}.items():
    html = html.replace("{{" + k + "}}", v)
open(OUT_HTML, "w").write(html)

def ts(x): return f"{int(x // 60)}:{x % 60:04.1f}"
L = [f"{C['id']}_{C['topik']} — RINGKASAN PREVIEW {G['ver']} ({G['tarikh']})"]
if G.get("url"): L.append(f"Halaman preview: {G['url']}")
L += [f"Brand: Yuran.my · Spokesperson: {G['spokesperson']} · Tag: {C['tag']} · Durasi: {D:.1f} s · 540×960", "",
      "1. TEKS HOOK / THUMBNAIL", f"   {C['hook']['chip']} (chip) / {C['hook']['l1']} / {C['hook']['l2']} (kotak biru #2A3B8F)",
      f"   Frame: spokesperson bercakap (isi {C['thumb_o']:.1f} s). Fail: {C['id']}_{C['topik']}_THUMB.png", "",
      "2. CAPTION PENUH (ikut percakapan; masa video preview; [asal: ...] = dibetulkan dari transkrip)"]
for c in caps:
    L.append(f"   [{ts(c['s'])}] " + " ".join(w["t"] + (f" [asal: {w['fix'] or '-'}]" if w["fix"] is not None else "") for w in c["w"]))
L += ["", "3. ANIMASI (±7 s), B-ROLL, SFX & ZOOM (masa video preview)"]
for m in mg: L.append(f"   {ts(m[0])}–{ts(m[1])}  {m[2]}: {m[3]}")
L.append("   SFX: " + ", ".join(f"{ts(x[0])} {x[1].split()[0]}" for x in sfx))
L.append("   Punch-in: " + ", ".join(f"{ts(z['t'])} {z['m']}" for z in zoom))
L += ["", "   Warna & audio:"] + [f"   - {a}: {b} ({c})" for a, b, c in G["aud"] + G["grd"]]
L += ["", "4. CTA", f"   {C['tag']}: pil “{C['cta']}” + end card logo putih, “{C['tagline']}”, {C['email']}.", "",
      "5. PERLU SEMAK"] + [f"   - {d[0]}: {d[1]}" for d in G["todo"]] + ["",
      "6. CAPTION TIKTOK + 5 HASHTAG", "   " + G["tt"], "   " + G["hs"]]
if G.get("log"): L += ["", "7. BARIS LOG (tambah ke 03_LOG/edit-log.csv)", "   " + G["log"]]
open(OUT_TXT, "w").write("\n".join(L) + "\n")
print("ok", len(html))
