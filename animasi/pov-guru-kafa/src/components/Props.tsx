import React from 'react';
import {warna} from '../config';
import {fontFamily} from '../fonts';
import {Tangan} from './Teacher';

const G = warna.garisan;

/** Bilik guru sekolah agama: dinding, tingkap, rak fail, jam. Saiz penuh 1080x1920. */
export const BilikGuru: React.FC = () => (
  <g>
    <rect x={0} y={0} width={1080} height={1920} fill={warna.dinding} />
    <rect x={0} y={1250} width={1080} height={420} fill={warna.dindingBawah} />
    <rect x={0} y={1244} width={1080} height={14} fill="#E8D2B4" />
    <rect x={0} y={1670} width={1080} height={250} fill={warna.lantai} />

    {/* tingkap */}
    <g>
      <rect x={70} y={330} width={460} height={600} rx={14} fill={warna.bingkaiTingkap} stroke={G} strokeWidth={6} />
      <rect x={96} y={356} width={408} height={548} rx={6} fill={warna.langit} />
      <circle cx={420} cy={450} r={46} fill="#FFF3B0" opacity={0.9} />
      <ellipse cx={200} cy={470} rx={70} ry={26} fill="#fff" opacity={0.9} />
      <ellipse cx={250} cy={455} rx={50} ry={22} fill="#fff" opacity={0.9} />
      {/* kubah masjid kecil di kejauhan */}
      <rect x={330} y={760} width={120} height={144} fill="#F2F7FB" />
      <path d="M 330 760 Q 390 660 450 760 Z" fill="#9CC9F2" />
      <rect x={300} y={690} width={16} height={214} fill="#F2F7FB" />
      <path d="M 296 690 L 308 650 L 320 690 Z" fill="#9CC9F2" />
      <circle cx={170} cy={820} r={90} fill={warna.pokok} />
      <circle cx={250} cy={860} r={70} fill="#86C78C" />
      <rect x={96} y={872} width={408} height={32} fill="#86C78C" />
      <line x1={300} y1={356} x2={300} y2={904} stroke={warna.bingkaiTingkap} strokeWidth={16} />
      <line x1={96} y1={630} x2={504} y2={630} stroke={warna.bingkaiTingkap} strokeWidth={16} />
      <rect x={56} y={920} width={488} height={26} rx={8} fill={warna.bingkaiTingkap} stroke={G} strokeWidth={5} />
    </g>

    {/* jam dinding */}
    <g transform="translate(830 250)">
      <circle r={62} fill="#fff" stroke={G} strokeWidth={6} />
      <line x1={0} y1={0} x2={0} y2={-38} stroke={G} strokeWidth={6} strokeLinecap="round" />
      <line x1={0} y1={0} x2={28} y2={10} stroke={G} strokeWidth={6} strokeLinecap="round" />
      <circle r={6} fill={G} />
    </g>

    {/* rak fail */}
    <g>
      <rect x={620} y={420} width={420} height={840} rx={10} fill={warna.rak} stroke={G} strokeWidth={6} />
      <rect x={640} y={440} width={380} height={800} fill={warna.rakBayang} />
      {[0, 1, 2].map((r) => {
        const y0 = 450 + r * 265;
        return (
          <g key={r}>
            {Array.from({length: 7}).map((_, i) => {
              const h = 200 - ((i * 37 + r * 13) % 40);
              return (
                <g key={i}>
                  <rect
                    x={652 + i * 52}
                    y={y0 + 240 - h}
                    width={46}
                    height={h}
                    rx={5}
                    fill={warna.fail[(i + r * 2) % warna.fail.length]}
                    stroke={G}
                    strokeWidth={4}
                  />
                  <rect x={660 + i * 52} y={y0 + 250 - h} width={30} height={40} rx={3} fill="#fff" opacity={0.85} />
                </g>
              );
            })}
            <rect x={630} y={y0 + 240} width={400} height={20} fill={warna.rak} stroke={G} strokeWidth={4} />
          </g>
        );
      })}
    </g>
  </g>
);

