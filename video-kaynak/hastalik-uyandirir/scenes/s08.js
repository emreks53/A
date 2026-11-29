// S08 — "belki zîhayatların sultanı hükmünde iken," (24.30–27.30)
// Mecaz maddileştirilmez (VIDEO-KURALLARI): "sultanı hükmünde" başına taç DEĞİL; insanın canlılar üzerindeki gerçek
// hâkimiyeti, onların ona güvenip uymasıyla gösterilir (çobanca, yumuşak bir otorite; kibir yok).
// Altın gün batımında adam çayırda sakin adımlarla ilerler; koyun peşinden gelir.
// 24.98 "zîhayatların": ceylan sağdan gelip yanına durur, tavşan sekerek ayaklarının dibine gelir, arı ve kelebek çevresinde.
// 25.72 "sultanı": adam durur, avucunu öne uzatır; kuş uçup gelip eline konar.
// 26.14–26.86 "hükmünde iken": canlılar çevresinde durup ona bakar; adam eline konan kuşa şefkatle gülümser; kamera hafifçe yaklaşır.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const L = require('./_s05_lib');
const K = require('./_s06_creatures');
const Wk = require('./_s02_walk');   // ayak izi tabanlı yürüyüş (ayak kaymaz) ve kol IK
const { seg, E, lerp, clamp, rgba, mix, shade, TAU, rng } = C;
const d = C.deg;

const HORIZ = 1060;
const G8 = 1180;
const SUN = { x: 866, y: 1000, R: 100 };
const LA = -0.32;           // ışık sağdan (batan güneş), hafif yukarıdan
const SS = 1.25;
const LAND = 25.74;         // kuşun ele konduğu an ("sultanı" 25.72)

