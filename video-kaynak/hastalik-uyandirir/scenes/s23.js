// S23 — "kabre gideceğini bil, öyle hazırlan." (93.80–97.60)   [VIDEO-KURALLARI: mecaz maddileşmez]
// Alacakaranlık (s17/s21/s22 ile aynı renkler). Servilerle çevrili sakin bir mezarlığın kenarında çimenlik; YOL YOK —
// "gitmek" yolculuk olarak gösterilmez, adam hiçbir yere yürümez, olduğu yerde durur.
// 93.80 adam mezarlığın kenarında sessizce durur: kitabı göğsüne bastırmış, dürülü seccade uzak elinde.
// 94.18 "kabre gideceğini": bakışı yakındaki sade bir mezara iner, kaşları hafifçe toplanır, düşünceli; kitabı göğsüne biraz
//   daha yaklaştırır (kamera usulca yaklaşır). 95.10 "bil": yavaş, kabullenen bir baş onayı; gözler bir an kapanır, yüz durulur.
// 95.86 "öyle hazırlan": gerçek hazırlık — eğilip seccadeyi elinde enine çevirerek önüne bırakır, seccade çimenin üstünde
//   açılır; dizleri seccadeye inerek topuklarına oturur, kitabını iki eliyle açıp sakin okur (sayfalarda yazı yok).
// Ayaklar yerde sabit (diz çökerken burunlar üstünde döner), el kitabı/seccadeyi gerçekten tutar.
// Yol çantası / fener / şafak ışığı / gökten ışık YOK.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const L = require('./_s21_lib');
const Wk = require('./_s21_walk');
const { seg, E, lerp, clamp, rgba, mix, TAU, rng } = C;
const d = C.deg;

const MAN = { x0: 300, y: 1255, h: 540 };
const H_ = MAN.h;
const T = {
  blink: 93.98,
  look0: 94.1, look1: 94.6,          // bakış mezara iner
  press0: 94.55, press1: 95.05,      // kitabı göğsüne yaklaştırır
  nod: 95.1,                         // baş onayı
  swing0: 95.6, rel: 95.9, land: 96.1,
  unroll0: 96.1, unroll1: 96.52,
  cr0: 95.64, cr1: 96.0,             // çömelme (ayaklar düz)
  kn1: 96.38,                        // dizler yere (burunlar üstünde dönerek)
  sit1: 96.62,                       // topuklara oturuş
  bk0: 96.22, bk1: 96.62,            // kitap okuma konumuna (diz çökerken başlar)
  open0: 96.56, open1: 96.84,        // kitap açılır (konuma varırken başlar; okuma duruşu daha uzun kalır)
  blink2: 97.32,
};
const X0 = -120, X1 = 1340, HZ = 975;
const LIGHT = -2.5;
const VPX = 690;                     // yerdeki derinlik çizgilerinin kaçış noktası (seccade ile aynı)

// ---------- gök ----------
function skyCv() {
  const y0 = -160, y1 = HZ + 40;
  const cols = ['#1A1C50', '#2A2D6E', '#423F86', '#665496', '#8E6A9E', '#B9849E', '#D9A2A4'];
  const stops = [0, 0.22, 0.42, 0.6, 0.76, 0.89, 1];
  return L.hcache('s23sky', X0, y0, X1 - X0, y1 - y0, 1.1, (x) => {
    const g = x.createLinearGradient(0, y0, 0, y1); cols.forEach((c, i) => g.addColorStop(stops[i], c));
    x.fillStyle = g; x.fillRect(X0, y0, X1 - X0, y1 - y0);
    P.bandFill(x, null, { x0: X0, y0, x1: X1, y1, w: X1 - X0, h: y1 - y0 }, cols, { seed: 2302, stops, wMin: 22, wMax: 40, lMin: 100, lMax: 300, mixJitter: 0.05 });
    const r = rng(2303);
    for (let i = 0; i < 12; i++) {
      const cy = r.range(240, 880), cx = r.range(X0, X1), len = r.range(200, 460), w = r.range(12, 22);
      const k = clamp((cy - 240) / 640);
      P.stroke(x, cx, cy, cx + len, cy + r.range(-5, 5), w, mix('#3A3A7C', '#9A7098', k), r.int(1, 1e9), { detail: 0.6, taper1: 0.55 });
    }
  });
}
const STARS = L.starList(2311, 60, { x0: X0, y0: -160, x1: X1, y1: 430 }, { bias: 1.5, bigP: 0.06 });

// ---------- uzak tepeler ----------
function farCv() {
  const y0 = 820, y1 = 1100;
  return L.hcache('s23far2', X0, y0, X1 - X0, y1 - y0, 1.15, (x) => {
    const hl = (base, amp, fr, ph, cols, seed) => {
      const top = []; for (let i = 0; i <= 90; i++) { const wx = X0 + (X1 - X0) * i / 90; top.push([wx, base - amp * (0.5 + 0.5 * Math.sin(wx * fr + ph)) - (C.noise1(wx / 50, seed) - 0.5) * 12]); }
      const poly = top.concat([[X1, y1], [X0, y1]]);
      x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 3.5; x.setLineDash([60, 120, 30, 160]); x.stroke(P.pathOf(top, false)); x.restore();
      x.save(); x.clip(P.pathOf(poly)); x.fillStyle = cols[1]; x.fillRect(X0, y0, X1 - X0, y1 - y0); x.restore();
      P.bandFill(x, P.pathOf(poly), { x0: X0, y0, x1: X1, y1, w: X1 - X0, h: y1 - y0 }, cols, { seed, stops: [0, 0.3, 1], wMin: 14, wMax: 26, lMin: 60, lMax: 200 });
    };
    hl(HZ - 6, 40, 0.007, 1.3, ['#8A76A8', '#76679C', '#685C92'], 2321);
    hl(HZ + 12, 28, 0.011, 0.2, ['#6A6098', '#5C548C', '#504A82'], 2322);
  });
}

