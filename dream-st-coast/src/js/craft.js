/* craft.js — Dream ST 程序化模型（比例取自官方三视图）、涂装、灯光、桨盘、尾焰；以及 AI 飞行器
   模型空间：机头朝 -Z，右侧 +X；SC 为展示放大系数。 */
(() => {
'use strict';
const { Geo, U } = G, SC = 1.3, V3 = THREE.Vector3;
const m = z => -z; // 图纸 z（向前为正）→ 模型 z

// ───────── 贴图 ─────────
const TEX = {};
const initTex = () => {
  TEX.livery = (base, stripe) => G.canvasTex(512, 1024, (c, w, h) => { // 俯视投影：x∈[-.27,.27] z∈[-1.36,1.36]
    const X = x => (x / .54 + .5) * w, Z = z => (.5 - z / 2.72) * h;
    c.fillStyle = base; c.fillRect(0, 0, w, h);
    c.fillStyle = stripe; for (const s of [-1, 1]) { const a = X(s * .012), b = X(s * .062); c.fillRect(Math.min(a, b), 0, Math.abs(b - a), h); }
    c.fillStyle = '#111214'; c.beginPath(); c.ellipse(X(0), Z(1.14), .064 / .54 * w, .064 / 2.72 * h, 0, 0, 7); c.fill();
    c.save(); c.translate(X(0), Z(1.14)); c.scale(.064 / .54 * w / 60, .064 / 2.72 * h / 60); c.fillStyle = '#fff'; c.font = '900 italic 88px Arial, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('5', -3, 6); c.restore();
  });
  TEX.flake = G.canvasTex(128, 128, (c) => { const d = c.createImageData(128, 128); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = 128 + (Math.random() - .5) * 54; d.data[i + 1] = 128 + (Math.random() - .5) * 54; d.data[i + 2] = 255; d.data[i + 3] = 255; } c.putImageData(d, 0, 0); }, false);
  TEX.flake.wrapS = TEX.flake.wrapT = THREE.RepeatWrapping; TEX.flake.repeat.set(9, 34);
  TEX.carbon = G.canvasTex(64, 64, (c) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const k = ((x + y) >> 1) % 2; const g = c.createLinearGradient(x * 8, y * 8, x * 8 + (k ? 8 : 0), y * 8 + (k ? 0 : 8)); g.addColorStop(0, k ? '#3c3e42' : '#17181a'); g.addColorStop(1, k ? '#1d1e21' : '#2c2e31'); c.fillStyle = g; c.fillRect(x * 8, y * 8, 8, 8); } });
  TEX.carbon.wrapS = TEX.carbon.wrapT = THREE.RepeatWrapping;
  TEX.panel = G.canvasTex(1024, 512, (c, w, h) => { // 三角镂空侧板
    c.clearRect(0, 0, w, h); c.fillStyle = '#26282b'; c.fillRect(0, 0, w, h); c.globalCompositeOperation = 'destination-out';
    const S = 92; for (let r = 0; r < 6; r++) for (let i = -1; i < 14; i++) { const x = i * S + (r % 2 ? S / 2 : 0), y = 170 + r * 62, up = (i + r) % 2; const e = 13; c.beginPath(); if (up) { c.moveTo(x + e, y + 52); c.lineTo(x + S - e, y + 52); c.lineTo(x + S / 2, y + 4); } else { c.moveTo(x + e, y + 4); c.lineTo(x + S - e, y + 4); c.lineTo(x + S / 2, y + 52); } c.closePath(); c.fill(); }
    c.globalCompositeOperation = 'source-over'; c.fillStyle = '#26282b'; c.beginPath(); c.moveTo(250, 0); c.lineTo(780, 0); c.lineTo(690, 176); c.lineTo(340, 176); c.fill(); });
  TEX.plate = G.canvasTex(1024, 256, (c, w, h) => { c.fillStyle = '#1D1D1F'; c.fillRect(0, 0, w, h); G.logo(c, 170, 82, 690, { word: true }); });
  TEX.seat = G.canvasTex(512, 256, (c, w, h) => { c.fillStyle = '#b9bdc2'; c.fillRect(0, 0, w, h); G.logo(c, 90, 96, 330, { word: true, ink: '#17181a' }); });
  TEX.hex = G.canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#17181a'; c.fillRect(0, 0, w, h); c.globalCompositeOperation = 'destination-out'; for (let y = 0; y < 7; y++) for (let x = 0; x < 7; x++) { c.beginPath(); for (let k = 0; k < 6; k++) c.lineTo(x * 40 + (y % 2) * 20 + 12 * Math.cos(k * 1.0472 + .5236), y * 36 + 18 + 12 * Math.sin(k * 1.0472 + .5236)); c.fill(); } });
  TEX.screen = G.canvasTex(256, 160, (c, w, h) => { c.fillStyle = '#061018'; c.fillRect(0, 0, w, h); c.strokeStyle = '#39d7ff'; c.lineWidth = 4; c.beginPath(); c.arc(78, 84, 46, 2.4, 6.9); c.stroke(); c.strokeStyle = '#FF5A00'; c.beginPath(); c.moveTo(148, 130); c.bezierCurveTo(170, 60, 210, 120, 236, 24); c.stroke(); c.fillStyle = '#fff'; c.font = '700 30px Arial'; c.textAlign = 'center'; c.fillText('NA80', 78, 95); });
};

