import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {babak, font, warna} from '../config';
import {fontFamily} from '../fonts';
import {Babak, kelip, lerp} from '../components/Babak';
import {Caption} from '../components/Caption';
import {Latar} from '../components/Latar';
import {Kilau, PhoneKecil} from '../components/Props';
import {KENING, Lengan, Tangan, Teacher} from '../components/Teacher';
import {wave} from '../timing';

const TX = 470;
const TY = 1090;
const TS = 1.1;

/** Logo teks kecil "Yuran.my" di bahagian atas */
const LogoTeks: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame, fps, config: {damping: 14}});
  return (
    <div style={{position: 'absolute', top: 150, left: 60, width: 870, display: 'flex', justifyContent: 'center'}}>
      <div
        style={{
          fontFamily,
          fontWeight: 800,
          fontSize: font.saizLogo,
          color: warna.biruUtama,
          background: warna.putih,
          padding: '8px 34px',
          borderRadius: 999,
          opacity: p,
          transform: `translateY(${(1 - p) * -30}px)`,
          letterSpacing: -0.5,
        }}
      >
        {babak.b5.logo.replace('.my', '')}
        <span style={{color: warna.biruAksen}}>.my</span>
      </div>
    </div>
  );
};

/** Babak 5 (13–15s): cikgu senyum lega, tunjuk skrin phone ke penonton + CTA. */
export const Babak5: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const sua = spring({frame: frame - 2, fps, config: {damping: 11, stiffness: 140}});
  const phSkala = 0.55 + 0.45 * sua;
  const phX = 770 - (1 - sua) * 120;
  const phY = 1300 + (1 - sua) * 120 + wave(frame, 1.2) * 5;

  // tangan kanan (pegang phone) dalam koordinat tempatan cikgu
  const tanganKanan: [number, number] = [(phX + 40 - TX) / TS, (phY + 200 * phSkala - TY) / TS];
  const jempol = spring({frame: frame - 8, fps, config: {damping: 10}});
  const lega = frame < 20;

  return (
    <Babak
      overlay={
        <>
          <LogoTeks />
          <Caption teks={babak.b5.teks} delay={3} top={250} saiz={font.saizBesar} gaya="biru" />
        </>
      }
    >
      <Latar id="b5" skala={1.15} kabur={4} />
      <Teacher
        x={TX}
        y={TY}
        skala={TS}
        ekspresi={{
          kening: KENING.gembira,
          mata: lega ? 'senyum' : 'buka',
          lihatX: 0,
          lihatY: 0,
          kelip: lega ? 0 : kelip(frame, 20),
          mulut: 'senyumBesar',
          mulutSaiz: 0.9 + 0.1 * Math.min(1, frame / 8),
          pipi: 0.75,
          condong: 4 + wave(frame, 0.8) * 1.5,
        }}
        belakang={
          <>
            <Lengan bahu={[-235, 340]} siku={[-360, 640]} tangan={[-262, 300 + (1 - jempol) * 200]} />
            <Lengan bahu={[235, 340]} siku={[370, 660]} tangan={tanganKanan} />
          </>
        }
        depan={
          <g>
            <Tangan x={-262} y={300 + (1 - jempol) * 200} sudut={-6} pose="jempol" cermin />
            {/* hembus nafas lega "fuh" */}
            {frame < 22 && (
              <g
                opacity={lerp(frame, [0, 4, 16, 22], [0, 1, 1, 0])}
                stroke="#9FB4D8"
                strokeWidth={7}
                strokeLinecap="round"
                fill="none"
                transform={`translate(${-120 - frame * 2} 130)`}
              >
                <path d="M 0 0 q -20 -8 -40 0" />
                <path d="M 6 22 q -26 -8 -52 2" />
                <path d="M 0 44 q -20 -6 -40 2" />
              </g>
            )}
          </g>
        }
      />
      {/* phone disua ke arah penonton */}
      <g transform={`translate(${phX} ${phY}) rotate(${-8 + (1 - sua) * 10}) scale(${phSkala * 1.45})`}>
        <PhoneKecil skrin="tick" />
      </g>
      <Tangan x={phX + 40} y={phY + 200 * phSkala} sudut={-14} pose="pegang" skala={1.15} />
      {[
        [640, 1010, 6],
        [930, 1120, 10],
        [905, 1520, 14],
        [610, 1560, 18],
      ].map(([x, y, d], i) => {
        const k = spring({frame: frame - d, fps, config: {damping: 8}});
        return <Kilau key={i} x={x} y={y} s={k * (0.8 + 0.2 * wave(frame, 2, i))} />;
      })}
    </Babak>
  );
};
