// Probe the music button against WeChat's real article page and audio card (their scripts and styles from
// res.wx.qq.com): which element a tap at each point of the clay button would reach.
//   node build/v3/audio_probe.js <saved article page.html> <music block.html> [widths] [shot prefix] [font[p]]
// font: the reader's font scale (1.25 ...); a trailing p shows the progress bar the card has while playing.
// The saved page is any public WeChat article (curl with an iPhone WeChat user agent, -L); the block is the part
// of dist/flightlog_v3_music.wechat.html from the music button to the end of the audio card.
const { chromium, devices } = require('playwright');
const fs = require('fs');
const [page, blockFile, ws = '390', shot = '', big = ''] = process.argv.slice(2);
const BLOCK = fs.readFileSync(blockFile, 'utf8');
(async () => {
  const b = await chromium.launch();
  const out = {};
  for (const W of ws.split(',').map(Number)) {
    const ctx = await b.newContext({ ...devices['iPhone 13'], viewport: { width: W, height: 800 } });
    const p = await ctx.newPage();
    const html = fs.readFileSync(page, 'utf8').replace(/(id="js_content"[^>]*>)/, `$1${BLOCK}`);
    await p.route('https://mp.weixin.qq.com/s/probe*', r => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: html }));
    await p.goto('https://mp.weixin.qq.com/s/probe', { waitUntil: 'load', timeout: 60000 }).catch(e => console.log('goto', e.message));
    await p.waitForTimeout(6000);
    out[W] = await p.evaluate((big) => {
      const c = document.getElementById('js_content'); c.style.visibility = 'visible'; c.style.opacity = 1;
      const host = document.querySelector('mp-common-mpaudio');
      if (!host || !host.shadowRoot) return { err: 'card not rendered' };
      const playing = /p$/.test(big); big = big.replace(/p$/, '');
      if (playing) host.shadowRoot.querySelector('.js_audio_progress_bar').style.display = 'block';  // as while it plays
      if (big && Number(big) !== 1) {   // the reader's font setting: every text in the card scaled by big (e.g. 1.5)
        const k = Number(big), st = document.createElement('style'), rules = [];
        host.shadowRoot.querySelectorAll('*').forEach((e, i) => { const cs = getComputedStyle(e); e.setAttribute('data-fz', i);
          rules.push(`[data-fz="${i}"]{font-size:${parseFloat(cs.fontSize) * k}px!important}`); });
        st.textContent = rules.join(''); host.shadowRoot.appendChild(st);
      }
      const R = e => { const q = e.getBoundingClientRect(); return [q.x, q.y, q.width, q.height].map(v => Math.round(v)); };
      const img = c.querySelector('img');
      const play = host.shadowRoot.querySelector('.js_voice_play');
      const card = host.shadowRoot.querySelector('.js_wx_mpaudio_card');
      const r = img.getBoundingClientRect();
      const hits = { play: 0, card: 0, other: 0 }, miss = [];
      for (let i = 0; i <= 20; i++) for (let j = 0; j <= 6; j++) {
        const x = r.x + 4 + (r.width - 8) * i / 20, y = r.y + 4 + (r.height - 8) * j / 6;
        const top = document.elementFromPoint(x, y);
        let k = 'other';
        if (top === host) {
          const inner = host.shadowRoot.elementFromPoint(x, y);
          k = inner && inner.closest('.js_voice_play') ? 'play' : 'card';
        }
        hits[k]++; if (k !== 'play') miss.push([Math.round(x - r.x), Math.round(y - r.y), k]);
      }
      // a tap just outside the button must not reach the card
      const outside = [[r.x - 12, r.y + r.height / 2], [r.right + 12, r.y + r.height / 2], [r.x + r.width / 2, r.y - 14], [r.x + r.width / 2, r.bottom + 14]]
        .map(([x, y]) => document.elementFromPoint(x, y) === host);
      return { img: R(img), host: R(host), hostW: host.offsetWidth, play: R(play), card: R(card), hits, miss: miss.slice(0, 12), outsideHitsCard: outside };
    }, big);
    if (shot) await p.screenshot({ path: `${shot}_${W}.png`, clip: { x: 0, y: 0, width: W, height: 700 } });
    await ctx.close();
  }
  console.log(JSON.stringify(out));
  await b.close();
})();
