// S09 (54.90–60.75) "Senesi, bir saniye gibi geçer; hasretli bir hayal ve esefli bir rüya olur."
// Alacakaranlık → gece. Vahada küçük, doğal kıyılı durgun bir havuz; uzak kıyısında S08'in solmuş lalesi, solda yolcu oturmuş
// suya bakıyor; sağda bir hurmanın uzun yaprağı havuzun üstüne sarkar, ucunda tek bir damla.
// Değer düzeni: zemin koyu, su gökyüzünün aynası olarak alt yarının en açık yeri; yansımalar suda koyu silüet → bir bakışta okunur.
// Mana eşlemesi: yansımada açmış lale ve güneşli gök belirir (geçmiş kavuşmanın "hasretli hayali"); tek damla düşer, halkalar
// hayali dağıtır, suda yine solmuş lale ve gece kalır ("esefli bir rüya").
// Olaylar: 54.90 kesme (güneşin son ince dilimi ufukta) · 55.30 güneş kaybolur, gök kademeli alacakaranlığa döner (55.3–56.9)
//          (S08'deki batışın son adımı → grpStep; kesmeden 0,4 sn sonra) · 57.80 sudaki lale başını kaldırıp açar, güneşli gök
//          lalenin çevresinden suya yayılır (57.8–58.8) (water) · 59.15 yaprağın ucundaki damla kopar, 59.55'te suya düşer;
//          halkalar açıldıkça hayali siler: içinden gece göğü ve solmuş lale çıkar (59.55–60.6) (drop)
// Katmanlar (p): gök + güneş + yıldız (ekran) · bulut 0.05 · uzak sırt 0.08 · tepeler 0.18 · vaha silüetleri 0.45 ·
//   ODAK 1.0 (uzak kıyı, yolcu, lale, hurma, BÜYÜK HAVUZ + yansıma) · soldan inen yamaç 1.35 · sağdan inen gölgeli tepe 1.75 · köşe sazları 2.1
// Mana yazısı yok: karenin ortası suyundur (havuz ≈ 850×360 px).
// Kamera: itme (z 1.00→1.26) + sola kayma + iniş; asla yukarı değil.
'use strict';
const G = require('./lib_G4');
const { C, K, F, Z } = G;

const T0 = 54.90, DUR = 5.85;
const T = { sunGone: 55.30, dusk: 56.90, dream: 57.80, dreamIn: 1.0, drop: 59.15, hit: 59.55, fadeA: 59.85, fadeB: 60.62 };
const L = 1;     // son ışık sağdan (batı)
const MP = 34;    // ön katmanların ek yanal akışı (dünya px/sn × (p−1))
const TAU = Math.PI * 2;

// ---- gök anahtarları (S08 sonu → alacakaranlık → koyu alacakaranlık) ----
const SKY0 = [[0, '#5D70A6'], [0.3, '#968DB5'], [0.55, '#E2A79A'], [0.78, '#F4BF8E'], [1, '#F7CA96']];
const SKY1 = [[0, '#3B4877'], [0.3, '#666797'], [0.55, '#A893B6'], [0.78, '#D7ADAB'], [1, '#E3B9A9']];
const SKY2 = [[0, '#212A47'], [0.3, '#364168'], [0.55, '#615F88'], [0.78, '#94809A'], [1, '#A88B9C']];

// ---- geometri (dünya, p=1) ----
const PX = 540, PY = 1080, PW = 352, PH = 152;          // havuz (organik elips; karenin ortası)
const rr = th => 1 + 0.045 * Math.sin(2 * th + 0.7) + 0.03 * Math.sin(3 * th + 2.1) + 0.015 * Math.sin(5 * th + 1.0);
const wpt = (th, k = 1, dk = 0) => { const r = rr(th) * k; return [PX + (PW * r + dk) * Math.cos(th), PY + (PH * r + dk * 0.34) * Math.sin(th)]; };
function farEdge(x) { let best = 1e9, by = PY; for (let i = 0; i <= 400; i++) { const th = Math.PI + Math.PI * i / 400; const [px, py] = wpt(th); const d = Math.abs(px - x); if (d < best) { best = d; by = py; } } return by; }
const MANX = 236, MS = 1.95;
const TUX = 474, TUS = 2.0;
const PALMX = 958, PALMY = 930;
let MANY = 812, TUY = 800;                               // init'te kıyıya göre ayarlanır
const ridgeF = x => 690 - 30 * Math.exp(-(((x - 160) / 260) ** 2)) - 20 * Math.exp(-(((x - 980) / 300) ** 2)) + 4 * Math.sin(x * 0.009 + 0.4);
const DUNES = { base: 748, items: [{ x: -80, w: 260, h: 58, a: 1.4 }, { x: 430, w: 290, h: 46, a: 1.5, rs: 0.5 }, { x: 1010, w: 260, h: 60, a: 1.3 }, { x: 1450, w: 260, h: 52 }] };
const midF = x => 772 + 3 * Math.sin(x * 0.011 + 0.6);
const bankTop = Z.spline([[-900, 792], [-300, 778], [60, 792], [330, 822], [620, 846], [860, 838], [1100, 806], [1500, 786], [2300, 800]]);
const H1 = Z.spline([[-900, 1080], [-300, 1168], [0, 1240], [130, 1284], [310, 1366], [520, 1462], [760, 1542], [1000, 1590], [1500, 1630], [2300, 1650]]);
const H2 = Z.spline([[-900, 1960], [0, 1880], [300, 1800], [500, 1722], [680, 1626], [840, 1534], [980, 1462], [1160, 1390], [1400, 1330], [2100, 1290]]);
const SUNX = 758, SUNR = 40;

