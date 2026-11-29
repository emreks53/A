// S03 — "mütemadiyen gelenlerin gitmesi" (7.10–9.90 sn; s04'e boya geçişi 9.6–10.2)
// Gerçek mana: doğanların ölmesi, nesillerin durmadan yer değiştirmesi (kapıdan girip çıkmak gibi kelimeyi canlandırma yok).
// Altın saatte uzun bir sırtta yan yana erkekler: beşikte bebek, oğlan, genç, baba, bastonlu dede. "mütemadiyen" (7.52) ile
// döngü başlar ve durmaz: kamera ağır ağır sola kayar, sıra sağa akar; herkes olduğu yerde (ayaklar yerde) bir yaş ilerler
// (boy, baş oranı, sakal, saç, duruş, baston), gencin ucunda yeni bir bebek beşiğiyle belirir, en sondaki dede sakin sakin
// silinir. "gelenlerin" (8.30): yeni gelen beşik ve çevresinde açan küçük çiçekler; "gitmesi" (8.94): dedenin solup gidişi.
'use strict';
const { createCanvas } = require('@napi-rs/canvas');
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const Wk = require('./_s02_walk');
const X = require('./_s02_props');
const { rng, clamp, lerp, mix, shade, rgba, TAU, E, seg, deg } = C;

const LIGHT = -0.6;                 // güneş sağda alçakta: ışık sağ üstten (gün batımı)
const X0 = 898, GAP = 160, S0 = 0.285;   // S0: açılışta döngü zaten bu kadar ilerlemiş          // j. kişinin dünya x'i: X0 - GAP*j
const FOOT = 1165;
const groundY = (wx) => FOOT + 9 * Math.sin(wx * 0.0042 + 0.7) + 4 * Math.sin(wx * 0.013 + 2);

// ---------- döngü ilerlemesi S(t): 7.52'de yumuşakça başlar, sonra sabit hızla sürer ----------
const VMAX = 1.0;
const TAB = (() => {
  const dt = 1 / 600, t0 = 6.5, n = Math.ceil((11 - t0) / dt), S = new Float64Array(n + 1);
  for (let i = 0; i < n; i++) { const t = t0 + (i + 0.5) * dt; S[i + 1] = S[i] + VMAX * Wk.sm((t - 7.38) / 0.35) * dt; }
  return { dt, t0, n, S };
})();
function S_at(t) { const u = clamp((t - TAB.t0) / TAB.dt, 0, TAB.n - 1e-9), i = Math.floor(u), k = u - i; return TAB.S[i] + (TAB.S[i + 1] - TAB.S[i]) * k; }

// ---------- yaşa göre görünüm (s: 0 bebek/beşik, 1 oğlan, 2 genç, 3 baba, 4 dede) ----------
const KEYS = [
  { s: 0.5, h: 196, hs: 1.9, beard: 0, age: 0, stoop: 0, lean: 1 },     // yürümeye başlayan çocuk (baş ≈ boyun 1/4'ü)
  { s: 1, h: 282, hs: 1.62, beard: 0, age: 0, stoop: 0, lean: 1 },      // oğlan (≈ 1/5)
  { s: 1.6, h: 420, hs: 1.28, beard: 0, age: 0, stoop: 0, lean: 1 },
  { s: 2.2, h: 548, hs: 1.04, beard: 0, age: 0, stoop: 0, lean: 1.5 },  // genç (sakalsız)
  { s: 3, h: 585, hs: 1.0, beard: 1, age: 0.12, stoop: 0.05, lean: 2 },
  { s: 4, h: 554, hs: 1.0, beard: 1, age: 1, stoop: 1, lean: 5 },
];
function look(s) {
  s = clamp(s, KEYS[0].s, 4);
  let i = 0; while (i < KEYS.length - 2 && s > KEYS[i + 1].s) i++;
  const a = KEYS[i], b = KEYS[i + 1], k = E.smooth((s - a.s) / (b.s - a.s));
  const o = {}; for (const key of ['h', 'hs', 'beard', 'age', 'stoop', 'lean']) o[key] = lerp(a[key], b[key], k);
  return o;
}