// ---------- çayır ----------
const groundTop = (wx) => 1000 + (C.noise1(wx / 60, 9) - 0.5) * 10;
// seccadenin ve adamın ayaklarının kapladığı yer (çimen öbekleri buraya konmaz)
function inMan(gx, gy) { return gx > MAN.x0 - 0.16 * H_ && gx < MAN.x0 + 0.78 * H_ && gy > MAN.y - 0.08 * H_ && gy < MAN.y + 0.1 * H_; }
function groundCv() {
  const y0 = 960, y1 = 2080;
  return L.hcache('s23ground2', X0, y0, X1 - X0, y1 - y0, 1.5, (x) => {
    const top = []; for (let i = 0; i <= 90; i++) { const wx = X0 + (X1 - X0) * i / 90; top.push([wx, groundTop(wx)]); }
    const poly = top.concat([[X1, y1], [X0, y1]]);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 4; x.setLineDash([90, 70, 40, 120]); x.stroke(P.pathOf(top, false)); x.restore();
    x.save(); x.clip(P.pathOf(poly)); x.fillStyle = '#34505C'; x.fillRect(X0, y0, X1 - X0, y1 - y0); x.restore();
    P.bandFill(x, P.pathOf(poly), { x0: X0, y0: 990, x1: X1, y1, w: X1 - X0, h: y1 - 990 }, ['#56688A', '#46607A', '#3A5868', '#2E4A5A', '#243C4E', '#1E3244'], { seed: 2361, stops: [0, 0.08, 0.2, 0.42, 0.7, 1], wMin: 16, wMax: 30, lMin: 70, lMax: 240 });
    const r = rng(2363);
    // derinliğe göre küçülen çimen öbekleri ve çiçekler
    for (let i = 0; i < 70; i++) {
      const gx = r.range(X0, X1), gy = r.range(1030, 1960);
      if (inMan(gx, gy)) continue;
      const persp = 0.25 + 0.75 * clamp((gy - HZ) / 420);
      R.grass(x, gx, gy, 42 * persp, r.int(1, 999), { c1: '#24404E', c2: '#5A7C7A' });
    }
    for (let i = 0; i < 26; i++) {
      const gx = r.range(X0, X1), gy = r.range(1060, 1820);
      if (inMan(gx, gy)) continue;
      const persp = 0.3 + 0.7 * clamp((gy - HZ) / 420);
      R.flower(x, gx, gy, 12 * persp, r.int(1, 99), { color: r.pick(['#D8CFF0', '#C9B6E8', '#F2E8F6']), dark: '#7E72AA', inner: '#C87AB0' });
    }
    // ön plan: iri leylak çiçekleri ve uzun otlar (derinlik için; anlam bandının altında)
    for (let i = 0; i < 16; i++) {
      const gx = r.range(X0 + 40, X1 - 40), gy = r.range(1615, 1850);
      R.grass(x, gx + r.range(-30, 30), gy + 6, r.range(60, 86), r.int(1, 999), { c1: '#1E3646', c2: '#4E6E70', n: 6 });
      if (r.chance(0.6)) R.flower(x, gx, gy - r.range(30, 60), r.range(20, 28), r.int(1, 99), { color: r.pick(['#C9B6E8', '#B8A6DA', '#D8CFF0']), dark: '#6E62A0', inner: '#B86AA4' });
    }
    // birkaç taş (ön planda, adamdan uzak)
    for (const [sx, sy, sw] of [[90, 1395, 70], [1010, 1330, 56], [1150, 1560, 84], [40, 1720, 96]]) {
      const pts = P.smoothPts([[sx - sw * 0.5, sy + 6], [sx - sw * 0.42, sy - sw * 0.3], [sx - sw * 0.05, sy - sw * 0.46], [sx + sw * 0.35, sy - sw * 0.36], [sx + sw * 0.5, sy - sw * 0.05], [sx + sw * 0.5, sy + 6]], true, 6);
      P.toneShape(x, pts, { base: '#6A6E92', dark: '#3E4268', light: '#9A98BA', lightAng: LIGHT, seed: sx + 2370, shadowW: 0.22, lightW: 0.12, dabs: 4 });
    }
  });
}

