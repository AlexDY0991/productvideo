// Film a seamless 360° turn of the 3D Dream Pro for the PowerPoint version (PowerPoint cannot run WebGL).
// Usage: node tools/render_turntable.js <frames-dir> [frames=240]
// then:  ffmpeg -framerate 30 -i <frames-dir>/f%04d.png -c:v libx264 -crf 20 -pix_fmt yuv420p pptx/media/dream-pro-turntable.mp4
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const ROOT = path.resolve(__dirname, '..');
const OUT = path.resolve(process.argv[2] || 'frames');
const N = +(process.argv[3] || 240);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 1080 } });
  p.on('pageerror', (e) => console.log('pageerror:', e.message));
  await p.route('http://deck.local/**', (route) => {
    const f = path.join(ROOT, decodeURIComponent(new URL(route.request().url()).pathname));
    if (!fs.existsSync(f)) return route.fulfill({ status: 404, body: 'nf' });
    route.fulfill({ status: 200, body: fs.readFileSync(f), headers: { 'content-type': f.endsWith('.html') ? 'text/html' : 'text/javascript' } });
  });
  await p.goto('http://deck.local/tools/turntable.html');
  await p.waitForFunction('window.ready === true', null, { timeout: 120000 });
  const canvas = await p.$('canvas');
  const t0 = Date.now();
  for (let i = 0; i < N; i++) {
    const az = 0.72 + (i / N) * Math.PI * 2;
    await p.evaluate(([az, i]) => { d.setOrbit({ az, el: 0.2 + Math.sin(i / 240 * Math.PI * 2) * 0.05, dist: 14.2, ty: 1.05, time: i / 30 }); d.renderOnce(); }, [az, i]);
    await canvas.screenshot({ path: path.join(OUT, `f${String(i).padStart(4, '0')}.png`) });
    if (i === 4) console.log('per frame ms', Math.round((Date.now() - t0) / 5));
  }
  console.log('done', N, 'frames in', Math.round((Date.now() - t0) / 1000), 's');
  await b.close();
})();