/** Meja di depan watak */
export const Meja: React.FC<{y: number}> = ({y}) => (
  <g>
    <rect x={-20} y={y} width={1120} height={60} rx={12} fill={warna.mejaAtas} stroke={G} strokeWidth={6} />
    <rect x={0} y={y + 56} width={1080} height={1920 - y} fill={warna.meja} stroke={G} strokeWidth={6} />
    <rect x={120} y={y + 130} width={360} height={150} rx={12} fill="none" stroke="#9E6C42" strokeWidth={6} />
    <rect x={260} y={y + 195} width={80} height={16} rx={8} fill="#9E6C42" />
  </g>
);

/** Buku rekod (tertutup). (0,0) = tengah buku */
export const BukuRekod: React.FC<{lebar?: number; tinggi?: number}> = ({lebar = 330, tinggi = 410}) => {
  const x = -lebar / 2;
  const y = -tinggi / 2;
  return (
    <g>
      <rect x={x + 10} y={y + 10} width={lebar} height={tinggi} rx={14} fill={warna.kertas} stroke={G} strokeWidth={6} />
      <rect x={x} y={y} width={lebar} height={tinggi} rx={14} fill={warna.kulitBuku} stroke={G} strokeWidth={6} />
      <rect x={x} y={y} width={44} height={tinggi} rx={12} fill={warna.kulitBukuBayang} stroke={G} strokeWidth={6} />
      <rect x={x + 76} y={y + 60} width={lebar - 110} height={110} rx={10} fill="#FFF7E6" stroke={G} strokeWidth={4} />
      <text
        x={x + 76 + (lebar - 110) / 2}
        y={y + 106}
        textAnchor="middle"
        fontFamily={fontFamily}
        fontWeight={800}
        fontSize={30}
        fill={warna.kulitBuku}
      >
        REKOD
      </text>
      <text
        x={x + 76 + (lebar - 110) / 2}
        y={y + 146}
        textAnchor="middle"
        fontFamily={fontFamily}
        fontWeight={800}
        fontSize={30}
        fill={warna.kulitBuku}
      >
        YURAN
      </text>
    </g>
  );
};

/** Baris "tulisan tangan" untuk muka surat buku */
export const IsiMukaSurat: React.FC<{x: number; y: number; w: number; h: number; berisi: boolean; seed?: number}> = ({
  x,
  y,
  w,
  h,
  berisi,
  seed = 1,
}) => {
  const baris = Math.floor((h - 60) / 34);
  return (
    <g>
      <line x1={x + 60} y1={y + 20} x2={x + 60} y2={y + h - 16} stroke="#F4A3A3" strokeWidth={3} />
      {Array.from({length: baris}).map((_, i) => {
        const ly = y + 56 + i * 34;
        const pjg = 80 + ((i * 53 + seed * 37) % 120);
        return (
          <g key={i}>
            <line x1={x + 16} y1={ly} x2={x + w - 16} y2={ly} stroke={warna.garisKertas} strokeWidth={2.5} />
            {berisi && (
              <>
                <path
                  d={`M ${x + 72} ${ly - 8} q 10 -10 20 0 t 20 0 t 20 0 t 20 0 l ${pjg - 80} 0`}
                  fill="none"
                  stroke={warna.tulisan}
                  strokeWidth={4}
                  strokeLinecap="round"
                />
                <path
                  d={`M ${x + w - 58} ${ly - 12} l 8 8 l 16 -16`}
                  fill="none"
                  stroke={warna.dahBayar}
                  strokeWidth={5}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </>
            )}
          </g>
        );
      })}
    </g>
  );
};

/** Parent: bahu + lengan masuk dari tepi kiri frame */
export const Parent: React.FC<{tanganX: number; tanganY: number; sudut: number; pose?: 'buka' | 'tunjuk'}> = ({
  tanganX,
  tanganY,
  sudut,
  pose = 'buka',
}) => {
  const siku: [number, number] = [70, tanganY + 170];
  const d = `M -80 ${tanganY + 260} L ${siku[0]} ${siku[1]} L ${tanganX - 20} ${tanganY + 30}`;
  return (
    <g>
      {/* bahu & belakang (blok besar di bucu kiri bawah) */}
      <path
        d="M -120 1300 Q 60 1270 170 1420 Q 240 1530 250 1920 L -120 1920 Z"
        fill={warna.bajuParent}
        stroke={G}
        strokeWidth={6}
      />
      <path d="M 40 1330 Q 120 1440 140 1600" fill="none" stroke={warna.bajuParentBayang} strokeWidth={10} strokeLinecap="round" />
      {/* lengan */}
      <Tangan x={tanganX} y={tanganY} sudut={sudut} pose={pose} skala={1.25} warnaKulit={warna.kulitParent} />
      <g fill="none" strokeLinecap="round" strokeLinejoin="round">
        <path d={d} stroke={G} strokeWidth={104} />
        <path d={d} stroke={warna.bajuParent} strokeWidth={92} />
      </g>
    </g>
  );
};

