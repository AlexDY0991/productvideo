// CoolFly Pre-A deck — editable PowerPoint version of index.html.
// Native text, shapes, tables and charts on three layouts (NIGHT, PEARL, BLEED); video loops as backgrounds;
// the live 3D is replaced by a filmed 360° turn. Motion (transitions, entrance effects, video autoplay/loop) is
// written afterwards by add_motion.py from motion.json, which this script emits.
// Usage: NODE_PATH=<dir with pptxgenjs> node pptx/build_pptx.js   → pptx/CoolFly-PreA.raw.pptx + pptx/motion.json
const pptxgen = require('pptxgenjs');
const fs = require('fs');
const path = require('path');

const HERE = __dirname;
const M = (f) => (f.endsWith('.mp4') && f !== 'dream-pro-turntable.mp4' ? path.join(HERE, '..', 'assets', 'video', f) : path.join(HERE, 'media', f));
const b64 = (f) => 'data:image/png;base64,' + fs.readFileSync(M(f)).toString('base64');
const u = (px) => +(px / 144).toFixed(4); // 1920×1080 stage px → inches on the 13.333×7.5 slide

// theme: dk1 night · lt1 pearl · dk2 ink · lt2 pearl-2 · accent1 CoolFly orange
const THEME = {
  name: 'CoolFly', headFontFace: 'Microsoft YaHei', bodyFontFace: 'Microsoft YaHei',
  colors: { dk1: '07090C', lt1: 'EEECE8', dk2: '121418', lt2: 'E3E1DC', accent1: 'FF5A00', accent2: 'A3A9B1', accent3: '3BE38F', accent4: '4A4F58', accent5: '565B63', accent6: 'FF8240', hlink: 'FF5A00', folHlink: 'FF8240' },
};
const HEX = { night: '07090C', night2: '0E1116', panel: '151A21', pearl: 'EEECE8', pearl2: 'E3E1DC', ink: '121418', mist: 'A3A9B1', mistInk: '565B63', orange: 'FF5A00', orangeHi: 'FF8240', green: '3BE38F', fault: 'FF3B30', graphite: '4A4F58', line: '30343B', lineInk: 'CFCDC8' };
const CN = 'Microsoft YaHei', SANS = 'Arial', DISP = 'Arial Black';

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: CN, bodyFontFace: CN };
pres.title = '酷飞 Pre-A 路演'; pres.author = 'CoolFly 酷飞'; pres.company = '酷飞（浙江）飞行器技术有限公司'; pres.subject = 'Pre-A Investor Presentation 2026';
const C = pres.SchemeColor;
const COL = { night: C.text1, pearl: C.background1, ink: C.text2, pearl2: C.background2, orange: C.accent1, mist: C.accent2, green: C.accent3, graphite: C.accent4, mistInk: C.accent5 };

const TOTAL = 25;
const motion = {}; let slideNo = 0;
const A = (name, effect = 'rise', delay = 0, dur = 700) => { (motion[slideNo].fx ||= []).push({ name, effect, delay, dur }); return name; };
const videos = (v) => (motion[slideNo].videos ||= []).push(v);

/* ---------------- layouts ---------------- */
function corners(color) {
  const L = 26, o = [];
  const seg = (x, y, w, h) => o.push({ line: { x: u(x), y: u(y), w: u(w), h: u(h), line: { color, width: 1.25, transparency: 45 } } });
  seg(48, 40, L, 0); seg(48, 40, 0, L);
  seg(1872 - L, 40, L, 0); seg(1872, 40, 0, L);
  seg(48, 1040, L, 0); seg(48, 1040 - L, 0, L);
  seg(1872 - L, 1040, L, 0); seg(1872, 1040 - L, 0, L);
  return o;
}
function master(title, bg, fg, logo, withTitle) {
  const objects = [...corners(fg)];
  if (withTitle !== 'bare') {
    objects.push({ image: { x: u(92), y: u(44), w: u(96), h: u(20), path: M(logo) } });
    objects.push({ text: { text: 'PRE-A · 2026', options: { x: u(1430), y: u(36), w: u(400), h: u(34), fontFace: SANS, fontSize: 7.5, bold: true, color: fg, transparency: 30, align: 'right', margin: 0 } } });
  }
    if (withTitle === true) {
    objects.push({ placeholder: { options: { name: 'eyebrow', type: 'body', x: u(128), y: u(100), w: u(1500), h: u(40), fontFace: SANS, fontSize: 9, bold: true, color: fg === HEX.pearl ? HEX.mist : HEX.mistInk, charSpacing: 2, margin: 0, align: 'left', valign: 'middle' }, text: '' } });
    objects.push({ placeholder: { options: { name: 'title', type: 'title', x: u(128), y: u(146), w: u(1640), h: u(180), fontFace: CN, fontSize: 34, bold: true, color: fg, margin: 0, align: 'left', valign: 'top', lineSpacingMultiple: 1.05 }, text: '' } });
  }
  pres.defineSlideMaster({ title, background: { color: bg }, objects, slideNumber: { x: u(1690), y: u(1012), w: u(150), h: u(34), fontFace: SANS, fontSize: 11, bold: true, color: fg, align: 'right', margin: 0, valign: 'middle' } });
}
master('NIGHT', HEX.night, HEX.pearl, 'logo-pearl.png', true);
master('PEARL', HEX.pearl, HEX.ink, 'logo-ink.png', true);
master('BLEED', HEX.night, HEX.pearl, 'logo-pearl.png', 'bare');

/* ---------------- helpers ---------------- */
function slide(layout, section, notes) {
  slideNo++; motion[slideNo] = {};
  const opts = { masterName: layout };
  if (section) { pres.addSection({ title: section }); }
  opts.sectionTitle = curSection = section || curSection;
  const s = pres.addSlide(opts);
  if (notes) s.addNotes(notes);
  return s;
}
let curSection = '';
function head(s, en, cn, title, size) {
  s.addText([{ text: en.toUpperCase() + '  ', options: {} }, { text: '/', options: { color: HEX.orange } }, { text: '  ' + cn, options: {} }], { placeholder: 'eyebrow' });
  s.addText(title, size ? { placeholder: 'title', fontSize: size } : { placeholder: 'title' });
  A('@eyebrow', 'fade', 0, 500); A('@title', 'rise', 120, 800);
}
function chap(s, text, light) {
  s.addText([{ text: '● ', options: { color: HEX.orange } }, { text, options: {} }], { x: u(92), y: u(1012), w: u(800), h: u(34), fontFace: SANS, fontSize: 8, bold: true, color: light ? HEX.ink : HEX.pearl, transparency: 25, margin: 0, valign: 'middle', isTextBox: true, objectName: 'Chapter label' });
}
const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, margin: 0, fontFace: CN, valign: 'top' }, o));
const R = (s, o) => s.addShape(pres.ShapeType.rect, Object.assign({ line: { type: 'none' } }, o));
const LINE = (s, x, y, w, h, color = HEX.line, width = 1, extra = {}) => s.addShape(pres.ShapeType.line, Object.assign({ x: u(x), y: u(y), w: u(w), h: u(h), line: Object.assign({ color, width }, extra.line || {}) }, extra.o || {}));
function foot(s, runs, y = 940, light) {
  R(s, { x: u(128), y: u(y + 14), w: u(44), h: u(3), fill: { color: HEX.orange }, objectName: A('Foot rule', 'wipeL', 900, 600) });
  T(s, runs, { x: u(194), y: u(y), w: u(1560), h: u(34), fontSize: 12, bold: true, color: light ? HEX.ink : HEX.pearl, valign: 'middle', objectName: A('Foot text', 'fade', 1000, 700) });
}
function bg(s, file, o = {}) { s.addImage(Object.assign({ path: M(file), x: 0, y: 0, w: 13.333, h: 7.5, objectName: 'Background' }, o)); }
function video(s, file, o = {}, durMs) {
  const name = o.objectName || 'Background video';
  s.addMedia(Object.assign({ type: 'video', path: M(file), x: 0, y: 0, w: 13.333, h: 7.5, cover: b64(file.replace('.mp4', '-poster.png')), objectName: name }, o));
  videos({ name, dur: durMs });
}
function overlay(s, file, o) { s.addImage(Object.assign({ path: M(file), objectName: 'Shade' }, o)); }

/* ======================= 01 COVER ======================= */
{
  const s = slide('BLEED', '封面', '开场：酷飞（CoolFly）Pre-A 路演。一句话定位——站姿 + 坐姿双产品线的个人电动飞行器公司，以超轻型路径先交付、再扩展。');
  video(s, 'coast-aerial.mp4', {}, 5000);
  overlay(s, 'shade-left.png', { x: 0, y: 0, w: 9.5, h: 7.5 });
  overlay(s, 'shade-bottom.png', { x: 0, y: 0, w: 13.333, h: 7.5 });
  T(s, [{ text: 'PRE-A INVESTOR PRESENTATION  ' }, { text: '·', options: { color: HEX.orange } }, { text: '  2026' }], { x: u(160), y: u(290), w: u(900), h: u(34), fontFace: SANS, fontSize: 9, bold: true, color: HEX.mist, charSpacing: 2, valign: 'middle', objectName: A('Kicker', 'fade', 300, 700) });
  s.addImage({ path: M('logo-pearl.png'), x: u(150), y: u(360), w: u(1060), h: u(221), objectName: A('Logo', 'wipeL', 600, 1400) });
  T(s, '高度，由你定义', { x: u(160), y: u(630), w: u(900), h: u(80), fontSize: 30, color: HEX.pearl, charSpacing: 9, objectName: A('Slogan', 'rise', 1500, 900) });
  T(s, 'YOUR WILL. YOUR ALTITUDE.', { x: u(166), y: u(724), w: u(900), h: u(40), fontFace: DISP, fontSize: 12, italic: true, color: HEX.orange, charSpacing: 3, objectName: A('Slogan EN', 'rise', 1750, 900) });
  T(s, '酷飞（浙江）飞行器技术有限公司\nHangzhou · China', { x: u(166), y: u(880), w: u(700), h: u(70), fontSize: 10, color: HEX.mist, lineSpacingMultiple: 1.3, objectName: A('Company', 'fade', 2200, 700) });
}

