// S10 (60.75–68.75) "Bekayı isteyen kalb-i insanî bir sene visalde, yalnız bir saniyecikte ancak zerre gibi bir zevkini alabilir."
// GECE, geniş çöl ufku; sağda birkaç hurma, otlar. Yolcu alçak bir sırtta yandan (sağa bakarak) oturur; göğsünde yumuşak, sıcak
// bir ışık nefesle hafifçe nabız atar (insanın hali; Allah'ı temsil etmez — yukarıdan ışık/hale/simge yok).
// Olaylar: 60.75 kesme · 64.60 alçaktan, yatay bir kayan yıldız hızla geçer (0,7 sn; "bir saniyecik") ·
//          65.60 yolcu avuçlarını açıp kaldırır (cloth) · 66.60 tek ateşböceği kıvılcımı otların arasından avuçlarına süzülür,
//          kısa parlar ve söner (66.6–67.8) ("zerre gibi zevk").
// Katmanlar (p): gök 0 · yıldız 0.02 · bulut 0.05 · uzak sırt 0.1 · tepeler 0.17 · tepeler+uzak hurmalar 0.28 · orta tepeler+hurmalar 0.5 ·
//                ODAK sırtı 1.0 (yolcu; gölgedeki yüzü manayı taşır) · ay ışığı alan sağ yamaç 1.6 · gölgede sol yamaç 2.2 · köşe otları 2.8
// Işık: ay kadrajın dışında sol üstte (light −1): ışık yüzleri solda, gölge sağda. Tek sıcak ışık: göğüs (ve kısa an ateşböceği).
// Kamera: yolcuya yavaş itme (z 1.00→1.40) + sola-aşağı hafif kayma; asla yukarı değil.
// Yolcu gece paletiyle (NPAL: aynı kıyafet, ay ışığında koyulaşmış; sırtı soldan ay ışığı alır) — pus karışımı onu arka planla aynı
//   değere çekip silikleştiriyordu. Göğüs sıcaklığı (figure.js chestWarm) küresiz, kumaşın içten ısınması; ateşböceği sarı-yeşil (ayrı okunur).
'use strict';
const C = require('../core');
const F = require('../figure');
const K = require('../kit');
const G = require('./lib_G5');
const Z = require('../zemin');

const T0 = 60.75, DUR = 8.0;
const T = { star: 64.6, palms: 65.6, fly: 66.6 };
const L = -1;
const NIGHT = {
  sky: [[0, '#0D1530'], [0.3, '#162142'], [0.55, '#23325A'], [0.72, '#34446E'], [0.82, '#46557F']],
  haze: '#44537C', star: '#F2EEDF',
  far: ['#34426C', '#3F4E78'], d1: ['#37456F', '#2D3961'], d2: ['#33406A', '#28335A'], d3: ['#2F3B64', '#232C50'],
  palmFar: '#283357', faceTop: '#262D4C', faceBot: '#2B3456', rim: '#3E4B76', rimDk: '#333F69',
  fg: '#313C66', fgRip: '#1E2645', fgLit: '#5A689A', grass: '#161D33', grassLit: '#4A5986',
  figHaze: '#121933', figK: 0.3,
};
const FIG = { x: 326, s: 2.3 };
// Gece paleti: AYNI yolcu, aynı kıyafet; renkler ay ışığına göre koyulaşıp serinler (pus karışımı figürü arka planla aynı
// değere çekip silikleştiriyordu). Ay ışığı soldan: sırt/omuz ışıklı ton, göğüs önü gölgede → göğüsteki sıcak ışık okunur.
const NPAL = Object.assign({}, F.PAL, {
  robe: '#343A6C', robeLit: '#5265A2', robeDk: '#1C2346',
  inner: '#9EA4B9', innerSh: '#5E6584', sash: '#9C8459', sashSh: '#6B5A3F',
  skin: '#9C7464', skinSh: '#6A4F4E', beard: '#1B1619', turban: '#C3C7D5', turbanSh: '#7E869F', shoe: '#1B1619',
});
const SUM = 300;
// odak sırtı: yolcunun oturduğu kavisli kum sırtı; solda yüksek, sağa doğru belirgin iner (düz masa değil)
const crest = x => 1046 - 30 * Math.exp(-(((x - 120) / 360) ** 2)) + 150 * C.ss((x - 430) / 1000) + 2.5 * Math.sin(x * 0.017 + 0.4);
const silh = x => crest(x) - Math.max(0, 9 * Math.exp(-(((x - 120) / 260) ** 2)) + 4 * Math.sin(x * 0.011 + 0.8) - 1) * (x < 560 ? 1 : C.clamp(1 - (x - 560) / 160));
// ön yamaçlar (yRef 1400): sağdan yükselen, ay ışığına bakan yamaç + soldan yükselen gölgede yamaç (kamera sola kaydıkça girer)
const H1 = Z.spline([[-700, 1720], [-200, 1660], [160, 1585], [470, 1478], [760, 1352], [1020, 1238], [1290, 1160], [1560, 1130], [1900, 1190]]);
const H2 = Z.spline([[-900, 1300], [-420, 1236], [-160, 1290], [80, 1418], [300, 1548], [560, 1676], [900, 1800], [1400, 1930], [1900, 2000]]);
const R1 = C.ridgeFn(776, 46, 11, { freq: 0.0031, waves: 3, bumps: [[90, 200, 30], [700, 260, 22], [1150, 180, 34]] });
const D1 = { base: 842, items: [{ x: -80, w: 250, h: 70, a: 1.5 }, { x: 340, w: 290, h: 84, a: 1.6 }, { x: 830, w: 250, h: 66, a: 1.4 }, { x: 1250, w: 280, h: 80 }] };
const D2 = { base: 906, items: [{ x: 60, w: 230, h: 76, a: 1.6 }, { x: 520, w: 260, h: 92, a: 1.7, rs: 0.45 }, { x: 980, w: 250, h: 84, a: 1.5 }, { x: 1420, w: 260, h: 90 }] };
const D3 = { base: 990, items: [{ x: -90, w: 240, h: 96, a: 1.7 }, { x: 330, w: 220, h: 80, a: 1.6, rs: 0.5 }, { x: 800, w: 280, h: 126, a: 1.8, rs: 0.42 }, { x: 1260, w: 250, h: 104, a: 1.6 }] };