// ───────── 几何（全部飞行器共享） ─────────
let GEO;
const mirrorX = pts => pts.map(p => [-p[0], p[1], p[2]]);
const buildGeo = () => {
  const uv = (x, y, z) => [x / .54 + .5, .5 - z / 2.72]; // 模型 z=-图纸z
  // 上壳（漆面）/ 下壳（石墨灰）
  const up = (hw, ht, yt, ym, z) => [[-hw, ym, m(z)], [-hw * .985, ym + (yt - ym) * .35, m(z)], [-ht, yt - .006, m(z)], [-ht * .5, yt + .004, m(z)], [0, yt + .007, m(z)], [ht * .5, yt + .004, m(z)], [ht, yt - .006, m(z)], [hw * .985, ym + (yt - ym) * .35, m(z)], [hw, ym, m(z)]];
  const lo = (hw, hb, yb, ym, z) => [[hw, ym, m(z)], [hw * .97, ym - (ym - yb) * .4, m(z)], [hb, yb, m(z)], [0, yb - .006, m(z)], [-hb, yb, m(z)], [-hw * .97, ym - (ym - yb) * .4, m(z)], [-hw, ym, m(z)]];
  const strip = (o, i, yt, ym, z, s) => [[s * o, ym, m(z)], [s * o * .99, ym + (yt - ym) * .55, m(z)], [s * (o * .75 + i * .25), yt, m(z)], [s * i, yt, m(z)], [s * i, ym, m(z)]];
  const stripL = (o, i, yb, ym, z, s) => [[s * o, ym, m(z)], [s * (o * .96), (ym + yb) / 2, m(z)], [s * (o * .7 + i * .3), yb, m(z)], [s * i, yb, m(z)], [s * i, ym, m(z)]];
  const paint = [], dark = [];
  paint.push(Geo.loft([up(.165, .14, .012, 0, 1.36), up(.205, .17, .035, 0, 1.335), up(.228, .185, .078, .002, 1.25), up(.243, .19, .142, .004, 1.13), up(.247, .19, .148, .006, 1.05), up(.247, .192, .118, .008, .955)], { uv, caps: true }));
  dark.push(Geo.loft([lo(.165, .14, -.012, 0, 1.36), lo(.205, .17, -.045, 0, 1.33), lo(.228, .19, -.1, .002, 1.22), lo(.243, .2, -.145, .004, 1.1), lo(.247, .2, -.10, .006, .955)], { uv }));
  paint.push(Geo.loft([up(.236, .185, .125, .006, -.98), up(.234, .185, .15, .006, -1.07), up(.226, .175, .118, .004, -1.15), up(.205, .165, .05, .002, -1.3), up(.18, .15, .02, 0, -1.36)], { uv, caps: true }));
  dark.push(Geo.loft([lo(.236, .19, -.06, .006, -.98), lo(.23, .19, -.125, .006, -1.08), lo(.21, .17, -.06, .002, -1.27), lo(.18, .15, -.016, 0, -1.36)], { uv }));
  for (const s of [1, -1]) {
    const S = f => a => f(...a, s), rev = L => s < 0 ? L : L.reverse();
    paint.push(Geo.loft(rev([[.247, .19, .118, .008, .96], [.249, .19, .108, .006, .75], [.262, .2, .102, .004, .6], [.312, .262, .088, .002, .47], [.392, .37, .012, 0, .375]].map(S(strip))), { uv, caps: true, closed: true }));
    dark.push(Geo.loft(rev([[.247, .19, -.1, .008, .96], [.249, .19, -.135, .006, .75], [.262, .2, -.15, .004, .6], [.312, .262, -.11, .002, .47], [.392, .37, -.01, 0, .375]].map(S(stripL))), { uv, caps: true, closed: true }));
    paint.push(Geo.loft(rev([[.246, .2, .15, .006, -.55], [.244, .2, .158, .006, -.67], [.24, .2, .116, .006, -.74], [.236, .2, .125, .006, -.985]].map(S(strip))), { uv, caps: true, closed: true }));
    dark.push(Geo.loft(rev([[.246, .2, -.02, .006, -.55], [.244, .2, -.04, .006, -.74], [.236, .2, -.06, .006, -.985]].map(S(stripL))), { uv, caps: true, closed: true }));
  }
  // 笼架
  const fr = [], T = (pts, r = .0165) => { const P = pts.map(p => [p[0], p[1], m(p[2])]); fr.push(Geo.path(P, r)); if (P.some(p => Math.abs(p[0]) > .001) && !P.every((p, i) => P.some(q => Math.abs(q[0] + p[0]) < 1e-6))) fr.push(Geo.path(mirrorX(P), r)); };
  T([[.2, .11, 1.03], [.2, .425, .5], [.2, .455, .42], [.2, .585, -.53], [.2, .55, -.6], [.2, .12, -1.04]], .019);
  T([[.2, .43, .47], [.2, .1, .6]]); T([[.2, .58, -.57], [.2, 0, -.583]]); T([[.2, .32, -.84], [.2, .14, -.67]]);
  T([[.2, 0, 1.06], [.2, 0, -1.07]]); T([[.2, 0, .5], [.385, 0, .3], [.385, 0, -.27], [.2, 0, -.55]], .019);
  T([[.2, -.02, 1.03], [.235, -.48, .57], [.24, -.525, .5], [.24, -.525, -.48], [.235, -.48, -.56], [.2, -.02, -1.05]], .019);
  T([[.38, 0, .36], [.24, -.51, -.13], [.38, 0, -.33]], .013); T([[.2, -.1, .62], [.225, -.29, .84]], .013); T([[.2, -.02, -.56], [.225, -.29, -.8]], .013);
  T([[.2, 0, .1], [.24, -.52, .5]], .012); T([[.2, 0, -.2], [.24, -.52, -.5]], .012);
  for (const [y, z, x] of [[.43, .47, .2], [.583, -.55, .2], [.32, -.84, .2], [.115, 1.02, .2], [-.525, .5, .24], [-.525, -.13, .24], [-.525, -.48, .24], [0, .6, .2], [0, -.55, .2]]) fr.push(Geo.tube([-x, y, m(z)], [x, y, m(z)], .0155));
  fr.push(Geo.tube([-.2, .58, m(-.56)], [.2, .34, m(-.82)], .012), Geo.tube([.2, .58, m(-.56)], [-.2, .34, m(-.82)], .012), Geo.tube([-.24, -.52, m(.5)], [.24, -.52, m(-.13)], .011), Geo.tube([.24, -.52, m(-.13)], [-.24, -.52, m(-.48)], .011));
  // 机臂 + 动力舱
  const arm = [], pod = [], led = [], zs = [.985, -1.03];
  for (const z of zs) {
    const y = -.045; arm.push(Geo.tube([-1.26, y, m(z)], [1.26, y, m(z)], .03, 12));
    for (const s of [1, -1]) {
      pod.push(Geo.box(.17, .085, .1, s * .5, y, m(z)), Geo.box(.05, .11, .12, s * .43, y, m(z)), Geo.box(.05, .11, .12, s * .57, y, m(z)));
      pod.push(Geo.box(.12, .13, .14, s * 1.29, y, m(z)));
      for (const k of [1, -1]) { pod.push(new THREE.CylinderGeometry(.076, .076, .075, 18).translate(s * 1.3, y + k * .115, m(z)), new THREE.CylinderGeometry(.05, .07, .02, 18).translate(s * 1.3, y + k * .163, m(z))); for (let q = 0; q < 10; q++) pod.push(Geo.box(.012, .06, .012, s * 1.3 + Math.cos(q * .628) * .078, y + k * .115, m(z) + Math.sin(q * .628) * .078)); }
      led.push([s, z]);
    }
  }
  // 座舱
  const seat = [], tri = (a, b, c) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([...a, ...b, ...c]), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(6), 2)); g.computeVertexNormals(); return g; };
  const bx = (w, h, d, x, y, z, rx = 0) => { const g = new THREE.BoxGeometry(w, h, d); if (rx) g.rotateX(rx); return g.translate(x, y, m(z)); };
  seat.push(bx(.34, .05, .4, 0, -.2, -.1, .1), bx(.34, .46, .045, 0, 0, -.42, -.32));
  for (const s of [1, -1]) seat.push(tri([s * .195, .0, m(-.18)], [s * .195, 0, m(-.55)], [s * .195, .29, m(-.55)]));
  const pl = [bx(.3, .006, .5, 0, -.5, .28)]; // 踏板
  const pit = [bx(.09, .07, .06, .27, .015, .16), bx(.09, .07, .06, -.27, .015, .16), Geo.tube([.27, .02, m(.16)], [.27, .13, m(.17)], .013), Geo.tube([-.27, .02, m(.16)], [-.27, .13, m(.17)], .013), bx(.26, .15, .3, 0, -.22, .78), bx(.26, .16, .3, 0, -.16, -.82), bx(.22, .015, .03, 0, .1, .7)];
  // 飞行员
  const cap = (a, b, r) => { const A = new V3(a[0], a[1], m(a[2])), B = new V3(b[0], b[1], m(b[2])), d = B.clone().sub(A), g = new THREE.CapsuleGeometry(r, d.length(), 4, 10); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new V3(0, 1, 0), d.clone().normalize())); const c = A.add(B).multiplyScalar(.5); return g.translate(c.x, c.y, c.z); };
  const body = [cap([0, -.08, -.25], [0, .14, -.33], .125), cap([-.08, .16, -.33], [.08, .16, -.33], .085)];
  for (const s of [1, -1]) body.push(cap([s * .16, .15, -.32], [s * .25, -.01, -.16], .045), cap([s * .25, -.01, -.16], [s * .265, .09, .12], .038), cap([s * .08, -.13, -.18], [s * .1, -.03, .2], .066), cap([s * .1, -.03, .2], [s * .1, -.36, .42], .05), cap([s * .1, -.43, .42], [s * .1, -.44, .54], .045));
  const helmet = [new THREE.SphereGeometry(.128, 28, 20).scale(.92, 1, 1.08), bx(.14, .07, .1, 0, -.07, .09)];
  const visor = new THREE.SphereGeometry(.134, 28, 14, Math.PI * 1.5 - 1.15, 2.3, 1.1, .75).scale(.93, 1, 1.09); // 朝 -Z
  // 桨叶
  const blade = []; for (const s of [1, -1]) { const secs = []; for (let i = 0; i <= 10; i++) { const t = i / 10, x = .05 + t * .56, c = .028 + .05 * Math.sin(Math.min(1, t * 2.2 + .1) * 1.57) * (1 - t * .72), a = .5 * (1 - t * .75), dz = s * -.012 * Math.sin(t * 3); const co = Math.cos(a) * c, si = Math.sin(a) * c; secs.push([[s * x, si * .5, s * (co * .5) + dz], [s * x, .006 * (1 - t) + .002, dz], [s * x, -si * .5, s * (-co * .5) + dz], [s * x, -.004, dz]]); } blade.push(Geo.loft(secs, { closed: true, caps: true, uv: (x, y, z) => [x * 6, z * 12], deg: 60 })); }
  blade.push(new THREE.CylinderGeometry(.03, .035, .02, 12));
  // 侧板
  const quad = (a, b, c, d) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([...a, ...b, ...c, ...a, ...c, ...d]), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1]), 2)); g.computeVertexNormals(); return g; };
  const panel = [], plate = [];
  for (const s of [1, -1]) {
    const f = s > 0 ? -1 : 1, X = (y) => .383 - (.143) * (-y / .51);          // 贴着斜撑面
    const P = (z, y, e = 0) => [s * (X(y) + e), y, m(z)], mid = -.015;
    const g = new THREE.BufferGeometry(), v = [P(.36, -.01), P(-.33, -.01), P(-.13 + .02, -.5), P(-.13 - .02, -.5)];
    const pu = p => [f < 0 ? (-p[2] + .33) / .69 : 1 - (-p[2] + .33) / .69, 1 + p[1] / .5];
    const o = [v[0], v[1], v[2], v[1], v[3], v[2]]; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(o.flat()), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(o.map(pu).flat()), 2)); g.computeVertexNormals(); panel.push(g);
    const L = f < 0 ? [P(-.28 + mid, -.012, .012), P(-.2 + mid, -.155, .012), P(.2 + mid, -.155, .012), P(.28 + mid, -.012, .012)] : [P(.28 + mid, -.012, .012), P(.2 + mid, -.155, .012), P(-.2 + mid, -.155, .012), P(-.28 + mid, -.012, .012)];
    plate.push(quad(...L));
  }
  const head = new THREE.PlaneGeometry(.32, .18).rotateY(Math.PI).rotateX(-.32).translate(0, .29, m(-.475)), headB = bx(.33, .2, .03, 0, .29, -.5, -.32);
  const g = { paint: Geo.merge(paint), dark: Geo.merge(dark), frame: Geo.merge([...fr, ...pit]), arm: Geo.merge(arm), pod: Geo.merge(pod), seat: Geo.merge([...seat, headB]), head, foot: Geo.merge(pl), body: Geo.merge(body), helmet: Geo.merge(helmet), visor, blade: Geo.merge(blade), panel: Geo.merge(panel), plate: Geo.merge(plate), led };
  // 灯：机头白色水线灯、尾部刹车灯、舱体绿灯
  const line = (pts, h) => { const L = []; for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1]; L.push(quad([a[0], a[1] + h, a[2]], [a[0], a[1] - h, a[2]], [b[0], b[1] - h, b[2]], [b[0], b[1] + h, b[2]])); } return Geo.merge(L); };
  const arc = (P, y, e) => [...P.map(([x, z]) => [-(x + e), y, m(z > 0 ? z + e : z - e)]), ...P.slice().reverse().map(([x, z]) => [x + e, y, m(z > 0 ? z + e : z - e)])];
  g.nose = line(arc([[.249, .9], [.247, 1.07], [.23, 1.25], [.207, 1.335], [.166, 1.362]], .002, .003), .0055);
  g.tail = Geo.merge([line(arc([[.237, -1.06], [.229, -1.15], [.207, -1.3], [.182, -1.362]], .004, .004), .011), Geo.box(.3, .034, .008, 0, .034, m(-1.355)), Geo.box(.02, .1, .02, .2, .2, m(-1.0)), Geo.box(.02, .1, .02, -.2, .2, m(-1.0))]);
  const pl2 = (z) => led.filter(l => l[1] === z).map(([s]) => [Geo.box(.008, .075, .026, s * 1.353, -.045, m(z)), Geo.box(.03, .07, .008, s * 1.29, -.045, m(z) + (z < 0 ? .073 : -.073))]).flat();
  g.ledF = Geo.merge(pl2(zs[0])); g.ledR = Geo.merge(pl2(zs[1]));
  return g;
};