// ---------- önbellekli katmanlar ----------
function skyCv() {
  const w = C.W + 200, h = HORIZ + 100;
  return L.hcache('s08sky', w, h, SS, (x) => {
    x.fillStyle = P.UNDERPAINT; x.fillRect(0, 0, w, h);
    P.bandFill(x, null, { x0: 0, y0: 0, x1: w, y1: h, w, h }, ['#2A2266', '#4A2C82', '#86388A', '#C84E7C', '#EE7E52', '#FFB04C', '#FFDC8A'], { seed: 181, wMin: 22, wMax: 42, lMin: 90, lMax: 290, stops: [0, 0.16, 0.33, 0.5, 0.67, 0.84, 1] });
    // uzun ince gün batımı bulutları (altları sıcak ışıklı)
    const r = rng(182);
    for (let i = 0; i < 7; i++) {
      const y = r.range(380, 900), x0 = r.range(-60, w - 200), len = r.range(220, 460), th = r.range(16, 26);
      const warm = (y - 380) / 520;
      P.stroke(x, x0, y, x0 + len, y + r.range(-4, 4), th, mix('#7A3E86', '#C85A78', warm), r.int(1, 1e9), { detail: 0.6, taper1: 0.5, taper0: 0.8 });
      P.stroke(x, x0 + 20, y + th * 0.45, x0 + len * 0.9, y + th * 0.45 + r.range(-2, 2), th * 0.45, mix('#F07A5A', '#FFC060', warm), r.int(1, 1e9), { detail: 0.4, taper1: 0.4 });
    }
    R.stars(x, w, 300, 14, 183, 0, { maxY: 1 });
    // güneş (ufukta; tepelerin arkasında kalacak)
    const sx = SUN.x + 100, sy = SUN.y + 50;
    P.glow(x, sx, sy, SUN.R * 4.5, '#FF9A4A', 0.45);
    P.glow(x, sx, sy, SUN.R * 2.2, '#FFD27A', 0.5);
    R.sun(x, sx, sy, SUN.R, 0, { glow: '#FFC870', ring: '#FFB43A', disk: '#FFE6A8', seed: 184 });
  });
}
function groundCv() {
  const w = C.W + 200, y0 = HORIZ - 120, h = C.H + 140 - y0;
  return L.hcache('s08ground', w, h, SS, (x) => {
    x.translate(0, -y0);
    // uzak tepeler (mor siluet, güneş tarafında sıcak kenar)
    const far = []; for (let i = 0; i <= 60; i++) { const u = i / 60; far.push([u * w, HORIZ - 40 - 30 * Math.sin(u * 4.6 + 1.2) - 12 * Math.sin(u * 12 + 0.5)]); }
    P.toneShape(x, far.concat([[w, HORIZ + 60], [0, HORIZ + 60]]), { base: '#6A3E7E', dark: '#53306A', light: '#E07A6A', lightAng: -0.3, seed: 185, shadowW: 0.02, lightW: 0.006, dabs: 12, rimW: 4 });
    const r0 = rng(186);
    for (let i = 0; i < 6; i++) { const cx = r0.range(20, w - 20), k = Math.round(cx / w * 60); R.cypress(x, cx, far[k][1] + 16, r0.range(60, 100), r0.int(1, 99), { base: '#4A2E62', dark: '#3A2452', light: '#8A4A6A', lightAng: -0.3 }); }
    const mid = []; for (let i = 0; i <= 60; i++) { const u = i / 60; mid.push([u * w, HORIZ + 10 - 12 * Math.sin(u * 3.1 + 0.4)]); }
    P.toneShape(x, mid.concat([[w, HORIZ + 80], [0, HORIZ + 80]]), { base: '#8E4A6E', dark: '#74405E', light: '#F08A62', lightAng: -0.3, seed: 187, shadowW: 0.02, lightW: 0.008, dabs: 10, rimW: 4 });
    // altın çayır: ufukta parlak, öne doğru koyulaşan erik-kahve (anlam bandı sakin)
    const gt = []; for (let i = 0; i <= 60; i++) { const u = i / 60; gt.push([u * w, HORIZ + 44 + 6 * Math.sin(u * 5 + 1.3)]); }
    const g = gt.concat([[w, C.H + 140], [0, C.H + 140]]);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 6; x.setLineDash([110, 60, 40, 90]); x.stroke(P.pathOf(gt, false)); x.restore();
    x.save(); x.clip(P.pathOf(g)); x.fillStyle = '#B8743E'; x.fillRect(0, HORIZ, w, 1100); x.restore();
    P.bandFill(x, P.pathOf(g), { x0: 0, y0: HORIZ + 30, x1: w, y1: C.H + 140, w, h: C.H + 110 - HORIZ }, ['#F2B45A', '#D8924A', '#A86A44', '#7A4C48', '#5A3A48', '#46304A'], { seed: 188, wMin: 16, wMax: 32, lMin: 80, lMax: 260, stops: [0, 0.1, 0.25, 0.45, 0.7, 1] });
    const r = rng(189);
    for (let i = 0; i < 14; i++) { const k = r.int(2, 56), p0 = gt[k], p1 = gt[k + 2]; P.stroke(x, p0[0], p0[1] + 9, p1[0], p1[1] + 9, r.range(7, 12), '#FFD27A', r.int(1, 1e9), { detail: 0.5 }); }
    for (let i = 0; i < 18; i++) { const gx = r.range(20, w - 20); R.grass(x, gx, r.range(HORIZ + 70, 1170), r.range(18, 30), r.int(1, 999), { c1: '#8A5A3A', c2: '#E8B45A' }); }
    for (let i = 0; i < 9; i++) { const gx = r.range(20, w - 20); R.grass(x, gx, r.range(1600, 1780), r.range(28, 44), r.int(1, 999), { c1: '#3A2840', c2: '#6A4A50' }); }
  });
}