// Kamera: sabit hızlı yavaş itme (her an hareketli) + hafif sola kayma + iniş. Yolcu sol-ortada, önü (sağı) açık.
function camAt(lt) {
  const u = C.clamp(lt / DUR);
  const e = u; // doğrusal: hız sabit, kamera hiç durmaz
  return new C.Cam(C.lerp(690, 424, e), C.lerp(960, 1036, e), C.lerp(1.0, 1.4, e));
}

// figürün avuç/göğüs konumlarını (dünya, p=1) hesapla
function figOpts(t, lt, out) {
  const pk = C.ss(C.prog(t, T.palms, 0.85));
  const o = { x: FIG.x, y: crest(FIG.x) + 2, s: FIG.s, dir: 1, light: L, breathe: lt, pal: NPAL, headTilt: 0.06 + 0.1 * pk, bow: 0.02 + 0.05 * pk, out };
  if (pk > 0) Object.assign(o, G.palmsUp(pk));
  return o;
}
// ateşböceği: 66.6 otların arasında belirir → avuçlara süzülür (67.25) → kısa parlar → söner (67.8)
function fireflyAt(t, hand) {
  const u = t - T.fly; if (u < 0 || u > 1.25) return null;
  const sx = 652, sy = crest(652) - 36;
  const tx = hand.x + 1, ty = hand.y - 9;
  const m = C.ss(C.clamp(u / 0.66));
  // tembel kavis: önce biraz yükselir, sonra avuca iner; küçük yalpalama
  const x = C.lerp(sx, tx, m) + Math.sin(u * 7.3) * 5 * (1 - m);
  const y = C.lerp(sy, ty, m) - Math.sin(Math.PI * m) * 34 + Math.sin(u * 5.1 + 1) * 3 * (1 - m);
  const pop = C.easeBack(C.clamp(u / 0.16));
  const glow = u < 0.66 ? 0.72 + 0.1 * Math.sin(u * 9) : u < 0.95 ? 0.65 + 0.35 * C.ss((u - 0.66) / 0.14) : 1 - C.ss((u - 0.95) / 0.3);
  const bloom = C.ss(C.clamp((u - 0.66) / 0.16)) * (u < 0.95 ? 1 : 1 - C.ss((u - 0.95) / 0.3));
  return { x, y, k: C.clamp(pop) * glow, r: 15 + 14 * bloom, pop, bloom };
}

