// Screenshot every slide of the deck for visual QA. Files are served to the page through Playwright request
// routing, so no local web server is needed.
// Usage: node tools/shoot.js <outdir> [slideNumbers e.g. 1,5,9] [waitMs]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const ROOT = path.resolve(__dirname, '..');
const OUT = path.resolve(process.argv[2] || 'shots');
const ONLY = process.argv[3] ? process.argv[3].split(',').map(Number) : null;
const WAIT = +(process.argv[4] || 3800);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.glb': 'model/gltf-binary', '.wasm': 'application/wasm', '.webp': 'image/webp', '.mp4': 'video/mp4', '.woff2': 'font/woff2', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg' };
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.log('console:', m.type(), m.text().slice(0, 200)); });
  p.on('pageerror', (e) => console.log('pageerror:', e.message));
  await p.route('http://deck.local/**', (route) => {
    const u = new URL(route.request().url());
    const f = path.join(ROOT, decodeURIComponent(u.pathname));
    if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { console.log('404', u.pathname); return route.fulfill({ status: 404, body: 'nf' }); }
    route.fulfill({ status: 200, body: fs.readFileSync(f), headers: { 'content-type': types[path.extname(f)] || 'application/octet-stream' } });
  });
  await p.goto('http://deck.local/index.html');
  await p.waitForFunction('window.deck && window.deck.slides.length > 0');
  const n = await p.evaluate(() => deck.slides.length);
  for (let i = 1; i <= n; i++) {
    if (ONLY && !ONLY.includes(i)) continue;
    await p.evaluate((i) => deck.go(i - 1, { instant: true }), i);
    await p.waitForTimeout(i === 9 ? WAIT + 2500 : WAIT);
    await p.screenshot({ path: path.join(OUT, `s${String(i).padStart(2, '0')}.png`) });
  }
  await b.close();
})();