/* ======================= 02 OVERVIEW ======================= */
{
  const s = slide('NIGHT', 'Overview', '五个问题对应后面五章：为什么是个人飞行器、为什么是 CoolFly、订单交付与产能、商业模式、本轮融资。重点停在 70+ 架签约订单和 ¥7,000 万 Pre-A。');
  head(s, 'Overview', '投资摘要', 'CoolFly 项目总览');
  T(s, '站姿 + 坐姿双产品线的个人电动飞行器公司，以超轻型路径先交付、再扩展', { x: u(128), y: u(240), w: u(1500), h: u(44), fontSize: 14, color: HEX.mist, objectName: A('Subtitle', 'fade', 250, 700) });
  const cols = [
    ['01', '为什么是个人飞行器', '¥600', '亿', 'TAM · 现可进入 ¥500 亿', ['同类产品已高价交付', 'Jetson 订单排至 2028 年', '美欧监管路径已打开']],
    ['02', '为什么是 CoolFly', '站姿+坐姿', '', '双产品线 · $9.9–18.8 万', ['Urban 全球首款站姿个人飞行器', '三层安全 · 专利 15 项', '研发团队 50+ 人']],
    ['03', '订单、交付与产能', '70+', '架', '签约订单 · 6 个国家和地区', ['已在美加法实现交付', '海外订单占比约九成', '规模交付待新产线']],
    ['04', '商业模式', '整机+服务', '', '经销商模式', ['经销商销售整机', '培训、保险、维护服务', '轻资产全球出海']],
    ['05', '本轮融资', '¥7,000', '万', 'Pre-A 轮', ['约合 1,000 万美元', '新产线年产 500 架', '海外认证与渠道拓展']],
  ];
  const X0 = 128, W = 1624 / 5, Y0 = 330;
  cols.forEach(([n, h, big, unit, lab, items], i) => {
    const x = X0 + i * W, hl = i === 2, d = 300 + i * 110;
    if (hl) {
      R(s, { x: u(x), y: u(Y0), w: u(W), h: u(530), fill: { color: HEX.orange, transparency: 88 }, objectName: A(`Highlight ${n}`, 'fade', d, 800) });
      R(s, { x: u(x), y: u(Y0), w: u(W), h: u(3), fill: { color: HEX.orange }, objectName: A(`Highlight bar ${n}`, 'wipeL', d + 200, 600) });
    }
    LINE(s, x, Y0, 0, 530, HEX.line, 0.75);
    if (i === 4) LINE(s, x + W, Y0, 0, 530, HEX.line, 0.75);
    const isCN = !/^[¥\d]/.test(big);
    const run = [{ text: big, options: { fontFace: isCN ? CN : DISP, fontSize: isCN ? 26 : 30, bold: true, color: hl ? HEX.orange : HEX.pearl } }];
    if (unit) run.push({ text: unit, options: { fontFace: CN, fontSize: 15, bold: true, color: hl ? HEX.orange : HEX.pearl } });
    T(s, [{ text: n + '\n', options: { fontFace: SANS, fontSize: 8, bold: true, color: HEX.mist, charSpacing: 3, breakLine: false } }, { text: h, options: { fontSize: 12, bold: true, color: HEX.pearl } }], { x: u(x + 30), y: u(Y0 + 30), w: u(W - 50), h: u(90), lineSpacingMultiple: 1.5, objectName: A(`Col ${n} head`, 'rise', d, 700) });
    T(s, run, { x: u(x + 28), y: u(Y0 + 140), w: u(W - 40), h: u(80), valign: 'middle', objectName: A(`Col ${n} number`, 'rise', d + 80, 800) });
    T(s, lab, { x: u(x + 30), y: u(Y0 + 226), w: u(W - 50), h: u(56), fontSize: 10, color: HEX.orange, objectName: A(`Col ${n} label`, 'fade', d + 160, 600) });
    LINE(s, x + 30, Y0 + 296, W - 60, 0, HEX.line, 0.75);
    T(s, items.map((t, k) => ({ text: t, options: { bullet: { code: '25C6' }, breakLine: k < items.length - 1 } })), { x: u(x + 26), y: u(Y0 + 316), w: u(W - 46), h: u(200), fontSize: 10.5, color: hl ? HEX.pearl : HEX.mist, paraSpaceAfter: 6, objectName: A(`Col ${n} items`, 'fade', d + 240, 700) });
  });
  foot(s, [{ text: '本轮资金 + 产业化基地　', options: { color: HEX.orange } }, { text: '把已验证的订单转化为规模收入' }]);
  chap(s, 'OVERVIEW · 投资摘要');
}

/* ======================= 03 MILESTONES ======================= */
{
  const s = slide('NIGHT', null, '3 年半从成立到首台海外交付：前 28 个月是研发（地面滑跑），2025 年起进入爬升——Urban 首飞、春晚、EAA、首架海外交付、马尔代夫首飞。');
  s.addImage({ path: M('dream-runway-photo.jpg'), x: u(540), y: 0, w: u(1380), h: 7.5, sizing: { type: 'cover', w: u(1380), h: 7.5 }, objectName: 'Background photo' });
  overlay(s, 'shade-left-strong.png', { x: 0, y: 0, w: 13.333, h: 7.5 });
  overlay(s, 'shade-bottom.png', { x: 0, y: 0, w: 13.333, h: 7.5 });
  head(s, 'Milestones', '发展里程碑', '3 年半，从原型研发\n到首台海外交付');
  T(s, '从研发验证进入商业化阶段', { x: u(128), y: u(330), w: u(900), h: u(40), fontSize: 13, color: HEX.mist, objectName: A('Subtitle', 'fade', 250, 700) });
  T(s, [{ text: '7', options: { fontFace: DISP, fontSize: 66, bold: true } }, { text: ' 个节点', options: { fontSize: 20, bold: true } }], { x: u(1300), y: u(150), w: u(450), h: u(130), align: 'right', color: HEX.pearl, objectName: A('KPI', 'rise', 300, 800) });
  T(s, '2022.12 — 2026.10', { x: u(1300), y: u(285), w: u(450), h: u(30), align: 'right', fontSize: 10, color: HEX.mist, objectName: A('KPI caption', 'fade', 400, 600) });
  // take-off profile through the waypoints (chart origin 128, 470)
  const ox = 128, oy = 470;
  const W = [[40, 380, '2022.12', '酷飞正式成立', 'up'], [470, 372, '2025.04', '完成天使轮\n3,000 万融资', 'up'], [760, 316, '2025.09', 'Urban 飞行首秀', 'down'], [1040, 236, '2026.02', 'Urban 亮相央视春晚', 'down'], [1310, 140, '2026.07', 'EAA AirVenture 登陆美国市场\n首架海外交付', 'down'], [1580, 52, '2026.10', '受中马大使馆邀请\n马尔代夫首飞', 'left']];
  LINE(s, ox, oy + 396, 1620, 0, '4A4F58', 0.75);
  T(s, '≈ 28 个月研发', { x: u(ox + 200), y: u(oy + 404), w: u(300), h: u(30), fontFace: SANS, fontSize: 9, color: HEX.mist, objectName: 'Runway note' });
  const P = W.map((w) => [w[0], w[1]]);
  const pts = []; // cubic Catmull-Rom through the waypoints, in inches relative to the shape's box
  const bx = ox + 30, by = oy + 40, bw = 1560, bh = 350;
  const rel = (p) => ({ x: u(ox + p[0] - bx), y: u(oy + p[1] - by) });
  pts.push(rel(P[0]));
  for (let i = 0; i < P.length - 1; i++) {
    const p0 = P[i - 1] || P[i], p1 = P[i], p2 = P[i + 1], p3 = P[i + 2] || p2;
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6], c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    const e = rel(p2), r1 = rel(c1), r2 = rel(c2);
    pts.push({ x: e.x, y: e.y, curve: { type: 'cubic', x1: r1.x, y1: r1.y, x2: r2.x, y2: r2.y } });
  }
  s.addShape(pres.ShapeType.custGeom, { x: u(bx), y: u(by), w: u(bw), h: u(bh), points: pts, line: { color: HEX.orange, width: 2.5 }, fill: { type: 'none' }, objectName: A('Climb path', 'wipeL', 600, 3200) });
  W.forEach(([x, y, d, t, pos], k) => {
    const delay = 700 + k * 560;
    s.addShape(pres.ShapeType.ellipse, { x: u(ox + x - 9), y: u(oy + y - 9), w: u(18), h: u(18), fill: { color: HEX.orange }, line: { color: HEX.night, width: 1.5 }, objectName: A(`Waypoint ${d}`, 'zoom', delay, 400) });
    const lw = k === 4 ? 380 : 300, lines = t.split('\n').length;
    const lh = 34 + lines * 34;
    let lx = ox + x - lw / 2, ly = pos === 'up' ? oy + y - 26 - lh : oy + y + 24, al = 'center';
    if (pos === 'left') { lx = ox + x - lw + 10; al = 'right'; }
    T(s, [{ text: d + '\n', options: { fontFace: SANS, fontSize: 9.5, bold: true, color: HEX.orange, charSpacing: 2 } }, { text: t, options: { fontSize: 12, bold: true, color: HEX.pearl } }], { x: u(lx), y: u(ly), w: u(lw), h: u(lh), align: al, lineSpacingMultiple: 1.25, objectName: A(`Label ${d}`, 'fade', delay + 100, 500) });
  });
  chap(s, 'MILESTONES · 发展里程碑');
}

/* ======================= chapter dividers ======================= */
const AGENDA = ['01 为什么是个人飞行器', '02 为什么是 CoolFly', '03 订单、交付与产能', '04 商业模式', '05 本轮融资'];
function chapter(n, title, en, media, notes) {
  const s = slide('BLEED', `${String(n).padStart(2, '0')} ${title}`, notes);
  if (media.endsWith('.mp4')) video(s, media, {}, media === 'urban-canyon.mp4' ? 3000 : 4200); else bg(s, media);
  overlay(s, 'shade-left.png', { x: 0, y: 0, w: 11, h: 7.5 });
  overlay(s, 'shade-bottom.png', { x: 0, y: 0, w: 13.333, h: 7.5 });
  T(s, String(n).padStart(2, '0'), { x: u(96), y: u(150), w: u(1100), h: u(470), fontFace: DISP, fontSize: 230, bold: true, color: HEX.orange, valign: 'middle', objectName: A('Chapter number', 'wipeU', 300, 1300) });
  R(s, { x: u(132), y: u(622), w: u(640), h: u(3), fill: { color: HEX.orange }, objectName: A('Flight level', 'wipeL', 600, 1000) });
  T(s, title, { x: u(128), y: u(650), w: u(1400), h: u(150), fontSize: 54, bold: true, color: HEX.pearl, objectName: A('Chapter title', 'rise', 700, 900) });
  T(s, en, { x: u(132), y: u(800), w: u(1000), h: u(44), fontFace: DISP, fontSize: 14, italic: true, color: HEX.mist, charSpacing: 5, objectName: A('Chapter EN', 'fade', 950, 700) });
  T(s, AGENDA.map((t, k) => ({ text: t + (k === n - 1 ? '  ◂' : ''), options: { color: k === n - 1 ? HEX.pearl : '5B6068', bold: k === n - 1, breakLine: k < 4 } })), { x: u(1300), y: u(760), w: u(420), h: u(180), align: 'right', fontSize: 10, lineSpacingMultiple: 1.45, objectName: A('Agenda', 'fade', 1150, 700) });
  return s;
}

/* ======================= 04 CHAPTER 01 ======================= */
chapter(1, '为什么是个人飞行器', 'WHY PERSONAL FLIGHT', 'banking-flare.mp4', '第一章：品类判断与需求验证。');

/* ======================= 05 CATEGORY ======================= */
{
  const s = slide('NIGHT', null, '与以城市空中交通为主的大型 eVTOL 不同，我们走超轻型路径：监管更轻、个人拥有、经销商服务，先交付再扩展。美国 Dream ST 适用 Part 103。');
  s.addImage({ path: M('urban-coast-road.jpg'), x: u(1036), y: 0, w: u(884), h: 7.5, sizing: { type: 'cover', w: u(884), h: 7.5 }, objectName: 'Urban photo' });
  overlay(s, 'shade-left-strong.png', { x: u(900), y: 0, w: u(500), h: 7.5 });
  head(s, 'Category', 'Ultralight Path', '个人飞行器，而非空中出租车');
  T(s, '以超轻型路径率先进入市场', { x: u(128), y: u(240), w: u(900), h: u(40), fontSize: 14, color: HEX.mist, objectName: A('Subtitle', 'fade', 250, 700) });
  const hd = (t, en, us) => ({ text: [{ text: en + '\n', options: { fontFace: SANS, fontSize: 8, bold: true, color: HEX.mist, charSpacing: 3 } }, { text: t, options: { fontSize: 15, bold: true, color: us ? HEX.orange : HEX.pearl } }], options: { valign: 'bottom', fill: { color: HEX.night }, border: [{ type: 'none' }, { type: 'none' }, { pt: 1, color: HEX.line }, { type: 'none' }] } });
  const cell = (t, us, first) => ({ text: t, options: { fontSize: first ? 12 : 11.5, bold: first, color: us || first ? HEX.pearl : HEX.mist, fill: { color: us ? '2A1A10' : HEX.night }, border: [{ pt: 1, color: HEX.line }, { type: 'none' }, { pt: 1, color: HEX.line }, { type: 'none' }], valign: 'top' } });
  const rows = [
    [{ text: '', options: { fill: { color: HEX.night }, border: [{ type: 'none' }, { type: 'none' }, { pt: 1, color: HEX.line }, { type: 'none' }] } }, hd('传统 eVTOL', 'CONVENTIONAL eVTOL'), hd('超轻型飞行器', 'ULTRALIGHT', true)],
    [cell('监管路径', 0, 1), cell('通常需完成适航审定与运营批准'), cell('美国 Dream ST 适用 Part 103（无需执照与适航证）；更重机型可走 MOSAIC 轻型运动类路径', 1)],
    [cell('场景定位', 0, 1), cell('商业载客 / 城市交通'), cell('单人、运动或娱乐飞行', 1)],
    [cell('使用方式', 0, 1), cell('依赖运营体系与场站'), cell('以个人拥有和经销商服务为主', 1)],
    [cell('商业化节奏', 0, 1), cell('适航与基础设施先行，周期更长'), cell('先产品交付，再逐步扩展市场与机型', 1)],
  ];
  s.addTable(rows, { x: u(128), y: u(340), w: u(1150), colW: [u(170), u(420), u(560)], rowH: [u(90), u(120), u(80), u(80), u(90)], fontFace: CN, margin: [0.12, 0.16, 0.12, 0.16], objectName: A('Comparison table', 'rise', 350, 900) });
  chap(s, '01 · 品类路径');
}