// ---------- mezarlık: alçak duvar, serviler, sade mezar taşları, yakındaki bir mezar ----------
const CYP = { base: '#24524E', dark: '#132E36', light: '#7C8A62', lightAng: LIGHT, wr: 0.19 }; // s17 ile aynı renkler
const STONE = { base: '#D2C4D0', dark: '#76668E' };
const NEAR = { x: 870, y: 1150, s: 186, yN: 1214 };   // yakındaki mezar: baş taşı ve kenar taşlı mezar yeri
// derinlik çizgisi: yerdeki (x, y) noktasından kaçış noktasına doğru y2'ye
const recede = (x, y, y2) => VPX + (x - VPX) * (y2 - HZ) / (y - HZ);
function graveMound(x, cx, by, len, w, seed) {
  // baş taşının önünde, kameraya doğru uzanan alçak toprak/çimen tümseği
  const yN = by + len, xN = recede(cx, by, yN), wN = w * (yN - HZ) / (by - HZ);
  const pts = P.smoothPts([[cx - w * 0.5, by - 2], [cx + w * 0.5, by - 2], [xN + wN * 0.5, yN], [xN, yN + wN * 0.06], [xN - wN * 0.5, yN]], true, 6);
  P.toneShape(x, pts, { base: '#36565A', dark: '#2A444E', light: '#4E6E68', lightAng: LIGHT, rim: false, seed, shadowW: 0.12, lightW: 0.06, dabs: 3, texAng: 0 });
}
function cemCv() {
  const y0 = 380, y1 = 1250;
  return L.hcache('s23cem2', 440, y0, X1 - 440, y1 - y0, 1.5, (x) => {
    const r = rng(2331);
    const WB = 1070, WT = 1024;          // duvar dibi / üstü
    // duvarın ardındaki serviler (biraz puslu)
    const cyp = [[600, 380, 1], [700, 500, 2], [818, 420, 3], [944, 540, 4], [1070, 450, 5], [1186, 520, 6], [1300, 420, 7]];
    for (const [cx, hh, sd] of cyp) R.cypress(x, cx + r.range(-8, 8), WB - 10, hh, 2340 + sd, CYP);
    x.save(); x.globalAlpha = 0.14; x.fillStyle = '#8E6A9E'; x.fillRect(440, y0, X1 - 440, WB - y0); x.restore();
    // alçak taş duvar (s17'deki gibi), sol ucunda bir baş taşı
    P.toneShape(x, P.roundRectPts(548, WT, X1 - 528, WB - WT, 6), { base: '#8E7FA0', dark: '#5A4C78', light: '#C4A2A6', lightAng: LIGHT, seed: 2351, shadowW: 0.22, lightW: 0.12, dabs: 12, strokeAng: 0 });
    x.strokeStyle = rgba('#463A62', 0.55); x.lineWidth = 2;
    for (let i = 0; i < 30; i++) { const sx = 566 + i * 28 + r.range(-5, 5); x.beginPath(); x.moveTo(sx, WT + (i % 2 ? 4 : 23)); x.lineTo(sx + r.range(-2, 2), WT + (i % 2 ? 23 : 44)); x.stroke(); }
    x.beginPath(); x.moveTo(550, WT + 23); x.lineTo(X1, WT + 24); x.stroke();
    P.toneShape(x, P.roundRectPts(542, WT - 8, X1 - 518, 13, 4), { base: '#A694AE', dark: '#5E5080', light: '#D8B4B0', lightAng: LIGHT, seed: 2352, rim: false, shadowW: 0.3, dabs: 6 });
    P.toneShape(x, P.roundRectPts(532, WT - 20, 36, WB - WT + 20, 5), { base: '#9A8AAA', dark: '#5A4C78', light: '#D0AEAE', lightAng: LIGHT, seed: 2353, shadowW: 0.25, lightW: 0.14, dabs: 3 });
    // sade mezar taşları: arka sıra ve orta sıra (önlerinde alçak tümsekler)
    const stone = (sx, by, s, rot, seed) => {
      graveMound(x, sx, by, s * 0.3, s * 0.5, seed + 7);
      x.save(); x.translate(sx, by); x.rotate(rot);
      R.tombstone(x, 0, 0, s, { ...STONE, seed, rim: true });
      x.restore();
      for (let i = 0; i < 4; i++) { const fx = sx + r.range(-s * 0.28, s * 0.28), fy = by + r.range(-1, 3); P.stroke(x, fx, fy, fx + r.range(-4, 4), fy - r.range(6, 14) * s / 100, r.range(2, 3.5), r.pick(['#4E7A5A', '#6A8A5A', '#3A5E4E']), r.int(1, 1e9), { detail: 0, taper1: 0.3 }); }
      if (r.chance(0.6)) { const fx = sx + r.range(-s * 0.2, s * 0.2); x.fillStyle = r.pick(['#F2C6D6', '#F6E2B0', '#E6D6F2']); x.beginPath(); x.arc(fx, by - 4, 3.5 * s / 100, 0, TAU); x.fill(); }
    };
    for (const [sx, s, rot] of [[606, 108, 0.02], [700, 116, -0.03], [796, 106, 0.0], [1016, 118, 0.03], [1116, 110, -0.02], [1222, 116, 0.01], [1316, 108, -0.03]]) stone(sx, 1094, s, rot, 2360 + sx);
    for (const [sx, s, rot] of [[648, 142, -0.02], [1010, 150, 0.02], [1170, 144, -0.03], [1310, 150, 0.02]]) stone(sx, 1128, s, rot, 2370 + sx);
    // yakındaki mezar: kenar taşlarıyla çevrili mezar yeri ve sade baş taşı
    const { x: hx, y: hy, s: hs, yN } = NEAR;
    const w = hs * 0.78, wN = w * (yN - HZ) / (hy - HZ);
    const xN = recede(hx, hy, yN);
    const FL = [hx - w / 2, hy + 2], FR = [hx + w / 2, hy + 2], NR = [xN + wN / 2, yN], NL = [xN - wN / 2, yN];
    P.toneShape(x, [FL, FR, NR, NL], { base: '#3A5852', dark: '#2A4248', light: '#5E7C66', lightAng: LIGHT, rim: false, seed: 2381, shadowW: 0.12, lightW: 0.08, dabs: 4, texAng: 0 });
    for (let i = 0; i < 16; i++) {
      const u = r.range(0.12, 0.88), v = r.range(0.15, 0.9);
      const gx = lerp(lerp(FL[0], FR[0], u), lerp(NL[0], NR[0], u), v), gy = lerp(hy, yN, v);
      P.stroke(x, gx, gy, gx + r.range(-4, 4), gy - r.range(8, 18), r.range(2.5, 4), r.pick(['#4E7A5A', '#6A8A5A', '#3A5E4E']), r.int(1, 1e9), { detail: 0, taper1: 0.3 });
    }
    for (let i = 0; i < 3; i++) { const u = r.range(0.25, 0.75), v = r.range(0.35, 0.8); const gx = lerp(lerp(FL[0], FR[0], u), lerp(NL[0], NR[0], u), v), gy = lerp(hy, yN, v); R.flower(x, gx, gy, 9, 40 + i, { color: r.pick(['#F2E8F6', '#E6D6F2']), dark: '#7E72AA', inner: '#C87AB0' }); }
    // kenar taşları (alçak)
    const curb = (a, b, wA, wB, seed) => {
      const pts = [[a[0], a[1]], [b[0], b[1]], [b[0], b[1] - wB], [a[0], a[1] - wA]];
      P.toneShape(x, pts, { base: '#B4A4B8', dark: '#6A5A88', light: '#E2C4BA', lightAng: LIGHT, rim: false, seed, shadowW: 0.25, lightW: 0.2, dabs: 1, strokeAng: 0 });
    };
    const kH = (y) => 11 * (y - HZ) / (yN - HZ);
    curb(FL, NL, kH(hy), kH(yN), 2383);
    curb(FR, NR, kH(hy), kH(yN), 2384);
    curb(NL, NR, kH(yN), kH(yN), 2382);
    x.fillStyle = rgba('#1E2E40', 0.35); x.beginPath(); x.moveTo(NL[0], NL[1] + 1); x.lineTo(NR[0], NR[1] + 1); x.lineTo(NR[0] - 6, NR[1] + 8); x.lineTo(NL[0] - 8, NL[1] + 8); x.closePath(); x.fill();
    R.tombstone(x, hx, hy + 3, hs, { ...STONE, seed: 2385, rim: true });
    for (let i = 0; i < 5; i++) { const fx = hx + r.range(-hs * 0.2, hs * 0.2); P.stroke(x, fx, hy + 4, fx + r.range(-4, 4), hy - r.range(8, 16), r.range(2.5, 4), r.pick(['#4E7A5A', '#6A8A5A']), r.int(1, 1e9), { detail: 0, taper1: 0.3 }); }
  });
}