// ayakta duran poz: iki ayak da yere tam basar (IK), kollar serbest; nefes
function standPose(L, t, j) {
  const r = Wk.evalWalker({
    D: 0, legs: [{ loc: 0.3, fpA: 0.035, fpB: 0.035 }, { loc: 0.3, fpA: -0.05, fpB: -0.05 }],
    age: L.stoop, armAmp: 0, lean: deg(L.lean - 4), ext: lerp(0.992, 0.965, L.stoop),
  });
  const p = r.pose;
  const br = Math.sin(t * 2.2 + j * 1.7);
  p.torso += deg(0.6) * br; p.neck -= deg(0.5) * br;
  p.armN = deg(3) + deg(1.2) * br; p.armF = deg(-3) + deg(1) * br;
  p.elbowN = deg(10 + 14 * L.stoop); p.elbowF = deg(8 + 10 * L.stoop);
  p.mouth = lerp(0.3, 0.1, L.stoop); p.brow = lerp(-0.1, 0.1, L.stoop);
  p.eye = ((t + j * 0.37) % 2.3) < 0.08 ? 0.1 : 1;
  return p;
}

// dede bastonu: ucu yere sabit (dünya px), sap elde
function drawCane(ctx, cn, h) {
  if (!cn || cn.k <= 0) return;
  const tip = [cn.tip[0] * h, cn.tip[1] * h], g = [cn.grip[0] * h, cn.grip[1] * h];
  const top = [g[0] + cn.dir[0] * 0.035 * h, g[1] + cn.dir[1] * 0.035 * h];
  const k = E.outCubic(clamp(cn.k));
  const end = [lerp(top[0], tip[0], k), Math.min(0, lerp(top[1], tip[1], k))];
  M.partShade(ctx, M.capsule(end, top, 0.014 * h, 0.017 * h, 4), '#7A4A2A', '#4E2C18', '#B07A48', LIGHT, 0.4);
  const ang = Math.atan2(cn.dir[1], cn.dir[0]);
  const c = [top[0] + Math.cos(ang + Math.PI / 2) * -0.028 * h, top[1] + Math.sin(ang + Math.PI / 2) * -0.028 * h];
  ctx.strokeStyle = '#6E4226'; ctx.lineWidth = 0.017 * h; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.arc(c[0], c[1], 0.028 * h, ang + Math.PI * 1.5, ang + Math.PI * 2.4); ctx.stroke();
}

// bir kişi (yaş s), kök (x, y) dünya koordinatında
function drawPerson(ctx, s, x, y, t, j) {
  const L = look(s);
  let p = standPose(L, t, j), cane = null;
  const ck = seg(s, 3.42, 3.86);
  if (ck > 0) {
    const tipPx = 0.25 * 554;                                 // baston ucu dünyada sabit
    const hs = Wk.holdStick(p, [tipPx / L.h, 0], 0.43, 'N', E.inOutSine(seg(s, 3.3, 3.62)));
    p = hs.pose; cane = { tip: hs.tip, grip: hs.grip, dir: hs.dir, k: ck };
  }
  // uzun akşam gölgesi (güneş sağda): sola uzanır
  ctx.fillStyle = rgba('#4A2E5A', 0.24);
  ctx.beginPath(); ctx.ellipse(x - L.h * 0.3, y + 3, L.h * 0.42, 7 + L.h * 0.008, 0, 0, TAU); ctx.fill();
  const o = { x, y, h: L.h, age: L.age, beard: L.beard, light: LIGHT, mid: (c, sk, h) => drawCane(c, cane, h) };
  if (L.hs > 1.01) {
    // çocuk: baş oranı büyük (başı ayrı, büyütülmüş olarak çiz)
    M.drawMan(ctx, p, Object.assign({}, o, { parts: ['armF', 'legF', 'legN', 'torso'] }));
    const s1 = M.skeleton(p, L.h), h2 = L.h * L.hs, s2 = M.skeleton(p, h2);
    const dy = -0.05 * L.h * (L.hs - 1);                     // büyük baş biraz yukarıda otursun (boyun görünsün)
    M.drawMan(ctx, p, Object.assign({}, o, { h: h2, x: x + s1.headC[0] - s2.headC[0], y: y + s1.headC[1] - s2.headC[1] + dy, parts: ['head'] }));
    M.drawMan(ctx, p, Object.assign({}, o, { parts: ['armN'] }));
  } else {
    M.drawMan(ctx, p, o);
  }
}

