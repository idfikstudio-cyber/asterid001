"""Halaman storyboard draf (frame-by-frame) untuk semakan sebelum preview.

python3 ym_draft_page.py <draft.json> <out_index.html>
Gambar dijangka di img/<ID>_fNN.jpg (relatif kepada index.html).
"""
import json, sys, html

S = json.load(open(sys.argv[1]))
E = lambda s: html.escape(str(s))

def beat_row(v, i, b):
    kind = b.get("kind", "talk")
    tag = {"thumb": "Thumbnail", "end": "End card", "broll": "B-roll"}.get(kind, "Talking head")
    return f'''<li class="beat k-{kind}" id="{v['id']}-{i:02d}">
 <img src="img/{v['id']}_f{i:02d}.jpg" alt="Frame {i} {E(v['id'])}" loading="lazy" width="180" height="320">
 <div class="meta">
  <p class="t"><b>{E(b['out'])}</b><span class="kind">{tag}</span><span class="src">sumber {E(b.get('srcr',''))}</span></p>
  <p class="say">“{E(b['say'])}”</p>
  <dl>
   <dt>Visual</dt><dd>{E(b['vis'])}</dd>
   <dt>Caption</dt><dd>{E(b.get('cap','—'))}</dd>
   <dt>SFX</dt><dd>{E(b.get('sfx','—'))}</dd>
   <dt>Zoom</dt><dd>{E(b.get('zoom_desc','—'))}</dd>
  </dl>
 </div></li>'''

def video(v, first):
    strip = "".join(f'<a href="#{v["id"]}-{i:02d}"><img src="img/{v["id"]}_f{i:02d}.jpg" alt="" width="72" height="128"><span>{E(b["out"].split("–")[0])}</span></a>' for i, b in enumerate(v["beats"]))
    rows = "".join(beat_row(v, i, b) for i, b in enumerate(v["beats"]))
    ps = "".join(f"<li>{E(p)}</li>" for p in v["perlu_semak"])
    hook = " / ".join(v["beats"][0]["hook"])
    return f'''<section class="vid" id="{v['id']}" {'' if first else 'hidden'}>
 <header class="vh">
  <div><h2>{E(v['id'])} · {E(v['topik'])}</h2>
  <p class="facts"><span>{E(v['tag'])}</span><span>sumber {v['src_dur']} s</span><span>output ±{v['out_dur']} s</span><span>{len(v['beats'])} babak</span></p>
  <p class="hook">Hook: <b>{E(hook)}</b></p></div>
 </header>
 <div class="strip">{strip}</div>
 <div class="two">
  <ol class="beats">{rows}</ol>
  <aside>
   <h3>Perlu semak</h3><ul class="ps">{ps}</ul>
   <h3>Caption TikTok</h3><p class="cap">{E(v['caption_tiktok'])}</p><p class="tags">{E(v['hashtags'])}</p>
   <h3>Fail mentah</h3><p class="small">{E(v['drive_raw'])}</p>
  </aside>
 </div>
</section>'''

tabs = "".join(f'<button role="tab" data-v="{v["id"]}" aria-selected="{str(i == 0).lower()}">{E(v["id"])}<small>{E(v["topik"])}</small></button>' for i, v in enumerate(S))
body = "".join(video(v, i == 0) for i, v in enumerate(S))