// ---------- seccade ----------
// Yerde: boy (u) sağa, en (v) derinliğe (yakın → uzak). Derinlik eğik izdüşümle: uzak kenar yukarı ve biraz sağa.
const RUG = { len: 0.6 * H_, wid: 0.37 * H_, near: 0.058 * H_, far: -0.058 * H_, skew: 0.064 * H_, r0: 0.034 * H_ };
const KNEE_TOE = 0.134;                               // ayakta burun ucu (kök x'e göre, h=1)
RUG.xa = MAN.x0 + (KNEE_TOE + 0.012) * H_;            // seccadenin sol (arka) kenarı: burunların hemen önü
const DPX = RUG.skew / RUG.wid, DPY = (RUG.far - RUG.near) / RUG.wid;   // birim derinliğin ekrandaki izdüşümü
const rq = (u, v) => [RUG.xa + u * RUG.len + RUG.skew * v, MAN.y + lerp(RUG.near, RUG.far, v)];
// serili kısım: 0..uEnd (desen tam seccadeye göre sabit; açıldıkça ortaya çıkar)
function rugFlat(ctx, uEnd, fringeR) {
  if (uEnd < 0.004) return;
  const pts = [rq(0, 0), rq(uEnd, 0), rq(uEnd, 1), rq(0, 1)];
  ctx.fillStyle = rgba('#141E30', 0.3);
  ctx.beginPath(); ctx.moveTo(pts[0][0] + 2, pts[0][1] + 5); ctx.lineTo(pts[1][0] + 4, pts[1][1] + 5); ctx.lineTo(pts[2][0] + 4, pts[2][1] + 3); ctx.lineTo(pts[3][0], pts[3][1] + 3); ctx.closePath(); ctx.fill();
  const full = [rq(0, 0), rq(1, 0), rq(1, 1), rq(0, 1)];
  ctx.save(); ctx.clip(P.pathOf(pts));
  P.toneShape(ctx, full, { base: '#A8303E', dark: '#7A2234', light: '#C84E56', lightAng: -1.4, rim: false, shadowW: 0.08, lightW: 0.1, dabs: 4, texture: 0.45, seed: 2393 });
  const quad = (u0, v0, u1, v1) => [rq(u0, v0), rq(u1, v0), rq(u1, v1), rq(u0, v1)];
  ctx.strokeStyle = rgba('#F2D9A8', 0.9); ctx.lineWidth = 3; ctx.stroke(P.pathOf(quad(0.035, 0.12, 0.965, 0.88)));
  ctx.fillStyle = rgba('#2E4E78', 0.55); ctx.fill(P.pathOf(quad(0.07, 0.25, 0.93, 0.75)));
  ctx.strokeStyle = rgba('#E8B04A', 0.8); ctx.lineWidth = 2; ctx.stroke(P.pathOf(quad(0.07, 0.25, 0.93, 0.75)));
  // mihrap ucu (seccadenin ön/sağ ucunda sivri kemer biçimi) ve baklava motifleri
  ctx.fillStyle = rgba('#F2D9A8', 0.85);
  { const a = rq(0.8, 0.3), b = rq(0.9, 0.5), c = rq(0.8, 0.7); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.lineTo(c[0], c[1]); ctx.closePath(); ctx.fill(); }
  for (let u = 0.15; u < 0.76; u += 0.12) {
    const c = rq(u, 0.5), w = RUG.len * 0.04, hh = (RUG.near - RUG.far) * 0.17;
    ctx.fillStyle = rgba(u > 0.4 && u < 0.52 ? '#F2D9A8' : '#C84E56', 0.9);
    ctx.beginPath(); ctx.moveTo(c[0] - w, c[1]); ctx.lineTo(c[0] + RUG.skew * 0.17, c[1] - hh); ctx.lineTo(c[0] + w, c[1]); ctx.lineTo(c[0] - RUG.skew * 0.17, c[1] + hh); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
  // saçaklar: arka uçta hep, ön uçta seccade tam serilince belirir
  ctx.strokeStyle = rgba('#F2E2C0', 0.9 * E.smooth(clamp(uEnd / 0.06))); ctx.lineWidth = 1.6;
  for (let v = 0.05; v < 1; v += 0.1) { const p0 = rq(0, v); ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p0[0] - 8, p0[1] + 1); ctx.stroke(); }
  if (fringeR > 0.01) {
    ctx.strokeStyle = rgba('#F2E2C0', 0.9 * fringeR);
    for (let v = 0.05; v < 1; v += 0.1) { const p0 = rq(1, v); ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p0[0] + 8 * fringeR, p0[1] + 1); ctx.stroke(); }
  }
}
// dürülü seccade: ekseni yatay düzlemde psi açısıyla dönen silindir (psi=0: boyuna, sağa; psi=90°: enine, derinliğe)
// spin: kendi ekseni etrafındaki dönüş (yuvarlanırken sarmal döner)
function drawRoll(ctx, cx, cy, r, len, psi, spin) {
  if (r < 0.6) return;
  const ca = Math.cos(psi), sa = Math.sin(psi);
  const A = [(ca + DPX * sa) * len / 2, (DPY * sa) * len / 2];              // eksenin yarısı (ekranda)
  const e1 = [0, -1], e2 = [-sa + DPX * ca, DPY * ca];                       // uç dairesinin izdüşüm eksenleri
  const ell = (c, k = 1) => { const o = []; for (let i = 0; i < 28; i++) { const th = (i / 28) * TAU; o.push([c[0] + r * k * (Math.cos(th) * e1[0] + Math.sin(th) * e2[0]), c[1] + r * k * (Math.cos(th) * e1[1] + Math.sin(th) * e2[1])]); } return o; };
  const cP = [cx + A[0], cy + A[1]], cM = [cx - A[0], cy - A[1]];
  const hull = convexHull(ell(cP).concat(ell(cM)));
  P.toneShape(ctx, hull, { base: '#9A2E3C', dark: '#5E1A2C', light: '#C85A5A', lightAng: -1.6, rim: false, shadowW: 0.3, lightW: 0.2, dabs: 2, texture: 0.4, seed: 2391 });
  // görünen yüzdeki krem şeritler (kenar şeridi)
  const toCam = [DPX, -DPY, -1];                                            // kameraya doğru (x, yukarı, derinlik)
  const nf = (th) => Math.cos(th) * 1 * toCam[1] + Math.sin(th) * (-sa * toCam[0] + ca * toCam[2]);
  ctx.strokeStyle = rgba('#F2D9A8', 0.85); ctx.lineWidth = Math.max(1.2, r * 0.18); ctx.lineCap = 'round';
  for (const f of [-0.78, 0.78]) {
    const c = [cx + A[0] * f, cy + A[1] * f]; ctx.beginPath(); let on = false;
    for (let i = 0; i <= 28; i++) { const th = (i / 28) * TAU; if (nf(th) <= 0) { on = false; continue; } const q = [c[0] + r * (Math.cos(th) * e1[0] + Math.sin(th) * e2[0]), c[1] + r * (Math.cos(th) * e1[1] + Math.sin(th) * e2[1])]; if (on) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); on = true; }
    ctx.stroke();
  }
  // görünen uç (kameraya bakan): sarmal
  const capPlus = (ca * toCam[0] + sa * toCam[2]) > 0;
  const cc = capPlus ? cP : cM;
  const cap = ell(cc);
  P.toneShape(ctx, cap, { base: '#B8424E', dark: '#6A2030', light: '#E07070', lightAng: -1.6, rim: false, shadowW: 0.3, dabs: 0, texture: 0.3, seed: 2392 });
  ctx.strokeStyle = rgba('#F2D9A8', 0.7); ctx.lineWidth = Math.max(1, r * 0.08); ctx.beginPath();
  for (let i = 0; i <= 60; i++) { const k = i / 60, th = spin + k * TAU * 2.2, rr = r * (0.15 + 0.75 * k); const q = [cc[0] + rr * (Math.cos(th) * e1[0] + Math.sin(th) * e2[0]), cc[1] + rr * (Math.cos(th) * e1[1] + Math.sin(th) * e2[1])]; if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }
  ctx.stroke();
}
function convexHull(pts) {
  const p = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  return lo.slice(0, -1).concat(up.slice(0, -1));
}

