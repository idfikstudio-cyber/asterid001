"""Halaman preview Artifact + RINGKASAN + baris log untuk satu video Yuran.my.

python3 ym_page.py <edit_dir> <render_out_dir> <page_dir> <ver>
Baca config.json & transcript.json (edit_dir) dan plan.json (render_out_dir, dari ym_render.py).
Tulis <page_dir>/index.html (video: preview.mp4, poster: thumb.jpg), <edit_dir>/RINGKASAN.txt, <edit_dir>/edit-log-row.csv.
"""
import time
import json, sys, re, os, html

ED, RO, PD, VER = sys.argv[1:5]
C = json.load(open(f"{ED}/config.json")); TR = json.load(open(f"{ED}/transcript.json")); P = json.load(open(f"{RO}/plan.json"))
TPL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ym_preview_tpl.html")
O, D = P["offset"], P["total"]; SRC = C["src_dur"]
KEY = set(k.lower() for k in C["key"])
FIX_AT = {round(float(k), 1): v for k, v in C.get("fix_at", {}).items()}
def fmt(x): return f"{int(x // 60)}:{x % 60:04.1f}"
def ts(x): return f"{int(x // 60)}:{x % 60:05.2f}"

# ---- transkrip per ayat (perkataan dibetulkan ditanda) ----
caps = []
for s in TR:
    ws = []
    for w in s["words"]:
        raw = w["w"].strip()
        if not raw: continue
        if (raw.startswith("-") or raw.startswith(".")) and ws: ws[-1]["t"] += raw; continue
        fx = FIX_AT.get(round(w["s"], 1))
        if fx is not None:
            core = re.sub(r"[^\w\-\.]", "", raw).rstrip(".")
            new = raw.replace(core, fx.rstrip(".")) if core else fx
            ws.append({"t": new, "hl": False, "fix": core}); continue
        ws.append({"t": raw, "hl": False, "fix": None})
    for w in ws:
        if not w["fix"] and re.sub(r"[^\w\-\.]", "", w["t"]).strip(".").lower() in KEY: w["hl"] = True
    caps.append({"s": round(s["start"] + O, 2), "e": round(s["end"] + O, 2), "w": ws})

# ---- cue grafik / B-roll / SFX (masa output) ----
NAMES = {"big": "Teks besar", "pill": "Pil CTA", "timer": "Jam randik", "card": "Kad senarai", "chat": "Chat", "week": "Grid minggu", "quote": "Kad petikan"}
def desc(o):
    t = o["type"]
    if t == "big": return f"“{o['text'].replace(chr(10), ' / ')}”" + (f" + “{o['sub']}”" if o.get("sub") else "") + (" (biru aksen)" if o.get("color") == "acc" else " (putih, outline gelap)") + (" — dicoret merah" if o.get("strike_t") else "")
    if t == "pill": return f"Pil biru aksen “{o['text']}”"
    if t == "timer": return "Pil “MASA 00:00” berjalan laju (atas kanan, dalam safe zone)"
    if t == "card": return (f"“{o['title']}”: " if o.get("title") else "") + " · ".join(f"{i['text']} ({fmt(i['t'] + O)})" for i in o["items"])
    if t == "chat": return " · ".join(f"{ {'kita': 'Kita', 'ibu': 'Ibu bapa', 'status': 'Status', 'komen': 'Kotak komen'}[i['who']] }: {i['text']}" for i in o["items"])
    if t == "week": return "Kad “Seminggu” Isn–Jum, petak terisi satu-satu (tiada angka jam)"
    if t == "quote": return "Kad kelabu: " + " ".join(o["lines"])
mg = [[0, 1.0, "Thumbnail", f"Hook “{' / '.join(C['hook'])}” atas frame Farhan (sumber {fmt(C['thumb_t'])}), latar bokeh"],
      [C["label"]["s"] + O, C["label"]["e"] + O, "Label", f"Pil biru “{C['label']['text']}”"]]
for o in C["ov"]: mg.append([o["s"] + O, o["e"] + O, NAMES[o["type"]], desc(o)])
for b in C["broll"]:
    mg.append([b["s"] + O, b["e"] + O, "B-roll", f"{b['src']} ({'gambar, zoom perlahan' if b['kind'] == 'image' else 'video'}, {b['e'] - b['s']:.1f} s) pada {b['why']}" + ("; blur ringan pada data/avatar" if b.get("blur") else "") + ("; callout biru" if b.get("callout") else "")])
