// S11 (68.75–74.85) "Firak ise saniyesi bir sene değil, senelerdir. Çünkü firakın meydanı geniştir."
// Gündüz, pusa boğulmuş solgun sıcak çöl. Yolcu yalnız, asasıyla bir sırtın tepesinde durur (sağa, boşluğa bakar).
// Olaylar: 68.75 kesme + kamera yolcunun yakınından (≈2 kat) geri çekilmeye başlar (68.75–71.0) · 70.30 bir kum tülü yolcunun
//          sırtı boyunca kadrajı yatayda geçer (sand) · 71.60 ikinci geri çekilme (71.6–74.0): uçsuz bucaksız sırtlar, yolcu bir nokta (whoosh).
// Dünya: tek kaçış noktalı geri çekilme (V). Kamera yalnız geri çekilir ve hafifçe yana kayar: ufuk ekranda sabit, göğe dönme/kalkma yok.
//   Her kumul sırası kendi derinliğindedir (dw = kalkış kamerasından derinlik; ekranda ölçek k = dRef/(dw+c)). Uzakta seyrek "büyük" sıralar
//   (MAJ, son karenin pikselinde tasarlandı), arada yalnız geçişte görünen ara sıralar (kaldırıldı), yakında elle
//   kurulmuş çapraz yamaçlar: ilk çekilme F1–F3, son kompozisyon A (yazının kumulu) – B (sağdan, gölgede) – D (soldan, ışıkta).
// Mana: "ayrılık" F1'in gölge yüzünde, "ayrılığın" A'nın gölge yüzünde okunur; aradaki geçiş (71.2–73.1) manasızdır.
'use strict';
const C = require('../core');
const F = require('../figure');
const K = require('../kit');
const G = require('./lib_G5');
const Z = require('../zemin');
const { mix, rgba, clamp, lerp, hash } = C;
const TAU = Math.PI * 2;

const T0 = 68.75;
const T = { veil: 70.3, pull2: 71.6, pull2End: 74.7, end: 74.85 };
const V = { x: 470, y: 640 }, HC = 560;
const VY = t => 640 - 66 * C.clamp((t - 68.75) / 6.1);   // çok yavaş aşağı bakış (sahne yukarı kayar; göğe asla)
const L = 1;                       // güneş sağda (pusun içinde soluk)
const C1 = 1.2, C1b = 1.35, C2 = 32.0, CE = 32.4;   // kamera geri çekilme yolu (kalkış: yolcu d=1)

// ---------- kamera ----------
const pullF = t => C.camEase((t - T.pull2) / (T.pull2End - T.pull2));     // 2. çekilmenin ilerlemesi (0..1)
function camAt(t) {
  let c;
  if (t <= 71.0) c = C1 * G.pullEase((t - T0) / (71.0 - T0), 0.05, 2.2);                 // kesmede zaten hareketli, yavaşlayarak
  else if (t <= T.pull2) c = lerp(C1, C1b, (t - 71.0) / (T.pull2 - 71.0));                   // yavaş devam
  else {
    // 2. çekilme LOGARİTMİK uzaklıkta yumuşatılır (algılanan hız düzgün: ~1,1 sn hızlanma, ~2 sn yavaşlama)
    c = Math.exp(lerp(Math.log(1 + C1b), Math.log(1 + CE), pullF(t))) - 1;
  }
  // yana kayma: başta hafif; sonda yakın yamaçlar paralaksla sola kayar (uzak sırtlar yerinde)
  const xc = 26 * Math.sin(Math.min(1, (t - T0) / 6.1) * 1.4) + 190 * Math.max(0, t - 72.6) / 2.25;
  return { c, xc };
}

// ---------- renkler ----------
const SKY = [[0, '#B7C6D1'], [0.3, '#D3D8D9'], [0.55, '#ECE3D6'], [0.72, '#F6E6D1']];
const HZ = '#F3E3CE';
const COLS = { lit: '#EDC093', shade: '#B4826F', rim: '#EFCCA2', face: '#7C534F' };
// uyarlanır pus: geri çekildikçe pus mesafesi de büyür (son karede de yakın koyu → uzak soluk katmanlanma korunur)
function hz(dc, c) { return 0.94 * (1 - Math.exp(-dc / Math.max(2.4, 0.6 * (1 + c)))); }

