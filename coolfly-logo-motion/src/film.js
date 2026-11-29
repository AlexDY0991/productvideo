// CoolFly logo ident + reusable Ending. Canvas 2D, deterministic: window.__seek(t) is a pure function of t.
// Query: seg=full|ident|ending · mark=1|0 (symbol on/off) · fmt=16x9|9x16 · under=black|white (standalone ending plate,
// used for alpha matting) · t=<s> (preview a still in a normal browser).
(() => {
  'use strict';
  const Q = new URLSearchParams(location.search);
  const SEG = Q.get('seg') || 'full';
  const MARK = Q.get('mark') !== '0';
  const FMT = Q.get('fmt') || '16x9';
  const UNDER = Q.get('under') || 'black';
  const VERT = FMT === '9x16';
  const W = VERT ? 1080 : 1920, H = VERT ? 1920 : 1080;
  const TL = window.TL, TI = TL.ident, TE = TL.ending, FPS = TL.fps;
  const ID = TL.identDur, ED = TL.endDur;
  const DUR = SEG === 'full' ? ID + ED : SEG === 'ident' ? ID : ED;
  const LG = window.LOGO;

  const cv = document.getElementById('c');
  cv.width = W; cv.height = H;
  const ctx = cv.getContext('2d');
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };

  // ------------------------------------------------------------------ helpers
  const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
  const lerp = (a, b, u) => a + (b - a) * u;
  const prog = (t, t0, t1) => clamp((t - t0) / (t1 - t0));
  const gauss = (t, c, w) => Math.exp(-(((t - c) / w) ** 2));
  const kick = (t, t0, tau) => (t < t0 ? 0 : (1 - Math.exp(-(t - t0) / 0.018)) * Math.exp(-(t - t0) / tau));
  function bez(x1, y1, x2, y2) {
    const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
    const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
    const sx = (u) => ((ax * u + bx) * u + cx) * u, sy = (u) => ((ay * u + by) * u + cy) * u;
    return (x) => {
      if (x <= 0) return 0; if (x >= 1) return 1;
      let lo = 0, hi = 1, u = x;
      for (let i = 0; i < 48; i++) { u = (lo + hi) / 2; if (sx(u) < x) lo = u; else hi = u; }
      return sy(u);
    };
  }
  const E = {
    lin: (x) => x,
    cam: bez(0.76, 0, 0.24, 1),       // camera push / pull
    follow: bez(0.55, 0, 0.25, 1),
    soft: bez(0.37, 0, 0.63, 1),
    snap: bez(0.25, 0.1, 0, 1),        // snap pull-back
    enter: bez(0.16, 1, 0.3, 1),       // expo-like entry
    wipe: bez(0.5, 0, 0.12, 1),
    expo: (x) => (x >= 1 ? 1 : (1 - Math.pow(2, -10 * x)) / (1 - Math.pow(2, -10))),
    quint: (x) => 1 - Math.pow(1 - x, 5),
    cubOut: (x) => 1 - Math.pow(1 - x, 3),
    quadIn: (x) => x * x,
    cubIn: (x) => x * x * x,
  };
  function monotone(xs, ys, m0) {
    const n = xs.length, d = [], m = new Array(n);
    for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
    m[0] = m0 != null ? m0 : d[0]; m[n - 1] = d[n - 2];
    for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
    for (let i = 0; i < n - 1; i++) {
      if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
      const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
      if (s > 9) { const k = 3 / Math.sqrt(s); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]; }
    }
    return (x) => {
      if (x <= xs[0]) return ys[0];
      if (x >= xs[n - 1]) return ys[n - 1] + m[n - 1] * (x - xs[n - 1]);
      let i = 0; while (i < n - 2 && x > xs[i + 1]) i++;
      const h = xs[i + 1] - xs[i], u = (x - xs[i]) / h, u2 = u * u, u3 = u2 * u;
      return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];
    };
  }
  const cubic = (p0, p1, p2, p3, n = 80) => {
    const f = (u) => { const v = 1 - u; return [v * v * v * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u * u * u * p3[0], v * v * v * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u * u * u * p3[1]]; };
    f.n = n; return f;
  };
  const line = (a, b) => { const f = (u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u)]; f.n = 24; return f; };
  function makePath(segs) {
    const pts = [], bnd = [0];
    segs.forEach((f, si) => { for (let i = si === 0 ? 0 : 1; i <= f.n; i++) pts.push(f(i / f.n)); bnd.push(pts.length - 1); });
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const Lt = cum[cum.length - 1];
    const idx = (s) => { let lo = 0, hi = cum.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= s) lo = m; else hi = m; } return lo; };
    const at = (s) => { s = clamp(s, 0, Lt); const i = idx(s), j = Math.min(i + 1, pts.length - 1); const u = (s - cum[i]) / ((cum[j] - cum[i]) || 1); return [lerp(pts[i][0], pts[j][0], u), lerp(pts[i][1], pts[j][1], u)]; };
    return { pts, cum, L: Lt, bounds: bnd.map((i) => cum[i]), at, idx };
  }

  // ------------------------------------------------------------------ palette (VI: Engineering Black #1D1D1F, CoolFly Orange #FF5A00, Fog #F4F5F7)
  const COL = { white: '#F4F5F7', orange: '#FF5A00', label: '#8E949D', line: '206,211,221' };
  const fillOf = (c) => (c === 'o' ? COL.orange : COL.white);

  // ------------------------------------------------------------------ logo paths
  const P = {};
  for (const k in LG.parts) P[k] = new Path2D(LG.parts[k].d);
  const UNION = new Path2D();
  ['chip', 'bar1', 'bar2', 'v', 'C1', 'C2', 'o1', 'o2', 'l1', 'Fmain', 'Ftop', 'l2', 'y1', 'y2'].forEach((k) => { if (MARK || !['chip', 'bar1', 'bar2', 'v'].includes(k)) UNION.addPath(P[k]); });

  // ------------------------------------------------------------------ offscreen layers
  const [bgCv, bgX] = mk(W, H);
  const GS = 0.25;
  const [gCv, gX] = mk(Math.round(W * GS), Math.round(H * GS));
  const [gbA, gbAX] = mk(gCv.width, gCv.height);
  const [gbB, gbBX] = mk(Math.round(W / 8), Math.round(H / 8));
  const [enCv, enX] = mk(W, H);
  const [trCv, trX] = mk(W, H);
  const grainTiles = [];

  function buildStatic() {
    const cx = W * 0.5, cy = H * (VERT ? 0.47 : 0.46);
    const g = bgX.createRadialGradient(cx, cy, 0, cx, cy, Math.hypot(W, H) * 0.6);
    g.addColorStop(0, '#2A2B30'); g.addColorStop(0.45, '#1D1D1F'); g.addColorStop(1, '#0B0B0D');
    bgX.fillStyle = g; bgX.fillRect(0, 0, W, H);
    let seed = 20261129;
    const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    for (let k = 0; k < 6; k++) {
      const [c, x] = mk(256, 256); const id = x.createImageData(256, 256);
      for (let i = 0; i < id.data.length; i += 4) { const v = clamp(128 + (rnd() + rnd() + rnd() - 1.5) * 110, 0, 255); id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
      x.putImageData(id, 0, 0); grainTiles.push(c);
    }
  }
  function drawGrain(c, t, amt = 0.075) {
    const f = Math.floor(t * FPS + 1e-4);
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
    c.globalCompositeOperation = 'overlay'; c.globalAlpha = amt;
    c.fillStyle = c.createPattern(grainTiles[f % grainTiles.length], 'repeat');
    c.translate(-((f * 97) % 256), -((f * 57) % 256));
    c.fillRect(0, 0, W + 256, H + 256);
    c.restore();
  }
  function glowBegin() { gX.setTransform(1, 0, 0, 1, 0, 0); gX.globalCompositeOperation = 'source-over'; gX.globalAlpha = 1; gX.clearRect(0, 0, gCv.width, gCv.height); }
  function glowEnd(c, strength = 1) {
    gbAX.setTransform(1, 0, 0, 1, 0, 0); gbAX.clearRect(0, 0, gbA.width, gbA.height);
    gbAX.filter = 'blur(2.2px)'; gbAX.drawImage(gCv, 0, 0); gbAX.filter = 'none';
    gbBX.setTransform(1, 0, 0, 1, 0, 0); gbBX.clearRect(0, 0, gbB.width, gbB.height);
    gbBX.filter = 'blur(4px)'; gbBX.drawImage(gCv, 0, 0, gbB.width, gbB.height); gbBX.filter = 'none';
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
    c.globalCompositeOperation = 'lighter'; c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high';
    c.globalAlpha = 0.8 * strength; c.drawImage(gbA, 0, 0, W, H);
    c.globalAlpha = 0.7 * strength; c.drawImage(gbB, 0, 0, W, H);
    c.restore();
  }

  // camera: world = VI page coordinates; cam = {x, y, z, sx, sy}
  function setCam(c, cam, k = 1) { const z = cam.z * k; c.setTransform(z, 0, 0, z, (W / 2 + cam.sx) * k - cam.x * z, (H / 2 + cam.sy) * k - cam.y * z); }
  const toScr = (cam, x, y) => [W / 2 + cam.sx + (x - cam.x) * cam.z, H / 2 + cam.sy + (y - cam.y) * cam.z];

  // ------------------------------------------------------------------ choreography geometry
  // A (mark=1): the dot builds the symbol (orange bar + V). B (mark=0, wordmark only): the same gesture draws the "C".
  const S0A = [483.26, 526.4];
  const S0 = MARK ? S0A : [757, 507];  // rotor hub = launch point
  const OFF = [S0[0] - S0A[0], S0[1] - S0A[1]];
  const R_DOT = 10;
  const B = { enter: [850, 230], corner: [713, 566], impact: [812, 568], zipEnd: [834, 538], hop: 230 };
  const C2_EDGE = (y) => 730.88 - 0.41113 * (y - 551.55);   // right edge of the C's stroke
  let FL, DIVE;                       // paths, built in init
  const ENTER_X0 = 1090, CORNER = [366, LG.pts.bar2Cy];
  const IMPACT = [439.6, 624], ZIP_END = [476, 525];
  const LAND = [LG.pts.fStemBottom[0], LG.pts.fStemBottom[1] - R_DOT * 0.9];
  const HOP_H = 270;

  function buildPaths() {
    const o = (x, y) => [x + OFF[0], y + OFF[1]];
    const loop = (a0, a1) => { const f = (u) => { const th = lerp(a0, a1, u); return o(880 + 100 * Math.sin(th) + 70 * th / (2 * Math.PI), 55 + 120 * Math.cos(th)); }; f.n = 90; return f; };
    FL = makePath([
      cubic(o(S0A[0], S0A[1]), o(S0A[0], 420), o(505, 262), o(560, 215)),
      cubic(o(560, 215), o(600, 175), o(760, 175), o(880, 175)),
      loop(0, Math.PI), loop(Math.PI, 2 * Math.PI),
      cubic(o(950, 175), o(1080, 175), o(1250, 330), o(1380, 560)),
      cubic(o(1380, 560), o(1484, 744), o(1800, 880), o(2120, 940)),
    ]);
    const k = TI.flightKeys;
    FL.s = monotone(k, FL.bounds, 0);
    FL.nodes = [{ s: FL.bounds[1] }, { s: FL.bounds[3] }, { s: lerp(FL.bounds[4], FL.bounds[5], 0.55) }];
    FL.nodes.forEach((n) => { n.p = FL.at(n.s); let lo = k[0], hi = k[k.length - 1]; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (FL.s(m) < n.s) lo = m; else hi = m; } n.t = lo; n.lab = LG.viLabel(n.p[0], n.p[1]); });
    DIVE = makePath([cubic(CORNER, [372, 500], [386, 508], [395, 522], 30), line([395, 522], IMPACT)]);
  }

  // dot pose: {x, y, vis, r, sq, sqAng}; sq > 1 = flattened along sqAng
  function dotPose(t) {
    const T = TI;
    if (t < T.ignite) return { x: S0[0], y: S0[1], vis: 0, r: 0 };
    if (t < T.launch) {
      const ign = E.expo(prog(t, T.ignite, T.ignite + 0.32));
      let r = R_DOT * ign;
      for (const tp of T.pulses) r *= 1 + 0.32 * gauss(t, tp + 0.03, 0.055);
      const a = E.soft(prog(t, 1.6, 1.97));
      return { x: S0[0], y: S0[1] + 5 * a, vis: ign, r, sq: 1 + 0.5 * a, sqAng: 0 };
    }
    const kEnd = T.flightKeys[T.flightKeys.length - 1];
    if (t < kEnd + 0.12) { const p = FL.at(FL.s(t)); return { x: p[0], y: p[1], vis: 1, r: R_DOT }; }
    if (!MARK && t < T.hopLand) return dotPoseB(t);
    if (t < T.dotEnter[0]) return { x: ENTER_X0, y: CORNER[1], vis: 0, r: R_DOT };
    if (t < T.dotEnter[1]) return { x: lerp(ENTER_X0, CORNER[0], E.expo(prog(t, T.dotEnter[0], T.dotEnter[1]))), y: CORNER[1], vis: 1, r: R_DOT };
    if (t < T.dive[0]) { const u = prog(t, T.dotEnter[1], T.dive[0]); return { x: CORNER[0] - 1.5 * Math.sin(Math.PI * u), y: CORNER[1], vis: 1, r: R_DOT, sq: 1 + 0.35 * Math.sin(Math.PI * u), sqAng: Math.PI / 2 }; }
    if (t < T.apex) { const p = DIVE.at(DIVE.L * E.quadIn(prog(t, T.dive[0], T.apex))); return { x: p[0], y: p[1], vis: 1, r: R_DOT }; }
    if (t < T.zip[0]) { const u = prog(t, T.apex, T.zip[0]); return { x: IMPACT[0], y: IMPACT[1] + 2 * Math.sin(Math.PI * u), vis: 1, r: R_DOT, sq: 1 + 0.6 * Math.sin(Math.PI * Math.sqrt(u)), sqAng: 0 }; }
    if (t < T.zip[1]) { const u = prog(t, T.zip[0], T.zip[1]); return { x: lerp(IMPACT[0], ZIP_END[0], u), y: lerp(IMPACT[1], ZIP_END[1], u), vis: 1, r: R_DOT }; }
    if (t < T.hopLand) {
      const u = prog(t, T.zip[1], T.hopLand);
      return { x: lerp(ZIP_END[0], LAND[0], u), y: ZIP_END[1] + (LAND[1] - ZIP_END[1]) * u - 4 * HOP_H * u * (1 - u), vis: 1, r: R_DOT };
    }
    const u = prog(t, T.hopLand, T.hopLand + 0.16);
    return { x: LAND[0], y: LAND[1] + 3 * Math.sin(Math.PI * clamp(u * 1.6)), vis: 1 - E.soft(prog(t, T.hopLand + 0.05, T.hopLand + 0.17)), r: R_DOT * (1 - 0.35 * u), sq: 1 + 0.7 * Math.sin(Math.PI * clamp(u * 1.4)), sqAng: 0 };
  }
  function dotPoseB(t) {
    const T = TI;
    if (t < T.dotEnter[0]) return { x: B.enter[0], y: B.enter[1], vis: 0, r: R_DOT };
    if (t < T.dotEnter[1]) { const e = E.expo(prog(t, T.dotEnter[0], T.dotEnter[1])); return { x: lerp(B.enter[0], B.corner[0], e), y: lerp(B.enter[1], B.corner[1], e), vis: 1, r: R_DOT }; }
    if (t < T.dive[0]) { const u = prog(t, T.dotEnter[1], T.dive[0]); return { x: B.corner[0], y: B.corner[1] + 1.5 * Math.sin(Math.PI * u), vis: 1, r: R_DOT, sq: 1 + 0.35 * Math.sin(Math.PI * u), sqAng: 0 }; }
    if (t < T.apex) { const e = E.quadIn(prog(t, T.dive[0], T.apex)); return { x: lerp(B.corner[0], B.impact[0], e), y: lerp(B.corner[1], B.impact[1], e), vis: 1, r: R_DOT }; }
    if (t < T.zip[0]) { const u = prog(t, T.apex, T.zip[0]); return { x: B.impact[0] + 2 * Math.sin(Math.PI * u), y: B.impact[1], vis: 1, r: R_DOT, sq: 1 + 0.6 * Math.sin(Math.PI * Math.sqrt(u)), sqAng: Math.PI / 2 }; }
    if (t < T.zip[1]) { const u = prog(t, T.zip[0], T.zip[1]); return { x: lerp(B.impact[0], B.zipEnd[0], u), y: lerp(B.impact[1], B.zipEnd[1], u), vis: 1, r: R_DOT }; }
    const u = prog(t, T.zip[1], T.hopLand);
    return { x: lerp(B.zipEnd[0], LAND[0], u), y: B.zipEnd[1] + (LAND[1] - B.zipEnd[1]) * u - 4 * B.hop * u * (1 - u), vis: 1, r: R_DOT };
  }
  function dotState(t) {
    const a = dotPose(t), dt = 1 / 240, b = dotPose(t - dt);
    a.vx = (a.x - b.x) / dt; a.vy = (a.y - b.y) / dt; a.speed = b.vis > 0 && a.vis > 0 ? Math.hypot(a.vx, a.vy) : 0;
    return a;
  }

  // ------------------------------------------------------------------ camera (ident)
  function followFlight(t) {
    let sx = 0, sy = 0;
    for (let i = 0; i < 8; i++) { const tk = clamp(t - i * 0.05, TI.launch, 4.6); const p = FL.at(FL.s(tk)); sx += p[0]; sy += p[1]; }
    return [sx / 8, sy / 8];
  }
  const blendCam = (a, b, w) => ({ x: lerp(a.x, b.x, w), y: lerp(a.y, b.y, w), z: Math.exp(lerp(Math.log(a.z), Math.log(b.z), w)) });
  function camIdent(t) {
    const c0 = { x: S0[0], y: S0[1], z: lerp(1.55, 1.78, E.soft(prog(t, 0, 2.0))) };
    const f = followFlight(t);
    const c1 = { x: lerp(S0[0], f[0], 0.62), y: lerp(S0[1] - 40, f[1], 0.62), z: 1.0 };
    const c2 = MARK ? { x: S0[0], y: 522, z: lerp(1.86, 1.95, E.soft(prog(t, 4.95, 6.0))) } : { x: 768, y: 508, z: lerp(2.4, 2.5, E.soft(prog(t, 4.95, 6.0))) };
    const c3 = MARK ? { x: 960, y: 526.4, z: lerp(1.0, 1.075, E.soft(prog(t, 7.1, 10.8))) } : { x: 1148.9, y: 526.4, z: lerp(1.3, 1.395, E.soft(prog(t, 7.1, 10.8))) };
    let c = blendCam(c0, c1, E.snap(prog(t, TI.launch, TI.launch + 0.75)));
    c = blendCam(c, c2, E.cam(prog(t, 4.12, 4.95)));
    c = blendCam(c, c3, E.cam(prog(t, 6.06, 7.18)));
    c.z *= 1 + 0.035 * kick(t, TI.apex, 0.14) + 0.012 * kick(t, TI.hopLand, 0.12) + 0.006 * kick(t, TI.bar1[1], 0.1) + (MARK ? 0.004 * kick(t, TI.chip[1], 0.1) : 0) + 0.01 * kick(t, TI.launch, 0.12);
    const sh = t < TI.apex ? 0 : Math.exp(-(t - TI.apex) / 0.11);
    c.sx = 6 * sh * Math.sin(2 * Math.PI * 17 * (t - TI.apex));
    c.sy = 5 * sh * Math.sin(2 * Math.PI * 11 * (t - TI.apex) + 1.3);
    return c;
  }

  // ------------------------------------------------------------------ world layers (ident)
  const CONS_H = MARK ? [417.17, 476.74, 516.14, 584.29, 635.70] : [430.25, 468.44, 551.55, 584.29, 622.61];
  const CONS_V = MARK ? [312.17, 440.01, 654.35, 690.05, 1607.83] : [690.05, 780.75, 1220.86, 1411.39, 1607.83];
  function consAlpha(t) {
    let a = 0.05 * E.soft(prog(t, 0.6, 1.6));
    a += 0.13 * E.cubOut(prog(t, TI.spec[0], TI.spec[0] + 0.35)) * (1 - E.soft(prog(t, TI.spec[1], TI.spec[2])));
    return a;
  }
  function drawConstruction(c, t, cam) {
    const a = consAlpha(t); if (a <= 0.002) return;
    const draw = E.cubOut(prog(t, 0.6, 1.7));
    const reach = 3000 * draw;
    c.save(); c.lineWidth = 1 / cam.z; c.strokeStyle = `rgba(${COL.line},${a})`;
    c.beginPath();
    for (const y of CONS_H) { c.moveTo(S0[0] - reach, y); c.lineTo(S0[0] + reach, y); }
    for (const x of CONS_V) { c.moveTo(x, S0[1] - reach); c.lineTo(x, S0[1] + reach); }
    c.stroke(); c.restore();
  }
  function airflowAlpha(t) { return E.soft(prog(t, TI.launch - 0.1, TI.launch + 0.7)); }
  function drawAirflow(c, t, cam, alpha, wake) {
    if (alpha <= 0.002) return;
    const z = cam.z, x0 = cam.x - (W / 2 + 60) / z, x1 = cam.x + (W / 2 + 60) / z, y0 = cam.y - (H / 2 + 80) / z, y1 = cam.y + (H / 2 + 80) / z;
    const gap = 62, step = 18 / z;
    const ws = [];
    if (wake) for (const [lag, A, sx, sy] of [[0.03, 30, 90, 34], [0.12, 24, 150, 48], [0.26, 16, 240, 62], [0.45, 9, 380, 80]]) {
      const d = dotPose(t - lag); if (d.vis > 0.01 && t - lag >= TI.launch) ws.push([d.x, d.y, A * d.vis, sx, sy]);
    }
    const dw = prog(t, TI.hopLand, TI.hopLand + 1.0), dwR = 1300 * E.cubOut(dw), dwA = 22 * (1 - dw) * (dw > 0 ? 1 : 0);
    c.save(); c.lineWidth = 1.15 / z;
    for (let yy = Math.floor(y0 / gap) * gap; yy <= y1; yy += gap) {
      const li = Math.round(yy / gap);
      const la = alpha * (0.05 + 0.03 * Math.sin(li * 2.17 + 0.7));
      c.strokeStyle = `rgba(${COL.line},${la})`;
      c.beginPath();
      for (let x = x0; x <= x1 + step; x += step) {
        let y = yy + 7 * Math.sin(x * 0.0042 + li * 0.9 + t * 0.55) + 4 * Math.sin(x * 0.011 - li * 1.7 - t * 0.8);
        for (const [px, py, A, sx, sy] of ws) { const dx = x - px, dy = y - py; const g = Math.exp(-(dx * dx) / (2 * sx * sx)); if (g < 0.002) continue; y += A * (dy / sy) * Math.exp(0.5 - (dy * dy) / (2 * sy * sy)) * g; }
        if (dwA > 0) { const dx = x - LAND[0], dy = y - LAND[1], r = Math.hypot(dx, dy) + 1e-3; y += dwA * (dy / r) * Math.exp(-((r - dwR) * (r - dwR)) / (2 * 70 * 70)); }
        if (x === x0) c.moveTo(x, y); else c.lineTo(x, y);
      }
      c.stroke();
    }
    c.restore();
  }
  // rotor angle: integral of a spin-up, precomputed (pure)
  let ROT = null;
  function buildRotor() { const dt = 1 / 600, n = Math.ceil(2.6 / dt) + 2; ROT = new Float64Array(n); let a = 0; for (let i = 0; i < n; i++) { const t = i * dt; ROT[i] = a; a += (1.4 + 34 * E.quadIn(prog(t, TI.spinUp[0], TI.spinUp[1]))) * dt; } }
  const rotA = (t) => { const f = clamp(t, 0, 2.59) * 600, i = Math.floor(f); return lerp(ROT[i], ROT[i + 1], f - i); };
  function drawRotor(c, t, cam, glow) {
    const T = TI; if (t < T.rotorDraw[0] || t > T.launch + 0.5) return;
    const burst = E.cubOut(prog(t, T.launch - 0.04, T.launch + 0.45));
    const fade = 1 - burst;
    const crouch = 1 - 0.1 * E.soft(prog(t, 1.6, 1.97));
    const radii = [64, 120, 184];
    const z = cam.z;
    c.save(); c.translate(S0[0], S0[1]);
    const breathe = 1 + 0.025 * (gauss(t, T.pulses[0] + 0.06, 0.08) + gauss(t, T.pulses[1] + 0.06, 0.08));
    radii.forEach((r0, i) => {
      const p = E.cubOut(prog(t, T.rotorDraw[0] + 0.09 * i, T.rotorDraw[1] + 0.09 * i));
      if (p <= 0) return;
      const r = r0 * crouch * breathe * (1 + 0.7 * burst * (1 + 0.3 * i));
      if (!glow) {
        c.strokeStyle = `rgba(${COL.line},${0.34 * fade})`; c.lineWidth = 1.3 / z;
        c.beginPath(); c.arc(0, 0, r, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * p); c.stroke();
      }
      if (i === 2 && !glow) { // dial ticks
        c.strokeStyle = `rgba(${COL.line},${0.22 * fade})`; c.lineWidth = 1 / z; c.beginPath();
        const n = 72;
        for (let k = 0; k < n * p; k++) { const a = -Math.PI / 2 + (k / n) * 2 * Math.PI, l = k % 6 === 0 ? 11 : 6; c.moveTo(Math.cos(a) * (r + 6), Math.sin(a) * (r + 6)); c.lineTo(Math.cos(a) * (r + 6 + l), Math.sin(a) * (r + 6 + l)); }
        c.stroke();
      }
    });
    // rotating arcs
    const pa = E.cubOut(prog(t, T.rotorDraw[0] + 0.2, T.rotorDraw[1] + 0.25));
    if (pa > 0) {
      const a = rotA(t), spin = E.quadIn(prog(t, T.spinUp[0], T.spinUp[1]));
      const r2 = radii[2] * crouch * breathe * (1 + 0.7 * burst * 1.6), r1 = radii[1] * crouch * breathe * (1 + 0.7 * burst * 1.3);
      const span = 1.55 * pa;
      // blurred rotor disc as it spins up
      if (spin > 0.02) { c.strokeStyle = glow ? `rgba(255,90,0,${0.25 * spin * fade})` : `rgba(255,90,0,${0.16 * spin * fade})`; c.lineWidth = (glow ? 6 : 2.2) / z; c.beginPath(); c.arc(0, 0, r2, 0, Math.PI * 2); c.stroke(); }
      c.lineCap = 'round';
      c.strokeStyle = `rgba(255,90,0,${fade})`; c.lineWidth = (glow ? 7 : 3.2) / z;
      c.beginPath(); c.arc(0, 0, r2, a - span, a); c.stroke();
      if (!glow) { c.strokeStyle = `rgba(150,156,166,${0.75 * fade})`; c.lineWidth = 2.4 / z; c.beginPath(); c.arc(0, 0, r1, -a * 0.62 + Math.PI, -a * 0.62 + Math.PI + 1.1 * pa); c.stroke(); }
      // phase nodes at the arc heads
      if (!glow) { c.fillStyle = `rgba(29,29,31,${fade})`; c.strokeStyle = `rgba(${COL.line},${0.9 * fade})`; c.lineWidth = 1.4 / z; c.beginPath(); c.arc(Math.cos(a) * r2, Math.sin(a) * r2, 4.5, 0, 2 * Math.PI); c.fill(); c.stroke(); }
    }
    c.restore();
    // ignition ring
    const ip = prog(t, T.ignite, T.ignite + 0.55);
    if (ip > 0 && ip < 1) { c.save(); c.strokeStyle = `rgba(255,140,60,${0.55 * (1 - ip) ** 1.5})`; c.lineWidth = (glow ? 5 : 1.6) / z; c.beginPath(); c.arc(S0[0], S0[1], 12 + 90 * E.cubOut(ip), 0, 2 * Math.PI); c.stroke(); c.restore(); }
  }
  function recordAlpha(t) { return E.soft(prog(t, TI.launch, TI.launch + 0.05)) * (1 - E.soft(prog(t, 4.12, 4.6))); }
  function drawRecord(c, t, cam, glow) {
    const a = recordAlpha(t); if (a <= 0.002 || t < TI.launch) return;
    const s = FL.s(Math.min(t, 4.6)), i = FL.idx(s);
    c.save(); c.lineCap = 'round'; c.lineJoin = 'round';
    c.strokeStyle = `rgba(255,90,0,${(glow ? 0.35 : 0.55) * a})`; c.lineWidth = (glow ? 3 : 1.6) / cam.z;
    c.beginPath(); c.moveTo(FL.pts[0][0], FL.pts[0][1]);
    for (let k = 1; k <= i; k++) c.lineTo(FL.pts[k][0], FL.pts[k][1]);
    const e = FL.at(s); c.lineTo(e[0], e[1]); c.stroke();
    if (!glow) for (const n of FL.nodes) {
      const na = a * E.cubOut(prog(t, n.t, n.t + 0.18)); if (na <= 0) continue;
      c.fillStyle = `rgba(29,29,31,${na})`; c.strokeStyle = `rgba(244,245,247,${na})`; c.lineWidth = 1.6 / cam.z;
      c.beginPath(); c.arc(n.p[0], n.p[1], 5.5, 0, 2 * Math.PI); c.fill(); c.stroke();
    }
    c.restore();
  }
  // hot trail behind the dot (time-sampled → natural spacing). Emissive: drawn opaque on black into its own layer and
  // added with 'lighter', so overlapping round caps never bead and the tail fades by colour, not alpha.
  const trailCol = (u) => {
    if (u < 0.6) { const k = Math.pow(u / 0.6, 1.25); return [255 * k, 90 * k, 0]; }
    const k = (u - 0.6) / 0.4; return [255, lerp(90, 196, k * k), lerp(0, 140, k * k)];
  };
  function drawTrail(c, t, cam, glow) {
    const T = TI;
    let span = 0.42;
    if (t > T.dotEnter[0] - 0.01) span = 0.16;
    if (t > T.zip[0]) span = 0.3;
    if (t > T.hopLand) span = Math.max(0.0, 0.3 - (t - T.hopLand) * 1.8);
    if (span <= 0.01) return;
    const N = 48; let prev = null;
    c.save(); c.lineCap = 'round';
    for (let k = N; k >= 0; k--) {
      const tk = t - span * (k / N), d = dotPose(tk);
      if (d.vis <= 0.01 || tk < T.launch) { prev = null; continue; }
      if (prev && Math.hypot(d.x - prev.x, d.y - prev.y) < 200) {
        const u = (1 - k / N) * d.vis;
        const wdt = R_DOT * 1.7 * Math.pow(u, 1.3);
        const [r, g, b] = trailCol(u);
        c.strokeStyle = glow ? `rgba(255,110,25,${0.9 * u})` : `rgb(${r | 0},${g | 0},${b | 0})`;
        c.lineWidth = Math.max(glow ? wdt * 1.8 : wdt, 0.7 / cam.z);
        c.beginPath(); c.moveTo(prev.x, prev.y); c.lineTo(d.x, d.y); c.stroke();
      }
      prev = d;
    }
    c.restore();
  }
  function trailLayer(c, t, cam) {
    trX.setTransform(1, 0, 0, 1, 0, 0); trX.fillStyle = '#000'; trX.fillRect(0, 0, W, H);
    setCam(trX, cam); drawTrail(trX, t, cam, false);
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'lighter'; c.drawImage(trCv, 0, 0); c.restore();
  }
  function drawDot(c, t, cam, glow) {
    const d = dotState(t); if (d.vis <= 0.005 || d.r <= 0.01) return;
    let rx = d.r, ry = d.r, ang = 0;
    if (d.speed > 60) { const st = 1 + clamp(d.speed / 1700, 0, 1.1); rx = d.r * st; ry = d.r / Math.sqrt(st); ang = Math.atan2(d.vy, d.vx); }
    else if (d.sq) { rx = d.r * d.sq; ry = d.r / d.sq; ang = d.sqAng || 0; }
    c.save(); c.translate(d.x, d.y); c.rotate(ang); c.scale(1, ry / rx);
    if (glow) {
      const R = rx * 3.2, g = c.createRadialGradient(0, 0, 0, 0, 0, R);
      g.addColorStop(0, `rgba(255,190,140,${d.vis})`); g.addColorStop(0.35, `rgba(255,100,20,${0.8 * d.vis})`); g.addColorStop(1, 'rgba(255,90,0,0)');
      c.fillStyle = g; c.beginPath(); c.arc(0, 0, R, 0, 2 * Math.PI); c.fill();
    } else {
      const g = c.createRadialGradient(-rx * 0.2, -rx * 0.25, 0, 0, 0, rx);
      g.addColorStop(0, `rgba(255,246,236,${d.vis})`); g.addColorStop(0.45, `rgba(255,170,110,${d.vis})`); g.addColorStop(1, `rgba(255,90,0,${d.vis})`);
      c.fillStyle = g; c.beginPath(); c.arc(0, 0, rx, 0, 2 * Math.PI); c.fill();
    }
    c.restore();
  }
  function drawShocks(c, t, cam, glow) {
    const z = cam.z;
    const ring = (x, y, t0, dur, r0, r1, col, a0, lw) => {
      const p = prog(t, t0, t0 + dur); if (p <= 0 || p >= 1) return;
      c.strokeStyle = `rgba(${col},${a0 * Math.pow(1 - p, 1.6)})`; c.lineWidth = (glow ? lw * 2.5 : lw) * (1 - 0.6 * p) / z;
      c.beginPath(); c.arc(x, y, lerp(r0, r1, E.cubOut(p)), 0, 2 * Math.PI); c.stroke();
    };
    const A = MARK ? LG.pts.apex : [B.impact[0] + 6, B.impact[1] + 14];
    c.save();
    ring(A[0], A[1] - 14, TI.apex, 0.7, 14, 300, '255,90,0', 0.9, 3);
    ring(A[0], A[1] - 14, TI.apex + 0.06, 0.8, 10, 210, '244,245,247', 0.4, 1.6);
    ring(LAND[0], LAND[1] + 6, TI.hopLand, 0.55, 8, 150, '255,90,0', 0.6, 2.2);
    // impact flash (hot core ≤2 frames, then orange bloom)
    const fp = t - TI.apex;
    if (fp >= 0 && fp < 0.5) {
      const R = (glow ? 135 : 64) * (1 + 1.2 * fp), a = Math.exp(-fp / (glow ? 0.12 : 0.05));
      const g = c.createRadialGradient(A[0], A[1] - 14, 0, A[0], A[1] - 14, R);
      g.addColorStop(0, `rgba(255,240,225,${a})`); g.addColorStop(0.3, `rgba(255,120,40,${0.7 * a})`); g.addColorStop(1, 'rgba(255,90,0,0)');
      c.fillStyle = g; c.beginPath(); c.arc(A[0], A[1] - 14, R, 0, 2 * Math.PI); c.fill();
    }
    c.restore();
  }

  // ------------------------------------------------------------------ logo (ident choreography)
  function partAt(c, name, col, tx, ty, sx, sy, ax, ay) {
    c.save(); c.translate(ax + tx, ay + ty); c.scale(sx, sy); c.translate(-ax, -ay); c.fillStyle = col; c.fill(P[name]); c.restore();
  }
  function streak(c, t, name, win, ax, ay, off, glow) {
    const p = prog(t, win[0], win[1]); if (p <= 0) return;
    const e = E.quint(p);
    const sx = 1 + 2.4 * Math.pow(1 - e, 2), sy = lerp(0.07, 1, E.cubOut(clamp(p * 1.35)));
    const col = fillOf(LG.parts[name].c);
    if (glow) { c.globalAlpha = 0.18 + 0.5 * (1 - e); partAt(c, name, col, off * (1 - e), 0, sx, sy, ax, ay); c.globalAlpha = 1; }
    else partAt(c, name, col, off * (1 - e), 0, sx, sy, ax, ay);
    if (p < 1) { // contrail
      const hx = ax + off * (1 - e) - 280 * sx, ta = (1 - e) * 0.55;
      c.strokeStyle = `rgba(244,245,247,${ta})`; c.lineWidth = 2.2; c.lineCap = 'round';
      c.beginPath(); c.moveTo(hx - 900 * (1 - e), ay); c.lineTo(hx, ay); c.stroke();
    }
    // landing glint on the slanted cut
    const g = t - win[1];
    if (g >= 0 && g < 0.4) {
      const a = Math.exp(-g / 0.1);
      const edge = name === 'bar1' ? [[385.48, 417.17], [406.56, 456.57]] : name === 'C1' ? [[789.88, 430.25], [775.93, 462.99]] : [[312.17, 417.17], [336.91, 454.74]];
      c.strokeStyle = `rgba(255,255,255,${a})`; c.lineWidth = glow ? 6 : 2.4; c.lineCap = 'round';
      c.beginPath(); c.moveTo(edge[0][0], edge[0][1]); c.lineTo(edge[1][0], edge[1][1]); c.stroke();
    }
  }
  function letterState(t) {
    const Fc = 1316, order = LG.letters.filter((l) => l.id !== 'F' && (MARK || l.id !== 'C')).map((l) => ({ l, d: Math.abs(l.cx - Fc) })).sort((a, b) => a.d - b.d);
    const st = {};
    order.forEach((o, rank) => {
      const t0 = TI.letters + rank * TI.letterStagger;
      const p = prog(t, t0, t0 + TI.letterDur), e = E.enter(p);
      // downwash: each letter is blown out of the F and inflates up from the baseline
      st[o.l.id] = { dx: (Fc - o.l.cx) * 0.5 * (1 - e), sy: lerp(0.12, 1, E.enter(clamp(p * 1.25))), a: E.cubOut(clamp(p * 2.4)), p };
    });
    return st;
  }
  function drawLogoIdent(c, t, cam, glow) {
    const T = TI;
    const gA = glow ? 1 : 1;
    c.save();
    const oCol = COL.orange, wCol = COL.white;
    if (glow) c.globalAlpha = 0.3;
    if (MARK) {
      // bar1 + chip: streamlines condensing into the symbol's wings
      if (glow) c.globalAlpha = 1;
      streak(c, t, 'bar1', T.bar1, 654.35, LG.pts.bar1Cy, -1050, glow);
      streak(c, t, 'chip', T.chip, 381.8, LG.pts.chipCy, -800, glow);
      if (glow) c.globalAlpha = 0.32;
      // bar2 painted by the dot (right → left)
      if (t >= T.dotEnter[0]) {
        const d = dotPose(t);
        const rx = t < T.dotEnter[1] ? d.x - 2 : 0;
        c.save(); c.beginPath(); c.rect(rx, 470, 700, 52); c.clip(); c.fillStyle = oCol; c.fill(P.bar2); c.restore();
      }
      // V: left arm revealed by the dive, right arm by the zip
      if (t >= T.dive[0]) {
        const d = dotPose(t);
        const yL = t < T.apex ? d.y + R_DOT * 0.7 : 700;
        const yR = t < T.zip[0] ? 700 : t < T.zip[1] ? d.y - R_DOT * 0.5 : 400;
        c.save(); c.beginPath(); c.rect(300, 500, 140.4, yL - 500); if (yR < 700) c.rect(440.4, yR, 120, 700 - yR); c.clip();
        c.fillStyle = oCol; c.fill(P.v); c.restore();
      }
      if (glow) c.globalAlpha = 0.12;
    } else {
      // B: the C — its top bar condenses from a streamline, the dot draws the stroke and base in one gesture
      if (glow) c.globalAlpha = 1;
      streak(c, t, 'C1', T.bar1, 871.99, 446.62, -1050, glow);
      if (glow) c.globalAlpha = 0.12;
      if (t >= T.dotEnter[0]) {
        const d = dotPose(t);
        c.save(); c.fillStyle = wCol;
        const left = new Path2D(); left.moveTo(600, 380); left.lineTo(C2_EDGE(380), 380); left.lineTo(C2_EDGE(620), 620); left.lineTo(600, 620); left.closePath();
        if (t < T.dive[0]) { c.clip(left); c.beginPath(); c.rect(600, 380, 300, d.y + R_DOT - 380); c.clip(); }
        else if (t < T.apex) { const u = new Path2D(left); u.rect(600, 540, d.x + R_DOT * 0.7 - 600, 60); c.clip(u); }
        c.fill(P.C2); c.restore();
      }
    }
    // wordmark
    if (t >= T.hopLand) {
      const ls = letterState(t);
      if (glow) c.globalAlpha = 0.1;
      for (const l of LG.letters) {
        if (l.id === 'F' || (!MARK && l.id === 'C')) continue;
        const s = ls[l.id]; if (s.a <= 0) continue;
        c.save(); c.globalAlpha *= s.a; c.translate(s.dx, 584.3); c.scale(1, s.sy); c.translate(0, -584.3); c.fillStyle = wCol; for (const pn of l.parts) c.fill(P[pn]); c.restore();
      }
      // F unfolding from the landed dot
      if (glow) c.globalAlpha = 0.35;
      const ys = lerp(584.3, 429, E.cubOut(prog(t, T.fStem[0], T.fStem[1])));
      const xm = lerp(1278, 1374, E.quint(prog(t, T.fMid[0], T.fMid[1])));
      const xt = lerp(1300, 1413, E.quint(prog(t, T.fTop[0], T.fTop[1])));
      c.fillStyle = oCol;
      if (t >= T.fTop[1] + 0.02) { c.fill(P.Fmain); c.fill(P.Ftop); }
      else {
        c.save(); c.beginPath(); c.rect(1200, ys, 140, 200); c.clip(); c.fill(P.Fstem); c.restore();
        if (xm > 1279) { c.save(); c.beginPath(); c.rect(1270, 480, xm - 1270, 60); c.clip(); c.fill(P.Fmid); c.restore(); }
        if (xt > 1301) { c.save(); c.beginPath(); c.rect(1290, 420, xt - 1290, 60); c.clip(); c.fill(P.Ftop); c.restore(); }
      }
    }
    c.restore();
    // light sweep across the finished lockup
    drawSweep(c, t, T.sweep, glow);
  }
  function drawSweep(c, t, win, glow, union = UNION) {
    const p = prog(t, win[0], win[1]); if (p <= 0 || p >= 1) return;
    const bx = MARK ? 312 : 690, ex = 1608;
    const x = lerp(bx - 260, ex + 260, E.soft(p));
    c.save(); c.clip(union);
    const g = c.createLinearGradient(x - 130, 600, x + 130, 360);
    const a = glow ? 0.9 : 0.65;
    g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, `rgba(255,252,248,${a})`); g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.fillRect(bx - 50, 400, ex - bx + 100, 260);
    c.restore();
  }
  // coordinate chips (screen space, crisp)
  function chip(c, x, y, lab, a, dirx = 1, diry = -1) {
    if (a <= 0.003) return;
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = a;
    const lx = x + dirx * 26, ly = y + diry * 26;
    c.strokeStyle = 'rgba(206,211,221,0.55)'; c.lineWidth = 1;
    c.beginPath(); c.moveTo(x, y); c.lineTo(lx, ly); c.lineTo(lx + dirx * 14, ly); c.stroke();
    c.font = '500 20px JBM'; c.fillStyle = COL.label; c.textBaseline = 'middle';
    c.textAlign = dirx > 0 ? 'left' : 'right';
    const tx = lx + dirx * 20;
    c.fillText(lab[0], tx, ly + (diry < 0 ? -12 : 12) - (diry < 0 ? 12 : 0));
    c.fillText(lab[1], tx, ly + (diry < 0 ? 12 : 36) - (diry < 0 ? 12 : 0));
    c.restore();
  }
  function drawChipsIdent(c, t, cam) {
    // flight nodes
    const ra = recordAlpha(t);
    FL.nodes.forEach((n, i) => {
      const a = ra * E.cubOut(prog(t, n.t + 0.04, n.t + 0.22)) * (1 - E.soft(prog(t, n.t + 0.85, n.t + 1.15)));
      const [sx, sy] = toScr(cam, n.p[0], n.p[1]);
      chip(c, sx, sy, n.lab, a, i === 1 ? -1 : 1, i === 1 ? -1 : -1);
    });
    // spec annotation on the final lockup (VI p.04 numbers)
    const s0 = TI.spec[0];
    LG.spec.forEach((s, i) => {
      if (!MARK && s.p[0] < 680) return;
      const a = E.cubOut(prog(t, s0 + 0.06 * i, s0 + 0.06 * i + 0.3)) * (1 - E.soft(prog(t, TI.spec[1], TI.spec[2])));
      if (a <= 0) return;
      const [sx, sy] = toScr(cam, s.p[0], s.p[1]);
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = a;
      c.strokeStyle = 'rgba(244,245,247,0.9)'; c.lineWidth = 1.2; c.fillStyle = 'rgba(29,29,31,0.9)';
      c.beginPath(); c.rect(Math.round(sx) - 4.5, Math.round(sy) - 4.5, 9, 9); c.fill(); c.stroke();
      c.restore();
      chip(c, sx, sy, s.lab, a, s.dx, s.dy);
    });
  }

  // ------------------------------------------------------------------ IDENT frame
  function renderIdent(c, t) {
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.filter = 'none';
    c.drawImage(bgCv, 0, 0);
    const cam = camIdent(t);
    // ambient orange light following the dot
    const d = dotPose(t);
    if (d.vis > 0) {
      const [sx, sy] = toScr(cam, d.x, d.y), R = 520 * Math.sqrt(cam.z);
      const g = c.createRadialGradient(sx, sy, 0, sx, sy, R);
      g.addColorStop(0, `rgba(255,90,0,${0.075 * d.vis})`); g.addColorStop(1, 'rgba(255,90,0,0)');
      c.fillStyle = g; c.fillRect(sx - R, sy - R, 2 * R, 2 * R);
    }
    setCam(c, cam);
    drawConstruction(c, t, cam);
    drawAirflow(c, t, cam, airflowAlpha(t), true);
    drawRotor(c, t, cam, false);
    drawRecord(c, t, cam, false);
    drawLogoIdent(c, t, cam, false);
    drawShocks(c, t, cam, false);
    trailLayer(c, t, cam);
    setCam(c, cam);
    drawDot(c, t, cam, false);
    // bloom
    glowBegin(); setCam(gX, cam, GS);
    drawRotor(gX, t, cam, true);
    drawRecord(gX, t, cam, true);
    drawLogoIdent(gX, t, cam, true);
    drawShocks(gX, t, cam, true);
    drawTrail(gX, t, cam, true);
    drawDot(gX, t, cam, true);
    glowEnd(c, 1);
    drawChipsIdent(c, t, cam);
    drawGrain(c, t);
  }

  // ------------------------------------------------------------------ ENDING (reusable outro)
  function endLayout() {
    if (MARK) {
      const w = VERT ? 860 : 940, s = w / 1296;
      return { s, vx: 960, vy: 526.4, cy: VERT ? 860 : 470, cnY: VERT ? 1012 : 642, enY: VERT ? 1078 : 708, cnPx: VERT ? 54 : 52, enPx: VERT ? 25 : 24 };
    }
    const w = VERT ? 820 : 880, s = w / 917.8;
    return { s, vx: 1148.9, vy: 526.4, cy: VERT ? 860 : 470, cnY: VERT ? 1012 : 642, enY: VERT ? 1078 : 708, cnPx: VERT ? 54 : 52, enPx: VERT ? 25 : 24 };
  }
  function endCam(te) {
    const Ly = endLayout(), push = lerp(1.0, 1.035, E.soft(prog(te, 0.2, ED)));
    return { x: Ly.vx, y: Ly.vy, z: Ly.s * push, sx: 0, sy: Ly.cy - H / 2 };
  }
  function drawLogoEnd(c, te, glow) {
    const T = TE;
    c.save();
    if (MARK) {
      const bars = [['bar1', 654.35, LG.pts.bar1Cy, 0], ['bar2', 567.3, LG.pts.bar2Cy, 0.035], ['chip', 381.8, LG.pts.chipCy, 0.07]];
      for (const [nm, ax, ay, dl] of bars) {
        const p = prog(te, T.bars[0] + dl, T.bars[1] + dl); if (p <= 0) continue;
        const e = E.quint(p), sx = 1 + 1.6 * Math.pow(1 - e, 2), sy = lerp(0.25, 1, E.cubOut(clamp(p * 1.6)));
        c.globalAlpha = glow ? (LG.parts[nm].c === 'o' ? 0.32 : 0.1) + 0.3 * (1 - e) : 1;
        partAt(c, nm, fillOf(LG.parts[nm].c), -1300 * (1 - e), 0, sx, sy, ax, ay);
      }
      const pv = E.cubOut(prog(te, T.v[0], T.v[1]));
      if (pv > 0) { c.globalAlpha = glow ? 0.32 : 1; c.save(); c.beginPath(); c.rect(300, 505, 260, 11 + 125 * pv); c.clip(); c.fillStyle = COL.orange; c.fill(P.v); c.restore(); }
    }
    // letters cascade from the left; the orange F drops in last and lands on the lock
    LG.letters.forEach((l, i) => {
      if (l.id === 'F') return;
      const t0 = T.letters + i * 0.035, p = prog(te, t0, t0 + 0.5), e = E.enter(p);
      if (p <= 0) return;
      c.save(); c.globalAlpha = (glow ? 0.1 : 1) * E.cubOut(clamp(p * 2.5)); c.translate(-230 * (1 - e), 0); c.fillStyle = COL.white; for (const pn of l.parts) c.fill(P[pn]); c.restore();
    });
    const pf = prog(te, T.lock - 0.36, T.lock), ef = E.enter(pf);
    if (pf > 0) { c.save(); c.globalAlpha = (glow ? 0.35 : 1) * E.cubOut(clamp(pf * 2.2)); c.translate(-40 * (1 - ef), -95 * (1 - ef)); c.fillStyle = COL.orange; c.fill(P.Fmain); c.fill(P.Ftop); c.restore(); }
    c.restore();
    drawSweep(c, te, T.sweep, glow);
  }
  function drawTagline(c, te) {
    const Ly = endLayout(), T = TE;
    const put = (txt, font, px, spacing, y, col, win, rise) => {
      const p = prog(te, win[0], win[1]); if (p <= 0) return;
      const e = E.enter(p);
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
      c.font = font; c.letterSpacing = spacing + 'px'; c.textBaseline = 'alphabetic'; c.textAlign = 'left';
      const w = c.measureText(txt).width - spacing;
      c.globalAlpha = E.cubOut(clamp(p * 1.8));
      const b = 7 * (1 - e); if (b > 0.05) c.filter = `blur(${b.toFixed(2)}px)`;
      c.fillStyle = col; c.fillText(txt, W / 2 - w / 2, y + rise * (1 - e));
      c.restore();
    };
    put('高度，由你定义', `500 ${Ly.cnPx}px NotoSC`, Ly.cnPx, Math.round(Ly.cnPx * 0.34), Ly.cnY, 'rgba(244,245,247,0.94)', T.tagCN, 16);
    put('YOUR WILL. YOUR ALTITUDE.', `${Ly.enPx}px Michroma`, Ly.enPx, Math.round(Ly.enPx * 0.4), Ly.enY, COL.label, T.tagEN, 12);
  }
  function renderEndWorld(c, te) {
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.filter = 'none';
    c.drawImage(bgCv, 0, 0);
    const cam = endCam(te);
    setCam(c, cam);
    drawAirflow(c, te + 20, cam, 0.85, false);
    drawLogoEnd(c, te, false);
    glowBegin(); setCam(gX, cam, GS); drawLogoEnd(gX, te, true); glowEnd(c, 0.9);
    drawTagline(c, te);
    drawGrain(c, te + ID);
  }
  // wipe: thin streamlines with the symbol's rounded bar-end, an orange lead and the end-card world inside
  const NB = VERT ? 28 : 16;
  const bandT0 = (i) => TE.wipe[0] + 0.035 + i * TE.bandStagger * 15 / (NB - 1) + 0.035 * Math.sin(i * 2.39 + 0.5);
  function bandsPath(te, lagExtra) {
    const h = H / NB, p = new Path2D(), dur = TE.wipe[1] - TE.wipe[0];
    for (let i = 0; i < NB; i++) {
      const t0 = bandT0(i) + lagExtra;
      const u = E.wipe(prog(te, t0, t0 + dur));
      if (u <= 0) continue;
      const hh = h + 1.2, x = lerp(-20, W + hh + 30, u), y = i * h - 0.6;
      p.moveTo(-40, y); p.lineTo(x, y); p.arc(x - hh, y, hh, 0, Math.PI / 2); p.lineTo(-40, y + hh); p.closePath();
    }
    return p;
  }
  let WIPE_DONE = 0;
  for (let i = 0; i < NB; i++) WIPE_DONE = Math.max(WIPE_DONE, bandT0(i) + (TE.wipe[1] - TE.wipe[0]) + TE.bandLag + 0.02);
  function renderEnding(c, te, underFn) {
    renderEndWorld(enX, te);
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.filter = 'none';
    if (te < WIPE_DONE) {
      underFn(c);
      c.setTransform(1, 0, 0, 1, 0, 0);
      c.fillStyle = COL.orange; c.fill(bandsPath(te, 0));
      c.save(); c.clip(bandsPath(te, TE.bandLag)); c.drawImage(enCv, 0, 0); c.restore();
    } else c.drawImage(enCv, 0, 0);
    const fa = E.soft(prog(te, TE.fade[0], TE.fade[1]));
    if (fa > 0) { c.fillStyle = `rgba(0,0,0,${fa})`; c.fillRect(0, 0, W, H); }
  }

  // ------------------------------------------------------------------ dispatch
  function render(t) {
    if (SEG === 'ident') return renderIdent(ctx, t);
    if (SEG === 'ending') return renderEnding(ctx, t, (c) => { c.fillStyle = UNDER === 'white' ? '#fff' : '#000'; c.fillRect(0, 0, W, H); });
    if (t < ID) return renderIdent(ctx, t);
    return renderEnding(ctx, t - ID, (c) => renderIdent(c, t));
  }
  function init() { buildStatic(); buildPaths(); buildRotor(); }

  window.__comp = { width: W, height: H, fps: FPS, duration: DUR };
  window.__ready = (async () => {
    await Promise.all([
      document.fonts.load('22px Michroma', 'YOUR WILL.'),
      document.fonts.load('500 48px NotoSC', '高度，由你定义'),
      document.fonts.load('500 20px JBM', 'X: 0123456789'),
    ]);
    await document.fonts.ready;
    init();
    render(Q.has('t') ? parseFloat(Q.get('t')) : 0);
    return true;
  })();
  window.__seek = async (t) => { await window.__ready; render(clamp(t, 0, DUR - 1e-4)); };
})();