// ---------- kitap (Risale rengi #D68661; sayfalarda yazı yok) ----------
// Kapalıyken ön kapak bize bakar, sırt solda. Açılış sürekli: iki yaprak sırt çizgisi çevresinde döner
// (yaprak açısı th: 0 = sağa yatık, 90° = bize doğru dik, 180° = sola yatık; derinlik yerel yukarıya BK_KZ ile izdüşer).
// Ön kapak sağdan kalkıp bize doğru dikilerek sola geçer; arka yaprak (sayfalar + arka kapak) okuma açısına kalkar,
// dış kenarı (uzak elin tuttuğu yan) yerinde kalır, sırt sağa, ortaya kayar. Sonda eski okuma V'si birebir.
const BK_A = 0.62, BK_EX = Math.cos(BK_A) * 0.62, BK_EY = Math.sin(BK_A) * 0.32;   // okuma V'sinin ölçüleri (w biriminde)
const BK_TF = Math.acos(1.05 * BK_EX);                // okuma açısı (yaprağın düzlemden kalkışı)
const BK_KZ = BK_EY / Math.sin(BK_TF);                // derinliğin yerel yukarıya izdüşüm oranı
function drawBook(ctx, x, y, s, open, rot) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  const w = s * 0.74, h = s, th = s * 0.16;
  const o = clamp(open);
  const thF = (Math.PI - BK_TF) * o, thB = BK_TF * o;  // ön / arka yaprak açısı (ön hep arkanın önünde: thF >= thB)
  const xs = lerp(0.5, 1.05 * BK_EX, o) * w - w * Math.cos(thB);   // sırt: arka yaprağın dış kenarı sabit kalacak biçimde
  const yT = -h * lerp(0.5, 0.52, o);                 // kapak üst kenarı (kapalı ±h/2 → açık V'deki -0.52h)
  const Lc = w, Lp = w / 1.05;                         // kapak / sayfa yaprak boyu
  const at = (a, u, v, kz = 1) => [xs + u * Math.cos(a), v - BK_KZ * kz * u * Math.sin(a)];
  const leafQ = (a, L, v0, v1, kz = 1) => [at(a, 0, v1), at(a, L, v1, kz), at(a, L, v0, kz), at(a, 0, v0)];
  // 1) arka yaprak, arkadan öne: arka kapağın kenarı (en dışta) → sayfa bloğunun yan kenarı (kapalıyken sağ-altta görünen
  //    krem şerit) → üst sayfa. Derinlik kayması (sağ-alt) açıldıkça kapanır; blok önce, kapak kenarı sonra yerine oturur,
  //    böylece arada hep "sayfa | sayfa kenarları | kapak kenarı" sırası görünür. Kapalıyken yalnız blok şeridi görünür.
  const DX = th * 0.6, DY = th * 0.5;
  const kR = 1 - E.smooth(clamp(o / 0.9)), kB = 1 - E.smooth(clamp(o / 0.5));
  const shift = (q, k) => q.map(([px, py]) => [px + DX * k, py + DY * k]);
  const coverB = leafQ(thB, Lc, yT, h / 2), pageB = leafQ(thB, Lp, -h * 0.47, h * 0.45, 0.92 * 1.05);
  if (o > 0) P.flat(ctx, shift(coverB, kR), '#C27450');
  if (kB > 0.002) {
    const blk = pageB.map((q, i) => lerp2(q, coverB[i], kB));
    P.flat(ctx, shift(blk, kB), '#F4E8CC');
    const oB = blk[1], oT = blk[2];
    ctx.strokeStyle = rgba('#C8B48E', 0.8 * Math.min(1, kB * 2)); ctx.lineWidth = 1;
    for (let i = 1; i < 4; i++) { const f = i / 4 * kB; ctx.beginPath(); ctx.moveTo(oT[0] + DX * f, oT[1] + DY * f + 3); ctx.lineTo(oB[0] + DX * f, oB[1] + DY * f); ctx.stroke(); }
  }
  if (o > 0) P.toneShape(ctx, pageB, { base: '#FBF3E2', dark: '#D8C8A8', light: '#FFFAF0', rim: false, shadowW: 0.15, lightW: 0.1, dabs: 0, highlights: 0, texture: 0.25, seed: 2396, lightAng: -1.2 });
  const spine = () => { ctx.strokeStyle = rgba('#B8A07A', 0.8); ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(xs, -h * 0.47); ctx.lineTo(xs, h * 0.45); ctx.stroke(); };
  const cF = Math.cos(thF);
  if (o > 0 && cF > 0) spine();
  // 2) ön yaprak
  if (cF > 0.012) {
    // dış yüz (kapak): kapalı kitabın kapağı, sırt çevresindeki dönüşün afin izdüşümüyle (desen/dokusu birlikte döner)
    ctx.save();
    ctx.transform(cF, -BK_KZ * Math.sin(thF), 0, 1, xs + (w / 2) * cF, -BK_KZ * (w / 2) * Math.sin(thF));
    const cov = P.roundRectPts(-w / 2, -h / 2, w, h, 3);
    P.toneShape(ctx, cov, { base: '#D68661', dark: '#9A5638', light: '#F0AE84', lightAng: -1.6, rim: false, shadowW: 0.14, lightW: 0.12, dabs: 1, texture: 0.35, seed: 2394 });
    ctx.fillStyle = '#A85E3E'; ctx.fillRect(-w / 2, -h / 2, w * 0.14, h);
    ctx.strokeStyle = rgba('#F6D6A0', 0.85); ctx.lineWidth = 1.6; ctx.strokeRect(-w / 2 + w * 0.24, -h / 2 + h * 0.12, w * 0.62, h * 0.76);
    if (o > 0) { ctx.fillStyle = rgba('#4A2618', 0.22 * Math.sin(thF)); ctx.fill(P.pathOf(cov)); }   // ışıktan döndükçe hafif koyulaşır
    ctx.restore();
  } else if (cF < -0.012) {
    // iç yüz: kapağın kenarı + sol sayfa
    P.flat(ctx, leafQ(thF, Lc, yT, h / 2), '#C27450');
    P.toneShape(ctx, leafQ(thF, Lp, -h * 0.47, h * 0.45, 0.92 * 1.05), { base: '#F6EBD2', dark: '#D8C8A8', light: '#FFFAF0', rim: false, shadowW: 0.15, lightW: 0.1, dabs: 0, highlights: 0, texture: 0.25, seed: 2394, lightAng: -1.2 });
  }
  // kapak tam yandan görünürken kalınlığı: ince bir kenar çizgisi (yaprak hiçbir karede kaybolmaz)
  const edgeK = 1 - Math.abs(cF) / 0.22;
  if (o > 0 && edgeK > 0) {
    ctx.strokeStyle = rgba(cF > 0 ? '#9A5638' : '#C27450', 0.9 * edgeK); ctx.lineWidth = 1.6; ctx.lineJoin = 'round';
    ctx.stroke(P.pathOf(leafQ(thF, Lc, cF > 0 ? -h / 2 : yT, h / 2)));
  }
  if (o > 0 && cF <= 0) spine();
  ctx.restore();
}

