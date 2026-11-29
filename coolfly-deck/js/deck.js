/* CoolFly Pre-A deck engine: stage fit, navigation, transitions, HUD, overview grid and per-slide scenes. */
(() => {
  'use strict';
  document.documentElement.classList.add('js');
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const stage = $('#stage');
  const slides = $$('.slide', stage);
  const N = slides.length;
  const hud = $('#hud');
  const fx = $('#fx');
  const EASE = 'cubic-bezier(.7,0,.2,1)';
  const SLANT = 22.7; // % of width: 1080px × tan(22°), the angle of the F in the CoolFly wordmark
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let cur = -1, busy = false, ov = false;

  /* ---------- fit ---------- */
  let scale = 1;
  function fit() {
    scale = Math.min(innerWidth / 1920, innerHeight / 1080);
    stage.style.transform = `translate(-50%, -50%) scale(${scale})`;
  }
  addEventListener('resize', fit); fit();

  /* ---------- HUD & tape ---------- */
  const rail = $('#tape-rail'), win = $('#tape-win');
  const chapNo = (el) => { const m = (el.dataset.chap || '').match(/^(0\d)/); return m ? m[1] : ''; };
  slides.forEach((el, i) => {
    const b = document.createElement('button');
    b.style.top = i * 30 + 'px';
    b.setAttribute('aria-label', `第 ${i + 1} 页`);
    if (el.classList.contains('chapter')) { b.classList.add('ch'); b.innerHTML = `<em>${chapNo(el)}</em>`; }
    b.addEventListener('click', (e) => { e.stopPropagation(); go(i); });
    rail.appendChild(b);
  });
  $('#hud-t').textContent = String(N).padStart(2, '0');
  function updateHud(i) {
    const el = slides[i];
    const n = String(i + 1).padStart(2, '0');
    $('#hud-n').textContent = n; win.textContent = n;
    $('#hud-chap').textContent = el.dataset.chap || '';
    hud.classList.toggle('ink', el.classList.contains('light'));
    hud.classList.toggle('hide-chrome', el.dataset.hud === 'bare');
    rail.style.transform = `translateY(${280 - (i * 30 + 15)}px)`;
    $$('button', rail).forEach((b, k) => b.classList.toggle('on', k === i));
  }

  /* ---------- reveal & media ---------- */
  function prime(el) { el.classList.add('noanim'); el.classList.remove('in'); void el.offsetWidth; el.classList.remove('noanim'); }
  function reveal(el) { if (el.classList.contains('in')) return; el.classList.add('in'); countUps(el); hooks[el.id]?.enter?.(el); }
  function media(el, on) {
    $$('video', el).forEach((v) => {
      if (on) { if (v.preload === 'none') v.preload = 'auto'; const p = v.play(); if (p) p.catch(() => {}); }
      else v.pause();
    });
  }
  function warm(i) {
    for (const j of [i + 1, i + 2, i - 1]) {
      const s = slides[j]; if (!s) continue;
      $$('video', s).forEach((v) => { if (v.preload === 'none') { v.preload = 'auto'; v.load(); } });
    }
  }
  const delayOf = (n) => { const rv = n.closest('.rv'); return rv ? (parseFloat(getComputedStyle(rv).getPropertyValue('--d')) || 0) + 250 : 250; };
  function countUps(el) {
    $$('[data-count]', el).forEach((n) => {
      const target = +n.dataset.count, sep = !!n.dataset.sep;
      const fmt = (v) => (sep ? Math.round(v).toLocaleString('en-US') : String(Math.round(v)));
      if (reduced) { n.textContent = fmt(target); return; }
      const t0 = performance.now() + delayOf(n);
      n.textContent = fmt(0);
      const step = (now) => {
        const p = Math.min(1, Math.max(0, (now - t0) / 1700));
        n.textContent = fmt(target * (1 - Math.pow(1 - p, 4)));
        if (p < 1 && el.classList.contains('in')) requestAnimationFrame(step); else n.textContent = fmt(target);
      };
      requestAnimationFrame(step);
    });
  }

  /* ---------- transitions ---------- */
  const anim = (el, kf, o) => el.animate(kf, Object.assign({ fill: 'both', easing: EASE }, o));
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const T = {
    async lift(a, b, d, mid) {
      const x = anim(a, [{ transform: 'none', opacity: 1, filter: 'blur(0px)' }, { transform: `translateY(${-d * 14}%) scale(.94)`, opacity: 0, filter: 'blur(10px)' }], { duration: 1000 });
      const y = anim(b, [{ transform: `translateY(${d * 24}%)`, opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 1000 });
      setTimeout(mid, 180); await y.finished; return [x, y];
    },
    async slash(a, b, d, mid) {
      // polygon corners TL, TR, BR, BL; the moving edge leans like the F in the wordmark
      const S = SLANT;
      const full = `polygon(0% 0%, ${100 + S}% 0%, 100% 100%, ${-S}% 100%)`;
      const start = d > 0 ? `polygon(0% 0%, 0% 0%, ${-S}% 100%, ${-S}% 100%)` : `polygon(${100 + S}% 0%, ${100 + S}% 0%, 100% 100%, 100% 100%)`;
      const y = anim(b, [{ clipPath: start }, { clipPath: full }], { duration: 1150 });
      const x = anim(a, [{ transform: 'none', filter: 'brightness(1)' }, { transform: `translateX(${-d * 8}%) scale(.97)`, filter: 'brightness(.35)' }], { duration: 1150 });
      const bar = $('.bar', fx);
      const z = anim(bar, d > 0
        ? [{ transform: 'translateX(-253px) skewX(-22deg)', opacity: 1 }, { transform: 'translateX(2103px) skewX(-22deg)', opacity: 1 }]
        : [{ transform: 'translateX(2103px) skewX(-22deg)', opacity: 1 }, { transform: 'translateX(-253px) skewX(-22deg)', opacity: 1 }], { duration: 1150 });
      setTimeout(mid, 260); await y.finished; z.cancel(); return [x, y];
    },
    async iris(a, b, d, mid) {
      const y = anim(b, [{ clipPath: 'circle(0% at 50% 56%)' }, { clipPath: 'circle(120% at 50% 56%)' }], { duration: 1200, easing: 'cubic-bezier(.75,0,.25,1)' });
      const x = anim(a, [{ transform: 'none', filter: 'brightness(1)' }, { transform: 'scale(1.18)', filter: 'brightness(.25)' }], { duration: 1200 });
      setTimeout(mid, 200); await y.finished; return [x, y];
    },
    async zoom(a, b, d, mid) {
      const big = 'scale(2.6)', small = 'scale(.62)';
      const x = anim(a, [{ transform: 'none', opacity: 1, filter: 'blur(0px)' }, { transform: d > 0 ? big : small, opacity: 0, filter: 'blur(16px)' }], { duration: 900, easing: 'cubic-bezier(.6,0,.9,.6)' });
      const y = anim(b, [{ transform: d > 0 ? small : big, opacity: 0, filter: 'blur(14px)' }, { transform: 'none', opacity: 1, filter: 'blur(0px)' }], { duration: 1000, delay: 260, easing: 'cubic-bezier(.1,.6,.2,1)' });
      setTimeout(mid, 380); await y.finished; return [x, y];
    },
    async shutter(a, b, d, mid) {
      const n = 7, w = 1920 / n;
      const slats = [];
      b.style.opacity = '0';
      for (let k = 0; k < n; k++) {
        const s = document.createElement('div'); s.className = 'slat';
        s.style.left = (k * w - 230) + 'px'; s.style.width = (w + 2) + 'px';
        s.style.background = k === n - 1 || k === 2 ? 'linear-gradient(90deg, #07090c 92%, #ff5a00 92%)' : '#07090c';
        fx.appendChild(s); slats.push(s);
      }
      const order = d > 0 ? slats : [...slats].reverse();
      const close = order.map((s, k) => anim(s, [{ transform: 'skewX(-22deg) scaleX(0)' }, { transform: 'skewX(-22deg) scaleX(1.02)' }], { duration: 460, delay: k * 45, easing: 'cubic-bezier(.7,0,.3,1)' }));
      const fade = anim(a, [{ transform: 'none' }, { transform: `translateX(${-d * 4}%)` }], { duration: 760 });
      await Promise.all(close.map((c) => c.finished));
      b.style.opacity = '1'; a.style.visibility = 'hidden';
      mid();
      const open = order.map((s, k) => anim(s, [{ transform: 'skewX(-22deg) scaleX(1.02)', transformOrigin: d > 0 ? 'right center' : 'left center' }, { transform: 'skewX(-22deg) scaleX(0)', transformOrigin: d > 0 ? 'right center' : 'left center' }], { duration: 560, delay: k * 50, easing: 'cubic-bezier(.7,0,.3,1)' }));
      await Promise.all(open.map((c) => c.finished));
      slats.forEach((s) => s.remove()); a.style.visibility = ''; b.style.opacity = '';
      return [fade];
    },
    async flash(a, b, d, mid) {
      const f = $('.flash', fx);
      b.style.opacity = '0';
      const x = anim(a, [{ transform: 'none' }, { transform: 'scale(1.08)' }], { duration: 420, easing: 'cubic-bezier(.5,0,1,.5)' });
      const up = anim(f, [{ opacity: 0 }, { opacity: 1 }], { duration: 380, easing: 'cubic-bezier(.5,0,1,.5)' });
      await up.finished; a.style.visibility = 'hidden'; b.style.opacity = ''; mid();
      const y = anim(b, [{ transform: 'scale(1.04)' }, { transform: 'none' }], { duration: 1100, easing: 'cubic-bezier(.16,1,.3,1)' });
      const down = anim(f, [{ opacity: 1 }, { opacity: 0 }], { duration: 900, easing: 'cubic-bezier(.16,1,.3,1)' });
      await down.finished; up.cancel(); down.cancel(); a.style.visibility = '';
      return [x, y];
    },
    async dip(a, b, d, mid) {
      const k = $('.blk', fx);
      b.style.opacity = '0';
      const up = anim(k, [{ opacity: 0 }, { opacity: 1 }], { duration: 520 });
      await up.finished; a.style.visibility = 'hidden'; b.style.opacity = ''; mid();
      const down = anim(k, [{ opacity: 1 }, { opacity: 0 }], { duration: 900, delay: 120 });
      await down.finished; up.cancel(); down.cancel(); a.style.visibility = '';
      return [];
    },
  };

  async function go(i, opts = {}) {
    i = Math.max(0, Math.min(N - 1, i));
    if (i === cur || busy) return;
    if (ov) { leaveOverview(i); return; }
    const a = slides[cur], b = slides[i], d = i > cur ? 1 : -1;
    busy = true;
    prime(b);
    b.classList.add('anim'); b.style.zIndex = 2;
    if (a) { a.classList.add('anim'); a.style.zIndex = 1; }
    media(b, true); warm(i);
    updateHud(i);
    const type = (d > 0 ? b.dataset.tr : a?.dataset.tr) || 'lift';
    let mids = false; const mid = () => { if (!mids) { mids = true; reveal(b); } };
    let anims = [];
    if (!a || opts.instant || reduced) { mid(); }
    else { try { anims = await (T[type] || T.lift)(a, b, d, mid); } catch (e) { mid(); } }
    mid();
    anims.forEach((x) => x && x.cancel());
    if (a) {
      a.classList.remove('active', 'anim'); a.style.zIndex = '';
      media(a, false); hooks[a.id]?.leave?.(a); prime(a);
    }
    b.classList.add('active'); b.classList.remove('anim'); b.style.zIndex = '';
    cur = i; busy = false;
    try { history.replaceState(null, '', '#slide-' + (i + 1)); } catch (e) { /* framed */ }
  }
  const next = () => go(cur + 1), prev = () => go(cur - 1);

  /* ---------- overview grid ---------- */
  const COLS = 5, OS = 0.172;
  function gridPos(k) {
    const rows = Math.ceil(N / COLS);
    const gx = (1920 - COLS * 1920 * OS) / (COLS + 1), gy = (1080 - rows * 1080 * OS) / (rows + 1);
    const c = k % COLS, r = Math.floor(k / COLS);
    return `translate(${gx + c * (1920 * OS + gx)}px, ${gy + r * (1080 * OS + gy)}px) scale(${OS})`;
  }
  function enterOverview() {
    if (busy) return; ov = true;
    slides.forEach((el) => { el.style.transition = 'none'; el.style.transform = 'none'; });
    void stage.offsetWidth;
    stage.classList.add('overview');
    slides.forEach((el, k) => { el.style.transition = ''; el.style.transform = gridPos(k); el.style.zIndex = k === cur ? 3 : ''; });
  }
  function leaveOverview(i) {
    ov = false;
    const prevCur = cur;
    slides.forEach((el, k) => { el.style.zIndex = k === i ? 3 : ''; });
    slides[i].style.transform = 'none';
    setTimeout(() => {
      stage.classList.remove('overview');
      slides.forEach((el) => { el.style.transform = ''; el.style.zIndex = ''; });
      if (i !== prevCur) {
        const a = slides[prevCur], b = slides[i];
        if (a) { a.classList.remove('active'); media(a, false); hooks[a.id]?.leave?.(a); prime(a); }
        prime(b); b.classList.add('active'); media(b, true); warm(i); updateHud(i); cur = i; reveal(b);
        try { history.replaceState(null, '', '#slide-' + (i + 1)); } catch (e) { /* framed */ }
      }
    }, 820);
  }
  stage.addEventListener('click', (e) => {
    if (!ov) return;
    const s = e.target.closest('.slide'); if (!s) return;
    e.preventDefault(); e.stopPropagation(); leaveOverview(slides.indexOf(s));
  }, true);
  const toggleOverview = () => (ov ? leaveOverview(cur) : enterOverview());

  /* ---------- input ---------- */
  addEventListener('keydown', (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const onBtn = e.target.closest && e.target.closest('button');
    const k = e.key;
    if (['ArrowRight', 'ArrowDown', 'PageDown'].includes(k) || ((k === ' ' || k === 'Enter') && !onBtn)) { e.preventDefault(); ov ? null : next(); }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].includes(k)) { e.preventDefault(); if (!ov) prev(); }
    else if (k === 'Home') go(0); else if (k === 'End') go(N - 1);
    else if (k === 'g' || k === 'G' || (k === 'Escape' && ov)) toggleOverview();
    else if (k === 'f' || k === 'F') { const d = document.documentElement; (document.fullscreenElement ? document.exitFullscreen() : d.requestFullscreen?.())?.catch?.(() => {}); }
  });
  let wheelLock = 0;
  addEventListener('wheel', (e) => {
    if (ov) return;
    const now = performance.now(); if (now < wheelLock || Math.abs(e.deltaY) < 30) return;
    wheelLock = now + 1200; e.deltaY > 0 ? next() : prev();
  }, { passive: true });
  let tx = 0, ty = 0;
  addEventListener('touchstart', (e) => { tx = e.touches[0].clientX; ty = e.touches[0].clientY; }, { passive: true });
  addEventListener('touchend', (e) => {
    if (e.target.closest('canvas')) return;
    const dx = e.changedTouches[0].clientX - tx, dy = e.changedTouches[0].clientY - ty;
    if (Math.max(Math.abs(dx), Math.abs(dy)) < 50) return;
    (Math.abs(dx) > Math.abs(dy) ? dx < 0 : dy < 0) ? next() : prev();
  }, { passive: true });
  $('#btn-next').addEventListener('click', next);
  $('#btn-prev').addEventListener('click', prev);
  $('#btn-grid').addEventListener('click', toggleOverview);

  /* ======================= scenes ======================= */
  const NS = 'http://www.w3.org/2000/svg';
  const svgEl = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent && parent.appendChild(e); return e; };
  function catmull(pts) {
    let d = `M${pts[0][0]} ${pts[0][1]}`;
    for (let i = 0; i < pts.length - 1; i++) {
      const p0 = pts[i - 1] || pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] || p2;
      const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6], c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
      d += ` C${c1[0].toFixed(1)} ${c1[1].toFixed(1)}, ${c2[0].toFixed(1)} ${c2[1].toFixed(1)}, ${p2[0]} ${p2[1]}`;
    }
    return d;
  }
  const hooks = {};

  /* 03 milestones: a take-off profile — long ground roll of R&D, then the climb */
  (() => {
    const wrap = $('#miles-chart'); if (!wrap) return;
    const W = [
      { p: [40, 380], d: '2022.12', t: '酷飞正式成立', pos: 'up' },
      { p: [470, 372], d: '2025.04', t: '完成天使轮<br>3,000 万融资', pos: 'up' },
      { p: [760, 316], d: '2025.09', t: 'Urban 飞行首秀', pos: 'down' },
      { p: [1040, 236], d: '2026.02', t: 'Urban 亮相央视春晚', pos: 'down' },
      { p: [1310, 140], d: '2026.07', t: 'EAA AirVenture 登陆美国市场<br>首架海外交付', pos: 'down', w: 360 },
      { p: [1580, 52], d: '2026.10', t: '受中马大使馆邀请<br>马尔代夫首飞', pos: 'downleft' },
    ];
    const pts = W.map((w) => w.p);
    const d = catmull(pts);
    $('#mpath').setAttribute('d', d); $('#mpath-bg').setAttribute('d', d);
    const path = $('#mpath'); const L = path.getTotalLength();
    // arc-length position of each waypoint
    const at = W.map((w) => { let best = 0, bd = 1e9; for (let s = 0; s <= L; s += 2) { const q = path.getPointAtLength(s); const dd = (q.x - w.p[0]) ** 2 + (q.y - w.p[1]) ** 2; if (dd < bd) { bd = dd; best = s; } } return best; });
    const dots = [], labs = [];
    W.forEach((w) => {
      const dot = document.createElement('div'); dot.className = 'dot'; dot.style.left = w.p[0] + 'px'; dot.style.top = w.p[1] + 'px'; wrap.appendChild(dot); dots.push(dot);
      const lab = document.createElement('div'); lab.className = 'wp' + (w.pos === 'up' ? ' up' : '') + (w.pos === 'downleft' ? ' left' : '');
      lab.style.left = (w.pos === 'downleft' ? w.p[0] + 12 : w.p[0]) + 'px';
      lab.style.top = (w.pos === 'up' ? w.p[1] - 26 : w.p[1] + 26) + 'px';
      if (w.w) lab.style.width = w.w + 'px';
      lab.innerHTML = `<div class="d">${w.d}</div><div class="t">${w.t}</div>`; wrap.appendChild(lab); labs.push(lab);
    });
    const craft = document.createElement('div'); craft.className = 'craft o';
    craft.innerHTML = '<svg viewBox="0 0 44 44" width="44" height="44"><use href="#quad"/></svg>'; wrap.appendChild(craft);
    let raf = 0;
    function set(s) {
      path.style.strokeDasharray = `${L}`; path.style.strokeDashoffset = `${L - s}`;
      const q = path.getPointAtLength(s), q2 = path.getPointAtLength(Math.min(L, s + 1));
      const ang = Math.atan2(q2.y - q.y, q2.x - q.x) * 180 / Math.PI;
      craft.style.transform = `translate(${q.x}px, ${q.y}px) rotate(${ang + 45}deg)`;
      at.forEach((a, k) => { const on = s >= a - 1; dots[k].classList.toggle('on', on); labs[k].classList.toggle('on', on); });
    }
    hooks['s-miles'] = {
      enter() {
        cancelAnimationFrame(raf); set(0);
        const t0 = performance.now() + 700, dur = 3600;
        const step = (now) => { const p = Math.min(1, Math.max(0, (now - t0) / dur)); const e = p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; set(e * L); if (p < 1) raf = requestAnimationFrame(step); };
        raf = requestAnimationFrame(step);
      },
      leave() { cancelAnimationFrame(raf); },
    };
    set(L); // complete at rest (overview, no-JS thumbnail)
  })();

  /* 06 market: price axis */
  (() => {
    const box = $('#mkt-axis'); if (!box) return;
    const Wd = 1040, x = (v) => (v - 80) / 120 * Wd;
    const s = svgEl('svg', { viewBox: `0 0 ${Wd} 230`, width: Wd, height: 230 }, box); s.style.overflow = 'visible';
    svgEl('line', { x1: 0, y1: 120, x2: Wd, y2: 120, stroke: 'rgba(238,236,232,.4)', 'stroke-width': 1.5 }, s);
    for (let v = 80; v <= 200; v += 20) {
      svgEl('line', { x1: x(v), y1: 114, x2: x(v), y2: 126, stroke: 'rgba(238,236,232,.5)' }, s);
      const t = svgEl('text', { x: x(v), y: 148, 'text-anchor': 'middle', class: 'tick' }, s); t.textContent = `$${v}K`;
    }
    const band = svgEl('g', {}, s);
    const grad = svgEl('linearGradient', { id: 'bandg', x1: 0, x2: 1 }, svgEl('defs', {}, s));
    svgEl('stop', { offset: 0, 'stop-color': '#ff5a00', 'stop-opacity': .35 }, grad); svgEl('stop', { offset: 1, 'stop-color': '#ff5a00', 'stop-opacity': .9 }, grad);
    const rect = svgEl('rect', { x: x(99), y: 162, width: x(188) - x(99), height: 22, fill: 'url(#bandg)' }, band);
    [[99, 'ST $99K', 'start'], [168, 'Pro $168K', 'middle'], [188, 'Urban $188K', 'end']].forEach(([v, l, an]) => {
      svgEl('line', { x1: x(v), y1: 156, x2: x(v), y2: 190, stroke: '#ffffff', 'stroke-width': 2.5 }, band);
      const t = svgEl('text', { x: x(v) + (an === 'start' ? -2 : an === 'end' ? 2 : 0), y: 216, 'text-anchor': an, fill: '#eeece8', 'font-family': 'JetBrains Mono, monospace', 'font-size': 16, 'font-weight': 600 }, band); t.textContent = l;
    });
    const t0 = svgEl('text', { x: x(99) - 14, y: 179, 'text-anchor': 'end', fill: '#ff5a00', 'font-family': 'Archivo, sans-serif', 'font-size': 18, 'font-weight': 800, 'letter-spacing': 1 }, band); t0.textContent = 'COOLFLY';
    const marks = [[148, 'Jetson ONE', '$148K'], [190, 'Pivotal Helix', '$190K']].map(([v, n, p]) => {
      const g = svgEl('g', {}, s);
      svgEl('line', { x1: x(v), y1: 58, x2: x(v), y2: 120, stroke: 'rgba(238,236,232,.7)', 'stroke-width': 1.5, 'stroke-dasharray': '3 4' }, g);
      svgEl('circle', { cx: x(v), cy: 120, r: 7, fill: '#eeece8' }, g);
      const t = svgEl('text', { x: x(v), y: 36, 'text-anchor': 'middle', fill: '#eeece8', 'font-family': 'Archivo, sans-serif', 'font-size': 20, 'font-weight': 700 }, g);
      t.textContent = `${n} · ${p}`; return g;
    });
    hooks['s-market'] = {
      enter() {
        band.animate([{ opacity: 0, transform: 'translateY(16px)' }, { opacity: 1, transform: 'none' }], { duration: 900, delay: 700, fill: 'both', easing: 'cubic-bezier(.16,1,.3,1)' });
        rect.animate([{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }], { duration: 1300, delay: 800, fill: 'both', easing: EASE });
        marks.forEach((g, k) => g.animate([{ opacity: 0, transform: 'translateY(-24px)' }, { opacity: 1, transform: 'none' }], { duration: 800, delay: 450 + k * 180, fill: 'both', easing: 'cubic-bezier(.16,1,.3,1)' }));
      },
    };
    rect.style.transformBox = 'fill-box'; rect.style.transformOrigin = 'left center';
  })();

  /* 09 Dream Pro: live 3D */
  (() => {
    const sec = $('#s-pro'); if (!sec) return;
    const canvas = $('#pro3d'), loader = $('#pro-loader'), layer = $('#pro-hs');
    const SPOTS = [
      { k: 'chute', en: 'PARACHUTE', cn: '整机降落伞', dx: 110, dy: -60 },
      { k: 'sensor', en: 'SENSING', cn: '激光雷达 + 视觉避障', dx: -300, dy: -70 },
      { k: 'motor', en: 'PROPULSION', cn: '四轴八桨 · 冗余动力', dx: 70, dy: -110 },
      { k: 'bags', en: 'AIRBAGS', cn: '底部安全气囊', dx: -250, dy: 90 },
      { k: 'skid', en: 'LANDING GEAR', cn: '双滑橇起落架', dx: 80, dy: 90 },
    ];
    const els = SPOTS.map((s) => {
      const g = document.createElement('div'); g.className = 'hs'; g.style.opacity = 0;
      g.innerHTML = `<div class="ln"></div><div class="pt"></div><div class="lb"><small>${s.en}</small>${s.cn}</div>`;
      layer.appendChild(g); return { s, g, ln: $('.ln', g), pt: $('.pt', g), lb: $('.lb', g) };
    });
    let dream = null, loading = null, shown = false;
    const CX = 520, CY = 60, CW = 1400;
    function place(out) {
      const k = canvas.getBoundingClientRect().width / CW || 1;
      els.forEach(({ s, g, ln, pt, lb }) => {
        const o = out[s.k]; if (!o) return;
        const x = CX + o.x / k, y = CY + o.y / k;
        const lx = x + s.dx, ly = y + s.dy;
        pt.style.left = x + 'px'; pt.style.top = y + 'px';
        const lw = lb.offsetWidth, lh = lb.offsetHeight;
        const ax = s.dx < 0 ? lx + lw : lx, ay = ly + lh / 2;
        lb.style.left = lx + 'px'; lb.style.top = ly + 'px';
        const len = Math.hypot(ax - x, ay - y), ang = Math.atan2(ay - y, ax - x);
        ln.style.left = x + 'px'; ln.style.top = y + 'px'; ln.style.width = len + 'px'; ln.style.transform = `rotate(${ang}rad)`;
        g.style.opacity = shown && o.vis ? 1 : 0;
      });
    }
    function load() {
      if (loading) return loading;
      const addScript = (src) => new Promise((ok, fail) => { const e = document.createElement('script'); e.src = src; e.onload = ok; e.onerror = () => fail(new Error('load ' + src)); document.head.appendChild(e); });
      const steps = ['js/draco-decoder.js', 'assets/model/dream-lite.glb.js', 'js/dream3d.bundle.js'];
      let chain = Promise.resolve();
      steps.forEach((src, k) => { chain = chain.then(() => addScript(src)).then(() => { $('span', loader).textContent = Math.round((k + 1) / steps.length * 80); }); });
      loading = chain.then(() => window.Dream3D.createDream(canvas, {
        onProgress: (p) => { $('span', loader).textContent = Math.round(80 + p * 20); },
        onFrame: place,
      })).then((d) => { dream = d; loader.style.display = 'none'; return d; })
        .catch((e) => { console.warn('3D unavailable', e); sec.classList.add('no3d'); loader.style.display = 'none'; });
      return loading;
    }
    $$('.views button', sec).forEach((b) => b.addEventListener('click', (e) => {
      e.stopPropagation();
      $$('.views button', sec).forEach((x) => x.classList.toggle('on', x === b));
      dream && dream.setView(b.dataset.view);
    }));
    hooks['s-pro'] = {
      enter() {
        shown = false;
        load().then((d) => {
          if (!d || !sec.classList.contains('active') && !sec.classList.contains('anim')) return;
          d.jump('low'); d.start(); d.setView('hero');
          $$('.views button', sec).forEach((x) => x.classList.toggle('on', x.dataset.view === 'hero'));
          setTimeout(() => { shown = true; }, 1400);
        });
      },
      leave() { shown = false; dream && dream.stop(); els.forEach((e) => (e.g.style.opacity = 0)); },
    };
    // warm the model while the previous slide is up
    hooks['s-pro'].preload = load;
  })();

  /* 12 NA80: fault injection on IMU A2 → unit A out, unit B takes over */
  (() => {
    const sec = $('#s-na80'); if (!sec) return;
    const A = $('#fcuA'), B = $('#fcuB'), msg = $('#na80-msg'), btn = $('#na80-inject');
    const busA = $('#busA'), busB = $('#busB');
    let timers = [];
    const clear = () => { timers.forEach(clearTimeout); timers = []; };
    function reset() {
      clear();
      A.className = 'fcu a active'; B.className = 'fcu b';
      $('h4 i', A).className = 'st-act'; $('h4 i', A).textContent = 'ACTIVE';
      $('h4 i', B).className = 'st-sby'; $('h4 i', B).textContent = 'STANDBY';
      $$('.imu', sec).forEach((x) => x.classList.remove('bad'));
      busA.classList.add('live'); busB.classList.remove('live');
      msg.classList.remove('warn'); msg.textContent = '● SYSTEM NOMINAL · 双通道在线';
    }
    function fault() {
      reset();
      const imu = $$('.imu', A)[1];
      imu.classList.add('bad'); msg.classList.add('warn'); msg.textContent = '● IMU-A2 异常 · 交叉校验识别';
      timers.push(setTimeout(() => {
        A.className = 'fcu a fault'; $('h4 i', A).className = 'st-flt'; $('h4 i', A).textContent = 'FAULT';
        B.className = 'fcu b active'; $('h4 i', B).className = 'st-act'; $('h4 i', B).textContent = 'ACTIVE';
        busA.classList.remove('live'); busB.classList.add('live');
        msg.classList.remove('warn'); msg.textContent = '● 已切换至 FCU-B · 毫秒级完成';
      }, 1100));
      timers.push(setTimeout(reset, 6500));
    }
    btn.addEventListener('click', (e) => { e.stopPropagation(); fault(); });
    reset();
    hooks['s-na80'] = { enter() { reset(); timers.push(setTimeout(fault, 3000)); }, leave: reset };
  })();

  /* 15 insurance: delivery loop */
  (() => {
    const box = $('#ins-loop'); if (!box) return;
    const steps = ['整机交付', '标准培训', '一体式保险', '维护服务', '经销商网络'];
    const xs = steps.map((_, k) => 90 + k * 268);
    const s = svgEl('svg', { viewBox: '0 0 1624 150', width: 1624, height: 150 }, box);
    const d = `M ${xs[0]} 52 H ${xs[4]} Q ${xs[4] + 50} 52 ${xs[4] + 50} 92 Q ${xs[4] + 50} 132 ${xs[4]} 132 H ${xs[0]} Q ${xs[0] - 50} 132 ${xs[0] - 50} 92 Q ${xs[0] - 50} 52 ${xs[0]} 52 Z`;
    svgEl('path', { d, fill: 'none', stroke: 'rgba(18,20,24,.25)', 'stroke-width': 2 }, s);
    const p = svgEl('path', { d, fill: 'none', stroke: '#ff5a00', 'stroke-width': 3, 'stroke-dasharray': '120 2600', id: 'insp' }, s);
    p.animate([{ strokeDashoffset: 0 }, { strokeDashoffset: -2700 }], { duration: 7000, iterations: Infinity });
    xs.forEach((x) => svgEl('circle', { cx: x, cy: 52, r: 6, fill: '#121418' }, s));
    steps.forEach((t, k) => { const e = document.createElement('div'); e.className = 'stp'; e.style.left = xs[k] + 'px'; e.style.top = '8px'; e.textContent = t; box.appendChild(e); });
    const r = document.createElement('div'); r.className = 'res'; r.style.top = '74px'; r.textContent = '→ 可复制的个人飞行器用户交付闭环'; box.appendChild(r);
  })();

  /* 18 traction: donut */
  (() => {
    const s = $('#tr-donut'); if (!s) return;
    const R = 150, C = 2 * Math.PI * R, gap = 6;
    const segs = [[73, '#eeece8'], [18, '#4a4f58'], [9, '#ff5a00']];
    svgEl('circle', { r: R, fill: 'none', stroke: 'rgba(238,236,232,.07)', 'stroke-width': 54 }, s);
    let acc = 0; const arcs = [];
    segs.forEach(([v, c]) => {
      const len = C * v / 100 - gap;
      const e = svgEl('circle', { r: R, class: 'seg', stroke: c, 'stroke-dasharray': `${len} ${C}`, 'stroke-dashoffset': -acc, transform: 'rotate(-90)' }, s);
      arcs.push([e, len]); acc += C * v / 100;
    });
    hooks['s-traction'] = {
      enter() { arcs.forEach(([e, len], k) => e.animate([{ strokeDasharray: `0 ${C}` }, { strokeDasharray: `${len} ${C}` }], { duration: 1200, delay: 650 + k * 260, fill: 'both', easing: EASE })); },
    };
  })();

  /* 19 users: auto-cycling panels */
  (() => {
    const box = $('#users-panels'); if (!box) return;
    const ps = $$('.pnl', box); let k = 0, t = 0;
    const set = (i) => { k = i; ps.forEach((p, j) => p.classList.toggle('on', j === i)); };
    const loop = () => { clearInterval(t); t = setInterval(() => set((k + 1) % ps.length), 4200); };
    ps.forEach((p, i) => { p.addEventListener('mouseenter', () => { set(i); loop(); }); p.addEventListener('click', (e) => { e.stopPropagation(); set(i); loop(); }); });
    hooks['s-users'] = { enter() { set(0); setTimeout(loop, 600); }, leave() { clearInterval(t); } };
  })();

  /* 22 business model: arcs out of Hangzhou */
  (() => {
    const box = $('#biz-map'); if (!box) return;
    const s = $('svg', box), W = 1180, H = 588;
    const P = (fx, fy) => [fx * W, fy * H];
    const hq = P(0.798, 0.478);
    const mk = [
      ['美国', P(0.185, 0.42)], ['加拿大', P(0.255, 0.285)], ['法国', P(0.468, 0.362)], ['中东', P(0.622, 0.505)], ['柬埔寨', P(0.752, 0.592)], ['巴西', P(0.33, 0.70)],
    ];
    const arcs = mk.map(([, p], k) => {
      const mx = (hq[0] + p[0]) / 2, my = (hq[1] + p[1]) / 2, dist = Math.hypot(hq[0] - p[0], hq[1] - p[1]);
      const d = `M${hq[0]} ${hq[1]} Q ${mx} ${my - dist * 0.38} ${p[0]} ${p[1]}`;
      const a = svgEl('path', { d, class: 'arc' }, s);
      const dot = svgEl('circle', { r: 4, fill: '#ffd1b3' }, s);
      const am = svgEl('animateMotion', { dur: `${2.6 + k * 0.3}s`, repeatCount: 'indefinite', path: d, begin: `${k * 0.4}s` }, dot);
      return a;
    });
    const add = (name, p, cls, sub) => {
      const e = document.createElement('div'); e.className = 'mk ' + (cls || ''); e.style.left = p[0] + 'px'; e.style.top = p[1] + 'px';
      e.innerHTML = `<i></i><span>${name}${sub ? `<small>${sub}</small>` : ''}</span>`; box.appendChild(e); return e;
    };
    const pins = mk.map(([n, p]) => add(n, p, n === '中东' ? 'lft' : ''));
    add('杭州总部', hq, 'hq', '研发与制造');
    hooks['s-biz'] = {
      enter() {
        arcs.forEach((a, k) => { const L = a.getTotalLength(); a.animate([{ strokeDasharray: `0 ${L}` }, { strokeDasharray: `${L} 0` }], { duration: 1400, delay: 700 + k * 160, fill: 'both', easing: EASE }); });
        pins.forEach((e, k) => e.animate([{ opacity: 0, transform: 'translate(-50%,-50%) scale(.4)' }, { opacity: 1, transform: 'translate(-50%,-50%) scale(1)' }], { duration: 600, delay: 1700 + k * 160, fill: 'both', easing: 'cubic-bezier(.16,1,.3,1)' }));
      },
    };
  })();

  /* 25 closing: slow starfield drifting down — we keep climbing */
  (() => {
    const c = $('#stars'); if (!c) return;
    const ctx = c.getContext('2d'); let raf = 0, stars = [];
    function init() { c.width = 1920; c.height = 1080; stars = Array.from({ length: 220 }, () => ({ x: Math.random() * 1920, y: Math.random() * 1080, z: Math.random() * 0.8 + 0.2 })); }
    function draw() {
      ctx.clearRect(0, 0, 1920, 1080);
      for (const s of stars) {
        s.y += s.z * 0.9; if (s.y > 1080) { s.y = 0; s.x = Math.random() * 1920; }
        ctx.globalAlpha = s.z * 0.7; ctx.fillStyle = s.z > 0.92 ? '#ff8a4c' : '#eeece8';
        ctx.fillRect(s.x, s.y, s.z * 2.2, s.z * 2.2 + s.z * 6);
      }
      raf = requestAnimationFrame(draw);
    }
    init();
    hooks['s-close'] = { enter() { cancelAnimationFrame(raf); draw(); }, leave() { cancelAnimationFrame(raf); } };
  })();

  /* preload the 3D model one slide ahead */
  const proIdx = slides.findIndex((s) => s.id === 's-pro');
  const origWarm = warm;
  warm = function (i) { origWarm(i); if (proIdx >= 0 && Math.abs(i - proIdx) <= 1) hooks['s-pro']?.preload?.(); };

  /* ---------- boot ---------- */
  const m = location.hash.match(/slide-(\d+)/);
  const start = m ? Math.max(0, Math.min(N - 1, +m[1] - 1)) : 0;
  go(start, { instant: true });
  window.deck = { go, next, prev, get index() { return cur; }, slides, overview: toggleOverview };
})();
