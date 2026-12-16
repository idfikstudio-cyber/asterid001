import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from 'remotion';
import {tempohPeralihan, video} from '../config';
import {s} from '../timing';

/**
 * Bingkai asas setiap babak: kanvas SVG 1080x1920 + zoom ringan semasa masuk
 * (peralihan "cut + zoom", maksimum 0.3 saat).
 */
export const Babak: React.FC<{
  children: React.ReactNode;
  overlay?: React.ReactNode;
  zoomMula?: number;
  tempohZoom?: number;
  kamera?: {skala: number; x: number; y: number};
}> = ({children, overlay, zoomMula = 1.08, tempohZoom = tempohPeralihan, kamera}) => {
  const frame = useCurrentFrame();
  const z = interpolate(frame, [0, Math.max(1, s(tempohZoom))], [zoomMula, 1], {
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });
  const k = kamera ?? {skala: 1, x: 540, y: 960};
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: '50% 45%'}}>
        <svg width={video.lebar} height={video.tinggi} viewBox={`0 0 ${video.lebar} ${video.tinggi}`}>
          <g transform={`translate(${k.x} ${k.y}) scale(${k.skala}) translate(${-k.x} ${-k.y})`}>{children}</g>
        </svg>
      </AbsoluteFill>
      {overlay}
    </AbsoluteFill>
  );
};

/** Kelip mata: 0 = buka, 1 = tutup. Berkelip setiap ~2.5 saat. */
export const kelip = (frame: number, offset = 0, tempoh = 75) => {
  const f = (frame + offset) % tempoh;
  if (f < 0 || f > 5) return 0;
  return f <= 2 ? f / 2 : (5 - f) / 3;
};

/** Interpolate ringkas dengan clamp */
export const lerp = (frame: number, input: number[], output: number[], easing = Easing.inOut(Easing.quad)) =>
  interpolate(frame, input, output, {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing});