/* ======================= 06 MARKET ======================= */
{
  const s = slide('NIGHT', null, '单人电动飞行器已经出现明确的六位数美元付费需求：Jetson ONE 2026–2027 产能售罄，Pivotal Helix 已交付。CoolFly 三款产品覆盖 9.9 万到 18.8 万美元价格带。');
  head(s, 'Market', '直接需求验证', '单人电动飞行器已经出现\n明确的高价付费需求');
  // price axis $80K → $200K over 1040 px
  const ax = 128, ay = 345, AW = 1040, X = (v) => ax + (v - 80) / 120 * AW;
  LINE(s, ax, ay + 120, AW, 0, '6B7079', 1);
  for (let v = 80; v <= 200; v += 20) {
    LINE(s, X(v), ay + 114, 0, 12, '6B7079', 1);
    T(s, `$${v}K`, { x: u(X(v) - 50), y: u(ay + 134), w: u(100), h: u(24), align: 'center', fontFace: SANS, fontSize: 8, color: HEX.mist });
  }
  R(s, { x: u(X(99)), y: u(ay + 162), w: u(X(188) - X(99)), h: u(22), fill: { color: HEX.orange, transparency: 20 }, objectName: A('CoolFly band', 'wipeL', 800, 1200) });
  T(s, 'COOLFLY', { x: u(X(99) - 140), y: u(ay + 160), w: u(126), h: u(26), align: 'right', fontFace: DISP, fontSize: 9, color: HEX.orange, valign: 'middle', objectName: A('Band label', 'fade', 900, 500) });
  [[99, 'ST $99K', 'left'], [168, 'Pro $168K', 'center'], [188, 'Urban $188K', 'right']].forEach(([v, l, al], k) => {
    LINE(s, X(v), ay + 156, 0, 34, HEX.pearl, 2);
    const x = al === 'left' ? X(v) - 2 : al === 'right' ? X(v) - 160 : X(v) - 80;
    T(s, l, { x: u(x), y: u(ay + 198), w: u(160), h: u(26), align: al, fontFace: SANS, fontSize: 8.5, bold: true, color: HEX.pearl, objectName: A(`Tick ${l}`, 'fade', 1200 + k * 120, 500) });
  });
  [[148, 'Jetson ONE · $148K'], [190, 'Pivotal Helix · $190K']].forEach(([v, l], k) => {
    LINE(s, X(v), ay + 58, 0, 62, HEX.pearl, 1, { line: { dashType: 'dash' } });
    s.addShape(pres.ShapeType.ellipse, { x: u(X(v) - 7), y: u(ay + 113), w: u(14), h: u(14), fill: { color: HEX.pearl }, line: { type: 'none' } });
    T(s, l, { x: u(X(v) - 160), y: u(ay + 18), w: u(320), h: u(32), align: 'center', fontFace: SANS, fontSize: 10, bold: true, color: HEX.pearl, objectName: A(`Marker ${k}`, 'rise', 450 + k * 180, 700) });
  });
  const cards = [['Jetson ONE', '$148,000', '2026、2027 年产能已售罄\n新订单预计 2028 年交付\n超过 690 个确认订单', '公开报道 · 2026.08'], ['Pivotal Helix', '$190,000', '起售价\n已进入交付阶段\n单座超轻型 eVTOL', '官网公开价格'], ['CoolFly', '$99K–$188K', '三款产品覆盖不同价格带\n站姿 + 坐姿产品矩阵\n首台已在加拿大交付验收', '终端建议零售价']];
  cards.forEach(([h, p, body, src], i) => {
    const x = 128 + i * 347, us = i === 2, d = 500 + i * 110;
    LINE(s, x, 612, 347, 0, HEX.line, 0.75);
    if (i) LINE(s, x, 612, 0, 290, HEX.line, 0.75);
    T(s, [{ text: h + '\n', options: { fontFace: SANS, fontSize: 13, bold: true, color: us ? HEX.orange : HEX.pearl } }, { text: p, options: { fontFace: DISP, fontSize: 21, color: us ? HEX.orange : HEX.pearl } }], { x: u(x + (i ? 28 : 0)), y: u(632), w: u(320), h: u(100), lineSpacingMultiple: 1.3, objectName: A(`Card ${h}`, 'rise', d, 700) });
    T(s, body, { x: u(x + (i ? 28 : 0)), y: u(740), w: u(310), h: u(110), fontSize: 10, color: us ? HEX.pearl : HEX.mist, lineSpacingMultiple: 1.35, objectName: A(`Card body ${h}`, 'fade', d + 120, 600) });
    T(s, src, { x: u(x + (i ? 28 : 0)), y: u(860), w: u(300), h: u(26), fontFace: SANS, fontSize: 8, color: '7D838C', charSpacing: 1 });
  });
  // TAM rings
  s.addShape(pres.ShapeType.ellipse, { x: u(1260), y: u(330), w: u(480), h: u(480), fill: { color: HEX.pearl, transparency: 95 }, line: { color: '5B6068', width: 1 }, objectName: A('TAM ring', 'zoom', 400, 800) });
  s.addShape(pres.ShapeType.ellipse, { x: u(1281), y: u(370), w: u(438), h: u(438), fill: { color: HEX.orange, transparency: 82 }, line: { color: HEX.orange, width: 1.25 }, objectName: A('SAM ring', 'zoom', 600, 800) });
  T(s, [{ text: 'TAM 总市场 · ' }, { text: '¥600 亿', options: { bold: true, color: HEX.pearl } }], { x: u(1300), y: u(342), w: u(400), h: u(26), align: 'center', fontSize: 9, color: HEX.mist, objectName: A('TAM label', 'fade', 700, 500) });
  T(s, [{ text: '¥500', options: { fontFace: DISP, fontSize: 44 } }, { text: '亿', options: { fontSize: 18, bold: true } }], { x: u(1300), y: u(510), w: u(400), h: u(100), align: 'center', valign: 'middle', color: HEX.pearl, objectName: A('SAM number', 'rise', 800, 800) });
  T(s, '现可进入市场', { x: u(1300), y: u(612), w: u(400), h: u(30), align: 'center', fontSize: 11, color: HEX.pearl, objectName: A('SAM label', 'fade', 900, 500) });
  foot(s, [{ text: '市场已经验证用户愿意为个人飞行器支付' }, { text: '六位数美元', options: { color: HEX.orange } }, { text: '价格，品类已从预售进入交付阶段；CoolFly 下一阶段的核心是把订单转化为稳定交付。' }]);
  chap(s, '01 · 需求验证');
}

/* ======================= 07 CHAPTER 02 ======================= */
chapter(2, '为什么是 CoolFly', 'WHY COOLFLY', 'urban-canyon.mp4', '第二章：产品、技术、安全、保险与团队。');

/* ======================= 08 PRODUCTS ======================= */
{
  const s = slide('PEARL', null, '三款产品覆盖三个价格带：Dream ST 入门已交付，Dream Pro 是当前订单主力，Urban 站姿旗舰定义新品类。三款共享 NA80 飞控，均已获得 CE 和 FCC 认证。');
  head(s, 'Product', '产品矩阵', '三款产品覆盖入门、性能与旗舰市场');
  T(s, 'Dream 系列负责走量交付，Urban 建立站姿新品类 · 共享 NA80 自研飞控平台', { x: u(128), y: u(240), w: u(1500), h: u(40), fontSize: 14, color: HEX.mistInk, objectName: A('Subtitle', 'fade', 250, 700) });
  const P = [
    ['dream-st-orange-cut.png', 1405 / 421, 'SEATED · ENTRY', 'Dream ST', '入门坐姿 · 已交付', '$99,000', [['114', 'kg', '空机重量'], ['16', 'min', '续航'], ['100', 'km/h', '最高速度']], 16, '!!Dream ST'],
    ['dream-pro-white-cut.png', 1352 / 409, 'SEATED · PERFORMANCE', 'Dream Pro', '高性能坐姿产品', '$168,000', [['120', 'kg', '载重'], ['40', 'min', '续航'], ['100', 'km/h', '最高速度']], 40, '!!Dream Pro'],
    ['urban-studio-cut.png', 1213 / 808, 'STANDING · FLAGSHIP', 'Urban', '站姿旗舰 · 定义新品类', '$188,000', [['164', 'kg', '空机重量'], ['11', 'min', '续航'], ['36', 'km/h', '最高速度']], 11, '!!Urban'],
  ];
  const CW = (1624 - 72) / 3;
  P.forEach(([img, ar, tag, name, pos, price, specs, mins, morph], i) => {
    const x = 128 + i * (CW + 36), d = 300 + i * 150;
    const bw = CW - 36, bh = 210; let w = bw, h = w / ar; if (h > bh) { h = bh; w = h * ar; }
    s.addImage({ path: M(img), x: u(x + (CW - w) / 2), y: u(300 + 26 + (bh - h)), w: u(w), h: u(h), objectName: A(morph, 'rise', d, 900) });
    T(s, [{ text: tag + '\n', options: { fontFace: SANS, fontSize: 8, bold: true, color: HEX.mistInk, charSpacing: 3 } }, { text: name, options: { fontFace: DISP, fontSize: 28, color: HEX.ink } }], { x: u(x), y: u(552), w: u(CW), h: u(90), lineSpacingMultiple: 1.2, objectName: A(`${name} name`, 'rise', d + 80, 700) });
    T(s, pos, { x: u(x), y: u(654), w: u(CW), h: u(30), fontSize: 11, bold: true, color: HEX.orange, objectName: A(`${name} position`, 'fade', d + 120, 600) });
    LINE(s, x, 690, CW, 0, HEX.lineInk, 0.75);
    T(s, [{ text: price, options: { fontFace: DISP, fontSize: 24, color: HEX.ink } }, { text: '  建议零售价', options: { fontSize: 9, color: HEX.mistInk } }], { x: u(x), y: u(704), w: u(CW), h: u(60), valign: 'middle', objectName: A(`${name} price`, 'rise', d + 160, 700) });
    specs.forEach(([v, un, lab], k) => {
      const sx = x + k * (CW / 3);
      if (k) LINE(s, sx - 8, 782, 0, 70, HEX.lineInk, 0.75);
      T(s, [{ text: v, options: { fontFace: DISP, fontSize: 16, color: HEX.ink } }, { text: ' ' + un, options: { fontFace: SANS, fontSize: 8, bold: true, color: HEX.ink } }, { text: '\n' + lab, options: { fontSize: 9, color: HEX.mistInk } }], { x: u(sx + (k ? 8 : 0)), y: u(780), w: u(CW / 3 - 12), h: u(76), lineSpacingMultiple: 1.3, objectName: A(`${name} spec ${k}`, 'fade', d + 220 + k * 60, 500) });
    });
    R(s, { x: u(x), y: u(868), w: u(CW), h: u(6), fill: { color: HEX.pearl2 } });
    R(s, { x: u(x), y: u(868), w: u(CW * mins / 40), h: u(6), fill: { color: i === 2 ? HEX.orange : HEX.ink }, objectName: A(`${name} endurance`, 'wipeL', 1100 + i * 100, 1200) });
  });
  [['NA80', '三款产品共享自研飞控平台'], ['CE · FCC', '三款产品均已获得认证'], ['', '续航条按 40 分钟等比例']].forEach(([b, t], k) => {
    const w = k === 2 ? 270 : 330, x = 128 + [0, 350, 700][k];
    s.addShape(pres.ShapeType.roundRect, { x: u(x), y: u(912), w: u(w), h: u(44), rectRadius: u(22), fill: { color: HEX.pearl }, line: { color: HEX.lineInk, width: 0.75 }, objectName: `Chip ${k}` });
    T(s, [{ text: b ? b + '  ' : '', options: { fontFace: SANS, bold: true } }, { text: t }], { x: u(x), y: u(912), w: u(w), h: u(44), align: 'center', valign: 'middle', fontSize: 9.5, color: HEX.ink, objectName: A(`Chip text ${k}`, 'fade', 1300 + k * 100, 500) });
  });
  chap(s, '02 · 产品矩阵', true);
}