// ---------- sıralar ----------
// yolcunun arkasındaki sırtlar (kalkışta orta/uzak kumullar) : tasarım d=1 (dünya) birimiyle
const BEHIND = [[1.8, 330, 210, 5], [2.9, 350, 330, 8], [4.8, 380, 520, 9], [8, 420, 760, 12], [14, 520, 1150, 13], [26, 700, 1700, 17], [50, 900, 2400, 21]]
  .map(([dw, off, h, seed]) => ({ kind: 'dunes', dw, dRef: 1, base: x => off + h * 0.05 * Math.sin(x / (h * 2.6) + seed), h, items: G.duneItems(seed, { x0: -24 * dw * 60 - 2000, x1: 24 * dw * 60 + 2000, h, w: 2.7 }) }));
// yolcunun sırtı: X=0'da tepe (yolcu orada durur); sağa doğru ışıklı arka yamaç kama gibi genişler
const ownH = X => 92 * Math.exp(-((X / 520) ** 2)) + 26 * Math.sin(X * 0.0021 + 1.1) - 26 * Math.sin(1.1) * Math.exp(-((X / 300) ** 2)) - 40 * C.ss((Math.abs(X) - 200) / 900);
const R0 = { kind: 'own', dw: 1, off: 330 };
// son karenin büyük sıraları: [dE (son uzaklık), taban ofseti px, boy px, tohum, eğim]
const MAJ = [[30.6, 21, 7, 31, 0], [27.6, 36, 14, 33, -0.004], [23.8, 58, 27, 35, 0.008], [19.6, 90, 45, 36, -0.012], [15.4, 134, 72, 38, 0.016], [11.2, 194, 100, 41, 0.03], [7.4, 262, 118, 52, -0.03], [4.9, 352, 128, 57, 0.02]];
// Sabit yükseklikte 14 kat geri çekilmede yakın sıralar her karede yarım ekran sıçrıyordu (göz takip edemiyor). Bunun yerine her sıra kadrajın altından
// girer ve son karedeki yerine LOGARİTMİK yolla, düzgün hızla küçülerek oturur (uzaktakiler daha önce girer: paralaks korunur). lS: başlangıç ölçeğinin logu.
const majRows = MAJ.map(([dE, o, h, seed, tilt]) => ({ kind: 'dunes', maj: true, lS: Math.log(Math.max((1 + CE) / (1 + C1b), 1400 / Math.max(6, o - 1.3 * h))), dw: dE - CE, dRef: dE, h, o, base: x => o + (x - 470) * tilt + h * 0.12 * Math.sin(x / (h * 3.1) + seed),
  items: G.duneItems(seed, { x0: -260, x1: 1360, h, w: 2.9, gap: 1.35 }).map(d => (Math.abs(d.x - 470) < 90 + d.w * 0.8 ? Object.assign(d, { h: Math.min(d.h, Math.max(1.5, o - 13)) }) : d)) }));