// birkaç parlak yıldız: küçük yumuşak hale ile, farklı fazlarda yavaşça pırıldar (sert artı/ışın yok)
const GLINTS = [[120, 140, 1.0, 0.3], [930, 90, 0.8, 1.7], [690, 300, 0.7, 2.9], [300, 420, 0.6, 4.1], [1010, 380, 0.75, 5.3], [40, 520, 0.55, 0.9], [540, 60, 0.65, 3.5]];
function starGlints(ctx, lt) {
  for (const [x, y, k, ph] of GLINTS) {
    const tw = 0.7 + 0.3 * Math.sin(lt * 1.3 + ph);
    const g = ctx.createRadialGradient(x, y, 0, x, y, 9 * k);
    g.addColorStop(0, C.rgba('#F6F2E4', 0.55 * tw * k)); g.addColorStop(1, C.rgba('#C9D3F0', 0));
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, 9 * k, 0, 6.283); ctx.fill();
    ctx.fillStyle = C.rgba('#FFFDF4', 0.95 * tw); ctx.beginPath(); ctx.arc(x, y, 1.6 * k + 0.6, 0, 6.283); ctx.fill();
  }
}

// tepe çizgisinde savrulan ince kum: sırt eğrisine oturur, iki ucu da sıfır kalınlığa iner (küt kenar yok)
function crestWisp(ctx, x, len, th, up) {
  const N = 14, f = i => Math.pow(Math.sin(Math.PI * i / N), 1.3) * (1.25 - 0.5 * i / N); ctx.beginPath();
  for (let i = 0; i <= N; i++) { const q = x + len * i / N; ctx.lineTo(q, crest(q) + 0.6 - up * f(i) - th * f(i)); }
  for (let i = N; i >= 0; i--) { const q = x + len * i / N; ctx.lineTo(q, crest(q) + 0.6 - up * f(i)); }
  ctx.closePath(); ctx.fill();
}