/* ======================= 09 DREAM PRO ======================= */
{
  const s = slide('NIGHT', null, 'Dream Pro：当前订单主力（按金额 73%）。载重 120 kg、续航 40 分钟（70 kg 飞行员）、最高 100 km/h。被动安全：整机降落伞 + 底部安全气囊；主动安全：激光雷达 + 视觉避障。视频是 3D 结构模型旋转，Pro 模块尺寸为示意。');
  s.background = { color: '0B0E13' };
  s.addMedia({ type: 'video', path: M('dream-pro-turntable.mp4'), x: u(1920 - 1400), y: 0, w: u(1400), h: 7.5, cover: b64('dream-pro-turntable-poster.png'), objectName: '!!Dream Pro' });
  videos({ name: '!!Dream Pro', dur: 8000 });
  T(s, [{ text: 'PRODUCT  ' }, { text: '/', options: { color: HEX.orange } }, { text: '  3D MODEL' }], { x: u(128), y: u(100), w: u(700), h: u(40), fontFace: SANS, fontSize: 9, bold: true, color: HEX.mist, charSpacing: 2, valign: 'middle', objectName: A('Eyebrow', 'fade', 0, 500) });
  T(s, [{ text: 'Dream\n', options: { color: HEX.pearl } }, { text: 'Pro', options: { color: HEX.orange, italic: true } }], { x: u(124), y: u(136), w: u(700), h: u(270), fontFace: DISP, fontSize: 62, lineSpacingMultiple: 0.85, objectName: A('Name', 'rise', 100, 900) });
  T(s, '高性能坐姿个人飞行器', { x: u(128), y: u(440), w: u(560), h: u(44), fontSize: 15, bold: true, color: HEX.pearl, objectName: A('Position', 'fade', 250, 600) });
  T(s, [{ text: '$168,000', options: { fontFace: DISP, fontSize: 21, color: HEX.pearl } }, { text: '  建议零售价', options: { fontSize: 10, color: HEX.mist } }], { x: u(128), y: u(486), w: u(560), h: u(56), valign: 'middle', objectName: A('Price', 'fade', 320, 600) });
  [['载重', '120', 'kg'], ['续航（70 kg 飞行员）', '40', 'min'], ['最高速度', '100', 'km/h'], ['动力布局', '四轴八桨', '']].forEach(([k, v, un], i) => {
    const y = 566 + i * 72;
    LINE(s, 128, y, 430, 0, HEX.line, 0.75);
    T(s, k, { x: u(128), y: u(y + 14), w: u(240), h: u(50), fontSize: 11, color: HEX.mist, valign: 'middle' });
    T(s, [{ text: v, options: { fontFace: un ? DISP : CN, fontSize: un ? 22 : 15, bold: true, color: HEX.pearl } }, { text: un ? ' ' + un : '', options: { fontFace: SANS, fontSize: 9, color: HEX.mist } }], { x: u(330), y: u(y + 10), w: u(228), h: u(56), align: 'right', valign: 'middle', objectName: A(`Stat ${i}`, 'rise', 400 + i * 90, 600) });
  });
  const mods = ['整机降落伞', '底部安全气囊', '激光雷达 + 视觉避障', '双滑橇起落架'];
  mods.forEach((t, i) => {
    const x = 128 + [0, 165, 330, 590][i], w = [150, 150, 245, 170][i];
    s.addShape(pres.ShapeType.roundRect, { x: u(x), y: u(880), w: u(w), h: u(44), rectRadius: u(22), fill: { color: HEX.panel }, line: { color: HEX.orange, width: 0.75 }, objectName: `Module ${i}` });
    T(s, t, { x: u(x), y: u(880), w: u(w), h: u(44), align: 'center', valign: 'middle', fontSize: 9.5, bold: true, color: HEX.pearl, objectName: A(`Module text ${i}`, 'fade', 900 + i * 120, 500) });
  });
  T(s, '3D 结构模型旋转 · Pro 模块尺寸为示意', { x: u(1300), y: u(960), w: u(460), h: u(26), align: 'right', fontSize: 8, color: '7D838C' });
  chap(s, '02 · DREAM PRO');
}

/* ======================= 10 URBAN ======================= */
{
  const s = slide('BLEED', null, 'Urban：全球首款站姿个人飞行器。360 度无遮挡视野、身体姿态操控、封闭式桨扇、NA80 双余度飞控。空机 164 kg，续航 11 分钟，最高 36 km/h，建议零售价 18.8 万美元。');
  bg(s, 'urban-infinity-pool.jpg', { objectName: 'Urban photo' });
  overlay(s, 'shade-left.png', { x: 0, y: 0, w: 9.2, h: 7.5 });
  overlay(s, 'shade-bottom.png', { x: 0, y: 0, w: 13.333, h: 7.5 });
  s.addImage({ x: u(92), y: u(44), w: u(96), h: u(20), path: M('logo-pearl.png') });
  T(s, [{ text: 'PRODUCT  ' }, { text: '/', options: { color: HEX.orange } }, { text: '  STANDING FLAGSHIP' }], { x: u(128), y: u(100), w: u(900), h: u(40), fontFace: SANS, fontSize: 9, bold: true, color: HEX.mist, charSpacing: 2, valign: 'middle', objectName: A('Eyebrow', 'fade', 0, 500) });
  T(s, 'Urban', { x: u(118), y: u(150), w: u(780), h: u(200), fontFace: DISP, fontSize: 84, color: HEX.pearl, valign: 'middle', objectName: A('Name', 'wipeL', 150, 1200) });
  T(s, [{ text: '全球首款站姿个人飞行器\n', options: { fontSize: 27, bold: true, color: HEX.pearl } }, { text: '站姿旗舰 · 定义新品类', options: { fontSize: 12, bold: true, color: HEX.orange } }], { x: u(132), y: u(390), w: u(900), h: u(140), lineSpacingMultiple: 1.4, objectName: A('Claim', 'rise', 400, 800) });
  ['360° 无遮挡视野', '身体姿态操控', '封闭式桨扇', 'NA80 双余度飞控'].forEach((t, i) => {
    T(s, [{ text: '◇  ', options: { color: HEX.orange, bold: true } }, { text: t }], { x: u(132 + (i % 2) * 330), y: u(600 + Math.floor(i / 2) * 54), w: u(320), h: u(40), fontSize: 12, bold: true, color: HEX.pearl, valign: 'middle', objectName: A(`Feature ${i}`, 'fade', 600 + i * 80, 500) });
  });
  [['164', 'kg', '空机重量'], ['11', 'min', '续航'], ['36', 'km/h', '最高速度'], ['$188K', '', '建议零售价']].forEach(([v, un, lab], i) => {
    T(s, [{ text: v, options: { fontFace: DISP, fontSize: 30, color: HEX.pearl } }, { text: un ? ' ' + un : '', options: { fontFace: SANS, fontSize: 11, bold: true, color: HEX.pearl } }, { text: '\n' + lab, options: { fontSize: 10, color: HEX.mist } }], { x: u(128 + i * 290), y: u(830), w: u(280), h: u(110), lineSpacingMultiple: 1.25, objectName: A(`Spec ${i}`, 'rise', 800 + i * 90, 700) });
  });
  chap(s, '02 · URBAN');
}

/* ======================= 11 NEW MODEL ======================= */
{
  const s = slide('NIGHT', null, '研发中的新机型（渲染图）。只展示外观，不对外公布参数。');
  s.background = { color: '050608' };
  head(s, 'Product', 'In Development', '研发中的新机型');
  s.addShape(pres.ShapeType.rect, { x: u(1590), y: u(160), w: u(170), h: u(44), fill: { type: 'none' }, line: { color: HEX.orange, width: 1 }, objectName: 'Badge frame' });
  T(s, 'NEXT · 研发中', { x: u(1590), y: u(160), w: u(170), h: u(44), align: 'center', valign: 'middle', fontFace: SANS, fontSize: 8.5, bold: true, color: HEX.orange, charSpacing: 3, objectName: A('Badge', 'fade', 300, 500) });
  s.addImage({ path: M('new-model-hero.jpg'), x: u(128), y: u(270), w: u(1624), h: u(525), objectName: A('New model', 'wipeL', 500, 2000) });
  s.addImage({ path: M('new-model-views-dark.jpg'), x: u(128 + (1624 - 160 * 2069 / 235) / 2), y: u(830), w: u(160 * 2069 / 235), h: u(160), objectName: A('Views', 'fade', 2300, 900) });
  chap(s, '02 · 研发中的新机型');
}

