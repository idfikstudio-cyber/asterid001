"""Halaman Artifact + RINGKASAN untuk YM-F-021 (montaj taklimat, tanpa audio asal).

python3 ym_tvet_page.py <edit_dir> <out_index.html> <out_ringkasan.txt>
edit_dir: plan.json (ym_tvet_render.py) + page.json
"""
import json, sys, html as H

ED, OUT_HTML, OUT_TXT = sys.argv[1:4]
P = json.load(open(f"{ED}/plan.json")); G = json.load(open(f"{ED}/page.json"))
D = P["total"]
FN = {1: "Pembayaran: kad invois → tekan “Bayar online” → ✓ “Pembayaran berjaya”",
      2: "Resit: kad RESIT, cop “DIBAYAR”, butang “Muat turun resit”",
      3: "Tunggakan: senarai “Status bayaran”, label SELESAI / TERTUNGGAK muncul satu-satu, baris tertunggak disorot",
      4: "Prestasi: kad “Prestasi kutipan yuran”, 6 bar tumbuh + garis trend (ilustrasi, tiada angka)"}
BRW = {1: "pilih invois → butang Make Payment", 2: "tekan download dalam senarai Payments → PDF resit sebenar + callout resit dibesarkan (data peribadi diblur)",
       3: "dashboard: Overdue Invoice Alerts + 43 overdue invoices", 4: "dashboard: kutipan bulan Okt (collected / % / pending)"}
th = P["thumb"]
mg = [[0, 1.0, "Thumbnail", "Chip TAKLIMAT + “Sistem Yuran.my / untuk TVET” atas frame penceramah (IMG_9883 @0:09, zoom 130%)"],
      [P["title"]["s"], P["title"]["e"], "Kad tajuk", "Chip TAKLIMAT + “Sistem Yuran.my” + “untuk Institusi TVET”"],
      [P["label"]["s"], P["label"]["e"], "Label nama", f"Pil biru “{P['label']['text']}”"],
      [P["grid"]["s"], P["grid"]["e"], "Grid 4 fungsi", "“4 FUNGSI UTAMA” + 4 jubin ikon muncul satu-satu"]]
brs = [s for s in P["segments"] if s["type"] == "broll"]
for f, b in zip(P["features"], brs):
    mg.append([f["s"], f["e"], "Tajuk fungsi", f"Kad atas: ikon + “FUNGSI {f['n']}” + “{f['title']}”"])
    mg.append([round(f["s"] + 0.35, 2), f["broll_s"], "Animasi", FN[f["n"]]])
    ss = b["ss"]; srcd = b.get("src_desc") or f"{b['src'].split('/')[-1]} @{int(ss // 60)}:{ss % 60:04.1f}"
    mg.append([b["s"], b["e"], "B-roll", f"B-ROLL/{srcd} (3.0 s): {BRW[f['n']]}"])
mg += [[P["recap"]["s"], P["recap"]["e"], "Rumusan", "Kad “Semua dalam Yuran.my”: 4 fungsi, ✓ muncul satu-satu"],
       [P["cta"]["s"], P["cta"]["e"], "Pil CTA", f"“{P['cta']['text']}”"],
       [P["end_s"], D, "End card", "Latar biru #2A3B8F + Logo Yuran White + “Cara MUDAH Urus Yuran” + butang CTA + hello@yuran.my"]]
mg = sorted([[round(a, 2), round(b, 2), c, d] for a, b, c, d in mg])
SFXN = {"whoosh": "whoosh lembut", "pop": "pop lembut", "click": "klik lembut", "ding": "ding lembut", "tick": "tick lembut"}
sfx = [[round(s["t"], 2), SFXN[s["f"]]] for s in P["sfx"]]
caps = [{"s": c["s"], "e": c["e"], "t": c["t"]} for c in P["captions"]]
SEG = [[0, 1.0, "Thumbnail", "TAKLIMAT · Sistem Yuran.my untuk TVET"]]
for s in P["segments"]:
    SEG.append([s["s"], s["e"], s["nama"], s.get("src_desc") or f"{s['src'].split('/')[-1]} @{s['ss']:.1f} s"])
SEG.append([P["end_s"], D, "End card", "Logo + Cara MUDAH Urus Yuran + CTA + hello@yuran.my"])

js = "const DATA=" + json.dumps(dict(caps=caps, mg=mg, sfx=sfx, dur=D), ensure_ascii=False)
for k, v in dict(SEG=SEG, ORIG=G["orig"], AUD=G["aud"], GRD=G["grd"], DONE=G["done"], TODO=G["todo"], TT=G["tt"], HS=G["hs"]).items():
    js += f";\nconst {k}=" + json.dumps(v, ensure_ascii=False)
js += ";"
tpl = open(__file__.replace("ym_tvet_page.py", "ym_preview_tpl.html")).read()
meta = f"{G['tag']} · Taklimat TVET · {G['tarikh']} · 540×960 · {D:.1f} saat"
out = tpl.replace("/*DATA*/", js)
for k, v in {"ID": G["id"], "TOPIK": G["topik"], "STATUS": G["status"], "META": meta, "DUR": f"{D:.1f}", "INTRO": G["intro"]}.items():
    out = out.replace("{{" + k + "}}", H.escape(v, quote=False))
open(OUT_HTML, "w").write(out)

def ts(x): return f"{int(x // 60)}:{x % 60:04.1f}"
L = [f"{G['id']}_{G['topik']} — RINGKASAN {G['ver']} ({G['tarikh']})",
     f"Brand: Yuran.my · Footage: majlis taklimat TVET (01_RAW/2026-12-14_Farhan_TVET) · Tag: {G['tag']} · Durasi: {D:.1f} s · 540×960", "",
     "1. TEKS HOOK / THUMBNAIL", "   TAKLIMAT (chip) / Sistem Yuran.my / untuk TVET — frame penceramah IMG_9883 @0:09", "",
     "2. CAPTION PENUH (audio asal dibuang; teks atas skrin, *biru* = highlight)"]
L += [f"   [{ts(c['s'])}] {c['t']}" for c in caps]
L += ["", "3. ANIMASI, B-ROLL & SFX (masa video)"] + [f"   {ts(a)}–{ts(b)} {c}: {d}" for a, b, c, d in mg]
L += ["   SFX: " + ", ".join(f"{ts(t)} {n.split()[0]}" for t, n in sfx), "",
      "   Warna & audio:"] + [f"   - {a}: {b} ({c})" for a, b, c in G["grd"] + G["aud"]]
L += ["", "4. CTA", f"   BOFU: pil “{P['cta']['text']}” + end card logo putih, “Cara MUDAH Urus Yuran”, hello@yuran.my.", "",
      "5. PERLU SEMAK"] + [f"   - {d[0]}: {d[1]}" for d in G["todo"]]
L += ["", "6. CAPTION TIKTOK + 5 HASHTAG", "   " + G["tt"], "   " + G["hs"]]
if G.get("log"): L += ["", "7. BARIS LOG (tambah ke 03_LOG/edit-log.csv)", "   " + G["log"]]
open(OUT_TXT, "w").write("\n".join(L) + "\n")
print("ok", len(out))