// ---------- adam ----------
const LT = M.L.thigh, LS = M.L.shin;
const dropAt = (fa) => { let m = -Infinity; for (const [a, b] of Wk.SHOE_UNIT) { const y = Wk.footOff(a, b, fa)[1]; if (y > m) m = y; } return m; };
// ayakta: ayaklar yan yana (yandan bakınca neredeyse üst üste), kitap göğüste, seccade uzak elde
const STAND = M.pose({ torso: d(3), neck: d(4), head: d(2), thighN: d(1), kneeN: d(1), thighF: d(1.3), kneeF: d(1.3), armF: d(6), elbowF: d(18), handF: d(-6), eye: 0.82, brow: 0, mouth: 0, grip: 0.8 });
const S0 = M.skeleton(STAND, 1);
const G = S0.legN.ankle[1] + dropAt(0);                 // ayakta tabanın yerel yüksekliği (zemin)
const FA1 = d(62);                                       // diz çökünce ayak: burun yerde, topuk yukarıda
const TIP0 = Wk.footOff(1, 0.25, 0)[0];
const ankleAt = (a0, fa) => [a0[0] + TIP0 - Wk.footOff(1, 0.25, fa)[0], G - dropAt(fa)];  // burun ucu sabit, ayak döner
const KN = (() => {
  const aN = ankleAt(S0.legN.ankle, FA1), kneeY = G - 0.03;
  const kneeX = aN[0] + Math.sqrt(LS * LS - (kneeY - aN[1]) ** 2);
  const heel = Wk.footOff(-0.38, 0, FA1);
  const hy = aN[1] + heel[1] - 0.05;
  return {
    kneeX, kneeY,
    crouch: [-0.05, -0.4],
    up: [kneeX - 0.03, kneeY - Math.sqrt(LT * LT - 0.03 * 0.03)],
    sit: [kneeX - Math.sqrt(LT * LT - (kneeY - hy) ** 2), hy],
  };
})();
const ANG_UP = Math.atan2(KN.up[0] - KN.kneeX, KN.up[1] - KN.kneeY), ANG_SIT = Math.atan2(KN.sit[0] - KN.kneeX, KN.sit[1] - KN.kneeY);
// diz çökme evreleri: a çömelme, b dizler yere, c topuklara oturuş
function kneelPhase(t) {
  return { a: E.inOutSine(seg(t, T.cr0, T.cr1)), b: E.inOutSine(seg(t, T.cr1, T.kn1)), c: E.inOutSine(seg(t, T.kn1, T.sit1)) };
}
function hipAt(t) {
  const k = kneelPhase(t), h0 = S0.hip;
  if (k.c > 0) { const a = lerp(ANG_UP, ANG_SIT, k.c); return [KN.kneeX + Math.sin(a) * LT, KN.kneeY + Math.cos(a) * LT]; }
  if (k.b > 0) return [lerp(KN.crouch[0], KN.up[0], k.b), lerp(KN.crouch[1], KN.up[1], k.b)];
  return [lerp(h0[0], KN.crouch[0], k.a), lerp(h0[1], KN.crouch[1], k.a)];
}
// gövde çerçevesinde omuza göre bir ofseti yerel noktaya çevir
function fromShoulder(s, p, off) { const a = p.torso - STAND.torso, c = Math.cos(a), si = Math.sin(a); return [s.sh[0] + off[0] * c - off[1] * si, s.sh[1] + off[0] * si + off[1] * c]; }
const CHEST = [0.1, 0.2];                                // kitabı göğsüne bastıran elin (bilek) omuza göre yeri
function manPose(t) {
  let p = Object.assign({}, STAND);
  const br = Math.sin(t * 2.1);
  const k = kneelPhase(t);
  // yüz ve baş: ileri bakış → mezara iner → onay → seccadeye → kitaba
  const look = E.inOutSine(seg(t, T.look0, T.look1));
  const nodK = seg(t, T.nod - 0.04, T.nod + 0.52);
  const nod = nodK < 0.4 ? E.inOutSine(nodK / 0.4) : 1 - 0.6 * E.inOutSine((nodK - 0.4) / 0.6);
  const prep = E.inOutSine(seg(t, T.swing0 - 0.06, T.swing0 + 0.3));
  const read = E.inOutSine(seg(t, T.bk0, T.bk1));
  p.neck = d(4) + d(5) * look + d(4) * nod;
  p.head = d(2) + d(11) * look + d(10) * nod;
  p.head += d(8) * prep * (1 - read);
  p.brow = 0.16 * look * (1 - E.inOutSine(seg(t, T.nod, T.nod + 0.45)));
  p.mouth = 0.12 * E.inOutSine(seg(t, T.nod + 0.15, T.nod + 0.6));
  const shut = Math.max(Math.sin(Math.PI * seg(t, T.nod, T.nod + 0.34)), Math.sin(Math.PI * seg(t, T.blink, T.blink + 0.13)), Math.sin(Math.PI * seg(t, T.blink2, T.blink2 + 0.13)));
  p.eye = lerp(lerp(0.82, 0.72, look), 0.58, read) * (1 - 0.9 * E.smooth(shut));
  // nefes ve kitabı göğse bastırma
  const press = E.inOutSine(seg(t, T.press0, T.press1));
  p.torso = d(3) + d(0.7) * br * (1 - k.a) + d(1.2) * nod;
  // çömelme: gövde öne eğilir; dizler yere inerken doğrulur; okurken hafif öne
  p.torso += d(22) * k.a - d(14) * k.b - d(6) * k.c + d(3) * read + d(0.6) * Math.sin(t * 1.9) * read;
  p.head += d(1.4) * Math.sin(t * 1.3 + 0.6) * E.inOutSine(seg(t, T.open1 - 0.1, T.open1 + 0.3));   // okurken satırları izleyen çok hafif baş hareketi
  p.neck += d(2) * k.a;
  // kalça (kök sabit: ayaklar yerinde)
  if (k.a > 0) {
    const hip = hipAt(t);
    p.px = hip[0]; p.py = -hip[1] - 0.5;
    const fa = FA1 * E.smooth(k.b);
    for (const [leg, th, kn, ft, a0] of [['legN', 'thighN', 'kneeN', 'footN', S0.legN.ankle], ['legF', 'thighF', 'kneeF', 'footF', S0.legF.ankle]]) {
      const an = ankleAt(a0, fa);
      const ik = Wk.legIK(hip, an);
      p[th] = ik.th; p[kn] = ik.kn; p[ft] = fa - ik.sa;
    }
  }
  const s = M.skeleton(p, 1);
  // yakın el: kitabı göğsüne bastırır; okuma evresinde kitabı önüne indirir
  const chest = fromShoulder(s, p, [CHEST[0] - 0.008 * press, CHEST[1] - 0.012 * press]);
  p = Wk.reach(p, chest, 'N', 1, d(150) + (p.torso - STAND.torso));
  // uzak el: seccadeyi yanında taşır → öne savurup bırakır → dizine iner → kitabı tutar
  const sw = E.inOutSine(seg(t, T.swing0, T.rel));
  const after = E.inOutSine(seg(t, T.rel, T.rel + 0.36));
  // savuruş, ayaktaki (STAND) kolun gerçek bilek konumu ve el açısından başlar: dal değişiminde sıçrama olmaz
  const side = s.armF.wrist, sideA = s.armF.handA;
  const toss = fromShoulder(s, p, [0.2, 0.26]);
  const follow = fromShoulder(s, p, [0.17, 0.3]);
  if (sw > 0 && after <= 0) {
    p = Wk.reach(p, lerp2(side, toss, sw), 'F', 1, lerp(sideA, d(70), sw));
  } else if (after > 0) {
    // bıraktıktan sonra el biraz izler, sonra uyluğun üstüne/dizine iner
    const rest = fromShoulder(s, p, [0.13, 0.3]);
    const tgt = after < 0.5 ? [lerp(toss[0], follow[0], after * 2), lerp(toss[1], follow[1], after * 2)] : [lerp(follow[0], rest[0], (after - 0.5) * 2), lerp(follow[1], rest[1], (after - 0.5) * 2)];
    p = Wk.reach(p, tgt, 'F', 1, lerp(d(70), d(40), after));
  }
  // okuma: iki el kitabı önünde tutar
  if (read > 0) {
    const s2 = M.skeleton(p, 1);
    p = Wk.reach(p, lerp2(chest, fromShoulder(s2, p, [0.17, 0.22]), read), 'N', 1, lerp(d(150) + (p.torso - STAND.torso), d(60), read));
    const s3 = M.skeleton(p, 1);
    const cur = s3.armF.wrist, curA = s3.armF.handA;   // o anki bilek ve el açısından (iniş evresiyle örtüşse de sürekli)
    p = Wk.reach(p, lerp2(cur, fromShoulder(s3, p, [0.215, 0.21]), read), 'F', 1, lerp(curA, d(75), read));
  }
  p.grip = 0.8;
  // uzak el: seccadeyi bırakınca açılır (boş el), kitaba varırken yeniden kavrar (yalnız uzak ele uygulanır, bkz. prepManGrip)
  p.gripF = lerp(lerp(0.8, 0.2, E.inOutSine(seg(t, T.rel, T.rel + 0.22))), 0.8, E.inOutSine(seg(t, lerp(T.bk0, T.bk1, 0.55), T.bk1)));
  return p;
}
const lerp2 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
// drawMan iki ele aynı p.grip'i uygular; uzak el (gövde katmanı, 'armF') p.gripF ile, yakın el p.grip ile çizilsin diye
// prepMan süresince drawMan'e parça listesine göre grip veren ince bir sarmalayıcı (dosyalar değişmez, hemen geri alınır)
function prepManGrip(ctx, p, mo, box, opts) {
  const gF = p.gripF ?? p.grip;
  if (Math.abs(gF - p.grip) < 1e-4) return L.prepMan(ctx, p, mo, box, opts);
  const dm = M.drawMan;
  M.drawMan = (c, pp, oo = {}) => dm(c, Object.assign({}, pp, { grip: oo.parts && oo.parts.includes('armF') ? gF : pp.grip }), oo);
  try { return L.prepMan(ctx, p, mo, box, opts); } finally { M.drawMan = dm; }
}
const MO = { y: MAN.y, h: H_, light: -2.2, rimAlpha: 0.7 };
const toW = (p, s, pt) => M.toWorld(pt, Object.assign({ x: MAN.x0 }, MO), s, p);
function gripW(p, s, which, k) { const a = s['arm' + which]; return toW(p, s, [lerp(a.wrist[0], a.tip[0], k), lerp(a.wrist[1], a.tip[1], k)]); }

