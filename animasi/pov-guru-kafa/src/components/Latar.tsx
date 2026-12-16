import React from 'react';
import {BilikGuru} from './Props';

/** Latar bilik guru dengan skala & kabur lembut (depth of field) */
export const Latar: React.FC<{skala?: number; kabur?: number; pusatX?: number; pusatY?: number; id: string}> = ({
  skala = 1,
  kabur = 0,
  pusatX = 540,
  pusatY = 700,
  id,
}) => (
  <g>
    {kabur > 0 && (
      <defs>
        <filter id={`kabur-${id}`} x="-10%" y="-10%" width="120%" height="120%">
          <feGaussianBlur stdDeviation={kabur} />
        </filter>
      </defs>
    )}
    <g filter={kabur > 0 ? `url(#kabur-${id})` : undefined}>
      <g transform={`translate(${pusatX} ${pusatY}) scale(${skala}) translate(${-pusatX} ${-pusatY})`}>
        <BilikGuru />
      </g>
    </g>
  </g>
);