// beşik + kundaktaki bebek (sc: belirme ölçeği)
function drawCradle(ctx, x, y, sc, t, baby = 1) {
  if (sc <= 0.01) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
  ctx.rotate(Math.sin(t * 3.1) * 0.05);
  // gölge
  ctx.fillStyle = rgba('#4A2E5A', 0.24); ctx.beginPath(); ctx.ellipse(-30, 2, 100, 8, 0, 0, TAU); ctx.fill();
  // kızaklar (yay biçimli)
  for (const dx of [-40, 40]) P.curveStroke(ctx, [[dx - 34, -14], [dx - 14, -2], [dx, 0], [dx + 14, -2], [dx + 34, -14]], 9, '#7A4A2E', 811 + dx, { bristles: 1 });
  for (const dx of [-40, 40]) P.toneShape(ctx, P.rectPts(dx - 6, -30, 12, 28), { base: '#8A5532', dark: '#4E2C18', light: '#C08A50', rim: false, seed: 812, shadowW: 0.35, dabs: 0, texture: 0.3, highlights: 0 });
  // gövde (sepet)
  const body = P.smoothPts([[-78, -92], [-70, -40], [-40, -24], [40, -24], [70, -40], [78, -92], [62, -60], [0, -54], [-62, -60]], true, 6);
  P.toneShape(ctx, body, { base: '#C98A4A', dark: '#8A4E2A', light: '#F2C07A', seed: 813, lightAng: LIGHT, shadowW: 0.16, lightW: 0.12, texture: 0.5, dabs: 4, rimW: 3 });
  ctx.save(); ctx.clip(P.pathOf(body)); ctx.strokeStyle = rgba('#7A4022', 0.5); ctx.lineWidth = 2.5;
  for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.moveTo(-80, -44 - i * 11); ctx.quadraticCurveTo(0, -30 - i * 11, 80, -44 - i * 11); ctx.stroke(); }
  ctx.restore();
  // kundak (açık mavi) ve baş (bebek çocuğa dönüşürken beşikten silinir)
  ctx.save(); ctx.globalAlpha *= baby;
  const blanket = P.smoothPts([[-36, -62], [-20, -80], [30, -84], [58, -72], [62, -58], [10, -54], [-30, -54]], true, 6);
  P.toneShape(ctx, blanket, { base: '#9FC7EC', dark: '#6A84C4', light: '#DDEEFF', seed: 814, lightAng: LIGHT, rim: false, shadowW: 0.22, lightW: 0.14, texture: 0.35, dabs: 2 });
  ctx.strokeStyle = rgba('#FFFFFF', 0.7); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(-6, -82); ctx.quadraticCurveTo(2, -66, -4, -55); ctx.stroke();
  P.toneShape(ctx, P.ellipsePts(-48, -70, 17, 16, 20), { base: M.LOOK.skin, dark: M.LOOK.skinDark, light: M.LOOK.skinLight, seed: 815, lightAng: LIGHT, rim: false, shadowW: 0.25, lightW: 0.15, texture: 0.25, dabs: 0, highlights: 0 });
  ctx.fillStyle = '#3A2A24'; ctx.beginPath(); ctx.ellipse(-55, -80, 11, 6, -0.4, 0, TAU); ctx.fill();
  ctx.strokeStyle = M.LOOK.eye; ctx.lineWidth = 2; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.arc(-41, -72, 3.2, 0.2, Math.PI - 0.2); ctx.stroke();       // uyuyan göz
  ctx.restore();
  ctx.restore();
}

