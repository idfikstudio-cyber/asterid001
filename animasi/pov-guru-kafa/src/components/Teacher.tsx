import React from 'react';
import {useCurrentFrame} from 'remotion';
import {warna} from '../config';
import {wave} from '../timing';

/**
 * Cikgu KAFA — dilukis sepenuhnya dengan SVG.
 * Koordinat tempatan: (0,0) = tengah muka. Badan memanjang ke bawah (~y 1300).
 */

export type Kening = [dalam: number, luar: number];

export const KENING = {
  biasa: [-66, -70] as Kening,
  kerut: [-48, -74] as Kening, // dahi berkerut (hujung dalam turun)
  risau: [-82, -60] as Kening, // hujung dalam naik
  naik: [-92, -90] as Kening, // terkejut
  gembira: [-80, -76] as Kening,
};

export type Mulut = 'senyum' | 'senyumBesar' | 'kekok' | 'muncung' | 'ombak' | 'o' | 'nipis';

export type Ekspresi = {
  kening: Kening;
  mata?: 'buka' | 'senyum' | 'besar';
  lihatX?: number; // -1 (kiri skrin) .. 1 (kanan skrin)
  lihatY?: number; // -1 (atas) .. 1 (bawah)
  kelip?: number; // 0 = buka, 1 = tutup
  mulut: Mulut;
  mulutSaiz?: number; // skala mulut
  peluh?: number; // 0..1 saiz titik peluh
  peluhTurun?: number; // px titik peluh menitis
  peluh2?: number; // titik peluh kedua (sebelah lagi)
  pipi?: number; // 0..1 merah pipi
  dahiKerut?: number; // 0..1 garis kerut antara kening
  condong?: number; // darjah, kepala senget
  pusing?: number; // -1..1 kepala pusing sedikit
  kepalaTurun?: number; // px (bahu terangkat / segan)
};

type Props = {
  x: number;
  y: number;
  skala: number;
  ekspresi: Ekspresi;
  /** Dilukis selepas badan, sebelum tudung (contoh: lengan atas) */
  belakang?: React.ReactNode;
  /** Dilukis paling depan (contoh: tangan, buku, phone) */
  depan?: React.ReactNode;
};

const G = warna.garisan;
const SW = 6; // tebal garisan

const TUDUNG_LUAR =
  'M 0 -255 C 175 -255 245 -130 240 30 C 236 150 262 240 330 330 Q 360 380 310 420 Q 160 500 0 510 Q -160 500 -310 420 Q -360 380 -330 330 C -262 240 -236 150 -240 30 C -245 -130 -175 -255 0 -255 Z';
const LUBANG_MUKA =
  'M -140 10 C -140 -115 -80 -168 0 -168 C 80 -168 140 -115 140 10 C 140 130 80 202 0 202 C -80 202 -140 130 -140 10 Z';

const Mata: React.FC<{cx: number; e: Ekspresi}> = ({cx, e}) => {
  const jenis = e.mata ?? 'buka';
  const lx = (e.lihatX ?? 0) * 11;
  const ly = (e.lihatY ?? 0) * 9;
  if (jenis === 'senyum') {
    return (
      <path
        d={`M ${cx - 24} 4 Q ${cx} -22 ${cx + 24} 4`}
        fill="none"
        stroke={warna.mata}
        strokeWidth={8}
        strokeLinecap="round"
      />
    );
  }
  const besar = jenis === 'besar';
  const rx = besar ? 29 : 25;
  const ry = (besar ? 35 : 30) * (1 - Math.min(1, e.kelip ?? 0));
  if (ry < 4) {
    return <path d={`M ${cx - 24} 0 Q ${cx} 8 ${cx + 24} 0`} fill="none" stroke={warna.mata} strokeWidth={7} strokeLinecap="round" />;
  }
  const pr = besar ? 12 : 15;
  return (
    <g>
      <ellipse cx={cx} cy={0} rx={rx} ry={ry} fill="#fff" stroke={G} strokeWidth={5} />
      <clipPath id={`mata-${cx}`}>
        <ellipse cx={cx} cy={0} rx={rx - 2} ry={ry - 2} />
      </clipPath>
      <g clipPath={`url(#mata-${cx})`}>
        <circle cx={cx + lx} cy={ly} r={pr} fill={warna.mata} />
        <circle cx={cx + lx + 5} cy={ly - 6} r={5} fill="#fff" />
      </g>
    </g>
  );
};

