import {video} from './config';

/** Tukar saat ke frame */
export const s = (saat: number) => Math.round(saat * video.fps);

/** Gelombang sinus ikut masa (untuk gerakan bernafas dsb.) */
export const wave = (frame: number, hz: number, phase = 0) =>
  Math.sin((frame / video.fps) * Math.PI * 2 * hz + phase);