// ---------- önbellekli katmanlar ----------
function skyCanvas() {
  return R.cached('s03g:sky', C.W + 120, 1300, (x) => {
    x.fillStyle = P.UNDERPAINT; x.fillRect(0, 0, C.W + 120, 1300);
    P.bandFill(x, null, { x0: 0, y0: 0, x1: C.W + 120, y1: 1300, w: C.W + 120, h: 1300 },
      ['#3E4C9C', '#6A57A8', '#B26AA4', '#EE8E7E', '#FDB878', '#FFE0A2'],
      { seed: 3301, stops: [0, 0.18, 0.4, 0.62, 0.82, 1], wMin: 22, wMax: 42, lMin: 90, lMax: 280, mixJitter: 0.06 });
  });
}
const FARW = 1700, FARX0 = -300;
const farTop = (wx) => 1002 - 70 * Math.pow(Math.max(0, Math.sin(wx * 0.0052 + 0.5)), 1.5) - 26 * Math.sin(wx * 0.017 + 1.3);
function farCanvas() {
  return R.cached('s03g:far', FARW, 420, (x) => {
    const oy = 840, r = rng(3302);
    const top = []; for (let k = 0; k <= 120; k++) { const wx = FARX0 + FARW * k / 120; top.push([wx - FARX0, farTop(wx) - oy]); }
    const poly = top.concat([[FARW, 420], [0, 420]]);
    x.save(); x.clip(P.pathOf(poly)); x.fillStyle = '#9A6AA8'; x.fillRect(0, 0, FARW, 420); x.restore();
    P.bandFill(x, poly, { x0: 0, y0: 0, x1: FARW, y1: 420, w: FARW, h: 420 }, ['#E7A0A6', '#B57AB0', '#8462A2'], { seed: 3303, wMin: 12, wMax: 22, lMin: 60, lMax: 180, stops: [0, 0.25, 1], angle: 0.02 });
    for (let i = 0; i < 40; i++) { const k = r.int(1, 117), p0 = top[k], p1 = top[k + 2]; P.stroke(x, p0[0], p0[1] + 4, p1[0], p1[1] + 4, r.range(5, 8), '#FFC79A', r.int(1, 1e9), { detail: 0.3 }); }
  });
}
const MIDW = 2100, MIDX0 = -500;
const midTop = (wx) => 1094 - 40 * Math.pow(Math.max(0, Math.sin(wx * 0.0046 + 2.1)), 1.4) - 12 * Math.sin(wx * 0.021);
function midCanvas() {
  return R.cached('s03g:mid', MIDW, 380, (x) => {
    const oy = 980, r = rng(3304);
    const top = []; for (let k = 0; k <= 160; k++) { const wx = MIDX0 + MIDW * k / 160; top.push([wx - MIDX0, midTop(wx) - oy]); }
    const poly = top.concat([[MIDW, 380], [0, 380]]);
    x.save(); x.strokeStyle = rgba(P.UNDERPAINT, 0.8); x.lineWidth = 4; x.setLineDash([70, 110, 30, 150]); x.stroke(P.pathOf(top, false)); x.restore();
    x.save(); x.clip(P.pathOf(poly)); x.fillStyle = '#B9874E'; x.fillRect(0, 0, MIDW, 380); x.restore();
    P.bandFill(x, poly, { x0: 0, y0: 0, x1: MIDW, y1: 380, w: MIDW, h: 380 }, ['#F2C46E', '#C99A52', '#8E6A4E'], { seed: 3305, wMin: 13, wMax: 24, lMin: 60, lMax: 190, stops: [0, 0.25, 1], angle: 0.02 });
    for (let wx = MIDX0 + 40; wx < MIDX0 + MIDW; wx += r.range(110, 240)) {
      const gy = midTop(wx) - oy + 4;
      if (r.chance(0.6)) R.cypress(x, wx - MIDX0, gy, r.range(70, 110), Math.round(wx + 900), { base: '#5A6A4A', dark: '#3A3A44', light: '#C9A65A', lightAng: LIGHT });
      else { const list = [P.blobPts(wx - MIDX0, gy - 30, 24, 20, r.int(1, 99), 0.12, 20), P.blobPts(wx - MIDX0 - 14, gy - 20, 15, 12, r.int(1, 99), 0.12, 16)]; x.fillStyle = '#5A3A2A'; x.fillRect(wx - MIDX0 - 2, gy - 12, 4, 14); P.toneUnion(x, list, { base: '#7E8A4A', dark: '#4A4A44', light: '#E2B45E', lightAng: LIGHT, seed: r.int(1, 99), rimW: 2.5, dabs: 3, highlights: 2, texture: 0.3 }); }
    }
  });
}
const GW = 2600, GX0 = -1100, GY0 = 1100;
function groundCanvas() {
  return R.cached('s03g:ground', GW, 820, (x) => {
    x.translate(-GX0, -GY0);
    const r = rng(3306);
    const top = []; for (let k = 0; k <= 260; k++) { const wx = GX0 + GW * k / 260; top.push([wx, groundY(wx) - 4]); }
    const poly = top.concat([[GX0 + GW, GY0 + 820], [GX0, GY0 + 820]]);
    x.save(); x.strokeStyle = rgba(P.UNDERPAINT, 0.85); x.lineWidth = 6; x.setLineDash([120, 50, 40, 90]); x.translate(-1.5, -2); x.stroke(P.pathOf(top, false)); x.restore();
    x.save(); x.clip(P.pathOf(poly)); x.fillStyle = '#7E9E4A'; x.fillRect(GX0, GY0, GW, 820); x.restore();
    P.bandFill(x, poly, { x0: GX0, y0: GY0, x1: GX0 + GW, y1: GY0 + 820, w: GW, h: 820 }, ['#E8C064', '#A9B04E', '#6E9A4C', '#4E7E4E'], { seed: 3307, wMin: 18, wMax: 34, lMin: 80, lMax: 280, stops: [0, 0.12, 0.45, 1] });
    // sırtta ışık (güneş sağda): sırt çizgisi boyunca altın darbeler
    for (let i = 0; i < 120; i++) { const k = r.int(1, 257), p0 = top[k], p1 = top[k + 2]; P.stroke(x, p0[0], p0[1] + 8, p1[0], p1[1] + 8, r.range(8, 13), r.chance(0.5) ? '#FFD98A' : '#F2C46E', r.int(1, 1e9), { detail: 0.4 }); }
    // sırtta kısa otlar
    for (let i = 0; i < 700; i++) { const wx = GX0 + r.range(0, GW), yy = groundY(wx) - 2 + r.range(0, 8), hh = r.range(8, 20), a = -Math.PI / 2 + r.range(-0.5, 0.5); P.stroke(x, wx, yy, wx + Math.cos(a) * hh, yy + Math.sin(a) * hh, r.range(3, 5), r.pick(['#E8C064', '#C9B256', '#9AAE4E', '#FFE08A']), r.int(1, 1e9), { detail: 0, taper1: 0.3 }); }
    // yamaçta çiçek benekleri (sakin, seyrek)
    for (let i = 0; i < 260; i++) { const wx = GX0 + r.range(0, GW), yy = groundY(wx) + 20 + Math.pow(r.next(), 1.2) * 650, d = clamp((yy - 1220) / 700); x.fillStyle = rgba(r.pick(['#FFF2D0', '#FFD06A', '#F59AC0', '#FFFFFF']), 0.85); x.beginPath(); x.ellipse(wx, yy, lerp(2, 6, d) * 1.3, lerp(2, 6, d), 0, 0, TAU); x.fill(); }
  });
}
const FGW = 3200, FGX0 = -1600;
function fgCanvas() {
  return R.cached('s03g:fg', FGW, 300, (x) => {
    x.translate(-FGX0, -1620);
    const r = rng(3308);
    for (let wx = FGX0 + 30; wx < FGX0 + FGW; wx += r.range(130, 260)) {
      const by = 1928 + r.range(-10, 20), s = r.range(150, 240);
      for (let k = 0; k < r.int(9, 14); k++) {
        const bx = wx + r.range(-s * 0.4, s * 0.4), hh = s * r.range(0.45, 1.0), lean = r.range(-0.4, 0.4);
        const line = []; for (let q = 0; q <= 7; q++) { const u = q / 7; line.push([bx + Math.sin(lean) * hh * u * u, by - hh * u]); }
        P.curveStroke(x, line, (u) => s * 0.05 * (1 - u * 0.85), r.pick(['#4E7E4E', '#6E9A4C', '#A9B04E', '#E8C064']), r.int(1, 1e9), { bristles: 1 });
      }
      if (r.chance(0.6)) { const fx = wx + r.range(-s * 0.2, s * 0.2), fy = by - s * r.range(0.6, 0.9); P.curveStroke(x, [[fx, by], [fx + 3, (fy + by) / 2], [fx, fy]], s * 0.022, '#4E6E3E', r.int(1, 1e9), { bristles: 1 }); R.flower(x, fx, fy, s * 0.11, r.int(1, 99), { color: r.pick(['#FBF6FF', '#FFE6C8']), tilt: r.range(-0.3, 0.3) }); }
    }
  });
}
function cloudSprite(k, s, seed) {
  return X.sprite('s03g:cloud' + k, s * 2.6, s * 1.5, s * 1.3, s * 0.95, (x) => R.cloud(x, s * 1.3, s * 0.95, s, seed, { lightAng: -0.7, base: '#FFE4D2', dark: '#C08AA8', light: '#FFF6E8' }));
}