page = f'''<!DOCTYPE html>
<html lang="ms"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Draf frame Yuran.my</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>
/* VOICE: kemas, profesional, nota editor kepada Farhan
   IDEA: papan storyboard editor — jalur filem di atas, kad babak di bawah
   PICTURE: jalur frame 9:16 sebenar setiap video
   COLOUR and TYPE: biru Yuran.my #2A3B8F dominan, aksen #29ABE2, putih; Inter
   LAYOUT: tab video, jalur filem, senarai babak + panel semakan di kanan */
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0f1430);--ink:light-dark(#231F20,#eef1fb);--mut:light-dark(#5b6170,#a9b1cc);--line:light-dark(#E7E8E9,#263066);--card:light-dark(#f6f7fa,#161d45);--blue:#2A3B8F;--acc:#29ABE2}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
.top{{background:var(--blue);color:#fff;padding:clamp(20px,3vw,36px) max(5vw,16px) 0}}
.top h1{{margin:0 0 4px;font-size:clamp(26px,4vw,40px);line-height:1.05;font-weight:800;text-wrap:balance}}
.top p{{margin:0 0 18px;max-width:70ch;color:#d9e2ff}}
[role=tablist]{{display:flex;gap:6px;flex-wrap:wrap}}
[role=tab]{{font:600 15px Inter,sans-serif;border:0;border-radius:12px 12px 0 0;padding:10px 16px;min-height:44px;background:rgba(255,255,255,.12);color:#fff;cursor:pointer;text-align:left}}
[role=tab] small{{display:block;font-weight:400;font-size:13px;opacity:.85}}
[role=tab][aria-selected=true]{{background:var(--bg);color:var(--ink)}}
[role=tab]:focus-visible{{outline:3px solid var(--acc);outline-offset:2px}}
.vid{{padding:24px max(5vw,16px) 48px;max-width:1240px;margin:0 auto}}
.vh h2{{margin:0;font-size:28px;line-height:1.1}}
.facts{{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 6px}}.facts span{{background:var(--card);border:1px solid var(--line);border-radius:99px;padding:2px 10px;font-size:13px;white-space:nowrap}}
.facts span:first-child{{background:var(--acc);color:#fff;border-color:var(--acc);font-weight:600}}
.hook{{margin:0;color:var(--mut)}}.hook b{{color:var(--ink)}}
.strip{{display:flex;gap:8px;overflow-x:auto;padding:16px 0;scroll-snap-type:x mandatory}}
.strip a{{flex:none;scroll-snap-align:start;text-decoration:none;color:var(--mut);font-size:13px;text-align:center}}
.strip img{{display:block;width:72px;height:128px;object-fit:cover;border-radius:8px;border:2px solid transparent}}
.strip a:hover img,.strip a:focus-visible img{{border-color:var(--acc)}}
.two{{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:32px;align-items:start}}
.beats{{list-style:none;margin:0;padding:0;display:grid;gap:14px}}
.beat{{display:grid;grid-template-columns:180px minmax(0,1fr);gap:18px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px;scroll-margin-top:16px}}
.beat img{{width:180px;height:320px;object-fit:cover;border-radius:10px;background:#000}}
.t{{margin:2px 0 8px;display:flex;gap:10px;flex-wrap:wrap;align-items:baseline}}.t b{{font-size:18px;white-space:nowrap}}
.kind{{font-size:13px;font-weight:600;color:var(--blue);background:light-dark(#e6ecff,#26357d);color:light-dark(#2A3B8F,#fff);padding:1px 8px;border-radius:6px}}
.k-broll .kind{{background:var(--acc);color:#fff}}.k-thumb .kind,.k-end .kind{{background:var(--blue);color:#fff}}
.src{{font-size:13px;color:var(--mut)}}
.say{{margin:0 0 10px;font-size:17px;font-weight:600}}
dl{{display:grid;grid-template-columns:5.5em minmax(0,1fr);gap:4px 10px;margin:0;font-size:15px}}dt{{color:var(--mut)}}dd{{margin:0}}
aside{{position:sticky;top:16px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px}}
aside h3{{margin:14px 0 6px;font-size:16px}}aside h3:first-child{{margin-top:0;color:#c2410c}}
.ps{{margin:0;padding-left:18px;font-size:15px}}.ps li{{margin-bottom:8px}}
.cap{{margin:0 0 4px;font-size:15px}}.tags{{margin:0;color:var(--acc);font-weight:600;font-size:15px}}.small{{font-size:13px;color:var(--mut);margin:0}}
.notes{{max-width:1240px;margin:0 auto;padding:0 max(5vw,16px) 40px;color:var(--mut);font-size:15px}}
.notes h3{{color:var(--ink);font-size:17px}}
@media(max-width:900px){{.two{{grid-template-columns:minmax(0,1fr)}}aside{{position:static;order:-1}}}}
@media(max-width:560px){{.beat{{grid-template-columns:110px minmax(0,1fr);gap:12px}}.beat img{{width:110px;height:196px}}dl{{grid-template-columns:minmax(0,1fr)}}dt{{font-weight:600}}}}
</style></head><body>
<div class="top">
 <h1>Draf frame-by-frame: 3 video Yuran.my (5 Dis 2026)</h1>
 <p>Mockup kasar setiap babak sebelum render preview — susunan caption, teks besar, kad, B-roll, zoom dan end card. Frame diambil dari video sebenar; animasi ditunjuk sebagai keadaan akhir. Kawasan merah pudar = luar safe zone TikTok (bawah 20%, kanan 15%).</p>
 <div role="tablist">{tabs}</div>
</div>
<main>{body}</main>
<section class="notes">
 <h3>Tetapan sama untuk ketiga-tiga video</h3>
 <ul>
  <li>Footage dianggap <b>sudah ditrim</b> (satu take berterusan, tiada ulangan, hampir tiada senyap &gt; 0.3 s) — isi tidak dipotong.</li>
  <li>Reframe asas 108% supaya mata naik dari ~44% ke ~38% tinggi frame; punch-in 110–115% setiap 2–3 potongan.</li>
  <li>Grade: jernihkan sedikit, kekalkan warna kulit; lampu latar ungu dikekalkan (sedikit dikurangkan tepu supaya tidak tumpah ke kulit). Latar bokeh lembut ikut guideline.</li>
  <li>Audio: denoise ringan, −14 LUFS, true peak −1 dBTP. Muzik korporat tenang 22–25 dB bawah suara dengan ducking — <b>MUSIC/ kosong</b>, jadi muzik dijana sendiri seperti video lepas.</li>
  <li>Font Inter (ganti Acumin Pro). Tiada video rujukan-gaya dalam BRAND/ — diteruskan ikut DNA dan gaya YM-F-016.</li>
  <li>SFX lembut sahaja (pop, tick, whoosh, ding). Tiada emoji, glitch atau shake.</li>
 </ul>
</section>
<script>{{
const tabs=[...document.querySelectorAll('[role=tab]')];
function show(id){{tabs.forEach(t=>t.setAttribute('aria-selected',t.dataset.v===id));document.querySelectorAll('.vid').forEach(s=>s.hidden=s.id!==id)}}
tabs.forEach((t,i)=>{{t.addEventListener('click',()=>{{show(t.dataset.v);history.replaceState(null,'','#'+t.dataset.v)}});t.addEventListener('keydown',e=>{{const d=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(d){{const n=tabs[(i+d+tabs.length)%tabs.length];n.focus();n.click()}}}})}});
function fromHash(){{const h=location.hash.slice(1);const v=h.split('-').slice(0,3).join('-');if(document.getElementById(v))show(v)}}
addEventListener('hashchange',fromHash);fromHash();
}}</script>
</body></html>'''
open(sys.argv[2], "w").write(page)