function camAt(lt) {
  const u = C.clamp(lt / DUR);
  return new C.Cam(C.lerp(612, 520, u), C.lerp(945, 985, u), Math.exp(Math.log(1.26) * u));
}
const ease = C.ss;
const kD = t => ease((t - T.sunGone) / (T.dusk - T.sunGone));                 // alacakaranlığa
const kN = t => ease((t - T.dusk) / (60.75 - T.dusk)) * 0.9;                    // geceye doğru
function tc(t, a, b, c) { return C.mix(C.mix(a, b, kD(t)), c, kN(t)); }
function skyAt(t) { return G.skyMix(G.skyMix(SKY0, SKY1, kD(t)), SKY2, kN(t)); }
function scrY(cam, f, sx, p) { const zz = 1 + (cam.z - 1) * p; const wx = (540 + (cam.x - 540) * p) + (sx - 540) / zz; return 960 + (f(wx) - (960 + (cam.y - 960) * p)) * zz; }
// hayal: kAwake = sudaki lalenin uyanışı (0 solmuş → 1 açmış); kDream = güneşli göğün görünürlüğü
const kAwake = t => ease((t - T.dream) / T.dreamIn) * (1 - ease((t - T.fadeA) / (T.fadeB - T.fadeA)));
const kDream = t => 0.95 * ease((t - T.dream) / 0.55) * (1 - ease((t - T.fadeA - 0.25) / (T.fadeB - T.fadeA)));
const ringR = age => 380 * age * (1 - 0.12 * age);     // damla halkasının dünya yarıçapı (yatay)

// ---- yansıma tuvalleri (ekran uzayı; bir kez ayrılır) ----
const RC = C.createCanvas(C.W, C.H), rctx = RC.getContext('2d');
const RD = C.createCanvas(C.W, C.H), dctx = RD.getContext('2d');
const DC = C.createCanvas(C.W, C.H), outx = DC.getContext('2d');

const DROP = {}, RINGS = [0, 0.17, 0.36];
function frondAt(lt) { const sw = K.wob(lt, 3.6, 0.8); return { ang: Math.PI - 0.16 + sw * 0.03, len: 232, droop: 128 + sw * 8, wid: 19 }; }
const PALM = { s: 1.42, h: 330, light: L, seed: 6, lean: -0.24, fl: 150, fronds: 11, sway: 2.1 };   // akşam meltemi: yapraklar belirgin, yavaş salınır

