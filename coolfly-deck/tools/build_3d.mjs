// Bundle the 3D scene into classic scripts so the deck runs from file:// and inside sandboxed viewers.
//   js/dream3d.bundle.js       three.js + js/dream3d.js as an IIFE → window.Dream3D.createDream
//   js/draco-decoder.js        Draco JS decoder source as a string → window.__DRACO_SRC
//   assets/model/dream-lite.glb.js  the model as base64 → window.__DREAM_GLB
// Usage: node tools/build_3d.mjs   (needs esbuild: npm i esbuild, or ESBUILD=/path/to/node_modules/esbuild)
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(import.meta.url);
const esbuild = require(process.env.ESBUILD || 'esbuild');

const threeMap = {
  name: 'three-vendor',
  setup(b) {
    b.onResolve({ filter: /^three(\/.*)?$/ }, (a) => ({
      path: a.path === 'three' ? path.join(ROOT, 'vendor/three/three.module.js') : path.join(ROOT, 'vendor/three', a.path.replace(/^three\//, '')),
    }));
  },
};

await esbuild.build({
  entryPoints: [path.join(ROOT, 'js/dream3d.js')],
  bundle: true, format: 'iife', globalName: 'Dream3D', minify: true, target: 'es2020',
  outfile: path.join(ROOT, 'js/dream3d.bundle.js'), plugins: [threeMap], legalComments: 'none',
  banner: { js: '/* CoolFly deck 3D — bundles three.js r169 (MIT, © 2010-2024 three.js authors) */' },
});

const draco = fs.readFileSync(path.join(ROOT, 'vendor/three/addons/libs/draco/draco_decoder.js'), 'utf8');
fs.writeFileSync(path.join(ROOT, 'js/draco-decoder.js'), `/* Draco 3D decoder (Apache-2.0, Google) as a string for DRACOLoader's worker */\nwindow.__DRACO_SRC=${JSON.stringify(draco)};\n`);

const glb = fs.readFileSync(path.join(ROOT, 'assets/model/dream-lite.glb'));
fs.writeFileSync(path.join(ROOT, 'assets/model/dream-lite.glb.js'), `window.__DREAM_GLB="${glb.toString('base64')}";\n`);

for (const f of ['js/dream3d.bundle.js', 'js/draco-decoder.js', 'assets/model/dream-lite.glb.js']) {
  console.log(f, Math.round(fs.statSync(path.join(ROOT, f)).size / 1024), 'KB');
}