// ---------- adam: yürüyüş → duruş (s02'deki ayak izi yöntemi, düz zemin) ----------
const MAN = { h: 660, S: 0.27, cad: 0.75, xRest: 560, kf: 2, delta: 0.05, tStop: 25.62 };
MAN.D0 = MAN.xRest / MAN.h - 2 * MAN.S * (MAN.kf + 0.8) - MAN.delta / 2;
MAN.ua = MAN.kf + 0.5;
MAN.ub = MAN.ua + 0.6 + MAN.delta / (2 * MAN.S);
function manState(t) {
  const { S, kf, D0, ua, ub, delta } = MAN;
  const u = ub - MAN.cad * Math.max(0, MAN.tStop - t);
  let D;
  if (u <= ua) D = D0 + 2 * S * u;
  else { const v = u - ua; D = D0 + 2 * S * ua + 2 * S * v * (1 - v / (2 * (ub - ua))); }
  const fpFinalF = D0 + 2 * S * (kf + 0.8), fpFinalN = fpFinalF + delta;
  const kN = Math.floor(u); let lN = u - kN, nA, nB;
  if (kN < kf) { nA = D0 + 2 * S * (kN + 0.3); nB = nA + 2 * S; }
  else if (kN === kf) { nA = D0 + 2 * S * (kf + 0.3); nB = fpFinalN; }
  else { nA = fpFinalN; nB = fpFinalN; lN = Math.min(lN, 0.3); }
  const uF = u + 0.5, kF = Math.floor(uF); let lF = uF - kF, fA, fB;
  if (kF <= kf) { fA = D0 + 2 * S * (kF - 0.2); fB = fA + 2 * S; }
  else { fA = fpFinalF; fB = fpFinalF; lF = Math.min(lF, 0.33); }
  const stopK = Wk.sm((u - ua) / (ub - ua));
  const settle = E.inOutSine(seg(t, MAN.tStop - 0.05, MAN.tStop + 0.5));
  const r = Wk.evalWalker({
    D, legs: [{ loc: lN, fpA: nA, fpB: nB }, { loc: lF, fpA: fA, fpB: fB }],
    age: 0, armAmp: d(18) * (1 - stopK), lean: d(1) * (1 - settle) - d(2) * settle,
    legOpts: { lift: 0.045 }, ext: lerp(0.988, 0.996, settle),
  });
  const p = r.pose;
  // yüz: ileriye sakin bakış; durunca avuç öne uzanır (kuş için), kuşa bakar, gülümser
  const raise = E.inOutSine(seg(t, 25.2, 25.62));
  let q = p;
  if (raise > 0) q = Wk.reach(p, [0.29, -0.66 + 0.004 * Math.sin(t * 2)], 'N', raise, d(96));
  q = Object.assign({}, q);
  const br = Math.sin(t * 2.1) * settle;
  q.torso += d(0.5) * br;
  // kuşa bakar: baş ve boyun avucuna doğru eğilir
  const lb = E.inOutSine(seg(t, 25.5, 25.9));
  q.head = d(3) + d(20) * lb; q.neck = (q.neck ?? d(4)) + d(6) * lb;
  q.mouth = 0.15 + 0.45 * E.inOutSine(seg(t, 25.78, 26.1));
  q.brow = -0.05; q.eye = (t > 24.92 && t < 25.0) ? 0.1 : 0.95;
  q.grip = 0.1;
  return { p: q, x: D * MAN.h };
}

// ---------- canlılar ----------
const SHS = 122 * 1.28, GZS = 142 * 1.25, RBS = 64 * 1.3, BDS = 72;
function sheepX(t) { return manState(Math.min(t, 25.9) - 0.2).x - 300; }
function gazelleX(t) { return lerp(1210, 805, E.inOutSine(seg(t, 24.95, 25.95))); }
function rabbitState(t) {
  const u = seg(t, 24.98, 26.05);
  const x = lerp(-80, 668, E.inOutSine(u));
  const hops = 5, hy = u > 0 && u < 1 ? Math.abs(Math.sin(Math.PI * hops * E.inOutSine(u))) * 46 : 0;
  return { x, hy, u };
}

