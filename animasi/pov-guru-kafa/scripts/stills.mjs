// Render still PNG untuk semakan. Guna: npm run stills -- 1 3.5 7 11 14
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import {existsSync, mkdirSync} from 'node:fs';
import path from 'node:path';

const saat = process.argv.slice(2).map(Number).filter((n) => !Number.isNaN(n));
const senarai = saat.length ? saat : [1, 3.5, 7, 11, 14];
const browserExecutable = existsSync('/opt/pw-browsers/chromium') ? '/opt/pw-browsers/chromium' : undefined;

const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const composition = await selectComposition({serveUrl, id: 'PovGuruKafa', browserExecutable});
mkdirSync('out/stills', {recursive: true});
for (const t of senarai) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(t * composition.fps));
  const output = `out/stills/still-${t}.png`;
  await renderStill({composition, serveUrl, frame, output, browserExecutable});
  console.log('✓', output, `(frame ${frame})`);
}
