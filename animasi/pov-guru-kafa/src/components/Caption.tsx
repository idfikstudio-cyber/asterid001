import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {font, warna, zonSelamat} from '../config';
import {fontFamily} from '../fonts';

/** Pecah "teks *highlight* teks" kepada bahagian */
const parse = (line: string) =>
  line.split(/(\*[^*]+\*)/g).filter(Boolean).map((part) =>
    part.startsWith('*') && part.endsWith('*')
      ? {text: part.slice(1, -1), hl: true}
      : {text: part, hl: false},
  );

const PAD_X = 38;
const BORDER = 6;
const SAIZ_MIN = 64;

/** Ukur lebar teks (tanpa cache, supaya sentiasa guna font yang sudah dimuat) */
const ukur = (teks: string, saiz: number) => {
  if (typeof document === 'undefined') return 0;
  const ctx = document.createElement('canvas').getContext('2d');
  if (!ctx) return 0;
  ctx.font = `800 ${saiz}px ${fontFamily}`;
  return ctx.measureText(teks).width;
};

type Props = {
  teks: string;
  /** Frame (dalam babak) teks mula muncul */
  delay?: number;
  /** Jarak dari atas skrin (px) */
  top?: number;
  saiz?: number;
  /** Kotak biru dengan teks putih (untuk CTA) */
  gaya?: 'putih' | 'biru';
};

/**
 * Teks utama dengan kotak latar + animasi pop (spring).
 * Kotak sentiasa di antara zon selamat kiri & kanan.
 */
export const Caption: React.FC<Props> = ({
  teks,
  delay = 2,
  top = 170,
  saiz = font.saizUtama,
  gaya = 'putih',
}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const pop = spring({frame: frame - delay, fps, config: {damping: 11, stiffness: 180, mass: 0.7}});
  const kiri = zonSelamat.kiri;
  const kanan = width - zonSelamat.kanan;
  const biru = gaya === 'biru';
  const lines = teks.split('\n');

  // Auto-muat: kecilkan font jika baris terpanjang melebihi ruang (minimum 64px)
  const ruang = kanan - kiri - PAD_X * 2 - BORDER * 2;
  const terpanjang = Math.max(...lines.map((l) => ukur(l.replace(/\*/g, ''), saiz)));
  let saizAkhir = saiz;
  if (terpanjang > ruang) {
    saizAkhir = Math.max(SAIZ_MIN, Math.floor((saiz * ruang) / terpanjang));
    if ((terpanjang * saizAkhir) / saiz > ruang) {
      console.warn(`Teks terlalu panjang untuk zon selamat: "${teks}". Tambah \\n dalam config.ts`);
    }
  }

  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: kiri,
        width: kanan - kiri,
        display: 'flex',
        justifyContent: 'center',
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          transform: `scale(${0.4 + 0.6 * pop}) rotate(${(1 - pop) * -4}deg)`,
          opacity: Math.min(1, pop * 1.6),
          transformOrigin: '50% 60%',
          background: biru ? warna.biruUtama : warna.kotakTeks,
          border: `${BORDER}px solid ${biru ? warna.putih : warna.outlineTeks}`,
          borderRadius: 34,
          padding: `26px ${PAD_X}px 30px`,
          boxShadow: `0 12px 0 ${biru ? '#1B2763' : 'rgba(42,59,143,0.25)'}`,
          maxWidth: kanan - kiri,
          boxSizing: 'border-box',
        }}
      >
        {lines.map((line, i) => (
          <div
            key={i}
            style={{
              fontFamily,
              fontWeight: 800,
              fontSize: saizAkhir,
              lineHeight: 1.18,
              textAlign: 'center',
              color: biru ? warna.putih : warna.teks,
              letterSpacing: -0.5,
              whiteSpace: 'nowrap',
            }}
          >
            {parse(line).map((p, j) => (
              <span key={j} style={{color: p.hl ? (biru ? '#8FE0FF' : warna.highlight) : undefined}}>
                {p.text}
              </span>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
};