// ───────── 材质 ─────────
const paintMat = (map, o = {}) => G.patch(new THREE.MeshPhysicalMaterial({ map, metalness: .55, roughness: .34, normalMap: TEX.flake, normalScale: new THREE.Vector2(.32, .32), clearcoat: 1, clearcoatRoughness: .035, envMapIntensity: 1.5, side: THREE.DoubleSide, ...o }), {
  key: 'paint', lamp: .9,
  // 流动高光：路灯/落日在清漆上的条状反射，随世界坐标滑过车壳
  emis: `totalEmissiveRadiance+=diffuseColor.rgb*vec3(.10,.17,.12)+diffuseColor.rgb*uNight*.10;vec3 V=normalize(cameraPosition-vWP),R=reflect(-V,wn);float fr=.06+.94*pow(1.-max(dot(wn,V),0.),4.);
    float ls=-vWP.z+R.z*-9.;float li=floor(ls/60.+.5);float str=exp(-pow((ls-li*60.)/7.,2.))*smoothstep(.15,.9,R.y);
    totalEmissiveRadiance+=lampCol(li)*str*uNight*(fr*2.2+.35);
    totalEmissiveRadiance+=vec3(1.6,.8,.35)*pow(max(dot(R,uSun),0.),90.)*(1.-uNight)*2.2;`
});
const std = (o, p = {}) => G.patch(new THREE.MeshStandardMaterial(o), p);
let M;
const initMat = () => {
  M = {
    frame: std({ color: '#1b1c1f', metalness: .75, roughness: .42, envMapIntensity: 1.2 }), dark: std({ color: '#3a3c40', metalness: .35, roughness: .45, side: 2 }),
    pod: std({ color: '#141518', metalness: .6, roughness: .5 }), arm: std({ map: TEX.carbon, metalness: .4, roughness: .32 }), blade: std({ map: TEX.carbon, metalness: .3, roughness: .4, side: 2 }),
    seat: std({ color: '#9a9ea4', roughness: .75, side: 2 }), head: std({ map: TEX.seat, roughness: .7 }), foot: std({ map: TEX.hex, alphaTest: .4, side: 2, roughness: .6 }),
    body: std({ color: '#17181b', roughness: .7 }), helmet: G.patch(new THREE.MeshPhysicalMaterial({ color: '#1a1b1e', roughness: .3, clearcoat: 1, clearcoatRoughness: .1 }), { key: 'helm' }),
    visor: G.patch(new THREE.MeshPhysicalMaterial({ color: '#7d5bff', metalness: 1, roughness: .08, iridescence: 1, iridescenceIOR: 1.9, envMapIntensity: 2 }), { key: 'visor' }),
    panel: std({ map: TEX.panel, alphaTest: .5, side: 2, metalness: .5, roughness: .5 }), plate: std({ map: TEX.plate, side: 2, roughness: .45, metalness: .2, emissive: '#fff', emissiveMap: TEX.plate, emissiveIntensity: .12 }),
    screen: new THREE.MeshBasicMaterial({ map: TEX.screen }), green: new THREE.MeshBasicMaterial({ color: new THREE.Color(.3, 4, .5) }), white: new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 5, 5.4), side: 2 })
  };
  M.arm.map = TEX.carbon;
};
const discMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, uniforms: { ...U, uTint: { value: new THREE.Color(1, 1, 1) } },
  vertexShader: `attribute vec2 aP;varying vec2 vU;varying vec3 vWP;void main(){vU=aP;vWP=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vWP,1.);}`,
  fragmentShader: `varying vec2 vU;varying vec3 vWP;${G.glsl} void main(){float r=length(vU)/.62;float a=atan(vU.y,vU.x);
    float bl=.5+.5*cos(a*2.-uTime*31.);bl=pow(bl,5.);float al=smoothstep(1.,.97,r)*smoothstep(.08,.3,r)*(.09+.24*bl);al+=smoothstep(.93,.985,r)*smoothstep(1.,.985,r)*.26;
    vec3 V=normalize(cameraPosition-vWP);float g=pow(abs(dot(reflect(-V,vec3(0,1,0)),uSun)),10.);
    vec3 c=mix(vec3(.10,.09,.09),vec3(.05,.06,.11),uNight)+vec3(1.4,.7,.3)*g*(1.-uNight)+lampLight(vWP,vec3(0,1,0))*.35;gl_FragColor=vec4(c,al);}` });
