import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {babak, warna} from '../config';
import {Babak, kelip, lerp} from '../components/Babak';
import {Caption} from '../components/Caption';
import {Latar} from '../components/Latar';
import {IsiMukaSurat, Meja, TandaSoal} from '../components/Props';
import {KENING, Lengan, Tangan, Teacher} from '../components/Teacher';
import {s, wave} from '../timing';

const G = warna.garisan;
// Kedudukan buku terbuka (koordinat skrin)
const TULANG = 500; // x tulang buku
const PW = 340; // lebar satu muka surat
const PT = 1080; // atas muka surat
const PH = 370; // tinggi muka surat

const MukaSurat: React.FC<{sisi: 'kiri' | 'kanan'; berisi: boolean; seed: number}> = ({sisi, berisi, seed}) => {
  const x = sisi === 'kiri' ? TULANG - PW : TULANG;
  return (
    <g>
      <rect x={x} y={PT} width={PW} height={PH} fill={warna.kertas} stroke={G} strokeWidth={5} />
      <IsiMukaSurat x={x} y={PT} w={PW} h={PH} berisi={berisi} seed={seed} />
    </g>
  );
};

/** Babak 2 (2–5s): selak buku laju, berhenti pada muka surat kosong, tanda soal muncul. */
export const Babak2: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const berhenti = s(babak.b2.berhentiSelak);
  const fSoal = s(babak.b2.tandaSoal);

  // Selak muka surat: satu selakan setiap 6 frame
  const TEMPOH = 6;
  const MULA = 2;
  const bilSelak = Math.floor((berhenti - MULA) / TEMPOH);
  const idx = Math.floor((frame - MULA) / TEMPOH);
  const sedangSelak = frame >= MULA && idx < bilSelak;
  const p = sedangSelak ? ((frame - MULA) % TEMPOH) / TEMPOH : 0;
  const cos = Math.cos(p * Math.PI);
  const selesai = frame >= MULA + bilSelak * TEMPOH;

  // Tangan kanan "riffle" semasa selak
  const goyang = sedangSelak ? Math.sin(p * Math.PI) * 14 : 0;

  // Ekspresi: fokus -> terkejut keliru
  const kejut = lerp(frame, [berhenti, berhenti + 6], [0, 1]);
  const kening = kejut > 0.5 ? KENING.naik : ([-56, -72] as [number, number]);
  const soal = spring({frame: frame - fSoal, fps, config: {damping: 9, stiffness: 200}});

  return (
    <Babak overlay={<Caption teks={babak.b2.teks} delay={2} />}>
      <Latar id="b2" skala={1.08} kabur={2.5} />
      <Teacher
        x={500}
        y={800}
        skala={1}
        ekspresi={{
          kening,
          dahiKerut: 1 - kejut,
          mata: kejut > 0.5 ? 'besar' : 'buka',
          lihatX: kejut > 0.5 ? lerp(frame, [berhenti + 10, berhenti + 30], [0.2, -0.3]) : 0.15 + goyang * 0.01,
          lihatY: kejut > 0.5 ? 0.3 : 0.9,
          kelip: kejut > 0.5 ? kelip(frame, 20, 60) : 0,
          mulut: kejut > 0.5 ? 'o' : 'nipis',
          mulutSaiz: kejut > 0.5 ? 0.9 : 1,
          condong: lerp(frame, [berhenti, berhenti + 12], [0, 6]),
          pipi: 0.25,
        }}
        belakang={
          <>
            <Lengan bahu={[-230, 340]} siku={[-390, 620]} tangan={[-345, 495]} />
            <Lengan bahu={[230, 340]} siku={[390, 620]} tangan={[350, 495 + goyang]} />
          </>
        }
      />
      <Meja y={1460} />
      {/* Buku terbuka */}
      <g>
        <rect x={TULANG - PW - 22} y={PT - 14} width={PW * 2 + 44} height={PH + 34} rx={14} fill={warna.kulitBuku} stroke={G} strokeWidth={6} />
        <MukaSurat sisi="kiri" berisi seed={idx + 3} />
        <MukaSurat sisi="kanan" berisi={!selesai} seed={idx + 7} />
        {/* muka surat sedang diselak */}
        {sedangSelak && (
          <g transform={`translate(${TULANG} 0) scale(${cos} 1) translate(${-TULANG} 0)`}>
            <MukaSurat sisi="kanan" berisi seed={idx + 5} />
            <rect x={TULANG} y={PT} width={PW} height={PH} fill="#000" opacity={0.18 * (1 - Math.abs(cos))} />
          </g>
        )}
        <line x1={TULANG} y1={PT} x2={TULANG} y2={PT + PH} stroke={G} strokeWidth={5} />
        {/* sorotan muka surat kosong */}
        {selesai && (
          <rect
            x={TULANG + 10}
            y={PT + 10}
            width={PW - 20}
            height={PH - 20}
            rx={8}
            fill="none"
            stroke={warna.belumBayar}
            strokeWidth={7}
            strokeDasharray="22 14"
            opacity={lerp(frame, [berhenti + 2, berhenti + 8], [0, 0.6 + 0.4 * wave(frame, 2)])}
          />
        )}
      </g>
      <Tangan x={150} y={1290} sudut={-18} pose="pegang" skala={1.05} cermin />
      <Tangan x={850} y={1290 + goyang} sudut={18 - goyang} pose="pegang" skala={1.05} />
      <TandaSoal x={730} y={515 + wave(frame, 1.5) * 6} skala={soal} sudut={(1 - soal) * 30 + wave(frame, 1) * 6} />
    </Babak>
  );
};