E = C["end"]
mg.append([round(D - 1.5, 2), D, "End card", "Latar biru #2A3B8F + Logo Yuran White + “Cara MUDAH Urus Yuran” + " + ("ruang komen “Berapa lama anda ambil masa untuk update payment?” dengan kotak “Tulis komen…” & kursor berkelip" if E["type"] == "comment" else f"butang “{E['cta']}”") + " + hello@yuran.my"])
mg = sorted([[round(a, 2), round(b, 2), c, d] for a, b, c, d in mg])
SFXN = {"pop": "pop lembut", "whoosh": "whoosh lembut", "ding": "ding lembut", "tick": "tick lembut", "click": "klik lembut"}
sfx = sorted([[round(t + O, 2), SFXN[n]] for t, n in C["sfx"]] + [[round(D - 1.65, 2), "whoosh lembut (end card)"]])
zoom = []
for z in C["zoom"]:
    zz = round(1.06 * z[1] * 100)
    zoom.append({"t": round(z[0] + O, 2), "m": f"{'zoom perlahan' if len(z) > 2 and z[2] > 1 else 'punch-in' if z[1] > 1 else 'kembali'} → {zz}%" + (f" ({z[2]:.1f} s)" if len(z) > 2 and z[2] > 1 else "")})
SEG = [[round(a, 2), round(b, 2), c, d] for a, b, c, d in C["seg"]]
A = P["audio"]
TODO = [list(x) for x in C["perlu_semak"]] + [
    ["Tiada video rujukan-gaya", "Tiada rujukan-gaya-*.mp4 dalam BRAND/; diteruskan ikut DNA dan gaya YM-F-016."],
    ["Preview MP4 di Drive", "Alat Drive tidak boleh muat naik fail video besar; RINGKASAN & THUMB dimuat naik ke _PREVIEW, video ada di halaman ini."]]
DONE = [["Thumbnail 1 s", f"“{' / '.join(C['hook'])}” di ruang atas kepala (kekal dalam potongan grid profil).", 0.5],
        ["Isi tidak dipotong", "Video sudah ditrim Farhan; tiada take ulangan.", None],
        ["Caption burn-in", "1–3 perkataan sebaris, kata kunci biru aksen, dalam safe zone (bawah 20% & kanan 15% kosong).", None],
        ["B-roll", "Dari B-ROLL/ Yuran.my sahaja, ≤ 3 s setiap sisipan, suara terus berjalan; blur ringan (sistem masih nampak).", None],
        ["End card & CTA", ("Ruang komen ikut arahan Farhan" if E["type"] == "comment" else f"“{E['cta']}” ikut sebutan Farhan") + "; logo putih atas biru, tiada shadow/watermark.", round(D - 0.8, 2)],
        ["Audio", f"{A['I']:.1f} LUFS, true peak {A['TP']:.1f} dBTP; muzik ~24 dB bawah suara + ducking.", None]]
for k, v in FIX_AT.items():
    DONE.append([f"Pembetulan pada {fmt(k + O)}", f"Caption ditulis “{v.rstrip('.')}”.", round(k + O, 2)])

# ---- tab Warna & audio ----
def rows(r): return "".join(f"<tr><td>{html.escape(a)}</td><td class=\"n\">{html.escape(b)}</td><td>{html.escape(c)}</td></tr>" for a, b, c in r)
GA = f"""<h3>Bokeh &amp; kejernihan</h3>
        <div class="tbl"><table><thead><tr><th>Langkah</th><th>Nilai</th><th>Kesan</th></tr></thead><tbody>{rows([
 ("Segmentasi orang", "MediaPipe multiclass", "Topeng Farhan setiap frame, tepi dilembutkan & dilicinkan antara frame."),
 ("Blur latar", "kernel cakera 9 px, berperingkat", "Latar (rak & lampu ungu) kabur lembut ikut guideline Yuran.my; subjek tajam."),
 ("Subjek jernih", "bilateral + unsharp 0.35", "Noise berkurang, muka & cermin mata lebih tajam."),
 ("Reframe", "106% asas", "Mata naik dari ~44% ke ~40% tinggi frame; punch-in ikut muka yang dijejak.")])}</tbody></table></div>
        <h3>Colour grade</h3>
        <div class="tbl"><table><thead><tr><th>Langkah</th><th>Nilai</th><th>Kesan</th></tr></thead><tbody>{rows([
 ("Kecerahan", "+0.015", "Cerah sedikit."), ("Kontras", "×1.04", "Lebih jelas."),
 ("Saturasi", "×1.03", "Tiada anjakan hue: warna kulit asli kekal; lampu ungu latar tidak ditambah.")])}</tbody></table></div>
        <h3>Audio</h3>
        <div class="tbl"><table><thead><tr><th>Langkah</th><th>Nilai</th><th>Kesan</th></tr></thead><tbody>{rows([
 ("High-pass", "70 Hz", "Buang dengung rendah bilik / aircond."),
 ("Denoise ringan", "afftdn 10 dB", "Bunyi latar berkurang tanpa suara jadi 'robot'."),
 ("Muzik", f"dijana sendiri, {A['music_gain']:+.1f} dB", "Korporat ringan 92 BPM (MUSIC/ kosong); ~24 dB bawah suara + ducking, naik sedikit pada end card."),
 ("SFX", "pop / whoosh / ding / tick lembut", "Dijana sendiri, bebas hak cipta."),
 ("Loudness akhir", f"{A['I']:.1f} LUFS · TP {A['TP']:.1f} dBTP", "Sasaran −14 LUFS, true peak ≤ −1 dBTP.")])}</tbody></table></div>"""

