/* core.js — 数学/噪声、无限海岸道路曲线、共享 GLSL、几何工具
   约定：s = 沿海岸向北行进的距离（米）；渲染空间 z = -(s - G.origin)，左(-x)是太平洋，右(+x)是内陆山坡。
   每前进 SHIFT 米整体平移一次原点，因此可以无限飞行而不丢失浮点精度。 */
(() => {
'use strict';
const G = window.G = { SHIFT: 1920, CHUNK: 160, LAMP: 60, origin: 0 };

// ───────── 数学 ─────────
G.clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
G.lerp = (a, b, t) => a + (b - a) * t;
G.ss = (a, b, v) => { v = G.clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
G.damp = (a, b, k, dt) => b + (a - b) * Math.exp(-k * dt);
G.rng = seed => { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const h2 = (x, y) => { let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263)) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
G.hash = (x, y = 0) => h2(x | 0, y | 0);
G.noise = (x, y) => { // 值噪声 0..1
  const ix = Math.floor(x), iy = Math.floor(y); let fx = x - ix, fy = y - iy;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  const a = h2(ix, iy), b = h2(ix + 1, iy), c = h2(ix, iy + 1), d = h2(ix + 1, iy + 1);
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
};
G.fbm = (x, y, o = 4) => { let a = .5, s = 0, n = 0; for (let i = 0; i < o; i++) { s += a * G.noise(x, y); n += a; a *= .5; x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; } return s / n; };

// ───────── 道路：正弦叠加，处处可解析求值（CPU 与 GPU 用同一公式） ─────────
const RX = [[70, 1 / 280, .4], [42, 1 / 131, 2.1], [10, 1 / 58, 4.2]];
const RY = [[11, 1 / 230, 1], [8, 1 / 107, .3], [2.6, 1 / 47, 2]], RY0 = 28;
const sum = (T, s) => T[0][0] * Math.sin(s * T[0][1] + T[0][2]) + T[1][0] * Math.sin(s * T[1][1] + T[1][2]) + T[2][0] * Math.sin(s * T[2][1] + T[2][2]);
const dsum = (T, s) => { let r = 0; for (const [a, k, p] of T) r += a * k * Math.cos(s * k + p); return r; };
const Road = G.Road = {
  HALF: 6.6, LANE: 3.2,
  x: s => sum(RX, s), y: s => RY0 + sum(RY, s),
  dx: s => dsum(RX, s), dy: s => dsum(RY, s),
  sec: s => { const d = dsum(RX, s); return Math.sqrt(1 + d * d); },
  curv: s => { let r = 0; for (const [a, k, p] of RX) r -= a * k * k * Math.sin(s * k + p); const d = dsum(RX, s); return r / Math.pow(1 + d * d, 1.5); },
  // 桥：每 800m 一格，在格内找路面最高点架桥，桥下是海湾
  bridgeOf(cell) {
    let b = cache.get(cell); if (b) return b;
    let best = -1, bs = 0;
    for (let s = cell * 800 + 120; s <= cell * 800 + 680; s += 8) { const y = Road.y(s); if (y > best) { best = y; bs = s; } }
    b = { s: bs, half: 58 + 18 * h2(cell, 77), ok: best > 26 && cell !== 0 };
    cache.set(cell, b); if (cache.size > 64) cache.delete(cache.keys().next().value);
    return b;
  },
  bridge(s) { const b = Road.bridgeOf(Math.floor(s / 800)); if (!b.ok) return 0; return 1 - G.ss(b.half * .62, b.half, Math.abs(s - b.s)); }
};
const cache = new Map();
G.toZ = s => -(s - G.origin);

// ───────── 地形高度 ─────────
G.ground = (s, u) => {
  const ry = Road.y(s), X = Road.x(s) + u * Road.sec(s);
  let h; const n2 = G.fbm(s / 34, X / 34, 3) - .5;
  if (u >= 0) {
    const t = Math.max(0, u - 9.5), hill = G.ss(0, 46, t);
    const amp = 18 + 74 * G.noise(s / 430, 7.7);
    const n1 = G.fbm(s / 150, X / 150, 4);
    h = ry - .35 + hill * (t * .1 + amp * G.ss(0, 250, t) * (.25 + 1.25 * n1) + n2 * 9) + G.ss(0, 9, t) * (1.6 + n2 * 3.2) * (.4 + G.noise(s / 60, 1.2));
  } else {
    const t = Math.max(0, -u - 9.2);
    const cw = 13 + 30 * G.noise(s / 170, 3.3) + .55 * ry;
    const beach = 9 + 52 * G.ss(.42, .75, G.noise(s / 360, 9.1));
    const q = t / cw;
    const rock = (1 - Math.abs(2 * G.fbm(s / 21, X / 21 + 40, 3) - 1));
    const cl = G.ss(.02, .3, q) * (1 - G.ss(.75, 1.15, q));
    h = G.lerp(ry - .35, 1.5, G.ss(.06, 1, q)) + cl * ((rock - .62) * 13 + n2 * 5);
    if (q > .85) { const d = t - cw; h = Math.min(h, 1.7 - Math.max(0, d) * 1.7 / beach + n2 * 1.3); }
    h = Math.max(h, -9);
  }
  const b = Road.bridge(s);
  if (b > 0) {
    const floor = (u < 0 ? -3.4 + u * .02 : -3.4 + u * .2 + Math.max(0, u - 70) * .25) + n2 * 5;
    h = G.lerp(h, Math.min(h, floor), G.clamp(b * (1.02 + (n2) * .25)));
  }
  return h;
};

// ───────── 共享 uniform ─────────
const V3 = THREE.Vector3, C = THREE.Color;
const sunAz = 27 * Math.PI / 180, sunEl = 7.5 * Math.PI / 180;
G.sun = new V3(-Math.sin(sunAz) * Math.cos(sunEl), Math.sin(sunEl), -Math.cos(sunAz) * Math.cos(sunEl)).normalize();
const U = G.U = {
  uTime: { value: 0 }, uNight: { value: 0 }, uFlash: { value: 0 },
  uRX: { value: [new V3(), new V3(), new V3()] }, uRY: { value: [new V3(), new V3(), new V3()] }, uRY0: { value: RY0 },
  uSun: { value: G.sun }, uFogD: { value: 1 / 1150 },
  uPlayer: { value: new V3() }, uPlayerV: { value: 0 },
  tNoise: { value: null }, tWaterN: { value: null },
  tMirror: { value: null }, uMirM: { value: new THREE.Matrix4() }
};
G.setOrigin = o => {
  G.origin = o; const T = Math.PI * 2;
  RX.forEach(([a, k, p], i) => U.uRX.value[i].set(a, k, (p + k * o) % T));
  RY.forEach(([a, k, p], i) => U.uRY.value[i].set(a, k, (p + k * o) % T));
};
G.setOrigin(0);

// ───────── 可平铺噪声贴图（周期 256，对应原点平移无缝） ─────────
{
  const N = 256, tn = (x, y, P, seed) => { const ix = Math.floor(x), iy = Math.floor(y); let fx = x - ix, fy = y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); const m = v => ((v % P) + P) % P; const a = h2(m(ix) + seed, m(iy)), b = h2(m(ix + 1) + seed, m(iy)), c = h2(m(ix) + seed, m(iy + 1)), d = h2(m(ix + 1) + seed, m(iy + 1)); return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy; };
  const tf = (x, y, P, o, seed) => { let a = .5, s = 0, n = 0; for (let i = 0; i < o; i++) { s += a * tn(x / N * P, y / N * P, P, seed + i * 991); n += a; a *= .55; P *= 2; } return s / n; };
  const st = v => G.clamp((v - .5) * 1.7 + .5) * 255;
  const d = new Uint8Array(N * N * 4), H = new Float32Array(N * N);
  for (let y = 0, i = 0; y < N; y++) for (let x = 0; x < N; x++, i++) {
    d[i * 4] = st(tf(x, y, 4, 5, 11)); d[i * 4 + 1] = st(tf(x, y, 8, 4, 501));
    d[i * 4 + 2] = h2(x + 7, y + 900) * 255; d[i * 4 + 3] = G.clamp(1.15 - Math.abs(2 * tf(x, y, 6, 4, 1501) - 1) * 3.4) * 255;
    const w = Math.PI * 2 / N;
    H[i] = tf(x, y, 9, 4, 2501) * 1.2 + .1 * Math.sin(w * (5 * x + 3 * y)) + .08 * Math.sin(w * (-4 * x + 9 * y)) + .05 * Math.sin(w * (13 * x + 6 * y));
  }
  const mk = (data) => { const t = new THREE.DataTexture(data, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t; };
  U.tNoise.value = mk(d);
  const n = new Uint8Array(N * N * 4);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const g = (a, b) => H[((b + N) % N) * N + ((a + N) % N)], i = (y * N + x) * 4;
    const dx = (g(x + 1, y) - g(x - 1, y)) * 7, dy = (g(x, y + 1) - g(x, y - 1)) * 7, l = 1 / Math.hypot(dx, dy, 1);
    n[i] = (-dx * l * .5 + .5) * 255; n[i + 1] = (-dy * l * .5 + .5) * 255; n[i + 2] = l * 255; n[i + 3] = G.clamp(H[y * N + x]) * 255;
  }
  U.tWaterN.value = mk(n);
}

// ───────── GLSL 公共片段 ─────────
G.glsl = `
uniform float uTime,uNight,uFlash,uRY0,uFogD,uPlayerV; uniform vec3 uRX[3],uRY[3],uSun,uPlayer; uniform sampler2D tNoise;
float roadX(float s){return uRX[0].x*sin(s*uRX[0].y+uRX[0].z)+uRX[1].x*sin(s*uRX[1].y+uRX[1].z)+uRX[2].x*sin(s*uRX[2].y+uRX[2].z);}
float roadY(float s){return uRY0+uRY[0].x*sin(s*uRY[0].y+uRY[0].z)+uRY[1].x*sin(s*uRY[1].y+uRY[1].z)+uRY[2].x*sin(s*uRY[2].y+uRY[2].z);}
float hash11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float hash21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 skyBase(vec3 d){
  float y=max(d.y,0.);float sd=max(dot(d,uSun),0.);
  float az=pow(max(dot(normalize(d.xz+vec2(1e-5)),normalize(uSun.xz))*.5+.5,0.),5.);
  vec3 hz=mix(vec3(.46,.28,.36),vec3(1.30,.47,.20),az);
  vec3 md=mix(vec3(.27,.27,.47),vec3(.74,.33,.30),az);
  vec3 zn=mix(vec3(.045,.10,.29),vec3(.10,.15,.38),az);
  vec3 c=mix(hz,md,smoothstep(0.,.15,y));c=mix(c,zn,smoothstep(.07,.58,y));
  c+=vec3(1.5,.50,.14)*pow(sd,26.)*.42+vec3(3.,1.4,.5)*pow(sd,300.);
  float city=smoothstep(-.35,.9,d.x);
  vec3 nh=mix(vec3(.030,.046,.110),vec3(.30,.055,.24),city*city);
  vec3 n=mix(nh,vec3(.012,.014,.040),smoothstep(0.,.34,y));
  n+=vec3(.05,.10,.18)*pow(sd,18.)*.8+vec3(.55,.62,1.)*uFlash*(.35+.65*exp(-y*3.));
  return mix(c,n,uNight);
}
vec3 fogCol(vec3 d){return skyBase(normalize(vec3(d.x,.015,d.z)));}
vec3 applyFog(vec3 c,vec3 wp){
  vec3 d=wp-cameraPosition;float L=length(d);d/=max(L,1e-3);
  float k=L*uFogD*mix(.86,1.25,uNight);float f=1.-exp(-pow(k,1.45));
  f*=mix(1.,.62,smoothstep(20.,170.,wp.y));
  return mix(c,min(fogCol(d),vec3(2.2)),clamp(f,0.,1.));
}
vec3 lampCol(float i){float m=mod(i,4.);return m<.5?vec3(1.,.14,.72):m<1.5?vec3(.08,.70,1.):m<2.5?vec3(.46,.24,1.):vec3(1.,.52,.22);}
// 路灯是周期函数，任何材质都能解析地算出“无限盏灯”的照明
vec3 lampLight(vec3 wp,vec3 n){
  float i0=floor(-wp.z/60.+.5);vec3 sum=vec3(0.);
  for(int k=-1;k<=1;k++){float i=i0+float(k),s=i*60.;float side=mod(i,2.)<.5?1.:-1.;
    vec3 L=vec3(roadX(s)+side*4.6,roadY(s)+8.2,-s)-wp;float d2=dot(L,L);
    sum+=lampCol(i)*(max(dot(n,L*inversesqrt(d2)),0.)*.85+.15)/(1.+d2*.017);}
  return sum*uNight*1.75;
}
`;
G.VWP = `{vec4 q=vec4(transformed,1.);
#ifdef USE_INSTANCING
q=instanceMatrix*q;
#endif
vWP=(modelMatrix*q).xyz;}`;

/* 给内置材质打补丁：天空色雾 + 解析路灯 + 自定义片段。
   o.vPars/o.vBegin 顶点；o.pars 片元声明；o.color 改 diffuseColor；o.rough 改粗糙度；o.normal 改 normal；o.emis 加自发光；o.lamp 灯光强度 */
G.patch = (mat, o = {}) => {
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U, o.uniforms || {});
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWP;\n' + G.glsl + (o.vPars || ''))
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + (o.vBegin || ''))
      .replace('#include <project_vertex>', '#include <project_vertex>\n' + G.VWP);
    let f = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWP;\n' + G.glsl + (o.pars || ''))
      .replace('#include <color_fragment>', '#include <color_fragment>\n' + (o.color || ''))
      .replace('#include <fog_fragment>', '')
      .replace('#include <dithering_fragment>', 'gl_FragColor.rgb=applyFog(gl_FragColor.rgb,vWP);');
    if (mat.isMeshStandardMaterial) {
      f = f.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + (o.rough || ''))
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + (o.normal || ''))
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
{ vec3 wn=inverseTransformDirection(normal,viewMatrix);
  totalEmissiveRadiance+=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.34))),.5)*lampLight(vWP,wn)*${(o.lamp ?? 1).toFixed(2)};
  ${o.emis || ''} }`);
    }
    sh.fragmentShader = f;
  };
  mat.customProgramCacheKey = () => o.key || JSON.stringify([o.vPars, o.vBegin, o.pars, o.color, o.rough, o.normal, o.emis, o.lamp]);
  mat.fog = false;
  return mat;
};

// ───────── 几何工具 ─────────
const Geo = G.Geo = {};
Geo.merge = (list) => { // 合并成单个非索引几何（position/normal/uv/color）
  let n = 0; const L = list.map(g => g.index ? g.toNonIndexed() : g); L.forEach(g => n += g.attributes.position.count);
  const p = new Float32Array(n * 3), nn = new Float32Array(n * 3), uv = new Float32Array(n * 2), col = new Float32Array(n * 3).fill(1); let o = 0;
  for (const g of L) {
    const a = g.attributes; p.set(a.position.array.subarray(0, a.position.count * 3), o * 3);
    if (!a.normal) g.computeVertexNormals(); nn.set(g.attributes.normal.array, o * 3);
    if (a.uv) uv.set(a.uv.array, o * 2); if (a.color) col.set(a.color.array, o * 3); o += a.position.count;
  }
  const r = new THREE.BufferGeometry();
  r.setAttribute('position', new THREE.BufferAttribute(p, 3)); r.setAttribute('normal', new THREE.BufferAttribute(nn, 3));
  r.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); r.setAttribute('color', new THREE.BufferAttribute(col, 3)); return r;
};
Geo.tint = (g, hex) => { if (g.index) g = g.toNonIndexed(); const c = new C(hex), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
Geo.tube = (a, b, r, seg = 7, r2 = r) => { // 两点间圆管
  const A = new V3(...a), B = new V3(...b), d = B.clone().sub(A), L = d.length();
  const g = new THREE.CylinderGeometry(r2, r, L, seg, 1, true); g.translate(0, L / 2, 0);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new V3(0, 1, 0), d.normalize())); g.translate(...a); return g;
};
Geo.path = (pts, r, seg = 7) => { const L = []; for (let i = 0; i < pts.length - 1; i++) L.push(Geo.tube(pts[i], pts[i + 1], r, seg)); for (const p of pts) L.push(new THREE.IcosahedronGeometry(r * 1.02, 1).translate(...p)); return Geo.merge(L); };
Geo.box = (w, h, d, x = 0, y = 0, z = 0) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
Geo.crease = (g, deg = 32) => { // 按折角平滑法线
  if (g.index) g = g.toNonIndexed(); const p = g.attributes.position.array, n = p.length / 3, fn = new Float32Array(p.length), map = new Map(), c = Math.cos(deg * Math.PI / 180);
  const a = new V3(), b = new V3(), d = new V3();
  for (let i = 0; i < n; i += 3) { a.fromArray(p, i * 3); b.fromArray(p, i * 3 + 3); d.fromArray(p, i * 3 + 6); b.sub(a); d.sub(a); b.cross(d); const ar = b.length() || 1e-9; for (let k = 0; k < 3; k++) { fn.set([b.x, b.y, b.z], (i + k) * 3); const q = (i + k) * 3, key = Math.round(p[q] * 2e3) + '_' + Math.round(p[q + 1] * 2e3) + '_' + Math.round(p[q + 2] * 2e3); (map.get(key) || map.set(key, []).get(key)).push(i + k); } }
  const out = new Float32Array(p.length);
  for (const ids of map.values()) for (const i of ids) {
    a.fromArray(fn, i * 3); const la = a.length() || 1e-9; let x = 0, y = 0, z = 0;
    for (const j of ids) { b.fromArray(fn, j * 3); if (a.dot(b) >= c * la * (b.length() || 1e-9)) { x += b.x; y += b.y; z += b.z; } }
    const l = Math.hypot(x, y, z) || 1; out.set([x / l, y / l, z / l], i * 3);
  }
  g.setAttribute('normal', new THREE.BufferAttribute(out, 3)); return g;
};
Geo.loft = (secs, { closed = false, caps = false, uv = null, deg = 32 } = {}) => { // 截面放样
  const p = [], n = secs[0].length, m = closed ? n : n - 1, tri = (a, b, c) => p.push(...a, ...b, ...c);
  for (let i = 0; i < secs.length - 1; i++) for (let j = 0; j < m; j++) { const k = (j + 1) % n, a = secs[i][j], b = secs[i][k], c = secs[i + 1][j], d = secs[i + 1][k]; tri(a, c, b); tri(b, c, d); }
  if (caps) for (const [S, f] of [[secs[0], 1], [secs[secs.length - 1], 0]]) { const c = [0, 1, 2].map(q => S.reduce((t, v) => t + v[q], 0) / n); for (let j = 0; j < m; j++) { const k = (j + 1) % n; f ? tri(c, S[j], S[k]) : tri(c, S[k], S[j]); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p), 3));
  const t = new Float32Array(p.length / 3 * 2); if (uv) for (let i = 0; i < p.length / 3; i++) { const r = uv(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]); t[i * 2] = r[0]; t[i * 2 + 1] = r[1]; }
  g.setAttribute('uv', new THREE.BufferAttribute(t, 2)); return Geo.crease(g, deg);
};
G.canvasTex = (w, h, draw, srgb = true) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };

// ───────── 酷飞标准 Logo（取自 VI 手册矢量） ─────────
const LOGO = [
  ['w', 'M462.5 75.1L467.6 63.2 476.7 63.2 494.7 19.6 507.6 19.6 487.9 66.9 476.5 75.1Z'], ['w', 'M478.2 19.5L483.7 36.9 476.5 53.6 466.4 19.5Z'],
  ['w', 'M459.2 5.5L445.8 5.5 426.4 54.2 431.1 61.2 445.1 61.2 450.7 49.4 441.2 49.4Z'], ['o', 'M422.6 28.4L393.9 28.4 403.3 5.5 390.5 5.5 367.6 61.2 380.5 61.2 389.1 40.2 417.5 40.2Z'],
  ['o', 'M406.8 5.5L436.5 5.5 431.5 17.3 401.8 17.3Z'], ['w', 'M367.5 5.5L354.1 5.5 334.7 54.2 339.3 61.2 353.3 61.2 358.9 49.4 349.4 49.4Z'],
  ['w', 'M315.1 19.3L305.6 19.3 292.7 28.6 284.4 51.7 291 61.2 313.5 61.2 326.7 51.7 335.4 28.6 328.8 19.3 318.6 19.3 314.1 31.5 322.2 31.5 315.4 49.6 297 49.6 303.6 31.5 310.6 31.5Z'],
  ['w', 'M263.1 19.3L253.5 19.3 240.7 28.6 232.4 51.7 239 61.2 261.5 61.2 274.7 51.7 283.4 28.6 276.8 19.3 266.5 19.3 262.1 31.5 270.2 31.5 263.4 49.6 245 49.6 251.6 31.5 258.6 31.5Z'],
  ['w', 'M211.8 5.5L241.5 5.5 236.5 17.3 206.8 17.3Z'], ['w', 'M190.5 49.4L208.5 5.5 201.2 5.5 193.4 10 175.7 54.2 180.4 61.2 218.2 61.2 223.9 49.4Z'],
  ['w', 'M64.3 14.4L48.1 14.4 39.1 .8 55.4 .8Z'], ['w', 'M148.6 15L73.2 15 65.6 .8 162.8 .8C162.8 8.7 156.4 15 148.6 15Z'],
  ['o', 'M117.1 36.6L60.3 36.6 51.7 22.3 131.4 22.3C131.4 30.2 125 36.6 117.1 36.6Z'], ['o', 'M89 44.2L104.9 44.2 85.3 79.8 60.3 36.6 76.6 36.6 85.3 51.1Z']];
G.logo = (ctx, x, y, w, { ink = '#fff', accent = '#FF5A00', word = false } = {}) => { // word: 只画字标
  const L = word ? LOGO.slice(0, 10) : LOGO, x0 = word ? 175 : 39, W = 508 - x0, k = w / W;
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.translate(-x0, word ? -5 : 0);
  for (const [c, d] of L) { ctx.fillStyle = c === 'w' ? ink : accent; ctx.fill(new Path2D(d)); } ctx.restore(); return k * (word ? 70 : 80);
};
G.logoSVG = (ink = '#fff', accent = '#FF5A00') => `<svg viewBox="39 0 469 80" role="img" aria-label="CoolFly">${LOGO.map(([c, d]) => `<path fill="${c === 'w' ? ink : accent}" d="${d}"/>`).join('')}</svg>`;
})();
