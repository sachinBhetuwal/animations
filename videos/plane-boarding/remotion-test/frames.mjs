// Render chosen frames of a composition to PNGs with one bundle: node frames.mjs Full out/sheet 0 90 150 ...
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
const [id, prefix, ...frames] = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const composition = await selectComposition({serveUrl, id, chromiumOptions: {gl: 'angle-egl'}});
for (const f of frames) {
  const t0 = Date.now();
  await renderStill({composition, serveUrl, output: `${prefix}_${f}.png`, frame: +f, chromiumOptions: {gl: 'angle-egl'}});
  console.log(f, Date.now() - t0, 'ms');
}