// 把多个桨盘合成一次绘制；aP 是盘内局部坐标
const discs = list => { const pos = [], ap = [], N = 32; for (const [x, y, z, k = 1] of list) for (let i = 0; i < N; i++) { const a = i / N * 6.28319, b = (i + 1) / N * 6.28319; for (const [p, q] of [[0, 0], [Math.cos(b), Math.sin(b)], [Math.cos(a), Math.sin(a)]]) { pos.push(x + p * .62 * k, y, z + q * .62 * k); ap.push(p * .62, q * .62); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aP', new THREE.Float32BufferAttribute(ap, 2)); const m = new THREE.Mesh(g, discMat); m.renderOrder = 5; return m; };
let dreamDiscs;

const layer1 = o => o.traverse(n => n.layers.enable(1));

G.initCraft = () => { initTex(); initMat(); GEO = buildGeo(); G.liveries = { orange: TEX.livery('#ff8220', '#f4f5f7'), white: TEX.livery('#eceef1', '#ff5a00'), silver: TEX.livery('#aeb6c2', '#1d1d1f'), graphite: TEX.livery('#3b3f47', '#ff5a00') }; };

/* 造一架 Dream 系列机体。返回 group 及动态部件 */
G.makeDream = ({ livery = 'orange', pilot = true, hero = true } = {}) => {
  const root = new THREE.Group(), g = new THREE.Group(); g.scale.setScalar(SC); root.add(g);
  const add = (geo, mat, sh = true) => { const o = new THREE.Mesh(geo, mat); o.castShadow = sh; g.add(o); return o; };
  const c = { root, g, props: [] };
  const paint = paintMat(G.liveries[livery]);
  add(GEO.paint, paint); add(GEO.dark, M.dark); add(GEO.frame, M.frame); add(GEO.arm, M.arm); add(GEO.pod, M.pod); add(GEO.seat, M.seat); add(GEO.head, M.head, false); add(GEO.foot, M.foot, false); add(GEO.panel, M.panel); add(GEO.plate, M.plate, false);
  if (pilot) { c.pilot = new THREE.Group(); g.add(c.pilot); const b = new THREE.Mesh(GEO.body, M.body); b.castShadow = true; c.pilot.add(b); c.head = new THREE.Group(); c.head.position.set(0, .36, .33); c.pilot.add(c.head); const h = new THREE.Mesh(GEO.helmet, M.helmet); h.castShadow = true; c.head.add(h, new THREE.Mesh(GEO.visor, M.visor)); }
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(.17, .105), M.screen); scr.position.set(0, .165, -.72); scr.rotation.x = -.45; g.add(scr);
  add(GEO.nose, M.white, false);
  c.tailMat = new THREE.MeshBasicMaterial({ color: '#f00', side: 2 }); c.podMat = new THREE.MeshBasicMaterial({ color: '#0f0' });
  add(GEO.tail, c.tailMat, false); add(GEO.ledF, M.green, false); add(GEO.ledR, c.podMat, false);
  const spots = GEO.led.flatMap(([s, z]) => [1, -1].map(k => [s * 1.3, -.045 + k * .182, m(z), 1, k * s]));
  if (hero) for (const [x, y, z, , d] of spots) { const b = new THREE.Mesh(GEO.blade, M.blade); b.position.set(x, y, z); if (y < -.045) b.rotation.x = Math.PI; b.castShadow = true; g.add(b); c.props.push({ b, dir: d }); }
  dreamDiscs = dreamDiscs || discs(spots); { const d = new THREE.Mesh(dreamDiscs.geometry, discMat); d.renderOrder = 5; g.add(d); }
  c.setTail = v => { // v: 0 示廓 → 1 猩红刹车
    c.tailMat.color.setRGB(1.1 + v * 13, .02 + v * .22, .03 + v * .3);
    c.podMat.color.setRGB(.3 + v * 9, 4 * (1 - v) + .1, .5 * (1 - v) + .15);
  };
  c.setTail(0);
  c.spin = (dt, rpm = 1) => { for (const p of c.props) p.b.rotation.y += p.dir * dt * (24 + 30 * rpm); };
  layer1(root); return c;
};

// ───────── AI：空中的士 / 货运六旋翼 ─────────
const airTaxi = () => {
  const root = new THREE.Group(), el = (rx, ry, yo, z) => Array.from({ length: 16 }, (_, i) => { const a = i / 16 * Math.PI * 2; return [Math.cos(a) * rx, Math.sin(a) * ry + yo, z]; });
  const col = G.hash(Math.random() * 1e6 | 0) < .5 ? '#e8ebf0' : '#8fb4c9';
  const hull = Geo.loft([el(.05, .04, -.1, -2.3), el(.42, .34, -.05, -1.9), el(.74, .62, .05, -1), el(.8, .7, .1, 0), el(.6, .52, .16, 1.1), el(.26, .24, .3, 2.1), el(.05, .06, .4, 2.6)].reverse(), { closed: true, deg: 60 });
  const wing = []; for (const z of [-1.15, 1.5]) { const s = z > 0 ? 1 : 1; wing.push(Geo.box(5 * s, .07, .5, 0, .62, z)); }
  wing.push(Geo.box(.07, .9, .55, 0, .75, 2.2)); const pods = []; const props = [];
  for (const z of [-1.15, 1.5]) for (const x of [-2.4, 2.4]) { pods.push(new THREE.CapsuleGeometry(.13, .8, 4, 10).rotateX(Math.PI / 2).translate(x, .62, z)); props.push([x, .82, z]); }
  const mats = { h: paintMat(null, { color: col, normalMap: null, metalness: .4 }), d: M.pod };
  const a = new THREE.Mesh(hull, mats.h), b = new THREE.Mesh(Geo.merge(wing), mats.h), p = new THREE.Mesh(Geo.merge(pods), mats.d);
  const gl = new THREE.Mesh(new THREE.SphereGeometry(.76, 24, 12, 0, 6.3, 0, 1.25).scale(.93, .82, 1.7).translate(0, .16, -.55), G.patch(new THREE.MeshPhysicalMaterial({ color: '#0c1420', metalness: .9, roughness: .06, envMapIntensity: 1.8 }), { key: 'glass' }));
  const c = { root, props: [], tailMat: new THREE.MeshBasicMaterial({ color: '#f00' }) };
  const t = new THREE.Mesh(Geo.merge([Geo.box(.09, .5, .05, 0, .8, 2.49), Geo.box(4.9, .035, .03, 0, .62, 1.77)]), c.tailMat), w = new THREE.Mesh(Geo.merge([Geo.box(.3, .05, .05, .3, -.02, -2.0), Geo.box(.3, .05, .05, -.3, -.02, -2.0)]), M.white);
  for (const o of [a, b, p]) o.castShadow = true; root.add(a, b, p, gl, t, w);
  root.add(discs(props.map(q => [...q, 1.75])));
  c.setTail = v => c.tailMat.color.setRGB(2.2 + v * 9, .05, .08); c.setTail(0); c.spin = () => {}; layer1(root); return c;
};
const cargo = () => {
  const root = new THREE.Group(), fr = [], pd = [], ds = [];
  for (let i = 0; i < 6; i++) { const a = i / 6 * 6.2832 + .5236, x = Math.cos(a) * 1.75, z = Math.sin(a) * 1.75; fr.push(Geo.tube([0, .55, 0], [x, .6, z], .055, 8)); pd.push(new THREE.CylinderGeometry(.13, .13, .2, 14).translate(x, .66, z)); ds.push([x, .8, z, 1.35]); }
  fr.push(new THREE.CylinderGeometry(.5, .62, .3, 6).translate(0, .55, 0)); for (const s of [1, -1]) fr.push(Geo.path([[s * .75, .4, .7], [s * .85, -.8, .8], [s * .85, -.8, -.8], [s * .75, .4, -.7]], .035));
  const hue = ['#2f6f9f', '#c9a227', '#7c8791'][Math.random() * 3 | 0];
  const box = Geo.merge([Geo.box(1.35, .95, 1.7, 0, -.15, 0), ...[-.6, -.2, .2, .6].flatMap(z => [Geo.box(1.4, .85, .06, 0, -.15, z)])]);
  const c = { root, tailMat: new THREE.MeshBasicMaterial({ color: '#f00' }) }; const A = new THREE.Mesh(Geo.merge([...fr, ...pd]), M.frame), B = new THREE.Mesh(box, std({ color: hue, roughness: .55, metalness: .3 }));
  const t = new THREE.Mesh(Geo.merge([Geo.box(.12, .3, .03, .58, -.1, .87), Geo.box(.12, .3, .03, -.58, -.1, .87)]), c.tailMat), w = new THREE.Mesh(Geo.box(1.1, .06, .03, 0, -.45, -.87), M.white);
  A.castShadow = B.castShadow = true; root.add(A, B, t, w, discs(ds)); c.setTail = v => c.tailMat.color.setRGB(2.4 + v * 9, .05, .08); c.setTail(0); c.spin = () => {}; layer1(root); return c;
};
G.makeAI = i => { const k = i % 5; return k === 1 ? airTaxi() : k === 3 ? cargo() : G.makeDream({ hero: false, livery: ['white', 'x', 'silver', 'x', 'graphite'][k] }); };

// ───────── 尾焰（氮气）与飞行轨迹 ─────────
G.makeFlame = () => {
  const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: 2, uniforms: { ...U, uP: { value: 0 } },
    vertexShader: `uniform float uP,uTime;varying float vT;varying vec3 vN,vV;void main(){vT=uv.y;vec3 p=position;float l=uv.y;p.xy*=1.+.12*sin(uTime*70.+l*22.)*l;p.z*=uP*(1.+.1*sin(uTime*91.));vec4 mv=modelViewMatrix*vec4(p,1.);vN=normalize(normalMatrix*normal);vV=normalize(-mv.xyz);gl_Position=projectionMatrix*mv;}`,
    fragmentShader: `uniform float uP,uTime;varying float vT;varying vec3 vN,vV;void main(){float e=pow(abs(dot(vN,vV)),1.4);float d=.65+.35*cos(vT*34.-uTime*40.);vec3 c=mix(vec3(1.4,1.8,4.),vec3(.75,.16,3.),smoothstep(0.,.55,vT));c=mix(c,vec3(1.3,.1,1.5),smoothstep(.5,1.,vT));float a=pow(1.-vT,1.5)*e*d*smoothstep(.02,.25,uP);gl_FragColor=vec4(c*a*3.2,1.);}` });
  const pts = []; for (let i = 0; i <= 14; i++) { const t = i / 14; pts.push(new THREE.Vector2(.085 * Math.pow(1 - t, .55) * (1 + .9 * Math.sin(t * 2.6)) + .002, t * 3.4)); }
  const geo = new THREE.LatheGeometry(pts, 18); // uv.y 沿长度
  geo.rotateX(Math.PI / 2); const root = new THREE.Group();
  for (const [x, y, z, k] of [[-.13, .02, 1.36, 1], [.13, .02, 1.36, 1], [-1.3, -.045, 1.12, .42], [1.3, -.045, 1.12, .42]]) { const o = new THREE.Mesh(geo, mat); o.position.set(x * SC, y * SC, z * SC); o.scale.set(k * 1.5, k * 1.5, k * 1.25); o.renderOrder = 7; root.add(o); }
  root.visible = false; layer1(root); return { root, set: p => { mat.uniforms.uP.value = p; root.visible = p > .02; } };
};