module.exports = {
  draw(ctx, t) {
    const ms = manState(t);
    const push = E.inOutSine(seg(t, 26.0, 27.4));
    const zoom = 1.04 + 0.08 * push;
    const cx = clamp(ms.x + 50, 430, 615) + 0 * push;
    const cy = lerp(898, 916, push);
    const [bx, by] = R.breathe(t, 2.5, 181);
    ctx.save();
    R.camera(ctx, { zoom, cx: cx + bx, cy: cy + by });
    // gök neredeyse sabit (çok uzak), zemin adamla birlikte
    ctx.drawImage(skyCv(), -100 + (cx - 540) * 0.85, -100, C.W + 200, HORIZ + 100);
    const r = rng(195);
    for (let i = 0; i < 7; i++) {
      const fx = (cx - 540) * 0.8 + lerp(-40, 1120, ((t - 24.0) * 0.06 + r.range(0, 0.12))) + i * 16, fy = 300 + r.range(-30, 30) + Math.sin(t * 0.8 + i) * 4;
      const fl = Math.sin(t * 9 + i * 1.7) * 5;
      ctx.strokeStyle = rgba('#3A2050', 0.7); ctx.lineWidth = 2.4; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(fx - 9, fy - fl * 0.6); ctx.quadraticCurveTo(fx - 4, fy - 3, fx, fy); ctx.quadraticCurveTo(fx + 4, fy - 3, fx + 9, fy - fl * 0.6); ctx.stroke();
    }
    const gy0 = HORIZ - 120; ctx.drawImage(groundCv(), -100, gy0, C.W + 200, C.H + 140 - gy0);
    // ceylan (adamın arkasında kalır; sağdan gelip yanında durur, ona bakar)
    const gx = gazelleX(t), gwalk = t < 25.95 ? (1210 - gx) / (GZS * 0.15) : null;
    const lookG = E.inOutSine(seg(t, 25.9, 26.3));
    K.gazelle(ctx, gx, G8 - 8, GZS, { dir: -1, t, look: lookG, la: LA, phase: 2, walk: gwalk, walkAmp: 0.4 });
    // koyun (peşinden gelir)
    const sx = sheepX(t), swalk = t < 25.72 ? sx / (SHS * 0.16) : null;
    K.sheep(ctx, sx, G8 + 4, SHS, { dir: 1, t, look: E.inOutSine(seg(t, 25.95, 26.4)), la: LA, phase: 1, walk: swalk, walkAmp: 0.36, graze: t < 25.72 ? 0.12 : undefined, seed: 17 });
    // adam
    ctx.fillStyle = rgba('#2A1838', 0.35); ctx.beginPath(); ctx.ellipse(ms.x - 40, G8 + 3, 92, 10, 0, 0, TAU); ctx.fill();
    M.drawMan(ctx, ms.p, { x: ms.x, y: G8, h: MAN.h, dir: 1, light: LA });
    const sk = M.skeleton(ms.p, MAN.h);
    const W = (q) => M.toWorld(q, { x: ms.x, y: G8, dir: 1 }, sk, ms.p);
    const a = sk.armN, palm = W([lerp(a.wrist[0], a.tip[0], 0.45), lerp(a.wrist[1], a.tip[1], 0.45) - 0.014 * MAN.h]);
    // tavşan (sekerek gelir, ayaklarının dibine oturur, ona döner)
    const rb = rabbitState(t);
    const turn = seg(t, 26.08, 26.3), rdir = turn < 0.5 ? 1 : -1, rsq = Math.max(0.06, Math.abs(Math.cos(Math.PI * turn)));
    ctx.save(); ctx.translate(rb.x, 0); ctx.scale(rsq, 1); ctx.translate(-rb.x, 0);
    if (rb.u > 0) K.rabbit(ctx, rb.x, G8 + 22 - rb.hy, RBS, { dir: rdir, t, look: E.inOutSine(seg(t, 26.25, 26.6)), la: LA, phase: 3 });
    ctx.restore();
    if (rb.u > 0) { ctx.fillStyle = rgba('#2A1838', 0.25 * (1 - rb.hy / 60)); ctx.beginPath(); ctx.ellipse(rb.x, G8 + 23, 34, 6, 0, 0, TAU); ctx.fill(); }
    // kuş: sağ üstten uçup avucuna konar
    const fk = seg(t, 25.2, LAND);
    if (fk > 0) {
      const ex = lerp(1180, palm[0] + 6, E.inOutSine(fk)), ey = lerp(330, palm[1], E.inOutSine(fk)) - Math.sin(Math.PI * fk) * 60;
      if (fk < 1) L.bird(ctx, ex, ey - BDS * 0.31, BDS, { col: L.BIRD_A, dir: -1, flap: t * TAU * 6, rot: 0.15 * (1 - fk), seed: 70, la: LA });
      else {
        const land = Math.exp(-(t - LAND) * 6) * Math.sin((t - LAND) * 16);
        K.bird(ctx, palm[0] + 6, palm[1] + land * 3, BDS, { t, dir: -1, look: 0.25, la: LA, phase: 4 });
      }
      if (fk >= 1) {
        // avuç kuşun önünde (parmaklar kuşu tutuyor gibi)
        M.drawMan(ctx, ms.p, { x: ms.x, y: G8, h: MAN.h, dir: 1, light: LA, parts: ['armN'] });
      }
    }
    // arı ve kelebek çevresinde
    K.bee(ctx, ms.x - 150 + Math.cos(t * 2.2) * 60, 830 + Math.sin(t * 2.2) * 26, 70, { dir: Math.sin(t * 2.2) < 0 ? 1 : -1, t, look: 0.2, la: LA, phase: 2, drift: 0 });
    K.butterfly(ctx, ms.x + 200 + Math.sin(t * 1.3) * 40, 900 + Math.sin(t * 2.1) * 30, 40, { t, fly: 1, phase: 1.3, rot: Math.sin(t * 2) * 0.25 });
    // gün batımı renk düzeni: hafif sıcak çarpma + güneş tarafında parlama
    ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = rgba('#FFD9B8', 0.55); ctx.fillRect(-300, -200, C.W + 600, C.H + 400); ctx.restore();
    P.glow(ctx, SUN.x + (cx - 540) * 0.85, SUN.y, 700, '#FF9A50', 0.22);
    ctx.restore();
  },
  sfx: [
    { t: 24.4, type: 'step', gain: 0.14 },
    { t: 24.98, type: 'rustle', gain: 0.18 },
    { t: 25.22, type: 'birds', gain: 0.18 },
    { t: 25.74, type: 'rustle', gain: 0.14 },
  ],
};