const KeningSatu: React.FC<{sisi: 1 | -1; k: Kening}> = ({sisi, k}) => {
  const [dalam, luar] = k;
  const xd = 26 * sisi;
  const xl = 90 * sisi;
  const mx = (xd + xl) / 2;
  const my = Math.min(dalam, luar) - 9;
  return (
    <path
      d={`M ${xd} ${dalam} Q ${mx} ${my} ${xl} ${luar}`}
      fill="none"
      stroke={warna.mata}
      strokeWidth={11}
      strokeLinecap="round"
    />
  );
};

const MulutSVG: React.FC<{m: Mulut; saiz: number}> = ({m, saiz}) => {
  const st = {fill: 'none', stroke: G, strokeWidth: 7, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const};
  let el: React.ReactNode;
  switch (m) {
    case 'senyum':
      el = <path d="M -42 -6 Q 0 30 42 -6" {...st} />;
      break;
    case 'senyumBesar':
      el = (
        <g>
          <path d="M -62 -12 Q 0 -4 62 -12 Q 56 64 0 68 Q -56 64 -62 -12 Z" fill="#7A2E3B" stroke={G} strokeWidth={6} strokeLinejoin="round" />
          <path d="M -54 -8 Q 0 -1 54 -8 L 50 8 Q 0 14 -50 8 Z" fill="#fff" />
          <ellipse cx={0} cy={48} rx={30} ry={14} fill="#F28B9B" />
        </g>
      );
      break;
    case 'kekok':
      el = (
        <g transform="rotate(-5)">
          <rect x={-56} y={-18} width={112} height={38} rx={16} fill="#fff" stroke={G} strokeWidth={6} />
          <line x1={-52} y1={1} x2={52} y2={1} stroke={G} strokeWidth={4} />
          {[-28, 0, 28].map((x) => (
            <line key={x} x1={x} y1={-16} x2={x} y2={18} stroke={G} strokeWidth={3.5} />
          ))}
        </g>
      );
      break;
    case 'muncung':
      el = <path d="M -32 12 Q 0 -12 32 12" {...st} />;
      break;
    case 'ombak':
      el = <path d="M -44 2 q 11 -12 22 0 t 22 0 t 22 0 t 22 0" {...st} />;
      break;
    case 'o':
      el = <ellipse cx={0} cy={4} rx={16} ry={20} fill="#7A2E3B" stroke={G} strokeWidth={6} />;
      break;
    case 'nipis':
      el = <path d="M -30 2 L 30 -2" {...st} />;
      break;
  }
  return <g transform={`scale(${saiz})`}>{el}</g>;
};

const TitikPeluh: React.FC<{x: number; y: number; s: number}> = ({x, y, s}) =>
  s <= 0.01 ? null : (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path
        d="M 0 -26 C 13 -8 18 4 18 12 A 18 18 0 0 1 -18 12 C -18 4 -13 -8 0 -26 Z"
        fill={warna.peluh}
        stroke={G}
        strokeWidth={4.5}
      />
      <ellipse cx={-6} cy={8} rx={4} ry={7} fill="#fff" opacity={0.85} />
    </g>
  );