G.makeTrails = () => {
  const N = 72, R = [-1.3, 1.3].flatMap(x => [[x * SC, -.02, 1.05 * SC, x < 0 ? 0 : 1, 1], [x * SC, -.02, -1 * SC, x < 0 ? 0 : 1, .55]]);
  const nT = R.length, pos = new Float32Array(nT * N * 2 * 3), dir = new Float32Array(nT * N * 2 * 3), dat = new Float32Array(nT * N * 2 * 4), idx = [];
  for (let t = 0; t < nT; t++) for (let i = 0; i < N - 1; i++) { const a = (t * N + i) * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  const geo = new THREE.BufferGeometry(); geo.setIndex(idx); for (const [n, a, k] of [['position', pos, 3], ['aDir', dir, 3], ['aDat', dat, 4]]) geo.setAttribute(n, new THREE.BufferAttribute(a, k).setUsage(THREE.DynamicDrawUsage));
  const side = new Float32Array(nT * N * 2); R.forEach((r, t) => side.fill(r[3], t * N * 2, (t + 1) * N * 2)); geo.setAttribute('aSide', new THREE.BufferAttribute(side, 1));
  const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, blending: THREE.AdditiveBlending, uniforms: { ...U, uNos: { value: 0 }, uAmp: { value: 1 } },
    vertexShader: `attribute vec3 aDir;attribute vec4 aDat;attribute float aSide;varying float vS;varying vec4 vD;uniform float uNos;
      void main(){vD=aDat;vS=aSide;vec3 v=cameraPosition-position;vec3 s=normalize(cross(aDir,v)+vec3(1e-5));float w=(.045+.10*aDat.w+.05*uNos)*(1.-.55*aDat.x)*aDat.z*smoothstep(.5,9.,length(v));
      gl_Position=projectionMatrix*viewMatrix*vec4(position+s*aDat.y*w*1.6,1.);}`,
    // 巡航=暖橙；漂移或雨夜=左青右粉；氮气=蓝紫
    fragmentShader: `varying vec4 vD;varying float vS;uniform float uNight,uNos,uAmp,uTime;void main(){
      float dr=clamp(max(vD.w,uNight*.8),0.,1.);vec3 warm=mix(vec3(3.4,1.3,.3),vec3(2.6,.4,.1),vD.x);
      vec3 cp=mix(vec3(.12,2.6,3.2),vec3(3.3,.35,1.9),vS);vec3 c=mix(warm,cp,dr);c=mix(c,mix(vec3(.6,.7,4.),vec3(2.2,.3,4.),vS),uNos*.75);
      float e=1.-abs(vD.y);float core=pow(e,5.)*1.5+pow(e,1.6)*.35;float a=pow(1.-vD.x,1.6)*smoothstep(0.,.03,vD.x)*uAmp*(.38+.9*vD.w+.8*uNos);
      a*=.8+.2*sin(vD.x*60.-uTime*30.);gl_FragColor=vec4(c*core*a,1.);}` });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 6; mesh.layers.enable(1);
  const H = R.map(() => []), tmp = new V3(); let acc = 0;
  return { mesh, mat, clear() { H.forEach(h => h.length = 0); },
    update(dt, craft, drift) {
      acc += dt; const push = acc > 1 / 70; if (push) acc = 0;
      R.forEach((r, t) => {
        tmp.set(r[0], r[1], r[2]); craft.root.localToWorld(tmp); const p = [tmp.x, tmp.y, tmp.z - G.origin, drift * r[4]], h = H[t]; // 以绝对 z 存储
        if (push || !h.length) { h.unshift(p); if (h.length > N) h.pop(); } else h[0] = p;
        for (let i = 0; i < N; i++) { const q = h[Math.min(i, h.length - 1)], a = h[Math.min(Math.max(i - 1, 0), h.length - 1)], b = h[Math.min(i + 1, h.length - 1)];
          for (let k = 0; k < 2; k++) { const o = (t * N + i) * 2 + k; pos[o * 3] = q[0]; pos[o * 3 + 1] = q[1]; pos[o * 3 + 2] = q[2] + G.origin; dir[o * 3] = a[0] - b[0]; dir[o * 3 + 1] = a[1] - b[1]; dir[o * 3 + 2] = a[2] - b[2] - 1e-4; dat[o * 4] = i / (N - 1); dat[o * 4 + 1] = k ? 1 : -1; dat[o * 4 + 2] = r[4]; dat[o * 4 + 3] = q[3]; } }
      });
      for (const n of ['position', 'aDir', 'aDat']) geo.attributes[n].needsUpdate = true;
    } };
};
G.CRAFT_SC = SC;
})();