/* ======================= 12 NA80 ======================= */
{
  const s = slide('NIGHT', null, 'NA80：酷飞自研军工级双余度飞控。两套独立飞控单元互为备份，每套集成 3 个航空级 IMU；检测到异常毫秒级切换。右侧动画演示 IMU-A2 异常 → FCU-A 下线 → FCU-B 接管。');
  video(s, 'na80.mp4', {}, 6370);
  overlay(s, 'shade-left-strong.png', { x: 0, y: 0, w: 13.333, h: 7.5 });
  T(s, [{ text: 'CORE TECH  ' }, { text: '/', options: { color: HEX.orange } }, { text: '  FLIGHT CONTROL' }], { x: u(128), y: u(100), w: u(700), h: u(40), fontFace: SANS, fontSize: 9, bold: true, color: HEX.mist, charSpacing: 2, valign: 'middle', objectName: A('Eyebrow', 'fade', 0, 500) });
  T(s, [{ text: 'NA', options: { color: HEX.pearl } }, { text: '80', options: { color: HEX.orange } }], { x: u(120), y: u(140), w: u(700), h: u(170), fontFace: DISP, fontSize: 72, valign: 'middle', objectName: A('Name', 'wipeL', 100, 1000) });
  T(s, '酷飞自研 · 军工级双余度飞控', { x: u(128), y: u(318), w: u(800), h: u(54), fontSize: 17, bold: true, color: HEX.pearl, objectName: A('Lead', 'rise', 300, 700) });
  [['REDUNDANCY', '两套相互独立的飞控单元互为备份，每套集成 3 个航空级 IMU'], ['MONITORING', '飞行中持续状态监测，检测到异常可在毫秒级完成判断和系统切换'], ['NAVIGATION', '北斗 · GPS · GLONASS · Galileo · QZSS 多卫星导航\n双天线 RTK 高精度定位']].forEach(([k, v], i) => {
    const y = 404 + i * 116;
    LINE(s, 128, y, 760, 0, HEX.line, 0.75);
    T(s, k, { x: u(128), y: u(y + 18), w: u(160), h: u(30), fontFace: SANS, fontSize: 8, bold: true, color: HEX.pearl, charSpacing: 1 });
    T(s, v, { x: u(290), y: u(y + 14), w: u(600), h: u(90), fontSize: 11.5, color: HEX.mist, lineSpacingMultiple: 1.35, objectName: A(`Point ${i}`, 'fade', 450 + i * 110, 600) });
  });
  // redundancy diagram (origin 1000, 250)
  const ox = 1000, oy = 250;
  const box = (x, y, w, h, name, color = '4A4F58', fill = '0A0D11') => s.addShape(pres.ShapeType.rect, { x: u(ox + x), y: u(oy + y), w: u(w), h: u(h), fill: { color: fill, transparency: 15 }, line: { color, width: 1.25 }, objectName: name });
  box(0, 70, 330, 234, A('FCU A', 'zoom', 600, 600), HEX.green);
  box(390, 70, 330, 234, A('FCU B', 'zoom', 700, 600));
  T(s, 'FCU · A', { x: u(ox + 24), y: u(oy + 94), w: u(160), h: u(30), fontFace: SANS, fontSize: 11, bold: true, color: HEX.pearl, charSpacing: 2, objectName: A('FCU A title', 'fade', 800, 400) });
  T(s, 'FCU · B', { x: u(ox + 414), y: u(oy + 94), w: u(160), h: u(30), fontFace: SANS, fontSize: 11, bold: true, color: HEX.pearl, charSpacing: 2, objectName: A('FCU B title', 'fade', 850, 400) });
  const tag = (x, text, color, fg, name, eff, delay) => { s.addShape(pres.ShapeType.rect, { x: u(ox + x), y: u(oy + 92), w: u(96), h: u(30), fill: { color }, line: { type: 'none' }, objectName: A(name + ' bg', eff, delay, 300) }); T(s, text, { x: u(ox + x), y: u(oy + 92), w: u(96), h: u(30), align: 'center', valign: 'middle', fontFace: SANS, fontSize: 7.5, bold: true, color: fg, charSpacing: 2, objectName: A(name, eff, delay, 300) }); };
  tag(210, 'ACTIVE', HEX.green, '062012', 'A active', 'fade', 900);
  tag(600, 'STANDBY', '1B1F25', HEX.mist, 'B standby', 'fade', 950);
  ['A', 'B'].forEach((ch, j) => [1, 2, 3].forEach((k) => {
    const x = (j ? 414 : 24) + (k - 1) * 98;
    s.addShape(pres.ShapeType.rect, { x: u(ox + x), y: u(oy + 144), w: u(86), h: u(86), fill: { color: HEX.green, transparency: 90 }, line: { color: HEX.green, width: 1.25 }, objectName: A(`IMU ${ch}${k}`, 'zoom', 1000 + j * 150 + k * 60, 400) });
    T(s, `IMU\n${ch}${k}`, { x: u(ox + x), y: u(oy + 144), w: u(86), h: u(86), align: 'center', valign: 'middle', fontFace: SANS, fontSize: 8, bold: true, color: HEX.green, objectName: A(`IMU ${ch}${k} label`, 'zoom', 1000 + j * 150 + k * 60, 400) });
  }));
  T(s, '飞控单元 A', { x: u(ox + 24), y: u(oy + 246), w: u(200), h: u(30), fontSize: 9, color: HEX.mist });
  T(s, '飞控单元 B', { x: u(ox + 414), y: u(oy + 246), w: u(200), h: u(30), fontSize: 9, color: HEX.mist });
  // bus to motor output
  const busA = s.addShape(pres.ShapeType.custGeom, { x: u(ox + 165), y: u(oy + 304), w: u(195), h: u(166), points: [{ x: 0, y: 0 }, { x: 0, y: u(96) }, { x: u(195), y: u(96) }, { x: u(195), y: u(166) }], line: { color: HEX.green, width: 1.5, dashType: 'dash' }, fill: { type: 'none' }, objectName: A('Bus A', 'wipeU', 1400, 600) });
  s.addShape(pres.ShapeType.custGeom, { x: u(ox + 360), y: u(oy + 304), w: u(195), h: u(166), points: [{ x: u(195), y: 0 }, { x: u(195), y: u(96) }, { x: 0, y: u(96) }], line: { color: '4A4F58', width: 1.5 }, fill: { type: 'none' }, objectName: A('Bus B', 'wipeU', 1450, 600) });
  box(160, 470, 400, 100, A('Motor output', 'zoom', 1600, 500));
  T(s, [{ text: 'MOTOR OUTPUT\n', options: { fontFace: SANS, fontSize: 10, bold: true, charSpacing: 2, color: HEX.pearl } }, { text: '四轴八桨动力输出', options: { fontSize: 9, color: HEX.mist } }], { x: u(ox + 160), y: u(oy + 470), w: u(400), h: u(100), align: 'center', valign: 'middle', lineSpacingMultiple: 1.3, objectName: A('Motor output label', 'zoom', 1600, 500) });
  // status line + the switch-over sequence (plays by itself)
  T(s, '● SYSTEM NOMINAL · 双通道在线', { x: u(ox), y: u(oy), w: u(560), h: u(34), fontFace: SANS, fontSize: 9, bold: true, color: HEX.green, charSpacing: 2, valign: 'middle', fill: { color: '0B0E12' }, objectName: A('Status nominal', 'fade', 600, 400) });
  A('Status nominal', 'exit', 3000, 300);
  s.addShape(pres.ShapeType.rect, { x: u(ox + 24 + 98), y: u(oy + 144), w: u(86), h: u(86), fill: { color: HEX.fault, transparency: 70 }, line: { color: HEX.fault, width: 2 }, objectName: A('IMU A2 fault', 'blink', 3000, 300) });
  T(s, '● IMU-A2 异常 · 交叉校验识别', { x: u(ox), y: u(oy), w: u(560), h: u(34), fontFace: SANS, fontSize: 9, bold: true, color: HEX.fault, charSpacing: 2, valign: 'middle', fill: { color: '0B0E12' }, objectName: A('Status fault', 'fade', 3050, 300) });
  A('Status fault', 'exit', 4300, 300);
  s.addShape(pres.ShapeType.rect, { x: u(ox), y: u(oy + 70), w: u(330), h: u(234), fill: { type: 'none' }, line: { color: HEX.fault, width: 1.5 }, objectName: A('FCU A fault frame', 'fade', 4300, 300) });
  tag(210, 'FAULT', HEX.fault, 'FFFFFF', 'A fault', 'fade', 4350);
  s.addShape(pres.ShapeType.rect, { x: u(ox + 390), y: u(oy + 70), w: u(330), h: u(234), fill: { type: 'none' }, line: { color: HEX.green, width: 1.5 }, objectName: A('FCU B active frame', 'fade', 4400, 300) });
  tag(600, 'ACTIVE', HEX.green, '062012', 'B active', 'fade', 4450);
  s.addShape(pres.ShapeType.custGeom, { x: u(ox + 360), y: u(oy + 304), w: u(195), h: u(166), points: [{ x: u(195), y: 0 }, { x: u(195), y: u(96) }, { x: 0, y: u(96) }, { x: 0, y: u(166) }], line: { color: HEX.green, width: 2, dashType: 'dash' }, fill: { type: 'none' }, objectName: A('Bus B live', 'wipeU', 4500, 500) });
  T(s, '● 已切换至 FCU-B · 毫秒级完成', { x: u(ox), y: u(oy), w: u(560), h: u(34), fontFace: SANS, fontSize: 9, bold: true, color: HEX.green, charSpacing: 2, valign: 'middle', fill: { color: '0B0E12' }, objectName: A('Status switched', 'fade', 4500, 300) });
  T(s, [{ text: '平台化：', options: { bold: true, color: HEX.pearl } }, { text: 'Dream ST、Dream Pro 与 Urban 共用 NA80，同一平台持续积累控制算法、飞行动力学数据与工程经验。' }], { x: u(1000), y: u(880), w: u(720), h: u(70), fontSize: 10, color: HEX.mist, lineSpacingMultiple: 1.35, objectName: A('Platform', 'fade', 1800, 600) });
  chap(s, '02 · NA80 飞控');
}

/* ======================= 13 SAFETY ======================= */
{
  const s = slide('NIGHT', null, '三层安全：系统冗余（双余度飞控、三冗余 IMU、冗余动力、主备双电池）、主动安全（感知避障、低电量主动降落、近地缓降、悬停辅助）、被动防护（整机降落伞、底部安全气囊、飞行员防护套装）。');
  head(s, 'Safety', '安全与智能化', '三层安全体系：\n系统冗余、主动安全、被动防护');
  const cx = 70 + 350, cy = 690;
  [[280, '8A9099', 'PASSIVE', HEX.mist], [210, HEX.orange, 'ACTIVE', HEX.orange], [140, HEX.pearl, 'REDUNDANCY', HEX.pearl]].forEach(([r, col, l, lc], i) => {
    s.addShape(pres.ShapeType.ellipse, { x: u(cx - r), y: u(cy - r), w: u(r * 2), h: u(r * 2), fill: { type: 'none' }, line: { color: col, width: 7, transparency: i === 0 ? 45 : i === 1 ? 20 : 10 }, objectName: A(`Ring ${l}`, 'zoom', 200 + (2 - i) * 200, 800) });
    T(s, l, { x: u(cx - 150), y: u(cy - r + 22), w: u(300), h: u(26), align: 'center', fontFace: SANS, fontSize: 8, bold: true, color: lc, charSpacing: 3, objectName: A(`Ring label ${l}`, 'fade', 300 + (2 - i) * 200, 500) });
  });
  s.addImage({ path: M('dream-flying-45.png'), x: u(cx - 150), y: u(cy - 100), w: u(300), h: u(169), objectName: A('Dream', 'zoom', 900, 800) });
  const cols = [
    ['系统冗余', 'REDUNDANCY', HEX.pearl, [['NA80 双余度飞控', '两套独立飞控系统'], ['三冗余 IMU', '多源状态感知与交叉校验'], ['冗余动力系统', '多动力单元协同控制'], ['主备双电池冗余', '能源系统冗余保障']]],
    ['主动安全', 'ACTIVE SAFETY', HEX.orange, [['激光雷达 + 视觉避障', '主动感知周边环境'], ['低电量主动降落', '提前进入安全处置流程'], ['智能近地缓降', '降低近地阶段操作风险'], ['智能悬停与飞行辅助', '降低操作负担']]],
    ['被动防护', 'PASSIVE SAFETY', '8A9099', [['整机降落伞', '极端状态下的空中安全兜底'], ['底部双安全气囊', '降低异常触地冲击'], ['飞行员安全防护套装', '人员侧最后一道防线']]],
  ];
  const CW = (1752 - 820 - 68) / 3;
  cols.forEach(([h, en, col, items], i) => {
    const x = 820 + i * (CW + 34), d = 400 + i * 150;
    s.addShape(pres.ShapeType.ellipse, { x: u(x), y: u(352), w: u(18), h: u(18), fill: { color: col }, line: { type: 'none' } });
    T(s, [{ text: h + '\n', options: { fontSize: 17, bold: true, color: HEX.pearl } }, { text: en, options: { fontFace: SANS, fontSize: 7.5, bold: true, color: HEX.mist, charSpacing: 3 } }], { x: u(x + 30), y: u(336), w: u(CW - 30), h: u(80), lineSpacingMultiple: 1.25, objectName: A(`${h} head`, 'rise', d, 700) });
    items.forEach(([b, t], k) => {
      const y = 432 + k * 96;
      LINE(s, x, y, CW, 0, HEX.line, 0.75);
      T(s, [{ text: b + '\n', options: { fontSize: 11.5, bold: true, color: HEX.pearl } }, { text: t, options: { fontSize: 9.5, color: HEX.mist } }], { x: u(x), y: u(y + 14), w: u(CW), h: u(76), lineSpacingMultiple: 1.3, objectName: A(`${h} ${k}`, 'fade', d + 120 + k * 70, 500) });
    });
  });
  T(s, '* 部分安全配置因机型不同而有所差异。', { x: u(820), y: u(930), w: u(800), h: u(30), fontSize: 9, color: HEX.mist });
  chap(s, '02 · 三层安全体系');
}

