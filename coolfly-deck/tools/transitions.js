// Walk the whole deck with real transitions; capture a frame mid-way into chosen slides and report errors.
// Usage: node tools/transitions.js <outdir> [slideNumbers to capture] [msIntoTransition]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const ROOT = path.resolve(__dirname, '..');
const OUT = path.resolve(process.argv[2] || 'tx');
const CAP = (process.argv[3] || '2,4,6,8,9,11').split(',').map(Number);
const AT = +(process.argv[4] || 520);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.glb': 'model/gltf-binary', '.wasm': 'application/wasm', '.webp': 'image/webp', '.mp4': 'video/mp4' };
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  p.on('pageerror', (e) => console.log('pageerror:', e.message));
  p.on('console', (m) => { if (m.type() === 'error') console.log('console error:', m.text().slice(0, 200)); });
  await p.route('http://deck.local/**', (route) => {
    const f = path.join(ROOT, decodeURIComponent(new URL(route.request().url()).pathname));
    if (!fs.existsSync(f)) return route.fulfill({ status: 404, body: 'nf' });
    route.fulfill({ status: 200, body: fs.readFileSync(f), headers: { 'content-type': types[path.extname(f)] || 'application/octet-stream' } });
  });
  await p.goto('http://deck.local/index.html');
  await p.waitForFunction('window.deck');
  const n = await p.evaluate(() => deck.slides.length);
  for (let i = 2; i <= n; i++) {
    await p.evaluate(() => deck.next());
    if (CAP.includes(i)) { await p.waitForTimeout(AT); await p.screenshot({ path: path.join(OUT, `t${String(i).padStart(2, '0')}.png`) }); }
    await p.waitForTimeout(1900);
    const idx = await p.evaluate(() => deck.index);
    if (idx !== i - 1) console.log('stuck: expected', i - 1, 'got', idx);
  }
  // back navigation and overview
  await p.evaluate(() => deck.prev()); await p.waitForTimeout(1800);
  await p.keyboard.press('g'); await p.waitForTimeout(1200);
  await p.screenshot({ path: path.join(OUT, 'overview.png') });
  await p.keyboard.press('g'); await p.waitForTimeout(1500);
  console.log('end index', await p.evaluate(() => deck.index));
  await b.close();
})();
