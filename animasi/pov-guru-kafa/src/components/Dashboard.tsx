import React from 'react';
import {interpolate, interpolateColors, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {dashboard, warna} from '../config';
import {fontFamily} from '../fonts';

/** Kedudukan phone besar di skrin (di luar zon selamat bawah & kanan) */
export const PHONE = {kiri: 215, atas: 600, lebar: 560, tinggi: 1040};

const Tick: React.FC<{p: number; saiz: number}> = ({p, saiz}) => {
  const panjang = 60;
  return (
    <svg width={saiz} height={saiz} viewBox="0 0 64 64">
      <circle cx={32} cy={32} r={30} fill={warna.dahBayar} transform={`scale(${Math.min(1, p * 1.4)})`} style={{transformOrigin: '32px 32px'}} />
      <path
        d="M 18 33 L 28 43 L 47 22"
        fill="none"
        stroke="#fff"
        strokeWidth={7}
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray={panjang}
        strokeDashoffset={panjang * (1 - Math.max(0, Math.min(1, (p - 0.3) / 0.7)))}
      />
    </svg>
  );
};

/**
 * Skrin dashboard Yuran.my dalam phone (HTML).
 * @param fTukar frame (dalam komponen) bila baris "akanBertukar" jadi hijau
 */
export const Dashboard: React.FC<{fTukar: number; fMasuk: number}> = ({fTukar, fMasuk}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const tukar = spring({frame: frame - fTukar, fps, config: {damping: 12, stiffness: 150}});
  const tickP = interpolate(frame, [fTukar, fTukar + 12], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const kilat = interpolate(frame, [fTukar, fTukar + 4, fTukar + 22], [0, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const bump = 1 + 0.05 * Math.sin(Math.min(1, Math.max(0, (frame - fTukar) / 10)) * Math.PI);

  const jumlah = dashboard.murid.length;
  const dahAsal = dashboard.murid.filter((m) => m.dahBayar).length;
  const dah = dahAsal + (tukar > 0.5 ? 1 : 0);
  const peratus = (dahAsal + Math.min(1, tukar)) / jumlah;

  const P = PHONE;
  return (
    <div
      style={{
        position: 'absolute',
        left: P.kiri,
        top: P.atas,
        width: P.lebar,
        height: P.tinggi,
        borderRadius: 70,
        background: warna.phoneBingkai,
        border: `7px solid ${warna.garisan}`,
        boxSizing: 'border-box',
        padding: 18,
        fontFamily,
        boxShadow: '0 30px 0 rgba(42,59,143,0.18)',
      }}
    >
      <div style={{width: '100%', height: '100%', borderRadius: 54, overflow: 'hidden', background: warna.latarApp, position: 'relative'}}>
        {/* bar atas */}
        <div style={{background: warna.biruUtama, padding: '44px 34px 30px', color: '#fff'}}>
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
            <div style={{fontWeight: 800, fontSize: 34}}>{dashboard.tajukApp}</div>
            <div style={{width: 44, height: 44, borderRadius: 22, background: warna.biruAksen}} />
          </div>
          <div style={{fontWeight: 800, fontSize: 44, marginTop: 18}}>{dashboard.tajuk}</div>
          <div style={{fontWeight: 600, fontSize: 26, opacity: 0.85}}>{dashboard.subtajuk}</div>
        </div>
        {/* ringkasan */}
        <div style={{margin: '24px 26px 10px', background: '#fff', borderRadius: 26, padding: '20px 24px', boxShadow: '0 4px 0 #E1E6F0'}}>
          <div style={{display: 'flex', justifyContent: 'space-between', fontWeight: 700, fontSize: 28, color: warna.hitam}}>
            <span>{dashboard.labelDahBayar}</span>
            <span style={{color: warna.dahBayar, transform: `scale(${bump})`, display: 'inline-block'}}>
              {dah}/{jumlah}
            </span>
          </div>
          <div style={{height: 18, borderRadius: 9, background: warna.kelabu, marginTop: 12, overflow: 'hidden'}}>
            <div style={{height: '100%', width: `${peratus * 100}%`, background: warna.dahBayar, borderRadius: 9}} />
          </div>
        </div>
        {/* senarai murid (nama rekaan) */}
        <div style={{padding: '8px 26px'}}>
          {dashboard.murid.map((m, i) => {
            const masuk = spring({frame: frame - fMasuk - i * 3, fps, config: {damping: 14, stiffness: 170}});
            const bertukar = 'akanBertukar' in m && m.akanBertukar;
            const hijau = m.dahBayar || (bertukar && tukar > 0.5);
            const pillBg = bertukar
              ? interpolateColors(tukar, [0, 1], [warna.belumBayarLatar, warna.dahBayarLatar])
              : hijau
                ? warna.dahBayarLatar
                : warna.belumBayarLatar;
            const pillFg = bertukar
              ? interpolateColors(tukar, [0, 1], [warna.belumBayar, warna.dahBayar])
              : hijau
                ? warna.dahBayar
                : warna.belumBayar;
            return (
              <div
                key={m.nama}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 16,
                  background: bertukar ? interpolateColors(kilat, [0, 1], ['#ffffff', '#C9F2DF']) : '#fff',
                  borderRadius: 24,
                  padding: '16px 18px',
                  marginBottom: 14,
                  boxShadow: bertukar && kilat > 0.01 ? `0 0 0 ${5 * kilat}px ${warna.dahBayar}` : '0 4px 0 #E1E6F0',
                  transform: `translateX(${(1 - masuk) * 80}px) scale(${bertukar ? bump : 1})`,
                  opacity: masuk,
                }}
              >
                <div
                  style={{
                    width: 64,
                    height: 64,
                    borderRadius: 32,
                    background: ['#FDE1C8', '#D6E8FB', '#E7DDF7', '#D9F2E3', '#FBE0E6'][i % 5],
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontWeight: 800,
                    fontSize: 28,
                    color: warna.biruUtama,
                    flexShrink: 0,
                  }}
                >
                  {m.nama[0]}
                </div>
                <div style={{flex: 1, fontWeight: 700, fontSize: 27, color: warna.hitam, lineHeight: 1.15}}>{m.nama}</div>
                {bertukar && tickP > 0 ? (
                  <div style={{width: 46, flexShrink: 0}}>
                    <Tick p={tickP} saiz={46} />
                  </div>
                ) : null}
                <div
                  style={{
                    background: pillBg,
                    color: pillFg,
                    fontWeight: 800,
                    fontSize: 22,
                    padding: '10px 14px',
                    borderRadius: 18,
                    whiteSpace: 'nowrap',
                    flexShrink: 0,
                  }}
                >
                  {hijau ? dashboard.labelDahBayar : dashboard.labelBelumBayar}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
