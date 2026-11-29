// Dream Pro — real-time 3D for the deck.
// Model: assets/model/dream-lite.glb (CoolFly structural CAD, reduced). Livery and Pro modules follow the
// confirmed film03 cockpit prop: pearl-white fairings, black tube cage, parachute pod on the roof, belly
// airbag pods, skid gear with spring bumpers, roof sensors and a nose camera dome (sizes estimated).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// Bundled by tools/build_3d.mjs into js/dream3d.bundle.js (a classic script exposing window.Dream3D).
// The model and the Draco decoder arrive as classic scripts too (window.__DREAM_GLB, window.__DRACO_SRC),
// so the deck runs from file:// with no server and inside sandboxed viewers that refuse .glb files.
function b64ToBuffer(b64) {
  const bin = atob(b64); const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out.buffer;
}

export async function createDream(canvas, { onProgress, onFrame } = {}) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.0; r.outputColorSpace = THREE.SRGBColorSpace;
  r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(r);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.55;

  const key = new THREE.SpotLight(0xffffff, 700, 0, 0.6, 0.85, 2);
  key.position.set(1.5, 12, 3); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; scene.add(key);
  const rimO = new THREE.DirectionalLight(0xff6a1a, 1.7); rimO.position.set(-7, 2.2, -6); scene.add(rimO);   // CoolFly orange rim
  const rimC = new THREE.DirectionalLight(0xbfd2ff, 2.0); rimC.position.set(8, 3, -4); scene.add(rimC);
  const fill = new THREE.DirectionalLight(0xffffff, 0.7); fill.position.set(0, 4, 9); scene.add(fill);

  // floor: soft shadow + a landing-pad disc with fine rings (drawn in the shader, no textures)
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ opacity: 0.55 }));
  shadow.rotation.x = -Math.PI / 2; shadow.receiveShadow = true; scene.add(shadow);
  const padMat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { uTime: { value: 0 }, uGlow: { value: 1 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
    fragmentShader: `varying vec2 vUv; uniform float uTime; uniform float uGlow;
      float ring(float d, float r, float w){ return smoothstep(w, 0., abs(d - r)); }
      void main(){
        vec2 p = vUv * 2. - 1.; float d = length(p); float a = atan(p.y, p.x);
        float base = smoothstep(1., 0.15, d) * 0.10;
        float rings = ring(d, .62, .004) * .55 + ring(d, .64, .0015) * .35 + ring(d, .92, .002) * .25;
        float ticks = step(.9, fract(a / 6.2831853 * 72.)) * smoothstep(.0, .01, d - .885) * smoothstep(.01, 0., d - .915) * .5;
        float sweep = pow(max(0., cos(a - uTime * .6)), 24.) * smoothstep(.95, .3, d) * .22 * uGlow;
        vec3 col = mix(vec3(.75, .78, .82), vec3(1., .36, 0.), .55 * uGlow);
        float alpha = base + (rings + ticks) * .9 + sweep;
        gl_FragColor = vec4(mix(vec3(.6,.64,.7), col, clamp(rings * 1.4 + sweep * 3., 0., 1.)), alpha * smoothstep(1., .96, d));
      }`,
  });
  const pad = new THREE.Mesh(new THREE.PlaneGeometry(7.4, 7.4), padMat); pad.rotation.x = -Math.PI / 2; pad.position.y = 0.002; scene.add(pad);

  const dl = new DRACOLoader(); dl.setDecoderConfig({ type: 'js' });
  dl._loadLibrary = (url) => (url === 'draco_decoder.js' ? Promise.resolve(window.__DRACO_SRC) : Promise.reject(new Error('no ' + url)));
  const loader = new GLTFLoader(); loader.setDRACOLoader(dl);
  onProgress && onProgress(0.5);
  const gltf = await loader.parseAsync(b64ToBuffer(window.__DREAM_GLB), '');
  onProgress && onProgress(1);
  const src = gltf.scene;
  const drop = []; src.traverse((o) => { if (o.isCamera || o.isLight) drop.push(o); }); drop.forEach((o) => o.parent.remove(o));

  const pearl = new THREE.MeshPhysicalMaterial({ color: 0xefede9, roughness: 0.3, metalness: 0, clearcoat: 0.8, clearcoatRoughness: 0.18 });
  const cage = new THREE.MeshStandardMaterial({ color: 0x17181b, roughness: 0.48, metalness: 0.35 });
  const seatG = new THREE.MeshStandardMaterial({ color: 0x58595b, roughness: 0.92 });
  const strap = new THREE.MeshStandardMaterial({ color: 0x111112, roughness: 0.9 });
  src.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = true; o.receiveShadow = true;
    if (o.name === 'Plane011' || o.name === 'Plane012') o.visible = false;
    if (o.name === 'Plane010' && o.material.map) {
      o.material = o.material.clone(); const t = o.material.map.clone();
      t.wrapS = THREE.RepeatWrapping; t.repeat.x = -1; t.offset.x = 1; t.needsUpdate = true; o.material.map = t;
    }
    const m = o.material, col = m && m.color;
    if (col && !m.map) {
      const hsl = {}; col.getHSL(hsl);
      if (hsl.s > 0.6 && hsl.h < 0.1 && hsl.l > 0.15 && !/^SHELL/.test(o.name)) o.material = pearl;
    }
    if (m && (m.name === 'Material #847' || m.name === 'Material #850')) o.material = cage;
    if (m && /^Material #279111/.test(m.name)) o.material = pearl;
    if (/BREP_077$|D947E9F6A009$|2D7A1F477588$|EA3D935BC002$/.test(o.name)) o.material = seatG;
    if (o.material && o.material.name === 'Material #144') o.material = strap;
  });
  const mixer = new THREE.AnimationMixer(src); gltf.animations.forEach((a) => mixer.clipAction(a).play()); mixer.setTime(0.07);

  const g = new THREE.Group(); const inner = new THREE.Group(); inner.add(src); inner.scale.setScalar(0.1); g.add(inner); scene.add(g);
  g.updateMatrixWorld(true);
  let box = new THREE.Box3().setFromObject(inner); const c = box.getCenter(new THREE.Vector3());
  inner.position.set(-c.x, -box.min.y, -c.z);

  // Pro modules (pilot faces +z; ground at y = -LIFT in g's frame)
  const LIFT = 0.28;
  const shellW = new THREE.MeshPhysicalMaterial({ color: 0xf2f1ed, roughness: 0.33, clearcoat: 0.6, clearcoatRoughness: 0.25 });
  const blk = new THREE.MeshStandardMaterial({ color: 0x141416, roughness: 0.5, metalness: 0.25 });
  const rubber = new THREE.MeshStandardMaterial({ color: 0x0c0c0c, roughness: 0.85 });
  const pro = new THREE.Group(); g.add(pro);
  const put = (geo, mat, x, y, z, rx = 0, ry = 0, rz = 0) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
    m.castShadow = m.receiveShadow = true; pro.add(m); return m;
  };
  const pod = (w, h, l, ch) => {
    const s2 = new THREE.Shape();
    s2.moveTo(-l / 2, h); s2.lineTo(l / 2, h); s2.lineTo(l / 2, ch); s2.lineTo(l / 2 - ch * 1.6, 0);
    s2.lineTo(-l / 2 + ch * 1.6, 0); s2.lineTo(-l / 2, ch); s2.closePath();
    const geo = new THREE.ExtrudeGeometry(s2, { depth: w - 0.06, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.025, bevelSegments: 3 });
    geo.translate(0, 0, -(w - 0.06) / 2); geo.rotateY(Math.PI / 2);
    return geo;
  };
  const bagF = put(pod(0.80, 0.24, 0.80, 0.08), shellW, 0, 0.08, 1.72);
  const bagM = put(pod(0.70, 0.17, 0.82, 0.06), shellW, 0, -0.17, 0.0);
  const bagR = put(pod(0.80, 0.26, 0.78, 0.08), shellW, 0, 0.16, -1.62);
  const chute = new THREE.Shape(); chute.moveTo(-0.30, 0); chute.lineTo(0.22, 0); chute.quadraticCurveTo(0.32, 0, 0.32, 0.10);
  chute.lineTo(0.30, 0.14); chute.quadraticCurveTo(0.27, 0.20, 0.12, 0.21); chute.lineTo(-0.24, 0.21); chute.quadraticCurveTo(-0.30, 0.21, -0.30, 0.15); chute.closePath();
  const cg = new THREE.ExtrudeGeometry(chute, { depth: 0.66, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.03, bevelSegments: 4 });
  cg.translate(0, 0, -0.33); cg.rotateY(Math.PI / 2);
  const chuteMesh = put(cg, shellW, 0, 2.27, -0.78);
  const ground = -LIFT, R = 0.028;
  for (const sx of [-0.62, 0.62]) {
    put(new THREE.CylinderGeometry(R, R, 2.5, 20), blk, sx, ground + R, 0.05, Math.PI / 2);
    for (const end of [-1, 1]) {
      const z0 = 0.05 + end * 1.25;
      for (let k = 0; k < 9; k++) put(new THREE.TorusGeometry(R + 0.012, 0.009, 8, 20), rubber, sx, ground + R, z0 + end * (0.02 + k * 0.022));
      put(new THREE.CylinderGeometry(R * 1.25, R * 1.25, 0.13, 20), rubber, sx, ground + R, z0 + end * 0.29, Math.PI / 2);
    }
    for (const sz of [-0.75, 0.8]) {
      const a = new THREE.Vector3(sx, ground + R, sz), b = new THREE.Vector3(Math.sign(sx) * 0.40, 0.03, Math.sign(sz) * 0.25);
      const len = a.distanceTo(b), mid = a.clone().add(b).multiplyScalar(0.5);
      const m = put(new THREE.CylinderGeometry(0.022, 0.022, len, 14), blk, mid.x, mid.y, mid.z);
      m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
    }
  }
  const roofY = (z) => 2.24 - (z + 0.9) * 0.183 + 0.03;
  for (const [x, z] of [[0.36, 1.15], [-0.36, 1.15], [0.36, 0.35], [-0.36, 0.35]]) {
    put(new THREE.CylinderGeometry(0.035, 0.035, 0.05, 20), blk, x, roofY(z) + 0.025, z);
    put(new THREE.CylinderGeometry(0.055, 0.05, 0.11, 24), rubber, x, roofY(z) + 0.105, z);
  }
  put(new THREE.BoxGeometry(0.14, 0.03, 0.14), blk, 0.22, 1.29, 1.95);
  put(new THREE.SphereGeometry(0.05, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xc8ccd2, roughness: 0.08, metalness: 0.9 }), 0.22, 1.305, 1.95);
  g.position.y = LIFT;
  g.updateMatrixWorld(true); box = new THREE.Box3().setFromObject(g);

  // hotspots, in g's frame: position + outward normal (hidden when facing away from the camera)
  const spots = {
    chute: { p: [0, 2.56, -0.78], n: [0, 1, -0.3] },
    sensor: { p: [-0.36, roofY(1.15) + 0.2, 1.15], n: [0, 1, 0.6] },
    bags: { p: [0, -0.05, 1.95], n: [0, -0.4, 1] },
    bagsRear: { p: [0, 0.05, -2.0], n: [0, -0.4, -1] },
    cam: { p: [0.22, 1.36, 2.02], n: [0, 0.3, 1] },
    motor: { p: [box.max.x * 0.82, 0.95, 1.05], n: [1, 0.2, 0.3] },
    skid: { p: [0.62, -0.2, 1.4], n: [1, -0.2, 0.4] },
  };
  const spotObjs = {};
  for (const [k, s] of Object.entries(spots)) {
    const o = new THREE.Object3D(); o.position.set(...s.p); g.add(o); spotObjs[k] = { o, n: new THREE.Vector3(...s.n).normalize() };
  }

  const cam = new THREE.PerspectiveCamera(28, 16 / 9, 0.05, 200);
  const target = new THREE.Vector3(0, 1.0, 0);
  // spherical orbit state: azimuth (around y), elevation, distance
  const st = { az: 0.72, el: 0.20, dist: 11.5, vaz: 0, auto: 0.045, drag: false };
  const goal = { az: st.az, el: st.el, dist: st.dist, tx: 0, ty: 1.0, set: false };
  const views = {
    hero: { az: 0.72, el: 0.20, dist: 11.5, ty: 1.0 },
    front: { az: 0.0, el: 0.10, dist: 11.0, ty: 1.0 },
    side: { az: Math.PI / 2, el: 0.08, dist: 11.8, ty: 1.0 },
    top: { az: 0.35, el: 1.25, dist: 12.5, ty: 0.6 },
    rear: { az: Math.PI - 0.7, el: 0.28, dist: 11.2, ty: 1.1 },
    low: { az: 0.5, el: -0.02, dist: 9.6, ty: 1.2 },
  };
  function setView(name, { auto = true } = {}) {
    const v = views[name]; if (!v) return;
    // shortest turn to the new azimuth
    let az = v.az; const tau = Math.PI * 2;
    while (az - st.az > Math.PI) az -= tau; while (az - st.az < -Math.PI) az += tau;
    Object.assign(goal, { az, el: v.el, dist: v.dist, ty: v.ty, set: true });
    st.auto = auto ? 0.045 : 0;
  }

  // pointer: drag to orbit
  let lx = 0, ly = 0, idleT = 0;
  canvas.addEventListener('pointerdown', (e) => { st.drag = true; lx = e.clientX; ly = e.clientY; canvas.setPointerCapture(e.pointerId); goal.set = false; e.stopPropagation(); });
  canvas.addEventListener('pointermove', (e) => {
    if (!st.drag) return;
    const dx = e.clientX - lx, dy = e.clientY - ly; lx = e.clientX; ly = e.clientY;
    st.vaz = -dx * 0.006; st.az += st.vaz; st.el = Math.max(-0.05, Math.min(1.3, st.el + dy * 0.004)); idleT = 0;
  });
  const up = (e) => { st.drag = false; };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('click', (e) => e.stopPropagation());

  let w = 0, h = 0;
  function resize() {
    const rect = canvas.getBoundingClientRect();
    const nw = Math.max(2, Math.round(rect.width)), nh = Math.max(2, Math.round(rect.height));
    if (nw === w && nh === h) return; w = nw; h = nh;
    r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(3.4e6 / (w * h))));
    r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
  }

  const clock = new THREE.Clock();
  let running = false, raf = 0, t = 0, bob = 0;
  const tmp = new THREE.Vector3(), toCam = new THREE.Vector3(), nW = new THREE.Vector3();
  function frame() {
    if (!running) return;
    raf = requestAnimationFrame(frame);
    const dt = Math.min(clock.getDelta(), 0.05); t += dt;
    resize();
    if (goal.set) {
      const k = 1 - Math.pow(0.0025, dt);
      st.az += (goal.az - st.az) * k; st.el += (goal.el - st.el) * k; st.dist += (goal.dist - st.dist) * k; target.y += (goal.ty - target.y) * k;
      if (Math.abs(goal.az - st.az) < 0.002 && Math.abs(goal.el - st.el) < 0.002) goal.set = false;
    } else if (!st.drag) {
      idleT += dt; st.vaz *= Math.pow(0.04, dt); st.az += st.vaz + st.auto * dt * Math.min(1, idleT / 1.5);
    }
    bob = Math.sin(t * 0.9) * 0.015;
    g.position.y = LIFT + bob;
    padMat.uniforms.uTime.value = t;
    cam.position.set(target.x + Math.sin(st.az) * Math.cos(st.el) * st.dist, target.y + Math.sin(st.el) * st.dist, target.z + Math.cos(st.az) * Math.cos(st.el) * st.dist);
    cam.lookAt(target);
    r.render(scene, cam);
    if (onFrame) {
      const out = {};
      for (const [k, s] of Object.entries(spotObjs)) {
        s.o.getWorldPosition(tmp);
        toCam.copy(cam.position).sub(tmp).normalize();
        nW.copy(s.n).applyQuaternion(g.quaternion);
        const facing = nW.dot(toCam);
        tmp.project(cam);
        out[k] = { x: (tmp.x * 0.5 + 0.5) * w, y: (-tmp.y * 0.5 + 0.5) * h, vis: facing > -0.15 && tmp.z < 1 };
      }
      onFrame(out, { az: st.az, el: st.el });
    }
  }
  function start() { if (running) return; running = true; clock.getDelta(); frame(); }
  function stop() { running = false; cancelAnimationFrame(raf); }
  function renderOnce() { resize(); cam.position.set(target.x + Math.sin(st.az) * Math.cos(st.el) * st.dist, target.y + Math.sin(st.el) * st.dist, target.z + Math.cos(st.az) * Math.cos(st.el) * st.dist); cam.lookAt(target); r.render(scene, cam); }
  function setPadGlow(v) { padMat.uniforms.uGlow.value = v; }
  function jump(name) { const v = views[name]; Object.assign(st, { az: v.az, el: v.el, dist: v.dist }); target.y = v.ty; goal.set = false; }

  // used by tools/render_turntable.js to film a 360° turn for the PowerPoint version
  function setOrbit({ az = st.az, el = st.el, dist = st.dist, ty = target.y, time = t } = {}) {
    Object.assign(st, { az, el, dist }); target.y = ty; t = time; padMat.uniforms.uTime.value = time; goal.set = false;
  }

  return { start, stop, setView, jump, renderOnce, setOrbit, setPadGlow, box, views };
}
