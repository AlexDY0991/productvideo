// Render HTML snippets to PNG (transparent unless the HTML paints a background).
// node build/render_html.js jobs.json
// jobs.json: [{ "html": "...", "width": 1080, "height": 420, "out": "assets/text/x.png" }, ...]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  for (const j of jobs) {
    await page.setViewportSize({ width: j.width, height: j.height });
    await page.setContent(
      `<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{margin:0;padding:0;background:transparent;` +
      `-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}</style></head><body>` +
      `<div style="width:${j.width}px;height:${j.height}px;overflow:hidden;position:relative">${j.html}</div></body></html>`,
      { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    fs.mkdirSync(path.dirname(j.out), { recursive: true });
    await page.screenshot({ path: j.out, omitBackground: true, clip: { x: 0, y: 0, width: j.width, height: j.height } });
    console.log('rendered', j.out);
  }
  await browser.close();
})();