/* ======================= 14 GJB ======================= */
{
  const s = slide('PEARL', null, '参照 GJB 军工级标准做安全设计与工程验证：正向安全设计 → 军工级工程标准 → 测试与验证 → 质量与追溯，覆盖产品全生命周期。');
  head(s, 'Engineering', 'GJB Standards', '参照 GJB 军工级标准开展安全设计与工程验证');
  T(s, '从产品定义、工程设计到测试验证与质量追溯，将安全要求贯穿产品全生命周期', { x: u(128), y: u(240), w: u(1500), h: u(40), fontSize: 14, color: HEX.mistInk, objectName: A('Subtitle', 'fade', 250, 700) });
  R(s, { x: u(128), y: u(300), w: u(1624), h: u(2), fill: { color: HEX.orange }, objectName: A('Flow', 'wipeL', 300, 1600) });
  const fr = [1, 1.45, 1.15, 1], tot = fr.reduce((a, b) => a + b), widths = fr.map((f) => 1624 * f / tot);
  let x = 128;
  const steps = [
    ['01', '正向安全设计', ['从产品定义阶段建立安全目标', '关键系统采用冗余', '故障容错', '安全余度设计']],
    ['02', '军工级工程标准', null],
    ['03', '测试与验证', null],
    ['04', '质量与追溯', ['核心元器件质量控制', '生产与装配标准化', '整机测试与交付检验', '产品全生命周期追溯']],
  ];
  steps.forEach(([n, h, items], i) => {
    const w = widths[i], px = i ? x + 34 : x, iw = w - (i ? 68 : 34), d = 350 + i * 130;
    if (i) LINE(s, x, 350, 0, 600, HEX.lineInk, 0.75);
    T(s, [{ text: n + '\n', options: { fontFace: SANS, fontSize: 10, bold: true, color: HEX.orange } }, { text: h, options: { fontSize: 18, bold: true, color: HEX.ink } }], { x: u(px), y: u(350), w: u(iw), h: u(90), lineSpacingMultiple: 1.4, objectName: A(`Step ${n}`, 'rise', d, 700) });
    if (items) items.forEach((t, k) => {
      LINE(s, px, 462 + k * 66, iw, 0, HEX.lineInk, 0.75);
      T(s, t, { x: u(px), y: u(474 + k * 66), w: u(iw), h: u(50), fontSize: 11.5, bold: true, color: HEX.ink, valign: 'middle', objectName: A(`Step ${n} ${k}`, 'fade', d + 120 + k * 60, 500) });
    });
    if (n === '02') [['GJB 150 系列', '环境适应性 ·《军用装备实验室环境试验方法》'], ['GJB 151B-2013', '电磁兼容 ·《军用设备和分系统电磁发射和敏感度要求》'], ['GJB/Z 35', '元器件降额 ·《元器件降额准则》'], ['GJB 150.16 / 150.18', '抗振动 / 抗冲击 ·《振动试验》《冲击试验》'], ['GJB 150 湿热 · 盐雾 · 霉菌', '防潮 / 防盐雾 / 防霉菌']].forEach(([b, t], k) => {
      LINE(s, px, 462 + k * 92, iw, 0, HEX.lineInk, 0.75);
      T(s, [{ text: b + '\n', options: { fontFace: SANS, fontSize: 10.5, bold: true, color: HEX.ink } }, { text: t, options: { fontSize: 9.5, color: HEX.mistInk } }], { x: u(px), y: u(472 + k * 92), w: u(iw), h: u(80), lineSpacingMultiple: 1.3, objectName: A(`Standard ${k}`, 'fade', d + 120 + k * 60, 500) });
    });
    if (n === '03') ['高温', '低温', '温度冲击', '湿热', '盐雾', '振动', '冲击', 'EMC'].forEach((t, k) => {
      const tw = (iw - 14) / 2, tx = px + (k % 2) * (tw + 14), ty = 462 + Math.floor(k / 2) * 104;
      s.addShape(pres.ShapeType.rect, { x: u(tx), y: u(ty), w: u(tw), h: u(90), fill: { color: 'FFFFFF', transparency: 55 }, line: { color: HEX.lineInk, width: 0.75 }, objectName: A(`Test ${k}`, 'zoom', d + 120 + k * 50, 400) });
      R(s, { x: u(tx + 16), y: u(ty + 39), w: u(12), h: u(12), fill: { color: HEX.orange } });
      T(s, t, { x: u(tx + 40), y: u(ty), w: u(tw - 44), h: u(90), fontSize: 11.5, bold: true, color: HEX.ink, valign: 'middle', objectName: A(`Test label ${k}`, 'zoom', d + 120 + k * 50, 400) });
    });
    x += w;
  });
  chap(s, '02 · 军工级工程标准', true);
}

/* ======================= 15 INSURANCE ======================= */
{
  const s = slide('PEARL', null, '一体式保险：整机厂商与人保财险、太保产险共同设计，覆盖飞行器、机上人员与第三者。国内已正式出单，海外正与当地保险公司对接。');
  head(s, 'Product', 'Integrated Insurance', '一体式保险');
  s.addImage({ path: M('logo-ink.png'), x: u(128), y: u(352), w: u(210), h: u(44), objectName: A('CoolFly logo', 'fade', 200, 500) });
  T(s, '×', { x: u(360), y: u(340), w: u(40), h: u(64), fontFace: SANS, fontSize: 20, color: HEX.mistInk, align: 'center', valign: 'middle' });
  s.addImage({ path: M('logo-picc.png'), x: u(420), y: u(342), w: u(64 * 652 / 226), h: u(64), objectName: A('PICC logo', 'fade', 300, 500) });
  T(s, '×', { x: u(620), y: u(340), w: u(40), h: u(64), fontFace: SANS, fontSize: 20, color: HEX.mistInk, align: 'center', valign: 'middle' });
  s.addImage({ path: M('logo-cpic.png'), x: u(680), y: u(345), w: u(58 * 373 / 103), h: u(58), objectName: A('CPIC logo', 'fade', 400, 500) });
  [['共同设计', '结合个人飞行器的特性、使用场景与风险管理需求，由整机厂商与头部保险机构共同设计。'], ['一体式方案', '不是单一险种的简单叠加，而是围绕产品购买、交付与实际使用建立整体保险解决方案。'], ['完成落地', '国内保险已正式出单并进入交付体系；海外正与各目标市场当地保险公司对接。']].forEach(([h, t], i) => {
    const x = 128 + i * 333;
    R(s, { x: u(x), y: u(470), w: u(i === 2 ? 333 : 333), h: u(2), fill: { color: HEX.ink } });
    T(s, [{ text: h + '\n', options: { fontSize: 15, bold: true, color: HEX.ink } }, { text: t, options: { fontSize: 10.5, color: HEX.mistInk } }], { x: u(x), y: u(494), w: u(305), h: u(200), lineSpacingMultiple: 1.45, objectName: A(`Point ${h}`, 'rise', 350 + i * 100, 700) });
  });
  ['飞行器', '机上人员', '第三者'].forEach((t, i) => {
    const w = t.length * 24 + 36;
    const x = 128 + [0, 96, 216][i];
    R(s, { x: u(x), y: u(750), w: u(w), h: u(46), fill: { color: HEX.ink }, objectName: A(`Cover ${t}`, 'zoom', 650 + i * 80, 400) });
    T(s, t, { x: u(x), y: u(750), w: u(w), h: u(46), align: 'center', valign: 'middle', fontSize: 11, bold: true, color: HEX.pearl, objectName: A(`Cover label ${t}`, 'zoom', 650 + i * 80, 400) });
  });
  T(s, '行业首个涵盖三者的一揽子保险方案', { x: u(470), y: u(750), w: u(600), h: u(46), valign: 'middle', fontSize: 10.5, color: HEX.mistInk, objectName: A('Cover note', 'fade', 900, 500) });
  s.addImage({ path: M('policy-cpic.jpg'), x: u(1250), y: u(250), w: u(340), h: u(340 * 1233 / 1100), rotate: -9, objectName: A('Policy CPIC', 'rise', 600, 900) });
  s.addImage({ path: M('policy-picc-a.jpg'), x: u(1360), y: u(220), w: u(340), h: u(340 * 1306 / 1100), rotate: 4, objectName: A('Policy PICC', 'rise', 750, 900) });
  s.addImage({ path: M('policy-picc-b.jpg'), x: u(1300), y: u(560), w: u(340), h: u(340 * 665 / 1100), rotate: -2, objectName: A('Policy PICC 2', 'rise', 900, 900) });
  // delivery loop
  const steps = ['整机交付', '标准培训', '一体式保险', '维护服务', '经销商网络'];
  const lx = 128 + 40, ly = 1080 - 96 - 150 + 52, sp = 268;
  s.addShape(pres.ShapeType.roundRect, { x: u(lx), y: u(ly), w: u(sp * 4 + 100), h: u(80), rectRadius: u(40), fill: { type: 'none' }, line: { color: 'A9A7A2', width: 1.25 }, objectName: A('Loop', 'fade', 1000, 700) });
  steps.forEach((t, k) => {
    const x = lx + 50 + k * sp;
    s.addShape(pres.ShapeType.ellipse, { x: u(x - 6), y: u(ly - 6), w: u(12), h: u(12), fill: { color: k === 2 ? HEX.orange : HEX.ink }, line: { type: 'none' } });
    T(s, t, { x: u(x - 90), y: u(ly - 50), w: u(180), h: u(34), align: 'center', valign: 'middle', fontSize: 11, bold: true, color: HEX.ink, objectName: A(`Loop step ${k}`, 'fade', 1100 + k * 100, 400) });
  });
  T(s, '→ 可复制的个人飞行器用户交付闭环', { x: u(lx + sp * 4 + 130), y: u(ly + 20), w: u(400), h: u(40), valign: 'middle', fontSize: 11, bold: true, color: HEX.orange, objectName: A('Loop result', 'fade', 1700, 600) });
  chap(s, '02 · 一体式保险', true);
}

/* ======================= 16 TEAM ======================= */
{
  const s = slide('NIGHT', null, '双院士领衔：董事长兼 CEO 李伟（18 年无人机行业经验），联合创始人、首席科学家王志胜（欧洲工程院院士），研发总监张继孝，控制与能量管理总监欧阳权，技术顾问吴宏鑫院士。');
  head(s, 'Team', '核心团队', '双院士领衔：创始团队覆盖飞控、整机与商业化');
  const people = [
    ['team-li.png', 900 / 1350, '李伟', '董事长兼 CEO', ['18 年无人机行业经验', '整机制造与出海销售完整闭环', '中国科技创新发明成果奖', '新质生产力科技创新领军人物']],
    ['team-wang.png', 900 / 1350, '王志胜', '联合创始人 · 首席科学家', ['欧洲工程院院士', '南航大教授、博导', '中国无人机十大风云人物', '牵头起草无人机国际标准']],
    ['team-zhang.png', 700 / 1002, '张继孝', '研发总监', ['资深飞行器飞控算法专家', '13 年飞控研发与技术管理经验', '主导多款量产机型算法迭代', '攻克多传感器融合导航技术']],
    ['team-ouyang.png', 728 / 1024, '欧阳权', '控制与能量管理总监', ['欧盟玛丽居里学者', '南航大副教授', 'IEEE 论文获奖者', '主持多个国家自然科学基金']],
    ['team-wu.png', 900 / 600, '吴宏鑫院士', '技术顾问', ['中国科学院院士', '控制理论与控制工程专家', '北京控制工程研究所研究员', '博士生导师']],
  ];
  const CW = (1624 - 4 * 24) / 5;
  people.forEach(([img, ar, name, role, items], i) => {
    const x = 128 + i * (CW + 24), d = 250 + i * 110, adv = i === 4;
    R(s, { x: u(x), y: u(300), w: u(CW), h: u(380), fill: { color: '1A1E25' }, objectName: A(`Panel ${name}`, 'fade', d, 600) });
    let h = adv ? 300 : 395, w = h * ar; if (w > CW) { w = CW; h = w / ar; }
    s.addImage({ path: M(img), x: u(x + (CW - w) / 2), y: u(680 - h), w: u(w), h: u(h), objectName: A(`Photo ${name}`, 'rise', d + 80, 800) });
    R(s, { x: u(x), y: u(677), w: u(CW), h: u(3), fill: { color: adv ? HEX.pearl : HEX.orange } });
    T(s, [{ text: name + '\n', options: { fontSize: 16, bold: true, color: HEX.pearl } }, { text: role, options: { fontSize: 9.5, bold: true, color: adv ? HEX.pearl : HEX.orange } }], { x: u(x), y: u(700), w: u(CW), h: u(80), lineSpacingMultiple: 1.35, objectName: A(`Name ${name}`, 'rise', d + 160, 600) });
    LINE(s, x, 790, CW, 0, HEX.line, 0.75);
    T(s, items.join('\n'), { x: u(x), y: u(806), w: u(CW), h: u(140), fontSize: 9, color: HEX.mist, lineSpacingMultiple: 1.45, objectName: A(`Bio ${name}`, 'fade', d + 240, 600) });
  });
  chap(s, '02 · 核心团队');
}

/* ======================= 17 CHAPTER 03 ======================= */
chapter(3, '订单、交付与产能', 'TRACTION', 'dream-fleet-runway.jpg', '第三章：订单结构、目标客群与国内 B 端案例。');

