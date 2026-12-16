# POV Guru KAFA — video animasi TikTok Yuran.my (Remotion)

1080×1920, 30 fps, tepat 15 saat. Semua watak & grafik dilukis dengan SVG/React (tiada gambar luar).

## Mula

```bash
npm install
npm run studio      # pratonton dalam browser (edit & nampak terus)
npm run render      # hasilkan out/pov-guru-kafa.mp4
npm run stills      # still PNG pada saat 1, 3.5, 7, 11, 14 -> out/stills/
npm run stills -- 0.5 8.2   # still pada saat lain
```

## Tukar teks, masa & warna — `src/config.ts` sahaja

- **Teks:** `babak.b1.teks` … `babak.b5.teks`. `\n` = baris baru, `*kata*` = highlight warna aksen.
  Jika satu baris terlalu panjang, font dikecilkan sendiri (minimum 64px). Lebih baik pecahkan baris dengan `\n`.
- **Masa babak:** `mula` / `tamat` (saat). Jumlah tempoh: `video.tempohSaat`.
- **Warna:** objek `warna` (tudung, baju kurung, latar, status dashboard, dll.).
- **Dashboard phone:** `dashboard.murid` (semua nama rekaan). `akanBertukar: true` = baris yang bertukar hijau.
- **Saiz font:** `font.saizUtama`, `font.saizBesar`.

## Tukar lagu

Letak fail lagu sebagai **`public/music.mp3`**, kemudian `npm run render`.
Jika fail itu tiada, video dirender tanpa audio. Kekuatan & fade: `muzik` dalam `config.ts`.

## Struktur

```
src/config.ts            semua teks, masa, warna
src/PovGuruKafa.tsx      susun 5 babak + slot muzik
src/scenes/Babak1-5.tsx  satu komponen setiap babak
src/components/          watak cikgu (Teacher), parent, buku, phone, dashboard, caption, latar
```