function bookState(t, p, s) {
  const open = E.inOutSine(seg(t, T.open0, T.open1));
  const gN = gripW(p, s, 'N', 0.35);
  const ok = E.inOutSine(seg(t, T.bk0, T.bk1));
  const chest = { x: gN[0] - 0.012 * H_, y: gN[1] - 0.03 * H_, rot: -0.12 + (p.torso - STAND.torso) * 0.6 };
  if (ok <= 0) return { x: chest.x, y: chest.y, open: 0, rot: chest.rot, s: 0.15 * H_ };
  const gF = gripW(p, s, 'F', 0.5);
  return { x: lerp(chest.x, (gN[0] + gF[0]) / 2 + 4, ok), y: lerp(chest.y, (gN[1] + gF[1]) / 2 - 0.04 * H_, ok), open, rot: lerp(chest.rot, -0.5 + 0.2 * open, ok), s: 0.15 * H_ };
}
// dürülü seccade: elde (boyuna → enine dönerek) → bırakılır, öne düşer → çimende açılır
const ROLL_UC0 = RUG.r0 / RUG.len;
function heldRoll(t) {
  const p = manPose(t), s = M.skeleton(p, H_), g = gripW(p, s, 'F', 0.42);
  const psi = d(90) * E.inOutSine(seg(t, T.swing0 + 0.04, T.rel - 0.02));
  return { x: g[0], y: g[1] + RUG.r0 * 0.55, psi };
}
let _rel = null;
function rollState(t) {
  if (t < T.rel) return { mode: 'hand', ...heldRoll(t), r: RUG.r0, spin: 0 };
  if (!_rel) _rel = heldRoll(T.rel);
  const landC = rq(ROLL_UC0, 0.5);
  const land = { x: landC[0], y: landC[1] - RUG.r0 };
  if (t < T.land) {
    const k = seg(t, T.rel, T.land);
    return { mode: 'fall', x: lerp(_rel.x, land.x, k), y: lerp(_rel.y, land.y, 0.3 * k + 0.7 * k * k), psi: d(90), r: RUG.r0, spin: -1.2 * k };
  }
  const ku = seg(t, T.unroll0, T.unroll1), u = 0.5 * E.outSine(ku) + 0.5 * E.inOutSine(ku);   // yumuşak başlar (iniş hızıyla), yavaşlayarak durur
  const uc = lerp(ROLL_UC0, 1, u);
  const r = RUG.r0 * Math.sqrt(Math.max(0, 1 - u));
  const c = rq(uc, 0.5);
  const bounce = 3 * Math.sin(Math.PI * seg(t, T.land, T.land + 0.12)) * (1 - seg(t, T.land, T.land + 0.12));
  return { mode: 'ground', x: c[0], y: c[1] - r - bounce, psi: d(90), r, spin: -1.2 - (uc - ROLL_UC0) * RUG.len / Math.max(4, RUG.r0 * 0.7), uEnd: Math.max(0, lerp(uc - ROLL_UC0, uc, u)), u };
}

