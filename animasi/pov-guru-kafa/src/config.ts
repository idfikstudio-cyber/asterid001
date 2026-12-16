/**
 * ============================================================
 *  CONFIG — edit fail ini sahaja untuk tukar teks, masa & warna
 * ============================================================
 *
 * - Teks: tukar `teks` dalam setiap babak.
 *     \n   = baris baru
 *     *kata* = kata itu diwarnakan dengan warna aksen (highlight)
 * - Masa: `mula` dan `tamat` dalam saat. Jumlah video ikut `video.tempohSaat`.
 * - Warna: semua warna dalam `warna` (kod hex).
 * - Lagu: letak fail `public/music.mp3`. Jika tiada, video dirender tanpa audio.
 */

export const video = {
  lebar: 1080,
  tinggi: 1920,
  fps: 30,
  tempohSaat: 15,
} as const;

/** Zon selamat TikTok (piksel). Teks penting tidak boleh masuk kawasan ini. */
export const zonSelamat = {
  bawah: 250,
  kanan: 150,
  atas: 140, // ruang untuk tab "Following / For You" TikTok
  kiri: 60,
} as const;

export const font = {
  /** Nama keluarga font dari @remotion/google-fonts (lihat src/fonts.ts) */
  keluarga: 'Poppins',
  saizUtama: 68, // minimum 64
  saizBesar: 92, // teks CTA babak akhir
  saizLogo: 52,
} as const;

export const warna = {
  // Brand Yuran.my (BRAND/warna.txt)
  biruUtama: '#2A3B8F',
  biruAksen: '#29ABE2',
  hitam: '#231F20',
  kelabu: '#E7E8E9',
  putih: '#FFFFFF',

  // Teks
  teks: '#231F20',
  kotakTeks: '#FFFFFF',
  highlight: '#29ABE2',
  outlineTeks: '#2A3B8F',

  // Watak cikgu
  kulit: '#F4C9A4',
  kulitBayang: '#E3AE86',
  pipi: '#F29C9C',
  tudung: '#C9B8E8', // ungu lavender pastel
  tudungBayang: '#A994D6',
  bajuKurung: '#BFE5D3', // hijau mint pastel
  bajuKurungBayang: '#98CDB4',
  garisan: '#3B2F4A', // warna garisan luar (outline)
  mata: '#2B2233',
  peluh: '#8FD3F4',

  // Parent (tepi frame)
  bajuParent: '#7C8DB5',
  bajuParentBayang: '#61729B',
  kulitParent: '#D9A47E',

  // Bilik guru
  dinding: '#FFF4E4',
  dindingBawah: '#F3E2CB',
  lantai: '#E2C9A6',
  langit: '#BFE6F7',
  pokok: '#9BD3A0',
  bingkaiTingkap: '#FFFFFF',
  rak: '#C99A6B',
  rakBayang: '#A87A4E',
  meja: '#B98353',
  mejaAtas: '#D19B69',
  fail: ['#F6A6A6', '#9CC9F2', '#F9D77E', '#A8DDB5', '#C9B8E8', '#F7B98B'],

  // Buku rekod
  kulitBuku: '#8E3B46',
  kulitBukuBayang: '#6E2B35',
  kertas: '#FFFDF6',
  garisKertas: '#BFD8EE',
  tulisan: '#4A5A8A',

  // Dashboard phone
  dahBayar: '#22B07D',
  dahBayarLatar: '#DDF6EC',
  belumBayar: '#F28C28',
  belumBayarLatar: '#FFEBD6',
  phoneBingkai: '#2B2D3A',
  latarApp: '#F4F7FC',
} as const;

/** Masa setiap babak (saat). Peralihan antara babak = cut pantas + zoom ringan. */
export const babak = {
  b1: {
    mula: 0.0,
    tamat: 2.0,
    teks: 'POV: Parents kata\n*dah bayar*...',
  },
  b2: {
    mula: 2.0,
    tamat: 5.0,
    teks: '...tapi dalam buku\n*tak ada rekod*',
    /** Saat (dalam babak) bila buku berhenti selak & tanda soal muncul */
    berhentiSelak: 1.7,
    tandaSoal: 2.0,
  },
  b3: {
    mula: 5.0,
    tamat: 9.0,
    teks: 'Nak tanya lagi, *segan*.\nTak tanya,\n*duit kurang*.',
  },
  b4: {
    mula: 9.0,
    tamat: 13.0,
    teks: 'Sekarang buka\nphone je.\nTerus nampak siapa\n*dah bayar*.',
    /** Saat (dalam babak) bila zoom ke skrin phone */
    zoomKePhone: 1.0,
    /** Saat (dalam babak) bila satu baris bertukar hijau */
    tukarHijau: 2.1,
  },
  b5: {
    mula: 13.0,
    tamat: 15.0,
    teks: 'DM *"YURAN"*\nuntuk demo',
    logo: 'Yuran.my',
  },
} as const;

/** Tempoh zoom peralihan pada awal setiap babak (saat, maksimum 0.3) */
export const tempohPeralihan = 0.25;

/** Dashboard dalam phone — SEMUA NAMA ADALAH REKAAN */
export const dashboard = {
  tajukApp: 'Yuran.my',
  tajuk: 'Yuran KAFA',
  subtajuk: 'Kelas Tahun 3 · Disember',
  labelDahBayar: 'Dah bayar',
  labelBelumBayar: 'Belum bayar',
  murid: [
    {nama: 'Aisyah Humaira', dahBayar: true},
    {nama: 'Muhammad Danish', dahBayar: true},
    {nama: 'Adam Haziq', dahBayar: false, akanBertukar: true},
    {nama: 'Nur Iman Sofea', dahBayar: true},
    {nama: 'Harith Zafran', dahBayar: false},
  ],
} as const;

export const muzik = {
  /** Nama fail dalam folder public/. Jika tiada, render tanpa audio. */
  fail: 'music.mp3',
  kekuatan: 0.6, // 0.0 – 1.0
  fadeKeluarSaat: 0.6,
} as const;