// ---------- küçük vurgular ----------
// yeni gelenin çevresinde çimende açan küçük çiçekler
function birthFlowers(ctx, x, y, k, t) {
  if (k <= 0) return;
  const r = rng(Math.round(x) + 77);
  for (let i = 0; i < 5; i++) {
    const dx = r.range(-120, 120), d0 = r.range(0, 0.4), sz = r.range(9, 14);
    const pk = C.pop(k, d0, 0.45, 2.2);
    if (pk <= 0) continue;
    const fx = x + dx, fy = groundY(fx) + r.range(4, 22);
    P.curveStroke(ctx, [[fx, fy], [fx + 1, fy - 10 * pk], [fx, fy - 20 * pk]], 3, '#5E8A3E', r.int(1, 1e9), { bristles: 0, detail: 0 });
    R.flower(ctx, fx, fy - 20 * pk, sz * pk, r.int(1, 99), { color: r.pick(['#FFFFFF', '#FFE4EE', '#FFF2C8']), tilt: Math.sin(t * 2 + i) * 0.15 });
  }
}
// giden dedenin ardından sağa savrulan birkaç kuru yaprak
function partingLeaves(ctx, x, y, k) {
  if (k <= 0 || k >= 1) return;
  const r = rng(Math.round(x) + 91);
  const S = require('./_s02_seasons');
  for (let i = 0; i < 9; i++) {
    const d0 = r.range(0, 0.35), kk = clamp((k - d0) / 0.65);
    if (kk <= 0 || kk >= 1) continue;
    const px = x + r.range(-50, 50) + kk * r.range(120, 260), py = y - r.range(80, 380) - kk * r.range(20, 120) + Math.sin(kk * 6 + i) * 14;
    const sz = r.range(8, 13) * Math.min(1, (1 - kk) * 4) * Math.min(1, kk * 6);
    if (sz > 0.5) S.leafShape(ctx, px, py, sz, i + kk * 7, r.pick(['#E5822E', '#F2C043', '#D2452E']), Math.sin(kk * 9 + i));
  }
}