/* ======================= 18 TRACTION ======================= */
{
  const s = slide('NIGHT', null, '70+ 架签约订单，海外占比 92%（按金额），覆盖 6 个国家和地区。当前 Dream Pro 占 73%；规划中 Urban 占比从 10% 提升到 45%，带动综合毛利率上行。');
  head(s, 'Traction', '订单结构', '订单结构：海外占九成，Dream Pro 为当前主力');
  [['70+', '架', '签约订单', true], ['92%', '', '海外订单占比（按金额）'], ['6', '个', '覆盖国家和地区']].forEach(([v, un, lab, hl], i) => {
    const y = 330 + i * 190;
    LINE(s, 128, y, 400, 0, HEX.line, 0.75);
    T(s, [{ text: v, options: { fontFace: DISP, fontSize: 48, color: hl ? HEX.orange : HEX.pearl } }, { text: un ? ' ' + un : '', options: { fontSize: 17, bold: true, color: hl ? HEX.orange : HEX.pearl } }, { text: '\n' + lab, options: { fontSize: 10.5, color: HEX.mist } }], { x: u(128), y: u(y + 18), w: u(400), h: u(160), lineSpacingMultiple: 1.05, objectName: A(`KPI ${i}`, 'rise', 250 + i * 120, 700) });
  });
  T(s, '已成交订单产品构成（按金额）', { x: u(590), y: u(330), w: u(500), h: u(34), fontSize: 11, bold: true, color: HEX.mist, objectName: A('Donut title', 'fade', 350, 500) });
  s.addChart(pres.ChartType.doughnut, [{ name: '订单构成', labels: ['Dream Pro', 'Dream ST', 'Urban'], values: [73, 18, 9] }], {
    x: u(570), y: u(380), w: u(400), h: u(400), holeSize: 62, chartColors: ['EEECE8', '4A4F58', 'FF5A00'], dataBorder: { pt: 2, color: '07090C' },
    showLegend: false, showValue: false, showPercent: false, showTitle: false, firstSliceAng: 0, objectName: A('Donut chart', 'zoom', 500, 900),
  });
  T(s, [{ text: '73%', options: { fontFace: DISP, fontSize: 36, color: HEX.pearl } }, { text: '\nDream Pro', options: { fontSize: 10, color: HEX.mist } }], { x: u(670), y: u(510), w: u(200), h: u(140), align: 'center', valign: 'middle', objectName: A('Donut center', 'fade', 900, 600) });
  [['Dream Pro', '73%', HEX.pearl], ['Dream ST', '18%', '4A4F58'], ['Urban', '9%', HEX.orange]].forEach(([n, v, c], k) => {
    R(s, { x: u(990), y: u(470 + k * 80), w: u(14), h: u(14), fill: { color: c } });
    T(s, [{ text: n + '\n', options: { fontSize: 9, color: HEX.mist } }, { text: v, options: { fontFace: DISP, fontSize: 16, color: HEX.pearl } }], { x: u(1014), y: u(458 + k * 80), w: u(140), h: u(80), lineSpacingMultiple: 1.1, objectName: A(`Legend ${n}`, 'fade', 1000 + k * 100, 400) });
  });
  // fix legend y after layout: separate rows
  T(s, '产品结构规划（按金额）', { x: u(1160), y: u(330), w: u(560), h: u(34), fontSize: 11, bold: true, color: HEX.mist, objectName: A('Plan title', 'fade', 450, 500) });
  s.addChart(pres.ChartType.bar, [
    { name: 'Dream ST', labels: ['2026', '2027', '2028'], values: [30, 20, 10] },
    { name: 'Dream Pro', labels: ['2026', '2027', '2028'], values: [60, 40, 45] },
    { name: 'Urban', labels: ['2026', '2027', '2028'], values: [10, 40, 45] },
  ], {
    x: u(1140), y: u(370), w: u(620), h: u(340), barDir: 'bar', barGrouping: 'percentStacked', barGapWidthPct: 45,
    chartColors: ['4A4F58', 'EEECE8', 'FF5A00'], catAxisOrientation: 'maxMin', valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' },
    catAxisLabelColor: 'EEECE8', catAxisLabelFontFace: SANS, catAxisLabelFontSize: 11, catAxisLineShow: false,
    showLegend: true, legendPos: 'b', legendColor: 'A3A9B1', legendFontFace: SANS, legendFontSize: 9,
    showValue: true, dataLabelPosition: 'ctr', dataLabelFormatCode: '0"%"', dataLabelColor: '121418', dataLabelFontSize: 9, dataLabelFontBold: true, dataLabelFontFace: SANS,
    objectName: A('Plan chart', 'wipeL', 650, 1200),
  });
  T(s, [{ text: '↗  ', options: { color: HEX.orange, bold: true } }, { text: 'Urban 占比逐年提升，带动综合毛利率上行' }], { x: u(1160), y: u(730), w: u(600), h: u(40), fontSize: 11, color: HEX.pearl, valign: 'middle', objectName: A('Plan note', 'fade', 1400, 600) });
  foot(s, '美国、加拿大、法国已实现交付；规模交付随新产线投产启动');
  chap(s, '03 · 订单结构');
}

/* ======================= 19 USERS ======================= */
{
  const s = slide('NIGHT', null, '海外目标客群是高净值个人用户，经由经销商触达：个人娱乐、农场与牧场、房车与露营、游艇与海岛。');
  head(s, 'Users', '核心用户与场景', '目标客群（海外）：高净值个人用户，经销商触达');
  const panels = [['use-recreation.jpg', 'RECREATION', '个人娱乐', '航空爱好者、科技早期用户与动力运动玩家'], ['use-farm.jpg', 'FARM & RANCH', '农场与牧场', '私有大面积土地，场内巡视与娱乐飞行'], ['use-rv.jpg', 'RV & CAMPING', '房车与露营', '户外生活方式人群，营地与旅行配套'], ['use-yacht.jpg', 'YACHT & ISLAND', '游艇与海岛', '滨水度假与高端休闲，作为游艇配套装备']];
  const PW = (1624 - 3 * 14) / 4;
  panels.forEach(([img, k, h, t], i) => {
    const x = 128 + i * (PW + 14), d = 250 + i * 120;
    s.addImage({ path: M(img), x: u(x), y: u(320), w: u(PW), h: u(600), sizing: { type: 'cover', w: u(PW), h: u(600) }, objectName: A(`Photo ${h}`, 'wipeU', d, 900) });
    s.addImage({ path: M('shade-panel.png'), x: u(x), y: u(320), w: u(PW), h: u(600), objectName: `Panel shade ${i}` });
    R(s, { x: u(x), y: u(320), w: u(PW), h: u(3), fill: { color: HEX.orange }, objectName: A(`Bar ${h}`, 'wipeL', d + 300, 600) });
    T(s, [{ text: k + '\n', options: { fontFace: SANS, fontSize: 8, bold: true, color: HEX.orange, charSpacing: 3 } }, { text: h + '\n', options: { fontSize: 19, bold: true, color: HEX.pearl } }, { text: t, options: { fontSize: 10, color: HEX.mist } }], { x: u(x + 26), y: u(720), w: u(PW - 52), h: u(180), valign: 'bottom', lineSpacingMultiple: 1.35, objectName: A(`Text ${h}`, 'rise', d + 250, 700) });
  });
  chap(s, '03 · 核心用户与场景');
}

/* ======================= 20 CASES ======================= */
{
  const s = slide('NIGHT', null, '国内 B 端：大型晚会（春晚、鸿蒙星光盛典）、机器人 × 文旅（长隆 × 智元、东莞 × 众擎 T800）、商业体与城市公园引流（金华世贸、杭钢公园 4 万+ 客流）。');
  head(s, 'Domestic', '国内 B 端案例', '国内 B 端案例：晚会、机器人联合表演与商业引流');
  const cats = [
    ['大型晚会与国家级舞台', [['case-chunwan.jpg', '2026 央视春晚', '哈尔滨分会场，零下 30 ℃ 双机公开载人飞行'], ['case-hongmeng.jpg', '鸿蒙星光盛典', '大型晚会开幕式，Urban 舞台飞行表演']]],
    ['机器人 × 文旅', [['case-zhiyuan.jpg', '长隆 × 智元', '珠海长隆，Urban 载智元机器人升空，与机器人方阵同场表演'], ['case-zhongqing.jpg', '东莞 × 众擎 T800', '东莞 R&A PARK 国庆 3 天，Urban 载人形机器人升空']]],
    ['商业体与城市公园引流', [['case-jinhua.jpg', '金华世贸广场', '2026.3.7–3.8，商场广场每日 4 场，“春晚同款 · 全国商场首秀”'], ['case-hanggang.jpg', '杭钢公园', '国庆期间 Urban 升空表演，吸引客流超过 4 万人']]],
  ];
  const CW = (1624 - 60) / 3;
  cats.forEach(([cat, tiles], i) => {
    const x = 128 + i * (CW + 30), d = 250 + i * 150;
    T(s, cat, { x: u(x), y: u(300), w: u(CW), h: u(34), fontSize: 9.5, bold: true, color: HEX.orange, charSpacing: 1, objectName: A(`Category ${i}`, 'fade', d, 500) });
    LINE(s, x, 342, CW, 0, HEX.line, 0.75);
    tiles.forEach(([img, h, t], k) => {
      const y = 362 + k * 226;
      s.addImage({ path: M(img), x: u(x), y: u(y), w: u(250), h: u(196), sizing: { type: 'cover', w: u(250), h: u(196) }, objectName: A(`Case ${h}`, 'zoom', d + 100 + k * 120, 600) });
      T(s, [{ text: h + '\n', options: { fontSize: 13.5, bold: true, color: HEX.pearl } }, { text: t, options: { fontSize: 9.5, color: HEX.mist } }], { x: u(x + 272), y: u(y + 4), w: u(CW - 272), h: u(190), lineSpacingMultiple: 1.45, objectName: A(`Case text ${h}`, 'fade', d + 180 + k * 120, 500) });
    });
  });
  LINE(s, 128, 836, 1624, 0, HEX.line, 0.75);
  T(s, '合作模式', { x: u(128), y: u(856), w: u(140), h: u(40), fontSize: 9, bold: true, color: HEX.mist, valign: 'middle' });
  ['晚会与活动表演', '商业体引流', '机器人联合表演', '文旅设备采购'].forEach((t, k) => {
    const w = t.length * 22 + 34, x = 290 + [0, 196, 352, 552][k];
    s.addShape(pres.ShapeType.rect, { x: u(x), y: u(856), w: u(w), h: u(40), fill: { type: 'none' }, line: { color: '3A3E45', width: 0.75 } });
    T(s, t, { x: u(x), y: u(856), w: u(w), h: u(40), align: 'center', valign: 'middle', fontSize: 10, color: HEX.pearl, objectName: A(`Mode ${k}`, 'fade', 900 + k * 80, 400) });
  });
  T(s, '国内 B 端客户', { x: u(128), y: u(910), w: u(150), h: u(40), fontSize: 9, bold: true, color: HEX.mist, valign: 'middle' });
  T(s, '浙江、四川、北京、江西等多地文旅景区、运营商已完成签约', { x: u(290), y: u(910), w: u(1300), h: u(40), fontSize: 11, color: HEX.pearl, valign: 'middle', objectName: A('Clients', 'fade', 1300, 600) });
  chap(s, '03 · 国内案例');
}

/* ======================= 21 CHAPTER 04 ======================= */
chapter(4, '商业模式', 'BUSINESS MODEL', 'cockpit-pov.mp4', '第四章：整机销售 + 服务，经销商网络轻资产出海。');