js = ("const DATA=" + json.dumps(dict(caps=caps, mg=mg, sfx=sfx, zoom=zoom, dur=D), ensure_ascii=False) + ";\nconst SEG=" + json.dumps(SEG, ensure_ascii=False)
      + ";\nconst DONE=" + json.dumps(DONE, ensure_ascii=False) + ";\nconst TODO=" + json.dumps(TODO, ensure_ascii=False)
      + ";\nconst TT=" + json.dumps(C["caption_tiktok"], ensure_ascii=False) + ";\nconst HS=" + json.dumps(C["hashtags"]) + ";")
meta = f"{C['tag']} · Farhan · 5 Dis 2026 · 540×960 · {D:.1f} saat"
intro = "Footage sudah ditrim Farhan, jadi isi tidak dipotong. Video bermula dengan thumbnail 1 saat, label “Farhan · Yuran.my”, grafik minimal ikut DNA Yuran.my (kemas & profesional), dan berakhir dengan end card 1.5 saat."
zintro = "Reframe asas 106%, punch-in 110–115% (×106%) pada baris penting, selang-seli dengan saiz asas. Pusat zoom ikut mata Farhan yang dijejak setiap frame (dilicinkan 1 s)."
h = open(TPL).read().replace("/*DATA*/", js)
for k, v in {"ID": C["id"], "TOPIK": C["topik"], "STATUS": f"Preview {VER}", "META": meta, "DUR": f"{D:.1f}", "EDIT_INTRO": intro, "ZOOM_INTRO": zintro, "GA": GA}.items():
    h = h.replace("{{" + k + "}}", v)
os.makedirs(PD, exist_ok=True); open(f"{PD}/index.html", "w").write(h)

# ---- RINGKASAN ----
L = [f"RINGKASAN EDIT — {C['id']}_{C['topik']} (preview {VER})", f"Brand: Yuran.my | Spokesperson: Farhan | Tag skrip: {C['tag']}",
     f"Durasi: {D:.1f} s (1 s thumbnail + {SRC:.1f} s isi + 1.5 s end card)", "DNA: yuran-my/CLAUDE.md v2", "",
     "1) TEKS HOOK / THUMBNAIL", f"   \"{' / '.join(C['hook'])}\" atas frame Farhan (sumber {fmt(C['thumb_t'])}).", "",
     "2) CAPTION PENUH (ikut percakapan; masa ikut video preview)"]
for c in caps: L.append(f"   [{ts(c['s'])}] " + " ".join(w["t"] for w in c["w"]))
L += ["", "3) SFX, ANIMASI, B-ROLL, ZOOM (masa ikut video preview)", "   Bokeh lembut pada latar; subjek dijernihkan sedikit."]
for m in mg: L.append(f"   {ts(m[0])}–{ts(m[1])} {m[2]}: {m[3]}")
for x in sfx: L.append(f"   {ts(x[0])} SFX {x[1]}")
L.append("   Zoom: " + "; ".join(f"{ts(z['t'])} {z['m']}" for z in zoom))
L += ["", "   Warna & audio:", "   - Bokeh lembut (MediaPipe), subjek dijernihkan (bilateral + unsharp 0.35); reframe 106%.",
      "   - Grade: kecerahan +0.015, kontras ×1.04, saturasi ×1.03; warna kulit asli kekal.",
      f"   - Audio: high-pass 70 Hz, denoise ringan 10 dB, {A['I']:.1f} LUFS, true peak {A['TP']:.1f} dBTP.",
      "   - Muzik dijana sendiri (MUSIC/ kosong), ~24 dB bawah suara + ducking.", "",
      "4) CTA", ("   End card ruang komen: \"Berapa lama anda ambil masa untuk update payment?\" + kotak \"Tulis komen…\" + hello@yuran.my (arahan Farhan: kekal komen)."
                if E["type"] == "comment" else f"   Disebut & end card: \"{E['cta']}\" + hello@yuran.my (arahan Farhan: kekal DM)."), "",
      "5) PERLU SEMAK"] + [f"   - {a}: {b}" for a, b in TODO] + ["", "6) CAPTION TIKTOK", "   " + C["caption_tiktok"], "   " + C["hashtags"]]
open(f"{ED}/RINGKASAN.txt", "w").write("\n".join(L) + "\n")
note = (f"Preview {VER} {time.strftime('%-d/%-m/%Y')}. {D:.1f}s; footage trim Farhan (isi tidak dipotong). "
        + ("CTA ruang komen (arahan Farhan). " if E["type"] == "comment" else f"CTA '{E['cta']}' ikut sebutan (arahan Farhan). ")
        + "Tiada rujukan-gaya; muzik dijana sendiri (MUSIC/ kosong); font Inter ganti Acumin Pro; B-roll blur ringan.")
open(f"{ED}/edit-log-row.csv", "w").write(f"{C['id']},{C['topik'].replace(' ', '')},FARHAN,{C['tag']},{D:.1f},PREVIEW,\"{note}\"\n")
print("ok", C["id"], len(h))