let _tmp = null;
function tmpCanvas() { return (_tmp = _tmp || createCanvas(C.W, C.H)); }

module.exports = {
  _dbg: { S_at, look },
  init() { skyCanvas(); farCanvas(); midCanvas(); groundCanvas(); fgCanvas(); },
  draw(ctx, t) {
    const S = S_at(t);
    const pan = GAP * S;                                   // kamera sola kayar → dünya sağa akar
    // vurgu: "gelenlerin"de genç uca, "gitmesi"nde yaşlı uca hafif yaklaşma
    const bL = C.win(t, 7.95, 8.75, 0.35, 0.35), bR = C.win(t, 8.7, 9.6, 0.35, 0.4);
    const [bx, by] = R.breathe(t, 2.5, 33);
    const z = 1.04 + 0.03 * bL + 0.03 * bR;
    R.camera(ctx, { zoom: z, cx: 540 - 22 * bL + 22 * bR + bx, cy: 960 + by });
    // gök ve güneş (sabit)
    ctx.drawImage(skyCanvas(), -60, -40);
    // alçak güneş uzak tepelerin ardına iner (figürlerin başının arkasında değil)
    R.sun(ctx, 690, 958, 84, t * 0.4, { disk: '#FFEFC0', ring: '#FFB347', glow: '#FFD08A', seed: 4 });
    P.glow(ctx, 690, 958, 560, '#FFB070', 0.2);
    const cl = [['a', 120, 3, 230, 300, 6], ['b', 86, 8, 760, 470, 9], ['c', 70, 12, 420, 640, 7]];
    for (const [key, s, seed, x0, y0, v] of cl) X.put(ctx, cloudSprite(key, s, seed), x0 + v * (t - 7) + 0.05 * pan, y0);
    // paralaks katmanlar
    const lay = (f, fn) => { ctx.save(); ctx.translate(f * pan, 0); fn(); ctx.restore(); };
    lay(0.18, () => ctx.drawImage(farCanvas(), FARX0, 840));
    lay(0.45, () => ctx.drawImage(midCanvas(), MIDX0, 980));
    lay(1, () => ctx.drawImage(groundCanvas(), GX0, GY0));
    // nesiller
    lay(1, () => {
      for (let j = 0; j < 10; j++) {
        const s = 4 - j + S + S0, wx = X0 - GAP * j, gy = groundY(wx);
        if (s < -0.2 || s > 4.95) continue;
        // yeni gelen: beşik (kişinin duracağı yerin solunda) belirir s -0.12..0.18; bebek s 0.55..0.85 arasında beşikten
        // silinirken yanında (sağda) küçük çocuk belirir; boş beşik s 0.85..1.1 küçülüp kaybolur. İki çocuk aynı beşiği paylaşmaz.
        const cx = wx - 86, cgy = groundY(cx);
        if (s < 0.99) {
          const sc = 0.92 * C.pop(s, -0.1, 0.3, 2.0) * (1 - E.inBack(clamp((s - 0.8) / 0.18), 1.4));
          drawCradle(ctx, cx, cgy, Math.max(0, sc), t, 1 - E.inOutSine(seg(s, 0.55, 0.85)));
          birthFlowers(ctx, cx, cgy, seg(s, -0.1, 0.5), t);
        }
        if (s >= 0.55) {
          const app = E.inOutSine(seg(s, 0.55, 0.85));          // çocuk beşiğin yanında yavaşça belirir (zıplama yok)
          const pk = lerp(0.9, 1, app);
          const fade = app * (1 - E.inOutSine(seg(s, 4.45, 4.9)));
          if (fade <= 0.002) continue;
          if (fade < 0.999) {
            // belirene/solana kişiyi ayrı tuvale çiz, sonra saydamlıkla bas (uzuv üst üste binmeleri görünmesin)
            const T = tmpCanvas(), tx = T.getContext('2d');
            tx.setTransform(1, 0, 0, 1, 0, 0); tx.clearRect(0, 0, C.W, C.H);
            tx.setTransform(ctx.getTransform());
            tx.translate(wx, gy); tx.scale(pk, pk); tx.translate(-wx, -gy);
            drawPerson(tx, s, wx, gy, t, j);
            const m = ctx.getTransform(); ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = fade; ctx.drawImage(T, 0, 0); ctx.restore(); ctx.setTransform(m);
          } else drawPerson(ctx, s, wx, gy, t, j);
          partingLeaves(ctx, wx, gy, seg(s, 4.42, 5.05));
        }
      }
    });
    // ön otlar
    lay(1.25, () => ctx.drawImage(fgCanvas(), FGX0, 1620));
  },
  sfx: [
    { t: 7.48, type: 'wind', gain: 0.16 },
    { t: 8.26, type: 'chime', gain: 0.18 },
    { t: 8.9, type: 'rustle', gain: 0.18 },
    { t: 9.2, type: 'wind', gain: 0.14 },
  ],
};