/* ======================= 22 BUSINESS MODEL ======================= */
{
  const s = slide('NIGHT', null, '收入：经销商采购整机，培训、保险、维护等服务持续贡献收入。渠道：欧美核心市场认证经销商铺量，线上预订结合本地交付，2028 年起布局品牌体验店。盈利：半自动产线与集中采购带来规模化降本。');
  head(s, 'Business Model', '商业模式', '整机销售 + 服务，经销商网络轻资产出海');
  const mx = 60, my = 300, MW = 1180, MH = 588;
  s.addImage({ path: M('world-map.png'), x: u(mx), y: u(my), w: u(MW), h: u(MH), transparency: 84, objectName: A('Map', 'fade', 200, 900) });
  const P = (fx, fy) => [mx + fx * MW, my + fy * MH];
  const hq = P(0.798, 0.478);
  const mk = [['美国', P(0.185, 0.42)], ['加拿大', P(0.255, 0.285)], ['法国', P(0.468, 0.362)], ['中东', P(0.622, 0.505)], ['柬埔寨', P(0.752, 0.592)], ['巴西', P(0.33, 0.70)]];
  mk.forEach(([n, p], k) => {
    const midx = (hq[0] + p[0]) / 2, midy = (hq[1] + p[1]) / 2, dist = Math.hypot(hq[0] - p[0], hq[1] - p[1]);
    const cxp = midx, cyp = midy - dist * 0.38;
    const minx = Math.min(hq[0], p[0], cxp), maxx = Math.max(hq[0], p[0], cxp), miny = Math.min(hq[1], p[1], cyp), maxy = Math.max(hq[1], p[1], cyp);
    const rx = (q) => u(q - minx), ry = (q) => u(q - miny);
    const fromLeft = p[0] < hq[0];
    const start = fromLeft ? p : hq, end = fromLeft ? hq : p; // draw left→right so a wipe from left traces the arc outward from Hangzhou for markets on the right
    s.addShape(pres.ShapeType.custGeom, { x: u(minx), y: u(miny), w: u(Math.max(1, maxx - minx)), h: u(Math.max(1, maxy - miny)), points: [{ x: rx(start[0]), y: ry(start[1]) }, { x: rx(end[0]), y: ry(end[1]), curve: { type: 'quadratic', x1: rx(cxp), y1: ry(cyp) } }], line: { color: HEX.orange, width: 1.5 }, fill: { type: 'none' }, objectName: A(`Arc ${n}`, fromLeft ? 'wipeR' : 'wipeL', 700 + k * 160, 1100) });
    s.addShape(pres.ShapeType.ellipse, { x: u(p[0] - 7), y: u(p[1] - 7), w: u(14), h: u(14), fill: { color: HEX.pearl }, line: { color: HEX.pearl, width: 4, transparency: 85 }, objectName: A(`Pin ${n}`, 'zoom', 1600 + k * 120, 400) });
    const left = n === '中东';
    T(s, n, { x: u(left ? p[0] - 116 : p[0] + 16), y: u(p[1] - 18), w: u(100), h: u(32), align: left ? 'right' : 'left', valign: 'middle', fontSize: 10, bold: true, color: HEX.pearl, objectName: A(`Pin label ${n}`, 'fade', 1650 + k * 120, 400) });
  });
  s.addShape(pres.ShapeType.ellipse, { x: u(hq[0] - 12), y: u(hq[1] - 12), w: u(24), h: u(24), fill: { color: HEX.orange }, line: { color: HEX.orange, width: 8, transparency: 75 }, objectName: A('HQ', 'zoom', 500, 500) });
  T(s, [{ text: '杭州总部\n', options: { fontSize: 11.5, bold: true, color: HEX.pearl } }, { text: '研发与制造', options: { fontSize: 8.5, color: HEX.mist } }], { x: u(hq[0] + 22), y: u(hq[1] - 26), w: u(200), h: u(60), lineSpacingMultiple: 1.2, objectName: A('HQ label', 'fade', 600, 500) });
  [['REVENUE · 收入', '整机销售 + 服务', '经销商采购整机；培训、保险、维护等服务持续贡献收入'], ['CHANNEL · 渠道', '认证经销商 + 本地化交付', '欧美核心市场由认证经销商铺量，线上预订结合本地交付；2028 年起布局品牌体验店'], ['MARGIN · 盈利', '规模化降本', '半自动产线与集中采购，单位成本随规模下降']].forEach(([k, h, t], i) => {
    const y = 320 + i * 196;
    LINE(s, 1270, y, 482, 0, HEX.line, 0.75);
    T(s, [{ text: k + '\n', options: { fontFace: SANS, fontSize: 7.5, bold: true, color: HEX.orange, charSpacing: 3 } }, { text: h + '\n', options: { fontSize: 15, bold: true, color: HEX.pearl } }, { text: t, options: { fontSize: 9.5, color: HEX.mist } }], { x: u(1270), y: u(y + 20), w: u(482), h: u(170), lineSpacingMultiple: 1.4, objectName: A(`Side ${i}`, 'rise', 400 + i * 120, 700) });
  });
  s.addShape(pres.ShapeType.ellipse, { x: u(128), y: u(890), w: u(12), h: u(12), fill: { color: HEX.orange }, line: { type: 'none' } });
  T(s, '杭州总部：研发、制造与交付支持', { x: u(150), y: u(880), w: u(420), h: u(32), fontSize: 9, color: HEX.mist, valign: 'middle' });
  s.addShape(pres.ShapeType.ellipse, { x: u(560), y: u(890), w: u(12), h: u(12), fill: { color: HEX.pearl }, line: { type: 'none' } });
  T(s, '已签约经销商 / 客户所在市场', { x: u(582), y: u(880), w: u(420), h: u(32), fontSize: 9, color: HEX.mist, valign: 'middle' });
  foot(s, [{ text: '研发制造集中在杭州，销售与服务依托全球经销商：' }, { text: '资产轻、扩张快', options: { color: HEX.orange } }]);
  chap(s, '04 · 商业模式');
}

/* ======================= 23 CHAPTER 05 ======================= */
chapter(5, '本轮融资', 'THE RAISE', 'headon-sea.mp4', '第五章：本轮融资与资金用途。');

/* ======================= 24 FINANCING ======================= */
{
  const s = slide('NIGHT', null, 'Pre-A 融资 7,000 万元（约 1,000 万美元）：57% 产线落地（新产线年产 500 架），21% 研发投入，21% 渠道与市场。资金到位后 6 个月新产线投产；2027 年规模化交付；2028 年推出新产品、实现盈亏平衡。');
  head(s, 'Financing', '融资方案', '融资方案：7,000 万元建设规模化产线，打通量产交付', 26);
  T(s, 'PRE-A', { x: u(128), y: u(300), w: u(400), h: u(34), fontFace: SANS, fontSize: 11, bold: true, color: HEX.orange, charSpacing: 6, objectName: A('Round', 'fade', 200, 500) });
  T(s, [{ text: '¥7,000', options: { fontFace: DISP, fontSize: 96 } }, { text: '万', options: { fontSize: 34, bold: true } }], { x: u(118), y: u(330), w: u(900), h: u(230), color: HEX.pearl, valign: 'middle', objectName: A('Ask', 'rise', 300, 1000) });
  T(s, '约合 1,000 万美元 · 新产线年产 500 架', { x: u(128), y: u(568), w: u(900), h: u(40), fontSize: 13, color: HEX.mist, objectName: A('USD', 'fade', 600, 600) });
  T(s, '资金用途', { x: u(128), y: u(660), w: u(400), h: u(34), fontSize: 11, bold: true, color: HEX.mist });
  const uses = [[57, '产线落地', '新建规模化产线，打通量产交付', HEX.orange], [21, '研发投入', '产品升级与新品开发', HEX.pearl], [21, '渠道与市场', '海外认证与全球渠道', '5B6068']];
  let x = 128; const UW = 860;
  uses.forEach(([v, h, t, c], i) => {
    const w = UW * v / 99 - 4;
    R(s, { x: u(x), y: u(708), w: u(w), h: u(18), fill: { color: c }, objectName: A(`Use bar ${h}`, 'wipeL', 900 + i * 180, 800) });
    T(s, [{ text: String(v), options: { fontFace: DISP, fontSize: 26, color: i === 0 ? HEX.orange : HEX.pearl } }, { text: '%\n', options: { fontFace: DISP, fontSize: 13, color: i === 0 ? HEX.orange : HEX.pearl } }, { text: h + '\n', options: { fontSize: 11.5, bold: true, color: HEX.pearl } }, { text: t, options: { fontSize: 9, color: HEX.mist } }], { x: u(x), y: u(742), w: u(Math.max(w, 230)), h: u(150), lineSpacingMultiple: 1.2, objectName: A(`Use ${h}`, 'rise', 1000 + i * 180, 600) });
    x += w + 4;
  });
  // climb to break-even (origin 1080, 270)
  const ox = 1080, oy = 270;
  s.addShape(pres.ShapeType.custGeom, { x: u(ox), y: u(oy + 60), w: u(660), h: u(540), points: [{ x: 0, y: u(540) }, { x: u(220), y: u(540) }, { x: u(220), y: u(360) }, { x: u(440), y: u(360) }, { x: u(440), y: u(180) }, { x: u(660), y: u(180) }, { x: u(660), y: 0 }], line: { color: HEX.orange, width: 2.5, endArrowType: 'triangle' }, fill: { type: 'none' }, objectName: A('Climb', 'wipeL', 700, 2200) });
  [[0, 600], [220, 420], [440, 240]].forEach(([dx, dy], k) => s.addShape(pres.ShapeType.ellipse, { x: u(ox + dx - 7), y: u(oy + dy - 7), w: u(14), h: u(14), fill: { color: HEX.orange }, line: { type: 'none' }, objectName: A(`Step dot ${k}`, 'zoom', 900 + k * 500, 300) }));
  [['资金到位后 6 个月', ['新产线投产', '海外认证推进，批量交付启动'], 6, 440], ['2027 年', ['规模化交付', '全球经销商网络铺开'], 226, 262], ['2028 年', ['推出新产品'], 446, 66]].forEach(([t, items, dx, dy], k) => {
    const runs = [{ text: t + '\n', options: { fontFace: SANS, fontSize: 10, bold: true, color: HEX.orange } }];
    if (k === 2) runs.push({ text: '实现盈亏平衡\n', options: { fontSize: 15, bold: true, color: HEX.orange } });
    runs.push({ text: items.join('\n'), options: { fontSize: 10, color: HEX.mist } });
    T(s, runs, { x: u(ox + dx), y: u(oy + dy), w: u(204), h: u(160), lineSpacingMultiple: 1.35, objectName: A(`Stage ${k}`, 'rise', 1000 + k * 500, 600) });
  });
  foot(s, [{ text: '本轮资金把已验证的产品与订单，转化为' }, { text: '可规模交付的产能', options: { color: HEX.orange } }]);
  chap(s, '05 · 融资方案');
}

/* ======================= 25 CLOSING ======================= */
{
  const s = slide('BLEED', '结尾', '收尾：酷飞，高度由你定义。');
  s.background = { color: '0A0C10' };
  s.addImage({ path: M('stars.png'), x: 0, y: 0, w: 13.333, h: 7.5, objectName: A('Stars', 'fade', 0, 1500) });
  s.addImage({ path: M('dream-flying-45.png'), x: u(335), y: u(150), w: u(1250), h: u(703), objectName: A('Dream', 'zoom', 300, 1300) });
  s.addImage({ path: M('logo-pearl.png'), x: u(610), y: u(690), w: u(700), h: u(146), objectName: A('Logo', 'wipeL', 900, 1200) });
  T(s, '酷飞 · 高度，由你定义', { x: 0, y: u(860), w: 13.333, h: u(60), align: 'center', fontSize: 20, color: HEX.pearl, charSpacing: 10, objectName: A('Slogan', 'rise', 1300, 900) });
  T(s, 'YOUR WILL. YOUR ALTITUDE. · PRE-A 2026', { x: 0, y: u(930), w: 13.333, h: u(40), align: 'center', fontFace: DISP, fontSize: 10, italic: true, color: HEX.orange, charSpacing: 4, objectName: A('Slogan EN', 'fade', 1500, 800) });
}

/* ---------------- transitions ---------------- */
const TR = { 2: 'wipe', 3: 'push', 4: 'fadeBlack', 5: 'push', 6: 'circle', 7: 'fadeBlack', 8: 'flash', 9: 'morph', 10: 'wipe', 11: 'fadeBlack', 12: 'flythrough', 13: 'push', 14: 'flash', 15: 'push', 16: 'wipe', 17: 'fadeBlack', 18: 'push', 19: 'circle', 20: 'wipe', 21: 'fadeBlack', 22: 'push', 23: 'fadeBlack', 24: 'flythrough', 25: 'fadeBlack' };
for (const [n, t] of Object.entries(TR)) motion[n].transition = t;

(async () => {
  const raw = path.join(HERE, 'CoolFly-PreA.raw.pptx');
  await pres.writeFile({ fileName: raw });
  fs.writeFileSync(path.join(HERE, 'motion.json'), JSON.stringify({ theme: THEME, slides: motion }, null, 1));
  console.log('wrote', raw, Object.keys(motion).length, 'slides');
})();