// ---- ilk çekilmenin ön yamaçları (tasarım: c=1.2'nin ekranı; y = V.y'ye göre ofset + 620) ----
const Y0 = 620;
const F1P = Z.spline([[-1500, 1080], [-300, 1040], [60, 962], [300, 896], [560, 858], [860, 822], [1120, 812], [1500, 880], [2400, 960]]);
const F2P = Z.spline([[-1500, 1180], [-420, 1010], [-120, 1060], [60, 1160], [290, 1322], [560, 1452], [860, 1548], [1200, 1620], [2400, 1700]]);
const F3P = Z.spline([[-1500, 2100], [200, 2010], [480, 1890], [760, 1720], [1000, 1572], [1220, 1480], [1500, 1450], [2400, 1560]]);
// ---- son kompozisyonun yakın yamaçları (tasarım: son karenin ekranı, ufuk y=574) ----
const AP = Z.spline([[-900, 1010], [-250, 1030], [60, 1012], [330, 968], [560, 908], [730, 858], [840, 842], [960, 872], [1180, 948], [1800, 1010]]);
const BP = Z.spline([[-900, 1700], [-200, 1690], [120, 1640], [400, 1548], [660, 1432], [900, 1322], [1110, 1252], [1330, 1222], [1700, 1270], [2400, 1330]]);
const DP = Z.spline([[-900, 1500], [-330, 1414], [-60, 1452], [150, 1530], [400, 1668], [680, 1800], [1000, 1910], [1500, 2010], [2200, 2060]]);
const near = (dw, dRef, y0, fn, fade, fin) => ({ kind: 'near', dw, dRef, y0, fn, fade, fin });
// fin: [başlangıç anı, hız, başlangıç ölçeği]: yakın yamaç kadrajın altından yumuşakça yükselir (kritik sönümlü), sonra çekilmeyle birlikte yavaşça oturur
const finK = (fin, t) => { const u = Math.max(0, t - fin[0]) * fin[1]; return Math.exp(Math.log(fin[2]) * ((1 + u) * Math.exp(-u) * 0.9 + 0.1 * (1 - pullF(t)))); };
const TUFT = { col: '#8A7B45', colLit: '#DCC788' }, TUFTD = { col: '#5E4C38', colLit: '#B79A62' };
const tufts = (ctx, P, list, lt, pal, h) => { for (const [x, d, s, sd, n] of list) Z.tuft(ctx, Object.assign({ x, y: P(x) + d, s, t: lt + sd * 0.21, light: L, seed: sd, n: n || 10, h: 64, sway: 1.6, haze: [HZ, h] }, pal)); };
// ilk çekilmenin yamaçları (F1–F3) SAYDAMLAŞMAZ: küçülürken rengi pusa karışır, öne gelen kumulların ardında kalır; ince işleri (dalgacık, ot) küçülerek söner
const farK = (h, near, dc) => lerp(h * near, 0.93, Math.pow(C.ss((dc - 2.7) / 7.5), 0.8));
const det = k => C.ss((k - 0.3) / 0.22), grow = (L0, g) => L0.map(a => [a[0], a[1], a[2] * g, ...a.slice(3)]);
const NEAR = [
  near(0.55, 1.75, Y0, (ctx, e) => {
    Z.face(ctx, { prof: F1P, x0: e.x0, x1: e.x1, bottom: 3200, yTop: 850, yMid: 1060, yBot: 1560, c0: '#80565E', c1: '#6E4748', c2: '#85584E', haze: [HZ, farK(e.h, 0.26, e.dc)], rim: { col: '#E9BE93', w: 6, ph: 2.2 },
      forms: [{ path: (() => { const q = new C.Path2D(); q.moveTo(860, 700); q.bezierCurveTo(800, 930, 620, 1010, 590, 1150); q.bezierCurveTo(560, 1290, 380, 1380, 300, 1620); q.lineTo(4000, 1620); q.lineTo(4000, 700); q.closePath(); return q; })(), col: '#8A5F60', a: 0.24 }] });
    if (e.k > 0.32) Z.slopeRipples(ctx, { prof: F1P, x0: e.v0, x1: e.v1, d0: 50, d1: 620, rows: 9, flat: 0.45, flatY: 930, t: e.lt, speed: -7, col: mix('#5C3B41', HZ, farK(e.h, 0.26, e.dc)), a: 0.24 * det(e.k), thick: 3.6, amp: 5, len: 400, seed: 5, persp: 1.15 });
    if (e.k > 0.32) { tufts(ctx, F1P, grow([[846, 12, 0.95, 3], [1010, 40, 0.8, 5]], det(e.k)), e.lt, TUFT, 0.15); tufts(ctx, F1P, [[390, 330, 1.0, 7], [560, 420, 1.2, 9], [300, 470, 1.3, 11]].slice(0, e.k > 1.35 ? 3 : 0), e.lt, TUFTD, 0.1); }
  }),
  near(0.0, 1.2, Y0, (ctx, e) => {
    Z.hump(ctx, { prof: F2P, peak: -420, x0: e.x0, x1: e.x1, bottom: 3200, light: L, lit: '#EBB888', lit2: '#D99C70', shade: '#A06B58', rs: 150, haze: [HZ, farK(e.h, 0.4, e.dc)], t: e.lt,
      ripples: e.k > 0.32 && { d0: 26, d1: 640, rows: 12, flat: 0.5, flatY: 1470, speed: -10, col: '#B97B56', a: 0.5 * det(e.k), colLit: '#FFE4C0', aLit: 0.5 * det(e.k), thick: 6, amp: 7, len: 360, seed: 9, persp: 1.3, x0: e.v0, x1: e.v1 },
      rim: { col: '#FFE6C6', w: 5, ph: 1.2, x0: e.x0, x1: e.x1 } });
    if (e.k > 0.32) {
      const g = det(e.k);
      tufts(ctx, F2P, grow([[96, 16, 1.2, 3], [215, 170, 1.4, 5], [452, 26, 1.0, 6], [700, 90, 1.25, 8], [420, 250, 1.6, 10, 12], [1010, 40, 1.1, 12]], g), e.lt, TUFT, 0.06);
      Z.pebbles(ctx, { x: 330, y: F2P(330) + 96, s: 1.2 * g, light: L, seed: 4, col: '#D0A080', colSh: '#94664C' });
      K.sandVeil(ctx, { prof: x => F2P(x) + 6, x0: e.v0 - 100, x1: e.v1 + 100, t: e.lt, k: 0.8 * g, wind: -1, n: 30, h: 52, col: '#FFE9CB', a: 0.42, speed: 260, seed: 31, thK: 1.3, lenK: 1.1 });
    }
  }),
  near(-0.45, 0.75, Y0, (ctx, e) => {
    Z.hump(ctx, { prof: F3P, peak: 1500, x0: e.x0, x1: e.x1, bottom: 3200, light: L, lit: '#E3AC7C', shade: '#96634F', shade2: '#7C4F47', rs: 200, haze: [HZ, farK(e.h, 0.4, e.dc)], t: e.lt,
      shRipples: e.k > 0.32 && { d0: 34, d1: 560, rows: 8, flat: 0.4, flatY: 1680, speed: -9, col: '#6A4038', a: 0.42 * det(e.k), thick: 6, amp: 7, len: 380, seed: 23, persp: 1.3, x0: e.v0, x1: e.v1 },
      rim: { col: '#F7D2A4', w: 6, ph: 0.4, x0: e.x0, x1: e.x1 } });
    if (e.k > 0.32) { const g = det(e.k); G.dryBranch(ctx, { x: 915, y: F3P(915) + 54, s: 1.05 * g, h: 52, ang: 0.14, w: 9, seed: 9, depth: 5, t: e.lt, light: L, col: '#4E362F', lit: '#BE916E', shadow: '#3E2422' }); tufts(ctx, F3P, grow([[1040, 30, 1.4, 16, 11], [700, 50, 1.3, 18], [610, 190, 2.1, 20, 13]], g), e.lt, TUFTD, 0.03); }
  }),
  // ---- son kompozisyon ----
  near(3.3 - CE, 3.3, 574, (ctx, e) => {
    Z.hump(ctx, { prof: AP, peak: 840, x0: e.x0, x1: e.x1, bottom: 3000, light: L, lit: '#E6B486', lit2: '#CF9470', gh: 700, shade: '#785055', shade2: '#7A504B', rs: 260, cy: 640, haze: [HZ, e.h * 0.4], t: e.lt,
      ripples: { d0: 20, d1: 480, rows: 9, flat: 0.4, flatY: 960, speed: -8, col: '#B97B5E', a: 0.45, colLit: '#FBE0BC', aLit: 0.4, thick: 4.5, amp: 5, len: 260, seed: 9, persp: 1.25, x0: Math.max(e.v0, 760), x1: e.v1 },
      shRipples: { d0: 50, d1: 560, rows: 8, flat: 0.4, flatY: 980, speed: -6, col: '#5C3B41', a: 0.22, thick: 3.4, amp: 5, len: 420, seed: 5, persp: 1.15, x0: e.v0, x1: 1100 },
      inside: (c2, sP) => { c2.save(); c2.clip(sP); c2.fillStyle = rgba('#6E474E', 0.32); c2.beginPath(); c2.moveTo(330, 900); c2.bezierCurveTo(400, 1060, 210, 1120, 190, 1240); c2.bezierCurveTo(170, 1340, 60, 1400, 0, 1560); c2.lineTo(-900, 1560); c2.lineTo(-900, 900); c2.closePath(); c2.fill(); c2.restore(); },
      rim: { col: '#F3CFA6', w: 5, ph: 2.0, x0: e.x0, x1: e.x1 } });
    tufts(ctx, AP, [[905, 60, 0.8, 41], [985, 130, 0.95, 43], [180, 14, 0.8, 45]], e.lt, TUFT, 0.1);
  }, null, [72.05, 3.5, 4.2]),
  near(2.1 - CE, 2.1, 574, (ctx, e) => {
    Z.hump(ctx, { prof: BP, peak: 1330, x0: e.x0, x1: e.x1, bottom: 3000, light: L, lit: '#E3AE82', shade: '#A9715A', shade2: '#99604E', rs: 160, haze: [HZ, e.h * 0.5], t: e.lt,
      shRipples: { d0: 30, d1: 520, rows: 9, flat: 0.45, flatY: 1470, speed: -9, col: '#7F4C40', a: 0.4, thick: 5.5, amp: 7, len: 360, seed: 23, persp: 1.3, x0: e.v0, x1: e.v1 },
      rim: { col: '#FADBB2', w: 6, ph: 1.8, x0: e.x0, x1: e.x1 } });
    G.dryBranch(ctx, { x: 938, y: BP(938) + 60, s: 1.0, h: 54, ang: -0.12, w: 9, seed: 5, depth: 5, t: e.lt, light: L, col: '#5B4038', lit: '#C69A78', shadow: '#4A2A28' });
    tufts(ctx, BP, [[760, 34, 1.15, 51], [1040, 130, 1.3, 53], [560, 60, 1.2, 57], [840, 190, 1.5, 59, 11]], e.lt, TUFTD, 0.04);
    Z.pebbles(ctx, { x: 668, y: BP(668) + 104, s: 1.15, light: L, seed: 4, col: '#C08C70', colSh: '#7D5142' });
  }, null, [72.3, 3.0, 3.6]),
  near(1.5 - CE, 1.5, 574, (ctx, e) => {
    Z.hump(ctx, { prof: DP, peak: -330, x0: e.x0, x1: e.x1, bottom: 3000, light: L, lit: '#ECBB8E', lit2: '#D79A70', shade: '#A56C55', rs: 140, t: e.lt,
      ripples: { d0: 26, d1: 560, rows: 10, flat: 0.5, flatY: 1760, speed: -10, col: '#B87C58', a: 0.52, colLit: '#FFE8C8', aLit: 0.52, thick: 6.5, amp: 7, len: 380, seed: 29, persp: 1.3, x0: e.v0, x1: e.v1 },
      rim: { col: '#FFEACB', w: 6, ph: 0.8, x0: e.x0, x1: e.x1 } });
    tufts(ctx, DP, [[60, 40, 1.5, 63, 12], [300, 40, 1.25, 65], [250, 250, 1.9, 67, 13], [590, 60, 1.4, 69, 11]], e.lt, TUFT, 0);
    K.sandVeil(ctx, { prof: x => DP(x) + 6, x0: e.v0 - 100, x1: e.v1 + 100, t: e.lt, k: 0.8, wind: -1, n: 30, h: 56, col: '#FFE9CB', a: 0.42, speed: 270, seed: 35, thK: 1.4, lenK: 1.1 });
  }, null, [72.4, 2.8, 3.4]),
  near(1.16 - CE, 1.16, 574, (ctx, e) => {
    for (const [x, y, s, n, sd] of [[-10, 1958, 2.6, 14, 11], [700, 1980, 2.0, 11, 17], [1090, 1950, 3.0, 16, 14]])
      Z.tuft(ctx, { x, y, s, t: e.lt + sd * 0.37, light: L, seed: sd, n, h: 112, spread: 74, col: '#54422F', colLit: '#BE9A5C', sway: 1.8, shadow: false });
  }, null, [72.55, 2.6, 2.2]),
];
const ROWS = [...BEHIND, R0, ...majRows, ...NEAR].sort((a, b) => b.dw - a.dw);