function draw(ctx, t, lt) {
  const cam = camAt(lt);
  const N = NIGHT;
  // ---- gök ----
  G.skyFill(ctx, N.sky, -260, 1000, 1200);
  cam.layer(ctx, 0.02, () => {
    // yıldızlar: çok sayıda soluk + az sayıda belirgin; ufka yaklaştıkça pusla söner (tema uzay değil, çöl gecesi)
    C.stars(ctx, 230, 7, -160, -80, 1400, 1100, N.star, 0.26, 1, lt);
    C.stars(ctx, 60, 23, -160, -80, 1400, 900, N.star, 0.55, 1, lt * 1.3);
    C.stars(ctx, 16, 19, -160, -80, 1400, 760, '#FFFFFF', 0.85, 1, lt * 0.7);
    starGlints(ctx, lt);
  });
  // ufuk pusu: ufukta serin, hafif açık şerit (gece göğünün dibi)
  cam.layer(ctx, 0.04, () => C.fogBand(ctx, 560, 800, '#4A5A86', 0.55, -400, 1600));
  cam.layer(ctx, 0.03, () => {
    // kayan yıldız: alçaktan, ufka yakın, sağdan sola hafif inerek (64.6–65.3)
    G.shootingStar(ctx, (t - T.star) / 0.7, 1110, 560, 470, 604, 220);
  });
  cam.layer(ctx, 0.05, () => {
    K.skyLayer(ctx, 'night', { t: lt, sky: false, drift: 4, cloudCol: '#3D4D79', clouds: [[40, 676, 330, 12, 0.75], [170, 702, 150, 8, 0.6], [650, 640, 290, 11, 0.7], [780, 668, 140, 7, 0.55], [300, 452, 260, 10, 0.4], [-60, 300, 220, 8, 0.3], [720, 236, 180, 7, 0.28]] });
  });
  // ---- uzak katmanlar ----
  cam.layer(ctx, 0.1, () => {
    C.fillProfileGrad(ctx, R1, -1600, 2700, 1400, N.far[0], N.far[1], 712, 832);
    K.fog(ctx, { y: 760, h: 110, col: N.haze, a: 0.75, t: lt, speed: 4, dir: -1, n: 5, seed: 2 });
  });
  cam.layer(ctx, 0.17, () => {
    K.dunes(ctx, Object.assign({ lit: N.d1[0], shade: N.d1[1], light: L, bottom: 1500, x0: -1600, x1: 2700 }, D1));
    K.fog(ctx, { y: 806, h: 104, col: N.haze, a: 0.7, t: lt, speed: 6, dir: -1, n: 6, seed: 5 });
  });
  cam.layer(ctx, 0.28, () => {
    K.dunes(ctx, Object.assign({ lit: N.d2[0], shade: N.d2[1], light: L, bottom: 1600, x0: -1600, x1: 2700, t: lt, crest: { a: 0.18, len: 80, col: '#6F7DA8', n: 3, th: 2, rate: 0.4 }, wind: 1 }, D2));
    [[842, 0.2, 1], [872, 0.25, 2], [905, 0.17, 3], [1180, 0.22, 4], [1214, 0.16, 5]].forEach(([x, s, sd]) =>
      K.palm(ctx, { x, y: D2.base - 58 + (x - 842) * 0.02, s, h: 250, t: lt, flat: true, col: N.palmFar, seed: sd, sway: 0.5, lean: 0.06 * (sd % 2 ? 1 : -1) }));
    K.fog(ctx, { y: 864, h: 100, col: N.haze, a: 0.72, t: lt, speed: 8, dir: -1, n: 7, seed: 8 });
  });
  cam.layer(ctx, 0.5, () => {
    K.dunes(ctx, Object.assign({ lit: N.d3[0], shade: N.d3[1], light: L, bottom: 1700, x0: -1600, x1: 2700, t: lt, ripples: { n: 3, a: 0.22, speed: 0.4, amp: 3, col: '#262F55' }, crest: { a: 0.4, len: 130, col: '#7E8CB6', n: 5, th: 2.8, rate: 0.55 }, wind: 1 }, D3));
    // birkaç hurma (sağda, ay ışığı tepe yapraklarında)
    const pal = { leaf: '#22314A', leafSh: '#19243A', leafLit: '#3B5172', trunk: '#353547', trunkSh: '#232331' };
    K.palm(ctx, Object.assign({ x: 868, y: 918, s: 0.52, h: 300, t: lt, light: L, seed: 7, lean: -0.1, sway: 1.6 }, pal));
    K.palm(ctx, Object.assign({ x: 948, y: 930, s: 0.44, h: 280, t: lt + 1.1, light: L, seed: 3, lean: 0.14, sway: 1.6 }, pal));
    K.palm(ctx, Object.assign({ x: 1046, y: 944, s: 0.58, h: 290, t: lt + 0.6, light: L, seed: 9, lean: -0.05, sway: 1.6 }, pal));
    K.grass(ctx, { x: 900, y: 944, s: 0.7, t: lt, light: L, seed: 4, n: 8, h: 40, col: '#1C2640', colLit: '#3E4E74' });
    K.fog(ctx, { y: 944, h: 96, col: N.haze, a: 0.62, t: lt, speed: 16, dir: -1, n: 7, seed: 11, wa: 0.4, len: 420 });
  });

  // yolcunun önündeki boşlukta, sırtın hemen arkasında yatan ay ışıklı kumul (düz pus alanı su gibi okunmasın)
  cam.layer(ctx, 0.74, () => {
    K.dunes(ctx, { base: 1150, items: [{ x: 1030, w: 320, h: 168, a: 1.6, rs: 0.5 }, { x: 1480, w: 260, h: 170, a: 1.6 }], lit: '#3E4B7E', shade: '#262F57', light: L, bottom: 1800, x0: -900, x1: 1900, t: lt, ripples: { n: 4, a: 0.3, speed: 0.4, amp: 3, col: '#2C3763' }, crest: { a: 0.35, len: 120, col: '#7E8CB6', n: 4, th: 2.6, rate: 0.5 }, wind: 1 });
    Z.tuft(ctx, { x: 842, y: 1070, s: 0.7, t: lt, light: L, seed: 12, n: 8, h: 54, col: '#1C2640', colLit: '#4A5B8C' });
  });

  // ---- ODAK SIRTI (p=1) ----
  const out = {};
  const fo = figOpts(t, lt, out);
  cam.layer(ctx, 1.0, () => {
    const x0 = -900, x1 = 2300, bot = 2400;
    const top = new C.Path2D(); top.moveTo(x0, bot); for (let x = x0; x <= x1; x += 5) top.lineTo(x, silh(x)); top.lineTo(x1, bot); top.closePath();
    ctx.fillStyle = N.rim; ctx.fill(top);
    Z.face(ctx, { prof: crest, x0, x1, bottom: bot, yTop: 1010, yMid: 1170, yBot: 1560, c0: '#303966', c1: '#262E53', c2: '#36416F', t: lt, rim: { col: '#5D6CA0', w: 4, ph: 0.6 },
      forms: [ // zirveden kıvrılarak sağa inen ikinci sırt (iki yakın ton)
        { path: (() => { const q = new C.Path2D(); q.moveTo(470, 1000); q.bezierCurveTo(540, 1100, 730, 1140, 790, 1250); q.bezierCurveTo(850, 1370, 1010, 1430, 1100, 1640); q.lineTo(2300, 1640); q.lineTo(2300, 1000); q.closePath(); return q; })(), col: '#3A467A', a: 0.34 }],
      ripples: { x0: -300, x1: 1500, d0: 50, d1: 560, rows: 8, flat: 0.4, flatY: 1080, speed: 6, col: '#1B2242', a: 0.26, thick: 3.2, amp: 5, len: 400, seed: 5, persp: 1.15 } });
    // tepe çizgisinde rüzgârla savrulan ince kum (sağa)
    for (const [cx, k] of [[560, 0.7], [140, 0.5]]) {
      for (let j = 0; j < 3; j++) {
        const ph = ((lt * (0.4 + 0.1 * j) + C.hash(cx + j)) % 1); const a = 0.3 * k * Math.sin(Math.PI * ph); const len = 80 * (0.4 + ph);
        ctx.fillStyle = C.rgba('#7E8CB6', a); crestWisp(ctx, cx, len, 4.2 + j * 1.4, j * 1.6);
      }
    }
    // otlar (sağdaki küme ateşböceğinin geldiği yer)
    Z.tuft(ctx, { x: 660, y: crest(660) + 3, s: 1.15, t: lt, light: L, seed: 3, n: 11, h: 58, col: N.grass, colLit: N.grassLit, sway: 1.2 });
    Z.tuft(ctx, { x: 708, y: crest(708) + 3, s: 0.8, t: lt + 0.9, light: L, seed: 8, n: 7, h: 50, col: N.grass, colLit: N.grassLit, sway: 1.2 });
    Z.tuft(ctx, { x: 86, y: crest(86) + 3, s: 1.0, t: lt + 0.4, light: L, seed: 6, n: 9, h: 54, col: N.grass, colLit: N.grassLit, sway: 1.2 });
    K.rock(ctx, { x: 520, y: crest(520) + 4, w: 30, h: 13, light: L, col: '#3E4A72', colSh: '#252D4C', seed: 4 });
    const hk = G.heartPulse(lt);   // göğüs sıcaklığının nefesle nabzı (gövde dışında ışık/hale yok)
    // yolcu; göğüs sıcaklığı figürün içinde, yakın koldan önce ve gövdeye kırpılı (figure.js chestWarm) + ateşböceği avuçta parlarken çok hafif artar
    const boost = t > T.fly ? 0.12 * C.clamp((t - T.fly - 0.66) / 0.14) * (t - T.fly < 0.95 ? 1 : 1 - C.ss((t - T.fly - 0.95) / 0.3)) : 0;
    F.seated(ctx, Object.assign(fo, { heart: 0.86 * hk + boost }));
    const ff = fireflyAt(t, out.handF || { x: 0, y: 0 });
    if (ff) {
      // avuçta parlarken avuç içine düşen sıcak ışık
      if (ff.bloom > 0) G.groundGlow(ctx, ff.x, ff.y + 6, 46, 16, '#FFD88A', 0.42 * ff.bloom);
      G.spark(ctx, ff.x, ff.y, ff.r * FIG.s * ff.pop + 0.01, ff.k);
    }
  });

  // ---- ön yamaçlar: sağdan inen ay ışıklı yamaç, soldan inen gölge yamaç (çapraz; yatay şerit yok) ----
  const yS = 1400;
  Z.haze(ctx, { y: 1500, h: 420, col: '#4A5A90', a: 0.22, t: lt, x0: -100, x1: 1200 });
  const TU = { col: '#141B36', colLit: '#6F82BE' };
  Z.near(ctx, cam, 1.6, 1400, yS, q => {
    const a = q.toW(-40), b = q.toW(1120);
    Z.hump(ctx, { prof: H1, peak: 1560, x0: a, x1: b, light: L, lit: '#5164A0', lit2: '#3B4A80', gh: 640, shade: '#20284A', rs: 260, t: lt,
      ripples: { d0: 26, d1: 640, rows: 12, flat: 0.5, flatY: 1560, speed: 8, col: '#2E3A6C', a: 0.6, colLit: '#7486C0', aLit: 0.36, thick: 5.5, amp: 7, len: 360, seed: 9, persp: 1.3 },
      rim: { col: '#93A4D2', w: 5, ph: 0.6, x0: a - 200, x1: b + 200 } });
    for (const [x, d, s, sd, n] of [[1260, 64, 1.35, 31, 10], [1085, 170, 1.3, 33, 10], [742, 22, 1.25, 35, 10], [600, 190, 1.5, 37, 11], [820, 260, 1.7, 43, 11], [390, 66, 1.2, 39, 9], [120, 40, 1.4, 41, 10], [420, 230, 1.6, 45, 11]])
      Z.tuft(ctx, Object.assign({ x, y: H1(x) + d, s, t: lt + sd * 0.21, light: L, seed: sd, n, h: 64, sway: 1.8 }, TU));
    Z.agave(ctx, { x: 880, y: H1(880) + 30, s: 1.25, t: lt, light: L, seed: 5, col: '#1D2C50', colLit: '#5A78A8' });
    Z.pebbles(ctx, { x: 668, y: H1(668) + 92, s: 1.25, light: L, seed: 4, col: '#6272A4', colSh: '#242C50' });
    Z.pebbles(ctx, { x: 1120, y: H1(1120) + 190, s: 1.1, light: L, seed: 8, n: 3, col: '#6272A4', colSh: '#242C50' });
    // sırttan savrulan ince kum: ay ışığında, sırta yakın ve soluk
    K.sandVeil(ctx, { prof: x => H1(x) + 6, x0: -300, x1: 1500, t: lt, k: 0.8, wind: 1, n: 26, h: 34, col: '#7586BC', a: 0.34, speed: 210, seed: 7, thK: 1.2, lenK: 0.9 });
    K.grains(ctx, { prof: x => H1(x) + 40, x0: -300, x1: 1500, t: lt, n: 40, wind: 1, speed: 110, col: '#93A4D2', a: 0.4, hop: 7, size: 1.2, seed: 3 });
  });
  Z.near(ctx, cam, 2.2, 1400, yS, q => {
    const a = q.toW(-40), b = q.toW(1120);
    Z.hump(ctx, { prof: H2, peak: -420, x0: a, x1: b, light: L, lit: '#3C4A7C', shade: '#232B50', shade2: '#191F3C', rs: 200, t: lt,
      shRipples: { d0: 34, d1: 560, rows: 9, flat: 0.4, flatY: 1640, speed: 8, col: '#141A34', a: 0.5, thick: 6, amp: 7, len: 380, seed: 23, persp: 1.3 },
      rim: { col: '#7F90C4', w: 6, ph: 1.6, x0: a - 200, x1: b + 200 } });
    for (const [x, d, s, sd, n] of [[330, 40, 1.5, 51, 11], [60, 54, 1.6, 53, 12], [610, 60, 1.3, 55, 9]])
      Z.tuft(ctx, { x, y: H2(x) + d, s, t: lt + sd * 0.17, light: L, seed: sd, n, h: 66, col: '#10162C', colLit: '#6072AE', sway: 2 });
    Z.agave(ctx, { x: 182, y: H2(182) + 76, s: 1.7, t: lt, light: L, seed: 2, col: '#182544', colLit: '#4C6A98' });
  });
  Z.near(ctx, cam, 2.8, 1920, 1920, q => {
    for (const [x, y, s, n, sd] of [[-70, 1950, 3.0, 15, 11], [330, 1962, 2.8, 14, 17], [640, 1970, 2.3, 13, 21], [1010, 1974, 2.2, 12, 23], [1450, 1948, 3.3, 17, 14]])
      Z.tuft(ctx, { x, y, s, t: lt + sd * 0.37, light: L, seed: sd, n, h: 112, spread: 74, col: '#0C1022', colLit: '#6376B4', sway: 2.4, shadow: false });
  });
}
module.exports = { draw, camAt, _geo: { crest, H1, H2, P: { crest: 1.0, H1: 1.6, H2: 2.2 } }, events: [{ t: 60.75, k: 'cut' }, { t: 64.6, k: 'star', sfx: 'none' }, { t: 65.6, k: 'palms', sfx: 'cloth' }, { t: 66.6, k: 'firefly', sfx: 'none' }] };
