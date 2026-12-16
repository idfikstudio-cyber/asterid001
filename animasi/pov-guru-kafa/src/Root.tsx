import React from 'react';
import {Composition} from 'remotion';
import {video} from './config';
import {PovGuruKafa} from './PovGuruKafa';

export const RemotionRoot: React.FC = () => (
  <Composition
    id="PovGuruKafa"
    component={PovGuruKafa}
    width={video.lebar}
    height={video.tinggi}
    fps={video.fps}
    durationInFrames={Math.round(video.tempohSaat * video.fps)}
  />
);
