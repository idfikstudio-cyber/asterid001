import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {babak} from '../config';
import {Babak, kelip, lerp} from '../components/Babak';
import {Caption} from '../components/Caption';
import {Latar} from '../components/Latar';
import {BukuRekod} from '../components/Props';
import {KENING, Kening, Lengan, Tangan, Teacher} from '../components/Teacher';
import {wave} from '../timing';

/** Babak 1 (0–2s): close-up cikgu pegang buku rekod, dahi berkerut. */
export const Babak1: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  // Hook: buku diangkat ke depan dalam 0.4s pertama
  const angkat = spring({frame, fps, config: {damping: 13, stiffness: 160}});
  const bukuY = 560 + (1 - angkat) * 140 + wave(frame, 1.2) * 4;
  const bukuSudut = -4 + wave(frame, 0.9) * 2;

  const kerut = lerp(frame, [3, 14], [0, 1]);
  const kening: Kening = [
    KENING.biasa[0] + (KENING.kerut[0] - KENING.biasa[0]) * kerut,
    KENING.biasa[1] + (KENING.kerut[1] - KENING.biasa[1]) * kerut,
  ];
  // sekali-sekala kening berkedut (lebih kerut) — nampak sedang berfikir
  const kedut = lerp(frame, [34, 38, 44], [0, 6, 0]);

  return (
    <Babak zoomMula={1.2} tempohZoom={0.4} overlay={<Caption teks={babak.b1.teks} delay={2} />}>
      <Latar id="b1" skala={1.3} kabur={4} pusatY={760} />
      <Teacher
        x={520}
        y={980}
        skala={1.4}
        ekspresi={{
          kening: [kening[0] + kedut, kening[1]],
          dahiKerut: kerut,
          mata: 'buka',
          lihatX: lerp(frame, [0, 20, 40, 60], [0, -0.15, 0.2, 0]),
          lihatY: 0.8,
          kelip: kelip(frame, 30),
          mulut: frame < 12 ? 'nipis' : 'muncung',
          condong: lerp(frame, [0, 30, 60], [-2, 3, 1]),
          pipi: 0.25,
        }}
        belakang={
          <>
            <Lengan bahu={[-245, 360]} siku={[-340, 720]} tangan={[-190, bukuY + 70]} />
            <Lengan bahu={[245, 360]} siku={[340, 720]} tangan={[190, bukuY + 70]} />
          </>
        }
        depan={
          <g>
            <g transform={`translate(0 ${bukuY}) rotate(${bukuSudut})`}>
              <BukuRekod />
            </g>
            <Tangan x={-176} y={bukuY + 60} sudut={12} pose="pegang" cermin />
            <Tangan x={176} y={bukuY + 60} sudut={-12} pose="pegang" />
          </g>
        }
      />
    </Babak>
  );
};