/** Tanda soal kecil atas kepala */
export const TandaSoal: React.FC<{x: number; y: number; skala: number; sudut: number}> = ({x, y, skala, sudut}) =>
  skala <= 0.01 ? null : (
    <g transform={`translate(${x} ${y}) rotate(${sudut}) scale(${skala})`}>
      <circle r={62} fill="#fff" stroke={warna.biruUtama} strokeWidth={8} />
      <path d="M -40 70 L -14 52 L -40 46 Z" fill="#fff" stroke={warna.biruUtama} strokeWidth={8} strokeLinejoin="round" />
      <circle r={56} fill="#fff" />
      <text y={30} textAnchor="middle" fontFamily={fontFamily} fontWeight={800} fontSize={92} fill={warna.biruAksen}>
        ?
      </text>
    </g>
  );

/** Kilauan kecil */
export const Kilau: React.FC<{x: number; y: number; s: number; warnaK?: string}> = ({x, y, s, warnaK = '#FFD45E'}) =>
  s <= 0.01 ? null : (
    <path
      transform={`translate(${x} ${y}) scale(${s})`}
      d="M 0 -30 Q 5 -5 30 0 Q 5 5 0 30 Q -5 5 -30 0 Q -5 -5 0 -30 Z"
      fill={warnaK}
      stroke={G}
      strokeWidth={4}
      strokeLinejoin="round"
    />
  );

/** Phone kecil (dalam tangan). (0,0) = tengah phone */
export const PhoneKecil: React.FC<{w?: number; h?: number; skrin?: 'senarai' | 'tick'}> = ({w = 170, h = 330, skrin = 'senarai'}) => {
  const x = -w / 2;
  const y = -h / 2;
  const sx = x + 12;
  const sy = y + 30;
  const sw = w - 24;
  const sh = h - 54;
  return (
    <g>
      <rect x={x} y={y} width={w} height={h} rx={28} fill={warna.phoneBingkai} stroke={G} strokeWidth={6} />
      <rect x={sx} y={sy} width={sw} height={sh} rx={14} fill={warna.latarApp} />
      <rect x={sx} y={sy} width={sw} height={sh * 0.16} rx={14} fill={warna.biruUtama} />
      <rect x={-18} y={y + 12} width={36} height={8} rx={4} fill="#555" />
      {skrin === 'senarai' &&
        [0, 1, 2, 3, 4].map((i) => {
          const ry = sy + sh * 0.22 + i * (sh * 0.15);
          const ok = i !== 2 && i !== 4;
          return (
            <g key={i}>
              <rect x={sx + 8} y={ry} width={sw - 16} height={sh * 0.12} rx={8} fill="#fff" />
              <rect x={sx + 16} y={ry + sh * 0.045} width={sw * 0.35} height={6} rx={3} fill="#9AA3B8" />
              <rect
                x={sx + sw * 0.56}
                y={ry + sh * 0.03}
                width={sw * 0.34}
                height={sh * 0.06}
                rx={6}
                fill={ok ? warna.dahBayar : warna.belumBayar}
              />
            </g>
          );
        })}
      {skrin === 'tick' && (
        <g transform={`translate(0 ${sy + sh * 0.55})`}>
          <circle r={sw * 0.32} fill={warna.dahBayar} stroke={G} strokeWidth={5} />
          <path
            d={`M ${-sw * 0.14} 0 L ${-sw * 0.03} ${sw * 0.11} L ${sw * 0.16} ${-sw * 0.1}`}
            fill="none"
            stroke="#fff"
            strokeWidth={sw * 0.07}
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          {[0, 1, 2].map((i) => (
            <rect key={i} x={-sw * 0.36} y={sw * 0.42 + i * 22} width={sw * (0.72 - i * 0.16)} height={10} rx={5} fill="#C8D0E0" />
          ))}
        </g>
      )}
    </g>
  );
};