export const Kepala: React.FC<{e: Ekspresi}> = ({e}) => {
  const frame = useCurrentFrame();
  const px = (e.pusing ?? 0) * 22;
  const pipi = e.pipi ?? 0.35;
  return (
    <g>
      {/* lapisan dalam tudung (anak tudung) */}
      <path d={LUBANG_MUKA} fill={warna.tudungBayang} />
      {/* muka */}
      <ellipse cx={px * 0.3} cy={14} rx={150} ry={195} fill={warna.kulit} />
      <ellipse cx={px * 0.3 + 70} cy={150} rx={60} ry={40} fill={warna.kulitBayang} opacity={0.25} />
      {/* tudung dengan lubang muka */}
      <path d={`${TUDUNG_LUAR} ${LUBANG_MUKA}`} fill={warna.tudung} fillRule="evenodd" stroke={G} strokeWidth={SW} strokeLinejoin="round" />
      {/* lipatan tudung */}
      <path d="M -150 250 Q 0 330 150 250" fill="none" stroke={warna.tudungBayang} strokeWidth={8} strokeLinecap="round" />
      <path d="M -250 360 Q -200 420 -120 450" fill="none" stroke={warna.tudungBayang} strokeWidth={7} strokeLinecap="round" />
      <path d="M 250 360 Q 200 420 120 450" fill="none" stroke={warna.tudungBayang} strokeWidth={7} strokeLinecap="round" />
      <path d="M -132 -40 C -130 -120 -70 -160 0 -160" fill="none" stroke="#fff" strokeOpacity={0.35} strokeWidth={10} strokeLinecap="round" />
      {/* kerongsang */}
      <circle cx={0} cy={222} r={13} fill="#F6D27A" stroke={G} strokeWidth={4} />

      {/* ciri muka (ikut arah pusing) */}
      <g transform={`translate(${px} 0)`}>
        {/* pipi */}
        <ellipse cx={-88} cy={70} rx={32} ry={18} fill={warna.pipi} opacity={pipi} />
        <ellipse cx={88} cy={70} rx={32} ry={18} fill={warna.pipi} opacity={pipi} />
        {/* kening */}
        <KeningSatu sisi={-1} k={e.kening} />
        <KeningSatu sisi={1} k={e.kening} />
        {/* kerut dahi */}
        {(e.dahiKerut ?? 0) > 0.05 && (
          <g opacity={e.dahiKerut} stroke={warna.kulitBayang} strokeWidth={6} strokeLinecap="round" fill="none">
            <path d="M -10 -96 Q -6 -80 -10 -64" />
            <path d="M 10 -96 Q 6 -80 10 -64" />
          </g>
        )}
        {/* mata */}
        <g transform="translate(0 -12)">
          <Mata cx={-58} e={e} />
          <Mata cx={58} e={e} />
        </g>
        {/* hidung */}
        <path d="M -4 36 Q 10 50 -6 60" fill="none" stroke={warna.kulitBayang} strokeWidth={6} strokeLinecap="round" />
        {/* mulut */}
        <g transform="translate(0 112)">
          <MulutSVG m={e.mulut} saiz={e.mulutSaiz ?? 1} />
        </g>
      </g>
      {/* peluh */}
      <TitikPeluh x={102 + px} y={-112 + (e.peluhTurun ?? 0)} s={e.peluh ?? 0} />
      <TitikPeluh x={-108 + px} y={-90 + wave(frame, 0.5) * 2} s={(e.peluh2 ?? 0) * 0.8} />
    </g>
  );
};

export const Teacher: React.FC<Props> = ({x, y, skala, ekspresi, belakang, depan}) => {
  const frame = useCurrentFrame();
  // Gerakan bernafas halus (~0.35 Hz)
  const nafas = wave(frame, 0.35);
  const badanY = nafas * 3;
  const kepalaY = nafas * 5 + (ekspresi.kepalaTurun ?? 0);
  const condong = ekspresi.condong ?? 0;

  return (
    <g transform={`translate(${x} ${y}) scale(${skala})`}>
      <g transform={`translate(0 ${badanY})`}>
        {/* badan baju kurung */}
        <g transform={`translate(0 400) scale(${1 + nafas * 0.006} ${1 + nafas * 0.01}) translate(0 -400)`}>
          <path
            d="M -330 420 Q -320 300 -200 270 L 200 270 Q 320 300 330 420 L 370 1400 L -370 1400 Z"
            fill={warna.bajuKurung}
            stroke={G}
            strokeWidth={SW}
            strokeLinejoin="round"
          />
          <path d="M -240 520 L -255 1400" stroke={warna.bajuKurungBayang} strokeWidth={8} fill="none" />
          <path d="M 240 520 L 255 1400" stroke={warna.bajuKurungBayang} strokeWidth={8} fill="none" />
          {/* corak bunga kecil */}
          {[
            [-160, 620], [60, 700], [180, 590], [-60, 820], [150, 900], [-200, 960], [10, 1040],
          ].map(([cx, cy], i) => (
            <g key={i} transform={`translate(${cx} ${cy})`} opacity={0.55}>
              {[0, 72, 144, 216, 288].map((a) => (
                <circle key={a} cx={Math.cos((a * Math.PI) / 180) * 9} cy={Math.sin((a * Math.PI) / 180) * 9} r={6} fill="#fff" />
              ))}
              <circle r={4} fill="#F6D27A" />
            </g>
          ))}
        </g>
        {belakang}
      </g>
      <g transform={`translate(0 ${kepalaY}) rotate(${condong} 0 260)`}>
        <Kepala e={ekspresi} />
      </g>
      <g transform={`translate(0 ${badanY})`}>{depan}</g>
    </g>
  );
};

