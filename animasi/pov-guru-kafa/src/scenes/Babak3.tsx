import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {babak, warna} from '../config';
import {Babak, kelip, lerp} from '../components/Babak';
import {Caption} from '../components/Caption';
import {Latar} from '../components/Latar';
import {Parent} from '../components/Props';
import {Ekspresi, KENING, Kening, Lengan, Mulut, Pose, Tangan, Teacher} from '../components/Teacher';
import {wave} from '../timing';

type T = [number, number];
const campur = (a: Kening, b: Kening, t: number): Kening => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];

/**
 * Babak 3 (5–9s): senyum kekok, pandang ke arah parent, peluh di dahi.
 * Ekspresi & tangan bergerak dalam 4 "beat":
 *   A  0–40   lambai kecil "hehe" dekat pipi, mata ke parent, peluh muncul & menitis
 *   B  40–68  mata pandang depan, angkat jari telunjuk — "nak tanya..." (mulut terbuka sikit)
 *   C  68–80  tak jadi: tangan turun, mulut berombak, mata lari ke bawah
 *   D  80–120 jari telunjuk berlaga (gelisah), bahu terangkat, pipi merah, senyum kekok semula
 */
export const Babak3: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const f = frame;

  // ---------- Ekspresi ----------
  let mulut: Mulut = 'kekok';
  if (f >= 44 && f < 50) mulut = 'nipis';
  if (f >= 50 && f < 66) mulut = 'o';
  if (f >= 66 && f < 82) mulut = 'ombak';

  const kening: Kening =
    f < 40
      ? campur(KENING.risau, KENING.naik, Math.max(0, wave(f, 1.5)) * 0.25) // kening terangkat-angkat
      : f < 66
        ? campur(KENING.risau, KENING.naik, lerp(f, [40, 50], [0, 0.8]))
        : campur(KENING.naik, KENING.risau, lerp(f, [66, 74], [0, 1]));

  const lihatX = lerp(f, [0, 38, 44, 64, 70, 80, 84], [-1, -1, 0.15, 0.15, -0.5, -0.5, -1]);
  const lihatY = lerp(f, [0, 64, 70, 80, 84], [0.1, -0.1, 0.6, 0.6, 0.15]);

  const peluh1 = spring({frame: f - 10, fps, config: {damping: 10, stiffness: 180}});
  const peluh2 = spring({frame: f - 78, fps, config: {damping: 10, stiffness: 180}});
  const segan = lerp(f, [76, 90], [0, 1]);

  const ekspresi: Ekspresi = {
    kening,
    mata: 'buka',
    lihatX,
    lihatY,
    kelip: f > 84 ? kelip(f, 10, 34) : kelip(f, 50, 80),
    mulut,
    mulutSaiz: mulut === 'kekok' ? 1 + 0.06 * wave(f, 3) : 1,
    peluh: peluh1,
    peluhTurun: lerp(f, [14, 70], [0, 46], undefined),
    peluh2,
    pipi: 0.45 + 0.5 * segan,
    condong: lerp(f, [0, 40, 50, 66, 80, 120], [-6, -4, 3, 3, -5, -7]) + wave(f, 4) * segan * 1.2,
    pusing: lerp(f, [0, 40, 48, 66, 74], [-0.5, -0.5, 0.1, 0.1, -0.5]),
    kepalaTurun: 16 * segan, // bahu terangkat, kepala "tenggelam"
  };

  // ---------- Tangan kanan skrin ----------
  // keyframe: bawah -> pipi (lambai) -> jari telunjuk -> turun ke dada (gelisah)
  const kx = lerp(f, [0, 6, 40, 48, 66, 78], [330, 225, 225, 232, 232, 124]);
  const ky = lerp(f, [0, 6, 40, 48, 66, 78], [920, 150, 150, -10, -10, 455]);
  let kSudut = 10 + wave(f, 3) * 16; // lambai "hehe"
  let kPose: Pose = 'buka';
  if (f >= 42) {
    kSudut = lerp(f, [42, 48], [10, -6]) + wave(f, 2.5) * 3;
    kPose = 'tunjuk';
  }
  if (f >= 70) kSudut = lerp(f, [70, 78], [-6, -90]);
  const gelisah = f >= 80 ? Math.max(0, wave(f, 4)) * 10 : 0; // jari berlaga
  const kanan: T = [kx + gelisah, ky];

  // ---------- Tangan kiri skrin ----------
  const lx = lerp(f, [0, 70, 80], [-330, -330, -124]);
  const ly = lerp(f, [0, 70, 80], [940, 940, 455]);
  const kiri: T = [lx - gelisah, ly];
  const lSudut = lerp(f, [70, 80], [0, 90]);

  const lenganKananDepan = f < 72; // semasa tangan diangkat, lengan di depan tudung
  const lenganKanan = <Lengan bahu={[235, 340]} siku={[345, 610]} tangan={kanan} />;

  // ---------- Parent ----------
  const pY = 1330 + wave(f, 1.6) * 16;
  const pSudut = 38 + wave(f, 1.6, 1) * 10;

  // garis "gelisah" dekat kepala
  const garis = lerp(f, [84, 92], [0, 1]);

  return (
    <Babak overlay={<Caption teks={babak.b3.teks} delay={2} />}>
      <Latar id="b3" skala={1.2} kabur={4} pusatX={640} pusatY={760} />
      <Teacher
        x={590}
        y={1010}
        skala={1.3}
        ekspresi={ekspresi}
        belakang={
          <>
            <Lengan bahu={[-235, 340]} siku={[-345, 640]} tangan={kiri} />
            {!lenganKananDepan && lenganKanan}
          </>
        }
        depan={
          <g>
            {lenganKananDepan && lenganKanan}
            <Tangan x={kiri[0]} y={kiri[1]} sudut={lSudut} pose={f >= 74 ? 'tunjuk' : 'buka'} cermin />
            <Tangan x={kanan[0]} y={kanan[1]} sudut={kSudut} pose={kPose} />
            {garis > 0 && (
              <g
                stroke={warna.garisan}
                strokeWidth={8}
                strokeLinecap="round"
                fill="none"
                opacity={garis}
                transform={`translate(-262 -250) scale(${0.7 + 0.3 * garis})`}
              >
                <path d="M 0 0 q 10 -14 0 -28 q -10 -14 0 -28" />
                <path d="M -44 22 q 12 -10 6 -26 q -6 -16 6 -26" />
                <path d="M 44 18 q 8 -12 2 -26 q -6 -14 4 -24" />
              </g>
            )}
          </g>
        }
      />
      <Parent tanganX={300} tanganY={pY} sudut={pSudut} />
    </Babak>
  );
};
