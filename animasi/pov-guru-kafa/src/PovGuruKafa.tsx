import React from 'react';
import {AbsoluteFill, getStaticFiles, Html5Audio, interpolate, Sequence, staticFile, useVideoConfig} from 'remotion';
import {babak, muzik, warna} from './config';
import {s} from './timing';
import {Babak1} from './scenes/Babak1';
import {Babak2} from './scenes/Babak2';
import {Babak3} from './scenes/Babak3';
import {Babak4} from './scenes/Babak4';
import {Babak5} from './scenes/Babak5';

const SENARAI = [
  {id: 'b1', C: Babak1, ...babak.b1},
  {id: 'b2', C: Babak2, ...babak.b2},
  {id: 'b3', C: Babak3, ...babak.b3},
  {id: 'b4', C: Babak4, ...babak.b4},
  {id: 'b5', C: Babak5, ...babak.b5},
];

/** Slot muzik: public/music.mp3 (pilihan). Jika tiada, video tanpa audio. */
const Muzik: React.FC = () => {
  const {durationInFrames} = useVideoConfig();
  const ada = getStaticFiles().some((f) => f.name === muzik.fail);
  if (!ada) return null;
  const fade = s(muzik.fadeKeluarSaat);
  return (
    <Html5Audio
      src={staticFile(muzik.fail)}
      volume={(f) =>
        interpolate(f, [0, 6, durationInFrames - fade, durationInFrames], [0, muzik.kekuatan, muzik.kekuatan, 0], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      }
    />
  );
};

export const PovGuruKafa: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: warna.dinding}}>
    {SENARAI.map(({id, C, mula, tamat}) => (
      <Sequence key={id} name={`Babak ${id.slice(1)}`} from={s(mula)} durationInFrames={s(tamat) - s(mula)}>
        <C />
      </Sequence>
    ))}
    <Muzik />
  </AbsoluteFill>
);