/* ---------------- Tangan & lengan ---------------- */

export type Pose = 'buka' | 'genggam' | 'tunjuk' | 'jempol' | 'pegang';

export const Tangan: React.FC<{
  x: number;
  y: number;
  sudut?: number;
  pose?: Pose;
  skala?: number;
  warnaKulit?: string;
  cermin?: boolean;
}> = ({x, y, sudut = 0, pose = 'buka', skala = 1, warnaKulit = warna.kulit, cermin = false}) => {
  const st = {fill: warnaKulit, stroke: G, strokeWidth: 5, strokeLinejoin: 'round' as const};
  const jari = (jx: number, panjang: number) => (
    <rect key={jx} x={jx - 8} y={-62 - panjang} width={16} height={panjang + 14} rx={8} {...st} />
  );
  return (
    <g transform={`translate(${x} ${y}) rotate(${sudut}) scale(${cermin ? -skala : skala} ${skala})`}>
      {pose === 'buka' && [-24, -8, 8, 24].map((jx, i) => jari(jx, [34, 42, 40, 30][i]))}
      {pose === 'tunjuk' && jari(-20, 52)}
      {pose === 'pegang' && [-24, -8, 8, 24].map((jx, i) => jari(jx, [14, 18, 17, 12][i]))}
      {/* tapak tangan */}
      <rect x={-36} y={-72} width={72} height={78} rx={28} {...st} />
      {(pose === 'genggam' || pose === 'tunjuk' || pose === 'jempol') && (
        <g stroke={G} strokeWidth={4} strokeLinecap="round">
          <line x1={-30} y1={-48} x2={22} y2={-48} />
          <line x1={-30} y1={-28} x2={22} y2={-28} />
        </g>
      )}
      {/* ibu jari */}
      {pose === 'jempol' ? (
        <rect x={-14} y={-130} width={26} height={70} rx={13} {...st} />
      ) : (
        <rect x={-62} y={-44} width={24} height={52} rx={12} transform="rotate(-35 -50 -20)" {...st} />
      )}
    </g>
  );
};

type Titik = [number, number];

/** Lengan baju kurung dari bahu -> siku -> pergelangan */
export const Lengan: React.FC<{bahu: Titik; siku: Titik; tangan: Titik; warnaBaju?: string}> = ({
  bahu,
  siku,
  tangan,
  warnaBaju = warna.bajuKurung,
}) => {
  // berhenti sedikit sebelum tangan supaya pergelangan nampak
  const dx = tangan[0] - siku[0];
  const dy = tangan[1] - siku[1];
  const len = Math.hypot(dx, dy) || 1;
  const hujung: Titik = [tangan[0] - (dx / len) * 22, tangan[1] - (dy / len) * 22];
  const d = `M ${bahu[0]} ${bahu[1]} L ${siku[0]} ${siku[1]} L ${hujung[0]} ${hujung[1]}`;
  return (
    <g fill="none" strokeLinecap="round" strokeLinejoin="round">
      <path d={d} stroke={G} strokeWidth={94} />
      <path d={d} stroke={warnaBaju} strokeWidth={82} />
    </g>
  );
};
