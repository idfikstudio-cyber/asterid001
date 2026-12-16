import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
Config.setCodec('h264');
Config.setCrf(18);
Config.setOverwriteOutput(true);
// Jika mesin ini ada Chromium sendiri, guna itu. Jika tiada, Remotion muat turun sendiri.
import {existsSync} from 'node:fs';
const local = '/opt/pw-browsers/chromium';
if (existsSync(local)) Config.setBrowserExecutable(local);