module.exports = {
  init() { skyCv(); farCv(); groundCv(); cemCv(); },
  draw(ctx, t) {
    // ---- kamera: geniş → "kabre" ile adama ve mezara usulca yaklaşır → "hazırlan" ile aşağı, seccadeye ----
    const k1 = E.inOutSine(seg(t, 93.6, 94.2)) * 0.2 + E.inOutSine(seg(t, 94.15, 95.4)) * 0.8;
    const k2 = E.inOutSine(seg(t, 95.55, 97.3));
    const zoom = 1.08 + 0.18 * k1 + 0.19 * k2;
    const cx = lerp(lerp(588, 596, k1), 540, k2), cy = lerp(lerp(1010, 1060, k1), 1120, k2);
    const [bx, by] = R.breathe(t, 3, 23);
    R.camera(ctx, { zoom, cx: cx + bx, cy: cy + by });

    L.putCache(ctx, skyCv());
    L.drawStars(ctx, STARS, t, 0.8);
    L.putCache(ctx, farCv());
    L.putCache(ctx, groundCv());
    L.putCache(ctx, cemCv());

    // ---- seccade, adam, kitap ----
    const p = manPose(t);
    const mo = Object.assign({ x: MAN.x0 }, MO);
    const pm = prepManGrip(ctx, p, mo, { x0: MAN.x0 - 0.6 * H_, y0: MAN.y - 1.15 * H_, x1: MAN.x0 + 0.8 * H_, y1: MAN.y + 16 }, { slot: 's23man', tint: { c: '#1A1C50', a: 0.22, c2: '#FFA050', a2: 0.05 } });
    const rs = rollState(t);
    if (rs.mode === 'ground') {
      rugFlat(ctx, rs.uEnd, E.smooth(seg(rs.u, 0.9, 1)));
      ctx.fillStyle = rgba('#141E30', 0.25 * clamp(rs.r / 6)); ctx.beginPath(); ctx.ellipse(rs.x + RUG.r0 * 0.3, MAN.y + 2, rs.r * 1.6 + 6, RUG.near * 0.7, -0.5, 0, TAU); ctx.fill();
      drawRoll(ctx, rs.x, rs.y, rs.r, RUG.wid, rs.psi, rs.spin);
    }
    // temas gölgeleri
    const kp = kneelPhase(t);
    const stand = 1 - kp.b;
    if (stand > 0.01) for (const G2 of [pm.s.legF, pm.s.legN]) { const an = L.W_(pm, G2.ankle); ctx.fillStyle = rgba('#141E30', 0.3 * stand); ctx.beginPath(); ctx.ellipse(an[0] + 0.04 * H_, MAN.y + 0.014 * H_, 0.08 * H_, 0.013 * H_, 0, 0, TAU); ctx.fill(); }
    if (kp.b > 0.01) { const kx = MAN.x0 + lerp(0.05, 0.2, kp.c) * H_; ctx.fillStyle = rgba('#141E30', 0.28 * kp.b); ctx.beginPath(); ctx.ellipse(kx, MAN.y + 0.012 * H_, 0.22 * H_, 0.02 * H_, 0, 0, TAU); ctx.fill(); }
    // elde ya da düşmekte olan rulo: uzak elin arkasında (el ruloyu kavrar görünür)
    if (rs.mode === 'hand' || rs.mode === 'fall') {
      if (rs.mode === 'fall') { ctx.fillStyle = rgba('#141E30', 0.22 * seg(t, T.rel, T.land)); ctx.beginPath(); ctx.ellipse(rs.x, MAN.y + 2, RUG.r0 * 2.2, RUG.near * 0.6, -0.5, 0, TAU); ctx.fill(); }
      drawRoll(ctx, rs.x, rs.y, rs.r, RUG.wid, rs.psi, rs.spin);
    }
    const bk = bookState(t, p, pm.s);
    L.blitMan(ctx, pm, (c) => drawBook(c, bk.x, bk.y, bk.s, bk.open, bk.rot));
  },
  sfx: [
    { t: 93.95, type: 'wind', gain: 0.16 },
    { t: 95.62, type: 'rustle', gain: 0.14 },
    { t: 96.1, type: 'thud', gain: 0.12 },
    { t: 96.12, type: 'rustle', gain: 0.22 },
    { t: 96.4, type: 'rustle', gain: 0.12 },
    { t: 96.6, type: 'paper', gain: 0.22 },
  ],
};