const crestY = (X, cam) => V.y + (R0.off - ownH(X)) / (1 + cam.c);

// ---------- ÇİZİM ----------
function draw(ctx, t, lt) {
  V.y = VY(t);
  const cam = camAt(t);
  const dy = V.y - 640;
  G.skyFill(ctx, SKY, -300 + dy, V.y + 30, V.y + 40);
  C.sunDisc(ctx, 790, 300 + dy, 170, 'rgba(0,0,0,0)', '#FFF6E6', 2.6, 0.32);
  C.sunDisc(ctx, 790, 300 + dy, 40, '#FFFAF0', '#FBEEDA', 3.6, 0.5);
  ctx.save(); ctx.translate(0, dy);
  K.skyLayer(ctx, 'noon', { t: lt, sky: false, drift: 10, cloudCol: '#FBF6EE', clouds: [[40, 246, 300, 16, 0.7], [140, 276, 150, 10, 0.55], [600, 420, 280, 13, 0.55], [700, 446, 130, 8, 0.45], [-80, 520, 260, 10, 0.4]] });
  ctx.restore();
  C.fogBand(ctx, V.y - 70, V.y + 12, HZ, 0.9, -100, 1200);
  ctx.fillStyle = HZ; ctx.fillRect(0, V.y, 1080, 1920 - V.y);
  // her sıra yalnız önündeki (daha yakın, sönmeyen) sıranın vadisine dek boyanır: gereksiz büyük dolgu yok
  let cover = 1960; const vis = [];
  const f2 = pullF(t);
  const view = r => { // [etkin uzaklık (pus için), ölçek] ya da null
    if (r.maj) { if (t < T.pull2) return null; return [Math.exp(lerp(Math.log(0.9), Math.log(r.dRef), f2)), Math.exp(r.lS * (1 - f2))]; }
    if (r.fin) { if (t < r.fin[0]) return null; const k = finK(r.fin, t); return [r.dRef / k, k]; }
    const dc = r.dw + cam.c; if (dc < 0.1) return null;
    if (r.kind === 'near' && t > T.pull2) return [dc, r.dRef / (r.dw + C1b) * Math.pow((1 + C1b) / (1 + cam.c), 1.18)];   // ilk yamaçlar: aynı log hızla (biraz daha çabuk) küçülür
    return [dc, r.dRef / dc];
  };
  for (let i = ROWS.length - 1; i >= 0; i--) {
    const r = ROWS[i], vw = view(r); if (!vw) continue; const dc = vw[0]; r._v = vw;
    r._bot = Math.min(1960, cover + 40); vis.push(r);
    if (r.kind === 'dunes' && (!r.fade || dc < r.fade[0])) { const k = vw[1]; let m = -1e9; for (let x = 0; x <= 1080; x += 90) m = Math.max(m, V.y + (r.base(V.x + (x - V.x + cam.xc / dc) / k) + r.h * 0.35) * k); cover = Math.min(cover, m); }
  }
  for (const r of vis.reverse()) {
    const dc = r._v[0];
    let al = 1; if (r.fade) { al = 1 - C.ss((dc - r.fade[0]) / (r.fade[1] - r.fade[0])); if (al <= 0.01) continue; }
    const s = 1 / dc, h = hz(dc, cam.c);
    if (r.kind === 'own') { ownRidge(ctx, cam, t, lt, s, h); continue; }
    const k = r._v[1], tx = V.x - cam.xc * s;
    const v0 = V.x + (-40 - tx) / k, v1 = V.x + (1120 - tx) / k;     // görünen tasarım aralığı
    if (r.kind === 'dunes') {
      if (V.y + (r.base(V.x) - r.h * 1.4) * k > r._bot) continue;
      const st = Math.max((v1 - v0) / 130, 0.2), far = r.dRef * 0 + dc;
      const lit = mix(COLS.lit, HZ, h), shade = mix(mix(COLS.shade, '#8E615B', clamp((9 - far) / 8) * clamp((cam.c - 3) / 6)), HZ, h * 0.94);
      ctx.save(); ctx.globalAlpha = al; ctx.translate(tx, V.y); ctx.scale(k, k); ctx.translate(-V.x, 0);
      const yb = r.base(V.x), mist = mix(HZ, COLS.lit, clamp(0.5 - h) * 0.7);
      G.duneField(ctx, { base: r.base, items: r.items, x0: v0, x1: v1, step: st, px: 1 / k, bottom: (r._bot - V.y) / k, lit, shade, light: L, mist: { col: mist, a: (0.55 + 0.35 * h) * clamp((dc - 0.6) / 4.5, 0.16, 1), y0: yb - r.h * 0.75, y1: yb + r.h * 0.9 } });
      ctx.restore();
    } else {
      ctx.save(); ctx.globalAlpha = al; ctx.translate(tx, V.y); ctx.scale(k, k); ctx.translate(-V.x, -r.y0);
      r.fn(ctx, { k, lt, h, dc, x0: v0 - 20, x1: v1 + 20, v0, v1, cam }); ctx.restore();
    }
  }
}
// yolcunun sırtı: ışıklı arka yamaç kaması, gölge yüzü, savrulan kum, yolcu, kum tülü olayı
function ownRidge(ctx, cam, t, lt, s, h) {
  const xS = X => V.x + (X - cam.xc) * s, dc = 1 / s, X0 = cam.xc + (-50 - V.x) * dc, X1 = cam.xc + (1130 - V.x) * dc, N = 130;
  const c0 = mix('#8B625F', HZ, Math.min(0.9 + 0.05 * clamp((cam.c - 8) / 12), h * lerp(0.32, 1.12, clamp(cam.c / 5)) + 0.3 * clamp((cam.c - 8) / 12))), pts = [];
  for (let k = 0; k <= N; k++) { const X = lerp(X0, X1, k / N); pts.push([xS(X), crestY(X, cam), X]); }
  const path = up => { const p = new C.Path2D(); p.moveTo(pts[0][0], R0._bot); for (const [x, y, X] of pts) p.lineTo(x, y - up(X)); p.lineTo(pts[N][0], R0._bot); p.closePath(); return p; };
  ctx.fillStyle = mix(COLS.rim, HZ, h * 0.6); ctx.fill(path(X => Math.max(0, 40 * C.ss((X - 30) / 900) + 6 * Math.sin(X * 0.004)) * s));
  const face = path(() => 0), yT = crestY(0, cam);
  const g = ctx.createLinearGradient(0, yT, 0, yT + 640 * s + 60); g.addColorStop(0, mix(c0, '#8A6478', 0.2)); g.addColorStop(0.4, c0); g.addColorStop(1, mix(c0, '#C08B72', 0.35)); ctx.fillStyle = g; ctx.fill(face);
  if (s > 0.12) {
    ctx.save(); ctx.clip(face); ctx.translate(V.x - cam.xc * s, V.y); ctx.scale(s, s);
    // zirveden sağa kıvrılarak inen ikinci sırt (yakın ton): yolcunun ayağından başlar
    ctx.fillStyle = rgba(mix(c0, '#E9C29C', 0.24), 0.5); ctx.beginPath(); ctx.moveTo(60, 200); ctx.bezierCurveTo(110, 330, 300, 380, 340, 500); ctx.bezierCurveTo(380, 640, 560, 720, 640, 960); ctx.lineTo(3000, 960); ctx.lineTo(3000, 200); ctx.closePath(); ctx.fill();
    const pf = X => R0.off - ownH(X);
    Z.slopeRipples(ctx, { prof: pf, x0: X0, x1: Math.min(X1, X0 + 3200), d0: 50, d1: 620, rows: 8, flat: 0.45, flatY: 330, t: lt, speed: -7, col: mix('#5E3B42', HZ, h * 0.5), a: 0.24, thick: 3.6, amp: 5, len: 420, seed: 7, persp: 1.15 });
    ctx.restore();
  }
  // tepe çizgisinde savrulan ince kum (rüzgâr sağdan)
  if (s > 0.1) for (const [X, k] of [[160, 0.8], [-420, 0.5], [700, 0.6]]) for (let j = 0; j < 3; j++) {
    const ph = ((lt * (0.42 + 0.11 * j) + hash(X + j)) % 1), a = 0.5 * k * Math.sin(Math.PI * ph), len = 110 * (0.4 + ph);
    // sırt eğrisine oturur; iki ucu da sıfır kalınlığa iner (küt kenar yok)
    const N = 14, th = 4.6 + j * 1.5, up = j * 1.7, f = i => Math.pow(Math.sin(Math.PI * i / N), 1.3) * (1.25 - 0.5 * i / N);
    ctx.fillStyle = rgba('#FBEBD6', a); ctx.beginPath();
    for (let i = 0; i <= N; i++) { const q = X - len * i / N; ctx.lineTo(xS(q), crestY(q, cam) + (0.6 - (up + th) * f(i)) * s); }
    for (let i = N; i >= 0; i--) { const q = X - len * i / N; ctx.lineTo(xS(q), crestY(q, cam) + (0.6 - up * f(i)) * s); }
    ctx.closePath(); ctx.fill();
  }
  // yolcu (tepede, sağa bakar; asalı; nefes): uzakta da bulunabilen bir nokta kalır (boyu en az ~17 px)
  const fsc = Math.max(1.72 * s, 0.09), hzF = Math.min(0.12, h * 0.55);
  F.standing(ctx, { x: xS(0), y: yT + 2 * s, s: fsc, dir: 1, light: L, staff: true, breathe: lt, headTilt: 0.04, haze: [HZ, hzF] });
  // kum tülü (70.3–71.6): sırt boyunca sağdan sola savrulan perde; yolcunun önünden geçer (yazının üstünde kalır)
  const vk = C.prog(t, T.veil, 1.45);
  if (vk > 0 && vk < 1) {
    const env = Math.sin(Math.PI * Math.min(1, vk * 1.15)) * (vk < 0.75 ? 1 : (1 - vk) / 0.25);
    const prof2 = x => { const X = (x - V.x) / s + cam.xc; return Math.min(1050, crestY(X, cam) + 8 * s); };
    ctx.save(); ctx.beginPath(); ctx.rect(-50, -50, 1180, 1112); ctx.clip();
    K.sandVeil(ctx, { prof: prof2, x0: -300, x1: 1500, t: lt, k: env, wind: -1, n: 60, h: 210 * Math.min(1.6, s * 1.4), col: '#FCEFDD', a: 0.82, speed: 420, seed: 4, lenK: 1.8, thK: 2.4 });
    K.sandVeil(ctx, { prof: x => prof2(x) - 60 * s, x0: -300, x1: 1500, t: lt + 1, k: env * 0.7, wind: -1, n: 34, h: 140 * s, col: '#FFF6EA', a: 0.6, speed: 520, seed: 9, lenK: 2.2, thK: 2 });
    ctx.restore();
  }
}
module.exports = { draw, camAt, events: [{ t: 68.75, k: 'cut' }, { t: 70.3, k: 'veil', sfx: 'sand' }, { t: 71.6, k: 'camera', sfx: 'whoosh' }] };
