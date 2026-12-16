import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {babak, tempohPeralihan} from '../config';
import {Babak, kelip, lerp} from '../components/Babak';
import {Caption} from '../components/Caption';
import {Dashboard, PHONE} from '../components/Dashboard';
import {Latar} from '../components/Latar';
import {PhoneKecil} from '../components/Props';
import {KENING, Lengan, Tangan, Teacher} from '../components/Teacher';
import {s} from '../timing';

// Kedudukan cikgu & phone kecil
const TX = 520;
const TY = 1000;
const TS = 1.15;
const PW = 170;
const PH = 330;

/** Babak 4 (9–13s): ambil phone, zoom ke skrin, satu baris bertukar hijau. */
export const Babak4: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const fZoom = s(babak.b4.zoomKePhone);
  const fZoomTamat = fZoom + s(tempohPeralihan);

  // phone naik dari bawah
  const naik = spring({frame, fps, config: {damping: 14, stiffness: 150}});
  const phoneX = 95;
  const phoneY = 470 + (1 - naik) * 650;

  // zoom: phone kecil -> memenuhi kedudukan phone besar
  const z = interpolate(frame, [fZoom, fZoomTamat], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });
  const pusatPhone = {x: TX + phoneX * TS, y: TY + phoneY * TS};
  const sasaran = {x: PHONE.kiri + PHONE.lebar / 2, y: PHONE.atas + PHONE.tinggi / 2};
  const skalaAkhir = PHONE.tinggi / (PH * TS);
  const sk = 1 + (skalaAkhir - 1) * z;
  const px = pusatPhone.x + (sasaran.x - pusatPhone.x) * z;
  const py = pusatPhone.y + (sasaran.y - pusatPhone.y) * z;
  const kameraTransform = `translate(${px} ${py}) scale(${sk}) translate(${-pusatPhone.x} ${-pusatPhone.y})`;
  const dashOpacity = interpolate(frame, [fZoom + 3, fZoomTamat], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const ideaPop = lerp(frame, [0, 8], [0, 1]);

  return (
    <AbsoluteFill>
      {frame < fZoomTamat + 2 && (
        <Babak>
          <g transform={kameraTransform}>
            <Latar id="b4" skala={1.12} kabur={3} />
            <Teacher
              x={TX}
              y={TY}
              skala={TS}
              ekspresi={{
                kening: frame < 10 ? KENING.naik : KENING.gembira,
                mata: frame < 10 ? 'besar' : 'buka',
                lihatX: 0.1,
                lihatY: lerp(frame, [6, 14], [0, 0.85]),
                kelip: kelip(frame, 40),
                mulut: frame < 10 ? 'o' : 'senyum',
                mulutSaiz: 0.8 + 0.2 * ideaPop,
                condong: 3,
                pipi: 0.4,
              }}
              belakang={
                <>
                  <Lengan bahu={[-235, 340]} siku={[-345, 640]} tangan={[-300, 940]} />
                  <Lengan bahu={[235, 340]} siku={[340, 660]} tangan={[phoneX + 90, phoneY + 120]} />
                </>
              }
              depan={
                <g>
                  <g transform={`translate(${phoneX} ${phoneY}) rotate(-4)`}>
                    <PhoneKecil w={PW} h={PH} />
                  </g>
                  <Tangan x={phoneX + 78} y={phoneY + 110} sudut={-25} pose="pegang" />
                </g>
              }
            />
          </g>
        </Babak>
      )}
      {frame >= fZoom + 3 && (
        <AbsoluteFill style={{opacity: dashOpacity, background: `rgba(244,247,252,${dashOpacity})`}}>
          <AbsoluteFill style={{background: 'linear-gradient(180deg, #E8F3FB 0%, #F6EEFB 100%)'}} />
          <Dashboard fMasuk={fZoomTamat - 4} fTukar={s(babak.b4.tukarHijau)} />
        </AbsoluteFill>
      )}
      <Caption teks={babak.b4.teks} delay={2} />
    </AbsoluteFill>
  );
};