function shorePath(k = 1, dk = 0) { const p = new C.Path2D(); for (let i = 0; i <= 120; i++) { const [x, y] = wpt(i / 120 * TAU, k, dk); if (i) p.lineTo(x, y); else p.moveTo(x, y); } p.closePath(); return p; }
// kıyı taşları: [açı(derece), en, boy, tohum]
// öbek öbek (iri + yanında küçük), aralıklar düzensiz: kolye gibi dizilmiş görünmesin
const STONES_FAR = [[196, 62, 23, 1], [208, 32, 13, 2], [262, 44, 14, 3], [308, 36, 12, 4], [326, 66, 23, 5], [338, 28, 12, 6]];
const STONES_NEAR = [[10, 84, 31, 7], [24, 40, 17, 8], [58, 96, 34, 9], [70, 40, 16, 10], [118, 88, 32, 11], [131, 36, 14, 12], [164, 72, 27, 13]];
function stones(ctx, list, cols) {
  for (const [deg, w, h, sd] of list) {
    const th = deg / 180 * Math.PI, [x, y] = wpt(th, 1, 8); const yy = y + (Math.sin(th) > 0 ? h * 0.15 : -h * 0.2);
    const r = C.rnd(sd * 97 + 5); const k1 = 0.25 + r() * 0.2, k2 = 0.2 + r() * 0.2;
    const p = new C.Path2D();
    p.moveTo(x - w / 2, yy + h * 0.3); p.bezierCurveTo(x - w / 2 - 3, yy - h * 0.4, x - w * k1, yy - h * 0.62, x + w * 0.05, yy - h * 0.6);
    p.bezierCurveTo(x + w * (0.28 + k2), yy - h * 0.6, x + w / 2 + 3, yy - h * 0.3, x + w / 2, yy + h * 0.3);
    p.quadraticCurveTo(x, yy + h * 0.55, x - w / 2, yy + h * 0.3); p.closePath();
    ctx.fillStyle = cols.sh; ctx.fill(p);
    ctx.save(); ctx.clip(p); ctx.fillStyle = cols.col; ctx.beginPath(); ctx.ellipse(x + L * w * 0.08, yy - h * 0.42, w * 0.52, h * 0.5, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = cols.lit; ctx.beginPath(); ctx.ellipse(x + L * w * 0.3, yy - h * 0.55, w * 0.3, h * 0.28, 0, 0, TAU); ctx.fill(); ctx.restore();
  }
}

function draw(ctx, t, lt) {
  const cam = camAt(lt);

  // ---- gök (ekran) ----
  C.sky(ctx, skyAt(t), 0, 740);
  const ks = C.clamp((t - 57.2) / 3.0);
  if (ks > 0) C.stars(ctx, 46, 909, 0, 0, C.W, 520, '#FFF4E0', 0.75 * ks, 1, lt);
  // güneş: son ince dilim ufkun ardında kaybolur (54.9–55.34); ufuktaki hale 55.3–56.9 arasında söner
  const ridgeTop = scrY(cam, ridgeF, SUNX, 0.08);
  const vis = 7 - 16 * (t - T0);
  C.sunDisc(ctx, SUNX, ridgeTop + 4, 150, 'rgba(0,0,0,0)', C.mix('#FFD9A8', '#E7B2AA', kD(t)), 2.6, 0.5 * (1 - kD(t)) + 0.08);
  if (vis > 0) C.sunDisc(ctx, SUNX, ridgeTop - vis + SUNR, SUNR, '#FFE7C4', '#FFC890', 3.2, 0.5);
  cam.layer(ctx, 0.05, () => {
    K.skyLayer(ctx, 'dusk', { t: lt, sky: false, drift: 5, cloudCol: tc(t, '#F4C9B6', '#CDA8BC', '#6E6890'), clouds: [[60, 300, 280, 16, 0.75], [170, 330, 150, 10, 0.6], [600, 236, 230, 14, 0.7], [700, 262, 100, 9, 0.5], [-40, 470, 210, 10, 0.45], [420, 560, 220, 8, 0.35]] });
  });

  // ---- uzak sırt + tepeler ----
  cam.layer(ctx, 0.08, () => {
    C.fillProfileGrad(ctx, ridgeF, -1600, 2700, 1300, tc(t, '#B9A2BC', '#9C8DB0', '#57577F'), tc(t, '#EBC6B6', '#CDB0C2', '#7E7096'), 640, 780);
    K.fog(ctx, { y: 690, h: 84, col: tc(t, '#EFCDBF', '#CDB2C6', '#7C7096'), a: 0.75, t: lt, speed: 4, dir: -1, n: 5, seed: 3 });
  });
  cam.layer(ctx, 0.18, () => {
    K.dunes(ctx, Object.assign({ lit: tc(t, '#D2A4A6', '#A68EAE', '#4E527A'), shade: tc(t, '#BA8C98', '#8E7AA0', '#42466C'), light: L, bottom: 1400, x0: -1600, x1: 2700 }, DUNES));
    K.fog(ctx, { y: 722, h: 64, col: tc(t, '#E6BCB4', '#BEA4BE', '#66648C'), a: 0.72, t: lt, speed: 6, dir: -1, n: 6, seed: 6 });
  });
  // ---- vaha: hurma silüetleri ----
  const silC = tc(t, '#7E6080', '#5A5078', '#282E52');
  cam.layer(ctx, 0.45, () => {
    for (const [x, s, sd] of [[-260, 0.42, 1], [-170, 0.5, 2], [-60, 0.36, 3], [60, 0.46, 4], [1060, 0.44, 5], [1150, 0.52, 6], [1250, 0.38, 7], [1340, 0.48, 8]])
      K.palm(ctx, { x, y: midF(x) + 2, s, h: 270, t: lt, flat: true, col: silC, seed: sd, sway: 0.6, lean: 0.08 * (sd % 2 ? 1 : -1) });
    for (const x of [-200, -20, 120, 1010, 1190, 1310]) G.reeds(ctx, { x, y: midF(x) + 1, s: 0.45, n: 7, h: 90, t: lt, col: silC, colLit: silC, head: silC, seed: (x & 31) + 1 });
    C.fillProfile(ctx, midF, -1600, 2700, 1200, tc(t, '#8E6E84', '#64587E', '#2C3256'), 8);
    K.fog(ctx, { y: 754, h: 50, col: tc(t, '#D6AEAE', '#A894B4', '#525680'), a: 0.55, t: lt, speed: 8, dir: -1, n: 6, seed: 9 });
  });

  // ---- ODAK (p=1) ----
  cam.layer(ctx, 1.0, () => {
    // kıyı zemini: havuzun çevresinde kavisli kum; üst kenarda gökten ışık alan ince sırt
    Z.face(ctx, { prof: bankTop, x0: -400, x1: 1700, bottom: 2400, yTop: 790, yMid: 1010, yBot: 1420, t: lt,
      c0: tc(t, '#A57880', '#7A6890', '#343A62'), c1: tc(t, '#7E5866', '#594A70', '#282D50'), c2: tc(t, '#8A5E62', '#5E4A6A', '#262B4C'),
      rim: { col: tc(t, '#E0AE9C', '#A48EAE', '#4C5482'), w: 6, ph: 0.9 },
      inside: c => {
        G.fold(c, tc(t, '#B98A88', '#8E7A9E', '#424A76'), 0.4, [560, 830], [[640, 880, 860, 900, 960, 980], [1040, 1060, 1090, 1180, 1240, 1300]], 1);
        Z.slopeRipples(c, { prof: bankTop, x0: -300, x1: 1500, d0: 26, d1: 620, rows: 9, flat: 0.5, flatY: 900, t: lt, speed: -5, col: tc(t, '#5A3C4C', '#3E3454', '#181C38'), a: 0.34, thick: 4, amp: 6, len: 330, seed: 5, persp: 1.25 });
      } });
    // uzak kıyı sazları
    const rc = { col: tc(t, '#46504A', '#363F58', '#18213C'), colLit: tc(t, '#B09A74', '#7F7A9C', '#3C4672'), head: tc(t, '#6A4A3E', '#4C3C50', '#222540') };
    for (const [x, s, sd] of [[30, 1.0, 3], [118, 0.8, 6], [742, 0.72, 9], [820, 0.9, 10], [1040, 1.0, 12], [1120, 0.8, 15]])
      G.reeds(ctx, Object.assign({ x, y: bankTop(x) + (x > 700 ? 62 : 26), s, n: 10, h: 120, t: lt + sd * 0.3, light: L, seed: sd, sway: 2.2 }, rc));
    // hurma (sağ, uzak kıyıda; havuza eğilir) + havuzun üstüne sarkan uzun yaprak
    const pc = palmCols(t);
    const pt = K.palm(ctx, Object.assign({ x: PALMX, y: PALMY, t: lt + 0.7 }, PALM, pc));
    const fr = frondAt(lt);
    const tip = G.frond(ctx, { x: pt.top[0], y: pt.top[1], ang: fr.ang, len: fr.len, droop: fr.droop, wid: fr.wid, col: pc.leaf, colSh: pc.leafSh, seed: 7 });
    Z.tuft(ctx, { x: PALMX + 26, y: PALMY + 6, s: 1.1, n: 10, h: 54, t: lt, light: L, seed: 8, col: rc.col, colLit: rc.colLit, sway: 1.4 });
    F.seated(ctx, manOpt(t, lt));
    // ıslak kıyı: dışta koyu nemli kum, içte su
    ctx.fillStyle = C.rgba(tc(t, '#5C4152', '#40365A', '#1A1F3E'), 0.55); ctx.fill(shorePath(1, 26));
    ctx.fillStyle = tc(t, '#4C3546', '#352D4E', '#151A36'); ctx.fill(shorePath(1, 12));
    drawWater(ctx, cam, t, lt);
    const sc = { col: tc(t, '#96707A', '#6C6088', '#363D66'), lit: tc(t, '#D8AC9E', '#A898B8', '#5A6496'), sh: tc(t, '#543C4C', '#3A3452', '#1A1F3A') };
    stones(ctx, STONES_FAR, sc);
    // solmuş lale (S08'in sonundaki hali), uzak kıyıda
    G.tulip(ctx, { x: TUX, y: TUY, s: TUS, t: lt, open: 1, wilt: 0.8, lost: 1, light: L, seed: 2, haze: [tc(t, '#9A7690', '#6E668E', '#2E365A'), 0.06 + 0.12 * kD(t) + 0.24 * kN(t)] });
    stones(ctx, STONES_NEAR, sc);
    // havuzun iki ucunda saz kümeleri (kıyıyı örter → derinlik)
    G.reeds(ctx, Object.assign({ x: PX - PW - 4, y: PY + 62, s: 1.3, n: 12, h: 130, t: lt + 1.1, light: L, seed: 21, sway: 2.2 }, rc));
    G.reeds(ctx, Object.assign({ x: PX + PW + 14, y: PY + 74, s: 1.15, n: 11, h: 124, t: lt + 2.2, light: L, seed: 23, sway: 2.2 }, rc));
    for (const [x, y, s, sd] of [[250, 1236, 1.0, 31], [470, 1262, 0.85, 32], [716, 1252, 1.05, 33], [886, 1206, 0.9, 34]]) Z.tuft(ctx, { x, y, s, n: 9, h: 50, t: lt + sd, light: L, seed: sd, col: rc.col, colLit: rc.colLit, sway: 1.6 });
    drawDrop(ctx, t, tip);
  });

  // ---- ön yamaçlar: soldan inen, son ışığı alan yamaç + sağdan inen gölgeli tepe; suyu bir çanak gibi kucaklar ----
  const flow = MP * lt, yS = 1404, gc = { col: tc(t, '#4A4A48', '#343852', '#141A34'), colLit: tc(t, '#B59A78', '#7E789E', '#3E4876') };
  const rk = { light: L, col: tc(t, '#A87C7C', '#74688E', '#3C4470'), colSh: tc(t, '#5E4250', '#403856', '#1C2140') };
  G.near(ctx, cam, 1.35, yS, flow, q => {
    G.hump(ctx, q, { prof: H1, peak: -520, light: L, lit: tc(t, '#C08A80', '#8472A0', '#3E4775'), lit2: tc(t, '#94666C', '#5E5078', '#2A3058'), gh: 560, t: lt,
      ripples: { d0: 28, d1: 560, rows: 11, flat: 0.5, flatY: 1600, speed: -8, col: tc(t, '#7C5260', '#4C4068', '#1E2446'), a: 0.5, colLit: tc(t, '#E8B8A2', '#A896BC', '#5C679C'), aLit: 0.36, thick: 6, amp: 7, len: 360, seed: 9, persp: 1.35 },
      inside: c => G.fold(c, tc(t, '#A67478', '#6E5E8A', '#30385F'), 0.45, [300, 1366], [[360, 1450, 520, 1500, 560, 1610], [600, 1740, 760, 1800, 820, 2000]], 1),
      rim: { col: tc(t, '#F2C4A6', '#B8A2C2', '#6A76AA'), w: 6, ph: 1.2 } });
    for (const [x, d, s, sd] of [[60, 60, 1.3, 41], [196, 24, 1.15, 43], [360, 30, 1.25, 45], [600, 24, 1.1, 47], [250, 190, 1.5, 49], [860, 30, 1.2, 51]])
      if (q.on(x)) Z.tuft(ctx, Object.assign({ x, y: H1(x) + d, s, t: lt + sd * 0.21, light: L, seed: sd, n: 10, h: 60, sway: 1.7 }, gc));
    Z.pebbles(ctx, Object.assign({ x: 450, y: H1(450) + 84, s: 1.35, seed: 4 }, rk));
    Z.pebbles(ctx, Object.assign({ x: 130, y: H1(130) + 130, s: 1.1, seed: 9, n: 3 }, rk));
  });
  G.near(ctx, cam, 1.75, yS, flow, q => {
    G.hump(ctx, q, { prof: H2, peak: 1700, light: L, lit: tc(t, '#6E4C5C', '#463C60', '#1D2344'), lit2: tc(t, '#543A4C', '#362E50', '#151A36'), gh: 520, t: lt,
      ripples: { d0: 34, d1: 480, rows: 8, flat: 0.45, flatY: 1640, speed: -7, col: tc(t, '#432E40', '#2A2442', '#0F142C'), a: 0.5, thick: 7, amp: 9, len: 400, seed: 19, persp: 1.3 },
      rim: { col: tc(t, '#E0A890', '#9A86AE', '#525D90'), w: 7, ph: 0.4 } });
    for (const [x, d, s, sd] of [[560, 26, 1.4, 61], [760, 24, 1.6, 63], [930, 30, 1.35, 65], [1090, 26, 1.6, 67], [840, 200, 1.7, 69]])
      if (q.on(x)) Z.tuft(ctx, Object.assign({ x, y: H2(x) + d, s, t: lt + sd * 0.17, light: L, seed: sd, n: 11, h: 62, sway: 1.8 }, gc));
    Z.pebbles(ctx, Object.assign({ x: 690, y: H2(690) + 90, s: 1.5, seed: 14 }, rk));
  });
  G.near(ctx, cam, 2.1, 1920, flow, q => {
    const cc = { col: tc(t, '#2F3236', '#23263E', '#0F152C'), colLit: tc(t, '#8E7C6A', '#655F86', '#303A64'), head: tc(t, '#5A4038', '#3C3248', '#1A1E38') };
    for (const [x, y, s, n, sd] of [[60, 1960, 3.9, 15, 21], [196, 1960, 3.3, 14, 11], [900, 1965, 2.7, 13, 17], [1080, 1960, 3.3, 14, 23]])
      if (q.on(x, 360)) G.reeds(ctx, Object.assign({ x, y, s, n, h: 132, t: lt + sd * 0.37, light: L, seed: sd, sway: 2.0 }, cc));
    for (const [x, y, s, n, sd] of [[320, 1985, 2.2, 12, 31], [600, 1995, 1.9, 11, 33], [1190, 1985, 2.6, 13, 35]])
      if (q.on(x, 300)) Z.tuft(ctx, { x, y, s, n, h: 96, spread: 66, t: lt + sd * 0.31, light: L, seed: sd, col: cc.col, colLit: cc.colLit, sway: 1.8, shadow: false });
  }, 0.35, 1920);
}
// yolcu: suya bakar (hayal belirince başı biraz daha eğilir)
function manOpt(t, lt) {
  return { x: MANX, y: MANY, s: MS, dir: 1, light: L, headTilt: 0.3 + 0.06 * ease((t - T.dream) / 1.2), bow: 0.1, breathe: lt + 1.3, haze: [tc(t, '#8A6A84', '#625C86', '#2C3254'), 0.08 + 0.14 * kD(t) + 0.24 * kN(t)] };
}

function palmCols(t) {
  return { trunk: tc(t, '#6E5452', '#4E4458', '#22263C'), trunkSh: tc(t, '#4E3C44', '#363048', '#181C30'), leaf: tc(t, '#3E5A50', '#2E4652', '#16243A'), leafSh: tc(t, '#2C443C', '#223444', '#101A2E'), leafLit: tc(t, '#6A8A6A', '#4E6A72', '#22364C') };
}
// ---- su: derin renk + (gerçek ⊕ hayal) yansıma, ekran uzayında bozulup kıyı içine kırpılır; halkalar ----
// Yansıma: her cisim kendi tabanına göre aynalanır. Gerçek katman gecenin koyu yansımasıdır; hayal katmanı aynı kadrajın güneşli hali.
// Sudaki lale kAwake ile başını kaldırıp açar, damladan sonra yeniden bükülür (iki katmanda aynı poz: çift görüntü olmaz).
function reflectScene(c, cam, t, lt, dream) {
  const aw = kAwake(t);
  cam.layer(c, 1.0, () => {
    const yT = PY - PH - 12, yB = PY + PH + 12, X0 = PX - PW - 40, X1 = PX + PW + 40;
    const g = c.createLinearGradient(0, yT, 0, yB);
    if (dream) { g.addColorStop(0, '#FBDDAE'); g.addColorStop(0.26, '#F7E6CC'); g.addColorStop(0.56, '#BFDBE9'); g.addColorStop(1, '#6FB0DD'); }
    else { g.addColorStop(0, tc(t, '#F6C49C', '#DDB0B4', '#93809E')); g.addColorStop(0.35, tc(t, '#D9A6A6', '#A68EB2', '#5A5A88')); g.addColorStop(1, tc(t, '#8480AE', '#5C6098', '#28305C')); }
    c.fillStyle = g; c.fillRect(X0, yT - 30, X1 - X0, yB - yT + 60);
    const mir = (y, f) => { c.save(); c.translate(0, 2 * y); c.scale(1, -1); f(); c.restore(); };
    if (dream) {
      C.sunDisc(c, PX + 244, PY - 12, 25, '#FFF9EC', '#FFE9BE', 3.4, 0.6);
      const cl = new C.Path2D();
      for (const [x, y, w, h, a] of [[PX - 60, PY + 92, 150, 11, 0.85], [PX - 8, PY + 108, 80, 8, 0.65], [PX + 214, PY + 66, 110, 9, 0.7], [PX - 236, PY + 34, 100, 8, 0.6]]) { const xx = x + 5 * lt; void a; cl.roundRect(xx - w / 2, y, w, h, h / 2); cl.roundRect(xx - w * 0.2, y + h * 0.4, w * 0.42, h * 1.1, h * 0.55); }
      c.fillStyle = C.rgba('#FFFFFF', 0.8); c.fill(cl);   // bütün kapsüller tek yolda, tek dolgu: kesişimde ek yeri kalmaz
    } else if (kN(t) > 0.15) { // gecede birkaç yıldızın sudaki izi
      for (let i = 0; i < 16; i++) { const x = PX + (C.hash(i * 3.3 + 4) - 0.5) * 1.8 * PW, y = PY + (C.hash(i * 7.1 + 2) - 0.15) * PH, a = kN(t) * (0.35 + 0.4 * C.hash(i * 1.7)) * (0.7 + 0.3 * Math.sin(lt * 1.6 + i)); c.fillStyle = C.rgba('#E9E6F6', a); c.beginPath(); c.arc(x, y, 1.5 + C.hash(i) * 0.9, 0, TAU); c.fill(); }
    }
    // uzak tepeler (düz ufka göre ayna; iki ton)
    mir(PY - PH - 2, () => {
      const hy = PY - PH - 2, d1 = x => hy - 34 - 20 * Math.sin(x * 0.0085 + 0.6) - 6 * Math.sin(x * 0.021), d2 = x => hy - 16 - 12 * Math.sin(x * 0.012 + 2.4) - 4 * Math.sin(x * 0.03);
      C.fillProfile(c, d1, X0, X1, hy + 60, dream ? '#EBC79C' : tc(t, '#B68C9E', '#8A78A2', '#4C4F7C'), 6);
      C.fillProfile(c, d2, X0, X1, hy + 60, dream ? '#D9A977' : tc(t, '#8E6A82', '#665A84', '#323860'), 6);
    });
    // (hurmanın yansıması havuzun dışına düşer; kadraja yalnız kopuk bir yaprak ucu girdiği için çizilmez)
    // (yolcu havuzun ucunda oturur; yansıması sazların ve taşların ardında kalır, çizilmez)
    mir(TUY + 5, () => G.tulip(c, { x: TUX, y: TUY, s: TUS * (1 + 0.06 * aw), t: lt, open: 1, wilt: 0.8 * (1 - aw), lost: dream ? 0 : 1, light: L, seed: 2, haze: dream ? null : [tc(t, '#6E5A7E', '#4E4C78', '#1E2648'), 0.45] }));
  });
}
function drawWater(ctx, cam, t, lt) {
  const wp = shorePath();
  ctx.fillStyle = tc(t, '#5E5478', '#46466E', '#1E2646'); ctx.fill(wp);
  const [ax, ay] = cam.toScreen(PX - PW * 1.1, PY - PH * 1.1, 1), [bx, by] = cam.toScreen(PX + PW * 1.1, PY + PH * 1.1, 1);
  const box = { x: ax - 4, y: ay - 4, w: bx - ax + 8, h: by - ay + 8 };
  rctx.setTransform(1, 0, 0, 1, 0, 0); rctx.clearRect(box.x - 2, box.y - 2, box.w + 4, box.h + 4);
  reflectScene(rctx, cam, t, lt, false);
  const kd = kDream(t);
  const z = cam.z, [ix, iy] = cam.toScreen(DROP.hx || PX, DROP.hy || PY, 1), asp = PH / PW;
  if (kd > 0.001) {
    dctx.setTransform(1, 0, 0, 1, 0, 0); dctx.globalCompositeOperation = 'source-over'; dctx.clearRect(box.x - 2, box.y - 2, box.w + 4, box.h + 4);
    reflectScene(dctx, cam, t, lt, true);
    // yayılış: güneşli gök, lalenin sudaki başından çevreye doğru açılır
    // (maske ayrı tuvalde boyanır, sonra bindirilir: degrade dolgu doğrudan 'destination-out' ile eksik boyanıyor)
    const mask = (op, cx, cy, R, soft) => {
      outx.setTransform(1, 0, 0, 1, 0, 0); outx.clearRect(box.x - 2, box.y - 2, box.w + 4, box.h + 4);
      outx.save(); outx.beginPath(); outx.rect(box.x - 2, box.y - 2, box.w + 4, box.h + 4); outx.clip(); outx.translate(cx, cy); outx.scale(1, asp * 1.1);
      const g = outx.createRadialGradient(0, 0, Math.max(0, R - soft), 0, 0, R); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); outx.fillStyle = g; outx.beginPath(); outx.arc(0, 0, R, 0, TAU); outx.fill(); outx.restore();
      dctx.save(); dctx.setTransform(1, 0, 0, 1, 0, 0); dctx.globalCompositeOperation = op; dctx.drawImage(DC, 0, 0); dctx.restore();
    };
    const ki = (t - T.dream) / (T.dreamIn + 0.25);
    if (ki < 1) { const [tx, ty] = cam.toScreen(TUX, TUY + 130, 1); mask('destination-in', tx, ty, 90 + 1100 * ease(ki), 90 + 420 * ease(ki)); }
    const age = t - T.hit;
    // dağılış: damlanın düştüğü sağ yandan sola geçen geniş, yumuşak bir dalga cephesi (ortada kapalı koyu daire oluşmaz: havuz göze benzemez)
    if (age > 0.05) { const q = ease((age - 0.05) / 0.95), [rx] = cam.toScreen(PX + PW + 170, PY, 1), [lx] = cam.toScreen(PX - PW - 380, PY, 1), Rb = 1500 * z; mask('destination-out', C.lerp(rx, lx, q) + Rb, iy, Rb, 330 * z); }
    rctx.save(); rctx.setTransform(1, 0, 0, 1, 0, 0); rctx.globalAlpha = kd; rctx.drawImage(RD, box.x, box.y, box.w, box.h, box.x, box.y, box.w, box.h); rctx.restore();
  }
  // bozulma: hafif satır titreşimi · hayal belirirken dalgalanma · damla halkaları
  const wobA = 4.2 * Math.sin(Math.PI * C.clamp((t - T.dream) / (T.dreamIn + 0.5)));
  const rings = [];
  for (const d of RINGS) { const age = t - T.hit - d; if (age > 0 && age < 1.5) rings.push([ringR(age) * z, 30 * z * Math.exp(-age * 1.1) * (1 - d * 0.9)]); }
  const rMax = rings.length ? rings[0][0] + 90 : 0;
  const by0 = Math.max(0, Math.floor(box.y)), rowOff = new Float32Array(Math.ceil(box.h) + 4);
  for (let r = 0; r < rowOff.length; r++) { const y = by0 + r; rowOff[r] = 1.2 * Math.sin(y * 0.15 + lt * 2.3) + 0.5 * Math.sin(y * 0.33 - lt * 3.1) + wobA * Math.sin(y * 0.09 + lt * 5.2); }
  G.displace(rctx, outx, box, (x, y, out) => {
    let ox = rowOff[y - by0] || 0, oy = 0;
    if (rings.length) {
      const dx = x - ix, dy = (y - iy) / asp, r = Math.sqrt(dx * dx + dy * dy) + 1e-3;
      if (r > rMax) { out[0] = ox; out[1] = 0; return out; }
      let w = 0;
      for (const [front, A] of rings) { const q = r - front; if (q > -90 && q < 90) w += A * Math.sin(q * 0.085) * Math.exp(-(q * q) / 2300); }
      ox += dx / r * w; oy += dy / r * w * asp;
    }
    out[0] = ox; out[1] = oy; return out;
  });
  ctx.save(); ctx.clip(wp);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 0.96; ctx.drawImage(DC, box.x, box.y, box.w, box.h, box.x, box.y, box.w, box.h); ctx.restore();
  // uzak kenarda gök parıltısı (kıyının dibinde ince açık şerit)
  ctx.fillStyle = C.rgba(tc(t, '#FFE6D2', '#E2CCDC', '#9690B6'), 0.5);
  ctx.beginPath(); for (let i = 0; i <= 60; i++) { const th = Math.PI * 1.04 + Math.PI * 0.92 * i / 60; const [x, y] = wpt(th, 1, 1); if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); }
  for (let i = 60; i >= 0; i--) { const th = Math.PI * 1.04 + Math.PI * 0.92 * i / 60; const [x, y] = wpt(th, 1, 1); ctx.lineTo(x, y + 4 * Math.sin(Math.PI * i / 60) + 1); } ctx.closePath(); ctx.fill();
  G.waterStreaks(ctx, { x0: PX - PW, x1: PX + PW, y0: PY - PH + 12, y1: PY + PH - 8, t: lt, n: 30, col: tc(t, '#FFF2E6', '#E6DCEC', '#A6A8D0'), a: 0.34, speed: 14, seed: 5 });
  // halkalar (görünür izler): kapalı çember değil; ışık alan yanlarda ucu incelen açık yaylar
  const yay = (R, a0, a1, w) => {
    const N = 36, P = (i, o) => { const th = a0 + (a1 - a0) * i / N, q = w * Math.pow(Math.sin(Math.PI * i / N), 0.8) * o; return [DROP.hx + (R + q) * Math.cos(th), DROP.hy + (R + q) * PH / PW * Math.sin(th)]; };
    ctx.beginPath(); for (let i = 0; i <= N; i++) ctx.lineTo(...P(i, 0.5)); for (let i = N; i >= 0; i--) ctx.lineTo(...P(i, -0.5)); ctx.closePath(); ctx.fill();
  };
  for (const d of RINGS) {
    const age = t - T.hit - d; if (age <= 0 || age > 1.4) continue;
    const u = age / 1.4, R = ringR(age) + 3, k = Math.pow(1 - u, 0.8) * (1 - d * 0.9), w = 5.6 * (1 - u * 0.4), sh = d * 2.2;
    ctx.fillStyle = C.rgba(tc(t, '#FFF6EE', '#F1EAF6', '#CFD2EC'), 0.8 * k);
    yay(R, Math.PI * (1.04 + sh * 0.1), Math.PI * (1.62 + sh * 0.1), w); yay(R, Math.PI * (0.08 + sh * 0.12), Math.PI * (0.56 + sh * 0.12), w * 0.8);
  }
  ctx.restore();
}
// damla: uçta asılı (hafif şişip söner) → 59.15 kopar → 59.55 suya düşer; küçük sıçrama
function drawDrop(ctx, t, tip) {
  const col = '#F4EEF8', colSh = '#A2A8CE';
  let x, y, sx = 1, sy = 1;
  if (t < T.drop) { const sw = 1 + 0.06 * Math.sin((t - T0) * 3.1); x = tip[0] - 1; y = tip[1] + 5 * sw; sy = 1.15 * sw; }
  else if (t < T.hit) { const u = (t - T.drop) / (T.hit - T.drop); x = DROP.x; y = C.lerp(DROP.y + 5, DROP.hy, u * u); sy = 1 + 0.9 * u; sx = 1 - 0.18 * u; }
  else {
    const a = t - T.hit; if (a > 0.34) return;
    const h = 40 * Math.sin(Math.PI * a / 0.34);
    ctx.fillStyle = C.rgba(col, 1 - a / 0.34); ctx.beginPath(); ctx.ellipse(DROP.hx, DROP.hy - h, 3.6, 4.6, 0, 0, TAU); ctx.fill();
    return;
  }
  ctx.save(); ctx.translate(x, y); ctx.scale(sx * 1.9, sy * 1.9);
  ctx.fillStyle = colSh; ctx.beginPath(); ctx.moveTo(0, -6.5); ctx.quadraticCurveTo(4.6, 0, 3.8, 2.6); ctx.arc(0, 2.6, 3.8, 0, Math.PI); ctx.quadraticCurveTo(-4.6, 0, 0, -6.5); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(0.4, -5.2); ctx.quadraticCurveTo(3.6, 0, 3.2, 2.4); ctx.arc(0.6, 2.4, 2.6, 0, Math.PI * 0.6); ctx.quadraticCurveTo(0.6, -1, 0.4, -5.2); ctx.fill();
  ctx.restore();
}

function init() {
  MANY = farEdge(MANX + 60) - 16; TUY = farEdge(TUX) - 4;
  const cv = C.createCanvas(4, 4), c = cv.getContext('2d'); const lt = T.drop - T0;
  const pt = K.palm(c, Object.assign({ x: PALMX, y: PALMY, t: lt + 0.7 }, PALM));
  const fr = frondAt(lt);
  const tip = G.frondPath(pt.top[0], pt.top[1], fr.ang, fr.len, fr.droop, fr.wid, true, 7).tip;
  DROP.x = tip[0] - 1; DROP.y = tip[1]; DROP.hx = tip[0] - 1; DROP.hy = PY + 18;
}

module.exports = {
  draw, init, camAt, T0,
  events: [{ t: 54.90, k: 'cut' }, { t: 55.30, k: 'sunGone', sfx: 'none', grpStep: true }, { t: 57.80, k: 'dream', sfx: 'water' }, { t: 59.15, k: 'drop', sfx: 'drop' }],
};
