// S06 — "Hem insan, zîhayatın en mükemmeli en yükseği" (17.30–22.10)
// Alacakaranlıkta kobalt-turkuaz gök altında bir çayır. Mecaz maddileştirilmez (VIDEO-KURALLARI): "en yükseği" bir
// mertebedir; piramit/merdiven/yukarıdan ışık YOK. İnsanın üstünlüğü gerçek davranışla: canlılar ona yönelir, ona güvenir.
// 17.78 "Hem": kamera gökten çayıra eğilir. 18.06 "insan": ortada adam belirir (sade bir açılma).
// 18.76 "zîhayatın": canlılar iki sıra hâlinde içten dışa POP eder, önce kendi işinde, dışa dönük.
// 19.50 "en mükemmeli": canlılar sırayla dönüp adama yönelir, başlarını kaldırıp ona bakar; adam sakin, hafif gülümser.
// 20.88 "en yükseği": adam dimdik durur ve elini nazikçe uzatır; canlılar yanına sokulup ona bakar, kuş omzuna konar,
// kelebek uzattığı parmağın ucuna konar.
'use strict';
const C = require('../engine/core');
const P = require('../engine/paint');
const R = require('../engine/props');
const M = require('../engine/man');
const L = require('./_s05_lib');
const K = require('./_s06_creatures');
const { createCanvas } = require('@napi-rs/canvas');
const Wk = require('./_s02_walk');   // yalnız kol IK (reach) için
const { seg, E, lerp, clamp, rgba, mix, shade, TAU, rng } = C;
const d = C.deg;

const G = 1250;            // canlıların durduğu yer çizgisi (dünya)
const HORIZ = 1050;
const MANX = 540, MANH = 400;
const CSC = 1.25;          // canlı ölçeği (ön sıra); arka sıra 0.9 katı
const LA = -2.3;
const SS = 1.25;
let LAYER = null;
// içten dışa açılır; tx: "en yükseği"nde toplanacakları yer
const SLOTS = [
  { kind: 'gazelle', x: 418, tx: 436, dir: 1, pop: 18.68, row: 0 },
  { kind: 'sheep', x: 690, tx: 652, dir: -1, pop: 18.77, row: 0 },
  { kind: 'bird', x: 304, tx: 304, dir: 1, pop: 18.87, row: 1 },
  { kind: 'rabbit', x: 818, tx: 770, dir: -1, pop: 18.96, row: 0 },
  { kind: 'bee', x: 222, tx: 222, dir: 1, pop: 19.05, row: 1 },
  { kind: 'fish', x: 846, tx: 846, dir: -1, pop: 19.13, row: 1 },
  { kind: 'ladybug', x: 252, tx: 300, dir: 1, pop: 19.22, row: 0 },
  { kind: 'butterfly', x: 742, tx: 742, dir: -1, pop: 19.3, row: 1 },
];
const ROWY = [0, -64], ROWS = [1, 0.9];
const TURN0 = 19.4, TURNDT = 0.05;      // "en mükemmeli": canlılar adama döner
const REACH0 = 20.86, REACH1 = 21.3;   // "en yükseği": dik durur, elini nazikçe uzatır
const GATHER0 = 20.98;                  // canlılar toplanır

// ---------- önbellekli katmanlar ----------
function skyCv() {
  const w = C.W + 160, h = HORIZ + 80;
  return L.hcache('s06sky', w, h, SS, (x) => {
    x.fillStyle = P.UNDERPAINT; x.fillRect(0, 0, w, h);
    P.bandFill(x, null, { x0: 0, y0: 0, x1: w, y1: h, w, h }, ['#131A58', '#1C2C82', '#2848A0', '#3264AE', '#5688B8', '#94B6C4', '#EACFA0'], { seed: 61, wMin: 22, wMax: 42, lMin: 90, lMax: 280, stops: [0, 0.18, 0.36, 0.55, 0.74, 0.9, 1] });
    R.stars(x, w, 640, 34, 63, 0, { maxY: 0.85 });
    L.cloud2(x, 930, 520, 56, 7, { base: '#B8B0D8', dark: '#64629E', light: '#F2D4C6', lightAng: -2.6, curl: '#F4DED4', curlA: 0.5 });
    // ay (sol üstte, solgun)
    P.glow(x, 320, 260, 150, '#CFE0FF', 0.3);
    P.toneShape(x, P.ellipsePts(320, 260, 36, 36, 36), { base: '#F3EED8', dark: '#C9C2B0', light: '#FFFFF4', rim: false, lightAng: -0.6, shadowW: 0.1, lightW: 0.04, texture: 0.35, seed: 64 });
  });
}
function groundCv() {
  const w = C.W + 160, y0 = HORIZ - 110, h = C.H + 120 - y0;
  return L.hcache('s06ground', w, h, SS, (x) => {
    x.translate(0, -y0);
    // uzak tepeler (iki kat) + servi siluetleri
    const far = []; for (let i = 0; i <= 60; i++) { const u = i / 60; far.push([u * w, HORIZ - 52 - 34 * Math.sin(u * 5.2 + 0.6) - 14 * Math.sin(u * 13 + 2)]); }
    P.toneShape(x, far.concat([[w, HORIZ + 40], [0, HORIZ + 40]]), { base: '#4A5A9E', dark: '#3A4886', light: '#6474B4', seed: 65, shadowW: 0.02, lightW: 0.01, dabs: 12, rimW: 4 });
    const r0 = rng(66);
    for (let i = 0; i < 7; i++) { const cx = r0.range(30, w - 30), k = Math.round(cx / w * 60); R.cypress(x, cx, far[k][1] + 18, r0.range(70, 110), r0.int(1, 99), { base: '#334A7E', dark: '#25366A', light: '#4A62A0' }); }
    const mid = []; for (let i = 0; i <= 60; i++) { const u = i / 60; mid.push([u * w, HORIZ - 14 * Math.sin(u * 3.4 + 2.2) - 8 * Math.sin(u * 9 + 1)]); }
    P.toneShape(x, mid.concat([[w, HORIZ + 60], [0, HORIZ + 60]]), { base: '#3E7A86', dark: '#2E6474', light: '#5A96A0', seed: 67, shadowW: 0.02, lightW: 0.01, dabs: 12, rimW: 4 });
    // çayır
    const gt = []; for (let i = 0; i <= 60; i++) { const u = i / 60; gt.push([u * w, HORIZ + 30 + 5 * Math.sin(u * 5 + 0.3)]); }
    const g = gt.concat([[w, C.H + 120], [0, C.H + 120]]);
    x.save(); x.strokeStyle = P.UNDERPAINT; x.lineWidth = 6; x.setLineDash([110, 60, 40, 90]); x.stroke(P.pathOf(gt, false)); x.restore();
    x.save(); x.clip(P.pathOf(g)); x.fillStyle = '#3F8466'; x.fillRect(0, HORIZ, w, 1000); x.restore();
    P.bandFill(x, P.pathOf(g), { x0: 0, y0: HORIZ + 20, x1: w, y1: C.H + 120, w, h: C.H + 100 - HORIZ }, ['#6FAE84', '#4E9672', '#3B7C64', '#2E6658', '#26554E'], { seed: 68, wMin: 16, wMax: 32, lMin: 80, lMax: 260, stops: [0, 0.12, 0.3, 0.6, 1] });
    const r = rng(69);
    for (let i = 0; i < 14; i++) { const k = r.int(2, 56), p0 = gt[k], p1 = gt[k + 2]; P.stroke(x, p0[0], p0[1] + 9, p1[0], p1[1] + 9, r.range(7, 12), '#8EC48A', r.int(1, 1e9), { detail: 0.5 }); }
    for (let i = 0; i < 16; i++) { const gx = r.range(20, w - 20); R.grass(x, gx, r.range(HORIZ + 60, 1240), r.range(18, 30), r.int(1, 999), { c1: '#2E6658', c2: '#6FAE84' }); }
    for (let i = 0; i < 10; i++) { const gx = r.range(20, w - 20); R.grass(x, gx, r.range(1330, 1800), r.range(26, 40), r.int(1, 999), { c1: '#26554E', c2: '#4E9672' }); }
  });
}
// ön plan çimenleri (ekran uzayında; uçları y≥1680)
function fgCv() {
  return L.hcache('s06fg', C.W + 80, 420, 1, (x) => {
    const r = rng(95);
    for (let i = 0; i < 26; i++) {
      const side = i % 2 ? 1 : -1;
      const gx = side < 0 ? r.range(-20, 330) : r.range(790, C.W + 100);
      R.grass(x, gx, r.range(330, 420), r.range(120, 230), r.int(1, 999), { c1: r.chance(0.5) ? '#173C3A' : '#1E4A44', c2: '#2C5E52', n: 6, wind: side * 0.15 });
    }
    for (let i = 0; i < 5; i++) { const gx = i % 2 ? r.range(840, 1060) : r.range(30, 260); R.flower(x, gx, r.range(200, 300), r.range(14, 20), r.int(1, 999), { color: '#D8D2EE', dark: '#7C74A8', inner: '#E8B23A' }); }
  });
}


// ---------- adam ----------
const STANDP = M.pose({ torso: d(3), neck: d(4), head: d(7), armN: d(3), elbowN: d(12), handN: d(6), armF: d(-5), elbowF: d(10), eye: 1, mouth: 0.05 });
const WARMP = M.pose({ torso: d(1), neck: d(3), head: d(10), armN: d(5), elbowN: d(16), handN: d(4), armF: d(-6), elbowF: d(14), eye: 0.95, mouth: 0.4, brow: -0.25 });
function manPose(t) {
  let p = M.lerpPose(STANDP, WARMP, E.inOutCubic(seg(t, 19.45, 19.95)));
  // "en yükseği": dimdik (göğüs açık, baş dik), yakın el avuç yukarı öne uzanır
  const up = E.inOutCubic(seg(t, REACH0, REACH1));
  p.torso -= d(3) * up; p.head -= d(6) * up; p.neck -= d(1) * up;
  const brth = Math.sin(t * 2.3);
  p.torso += d(0.6) * brth; p.py += 0.002 * brth;
  const rk = E.inOutSine(seg(t, REACH0, REACH1));
  if (rk > 0) p = Wk.reach(p, [0.33, -0.62 + 0.004 * Math.sin(t * 1.7)], 'N', rk, d(100));
  p.head += d(10) * E.inOutSine(seg(t, 21.45, 21.8));   // parmağındaki kelebeğe bakar
  return p;
}

// ---------- ateş böcekleri ----------
function fireflies(ctx, t, a) {
  const r = rng(91);
  for (let i = 0; i < 12; i++) {
    const bx = r.range(40, 1040), by = r.range(700, 1180), sp = r.range(0.25, 0.5), ph = r.range(0, TAU);
    const x = bx + Math.sin(t * sp + ph) * 40, y = by + Math.sin(t * sp * 1.3 + ph * 2) * 26;
    const fl = (0.5 + 0.5 * Math.sin(t * r.range(2, 4) + ph)) * a;
    if (fl < 0.05) continue;
    P.glow(ctx, x, y, 16, '#FFE27A', 0.5 * fl);
    ctx.fillStyle = rgba('#FFF6C8', 0.9 * fl); ctx.beginPath(); ctx.arc(x, y, 2.4, 0, TAU); ctx.fill();
  }
}

// pop anında küçük toz halkası ve parıltı
function popBurst(ctx, x, y, t, t0, w) {
  // yalnız birkaç küçük parıltı (yerde halka yok)
  const u = seg(t, t0, t0 + 0.5);
  if (u <= 0 || u >= 1) return;
  const a = 1 - u;
  const r = rng(Math.round(x));
  for (let i = 0; i < 4; i++) {
    const ang = -Math.PI / 2 + r.range(-1.1, 1.1), dist = w * (0.35 + 0.6 * E.outCubic(u)) * r.range(0.6, 1);
    R.sparkle(ctx, x + Math.cos(ang) * dist, y - w * 0.45 + Math.sin(ang) * dist * 0.8, r.range(4, 8) * a, a * 0.9, '#FFF3C8');
  }
}


module.exports = {
  draw(ctx, t) {
    // kamera: gökten çayıra eğiliş → adamın yakın planı → canlılar belirirken geri çekilme → hafif yaklaşma
    const down = E.inOutSine(seg(t, 16.9, 18.3));
    const back = E.inOutSine(seg(t, 18.5, 19.42));
    const hold = E.inOutSine(seg(t, 19.4, 22.1));
    const zoom = lerp(lerp(1.5, 1.75, down), 1.42, back) + 0.02 * hold;
    const cy = lerp(lerp(780, 1079, down), 1060, back) - 6 * hold;
    const cx = 540;
    const [bx, by] = R.breathe(t, 3, 61);
    ctx.save();
    R.camera(ctx, { zoom, cx: cx + bx, cy: cy + by });
    ctx.drawImage(skyCv(), -80, -80, C.W + 160, HORIZ + 80);
    const gy0 = HORIZ - 110; ctx.drawImage(groundCv(), -80, gy0, C.W + 160, C.H + 120 - gy0);
    const p = manPose(t);
    const sk = M.skeleton(p, MANH);
    const W = (q) => M.toWorld(q, { x: MANX, y: G, dir: 1 }, sk, p);
    const tip = W(sk.armN.tip);
    const later = [];
    const drawSlot = (i) => {
      const s = SLOTS[i];
      const k = C.pop(t, s.pop, 0.42, 2.0);
      if (k <= 0.001) return;
      const B = K.BEINGS[s.kind];
      const sc = CSC * ROWS[s.row], gy = G + ROWY[s.row];
      ctx.save(); ctx.translate(s.x, gy); ctx.scale(k * sc, k * sc); ctx.translate(-s.x, -gy); K.tuft(ctx, s.x, gy, B.tw, 'dusk', B.seed); ctx.restore();
      popBurst(ctx, s.x, gy, t, s.pop, B.tw * sc);
      // "en mükemmeli": dışa bakarken adama döner (yatay basılıp çevrilir; fanus çevrilmez, yalnız balık döner)
      const tu = seg(t, TURN0 + i * TURNDT, TURN0 + i * TURNDT + 0.24);
      const flip = s.kind !== 'fish';
      const facing = tu < 0.5 ? -s.dir : s.dir;
      const squash = flip ? Math.max(0.5, Math.abs(Math.cos(Math.PI * tu))) : 1;   // incelip çizgiye dönmesin; dönüş sıçramanın tepesinde
      const hop = Math.sin(Math.PI * tu) * 16;
      // "en yükseği": yanına sokulurlar
      const gk = E.inOutSine(seg(t, GATHER0 + i * 0.06, GATHER0 + i * 0.06 + 0.7));
      const x = lerp(s.x, s.tx, gk);
      const moving = Math.abs(s.tx - s.x) > 5;
      const off = moving ? E.smooth(seg(gk, 0, 0.35)) : 0;
      let y = gy - B.tw * sc * 0.15 * (1 - off) * Math.max(0, k) - hop;   // pop anında ayaklar kaideyle birlikte büyür (havada durmaz)
      const look = clamp(0.6 * E.inOutSine(seg(t, TURN0 + 0.15 + i * TURNDT, TURN0 + 0.55 + i * TURNDT)) + 0.35 * E.inOutSine(seg(t, 20.95 + i * 0.04, 21.4 + i * 0.04))
        + 0.1 * Math.sin(t * 2.3 + i * 1.7) * C.win(t, 19.9, 20.9, 0.3, 0.2));
      const o = { t, dir: facing, look, pop: k, scale: sc, la: LA, pal: 'dusk', tuft: false };
      if (s.kind === 'rabbit' && moving && gk > 0 && gk < 1) y -= Math.abs(Math.sin(gk * Math.PI * 3)) * 30;
      if ((s.kind === 'sheep' || s.kind === 'gazelle') && gk > 0 && gk < 1) { o.walk = (x - s.x) / (B.s * sc * 0.16); o.walkAmp = 0.38; }
      if (s.kind === 'ladybug') o.t = t + gk * 2;
      if (s.kind === 'bee') o.orbit = 0.35 * C.win(t, 19.7, 22.3, 0.35, 0.3);
      if (s.kind === 'bird') {
        // kuş adamın omzunun üstüne uçup konar
        const fk = seg(t, 21.05, 21.5);
        if (fk > 0) {
          const fw = [Math.cos(p.torso), Math.sin(p.torso)];
          const sh = W([sk.sh[0] - fw[0] * 0.075 * MANH, sk.sh[1] - fw[1] * 0.075 * MANH - 0.012 * MANH]);
          const bs = B.s * sc;
          const ex = lerp(s.x, sh[0], E.inOutSine(fk)), ey = lerp(y, sh[1], E.inOutSine(fk)) - Math.sin(Math.PI * fk) * 70;
          later.push(() => {
            if (fk < 1) L.bird(ctx, ex, ey - bs * 0.31, bs, { col: L.BIRD_A, dir: 1, flap: t * TAU * 6.5, seed: 70, la: LA });
            else K.bird(ctx, ex, ey, bs * 0.85, { t, dir: 1, look: 0.15, la: LA, phase: 4 });
          });
          return;
        }
      }
      if (s.kind === 'fish') {
        // küçük gölet (fanus yok): balık su altında döner, "en mükemmeli"nde adama doğru sıçrar; "en yükseği"nde başını çıkarır
        const pw = 64 * k * sc, ph = 20 * k * sc, cy0 = gy - 4;
        const pond = P.ellipsePts(x, cy0, pw, ph, 40);
        P.toneShape(ctx, P.ellipsePts(x, cy0 + 2, pw + 9, ph + 6, 40), { base: '#5E7A6A', dark: '#3A5A54', light: '#8AA886', seed: 640, rim: true, rimW: 2.5, shadowW: 0.2, dabs: 3, texture: 0.4 });
        P.toneShape(ctx, pond, { base: '#2E78B0', dark: '#1D4E8A', light: '#5FB2D2', lightAng: 1.2, seed: 641, rim: false, shadowW: 0.25, lightW: 0.2, dabs: 3, texture: 0.4, strokeAng: 0 });
        const jt = TURN0 + i * TURNDT, ju = seg(t, jt - 0.05, jt + 0.55);
        const pk = E.inOutSine(seg(t, 21.0, 21.35));
        ctx.save(); ctx.clip(P.pathOf(pond));
        if ((ju <= 0 || ju >= 1) && pk <= 0) {
          const a = t * 1.3;
          K.fish(ctx, x + Math.cos(a) * pw * 0.45 * (1 - pk), cy0 + Math.sin(a) * ph * 0.35, 30 * sc * k, { sx: lerp(clamp(-Math.sin(a) * 3, -1, 1), -1, pk), rot: 0, wag: Math.sin(t * 9) });
        }
        ctx.restore();
        // su halkaları
        for (let j = 0; j < 2; j++) { const v = (t * 0.5 + j * 0.5) % 1; ctx.strokeStyle = rgba('#CFEFF6', 0.5 * (1 - v)); ctx.lineWidth = 1.6; ctx.beginPath(); ctx.ellipse(x - pw * 0.2, cy0, pw * 0.25 * (0.3 + v), ph * 0.25 * (0.3 + v), 0, 0, TAU); ctx.stroke(); }
        // kenar taşları ve sazlar
        for (const [u, rr] of [[-0.95, 9], [0.9, 8], [-0.4, 7], [0.55, 6]]) P.toneShape(ctx, P.ellipsePts(x + u * pw, cy0 + ph * (Math.abs(u) > 0.8 ? 0.3 : 0.9), rr * sc, rr * sc * 0.7, 12), { base: '#B4A2C8', dark: '#6E5480', light: '#E8DCF0', rim: false, shadowW: 0.3, dabs: 0, highlights: 1, texture: 0.2, seed: 650 + rr });
        R.grass(ctx, x + pw * 0.85, cy0 - ph * 0.2, 30 * sc * k, 655, { c1: '#2E7A52', c2: '#8CC85A', n: 5 });
        if (ju > 0 && ju < 1) {
          // sıçrayış: adama doğru kısa yay, döner ve suya geri dalar
          const jx = x - ju * 50 * sc, jy = cy0 - Math.sin(Math.PI * ju) * 70 * sc;
          K.fish(ctx, jx, jy, 30 * sc, { sx: -1, rot: lerp(0.9, -0.9, ju), wag: Math.sin(t * 12) });
          if (ju > 0.85) for (let q = 0; q < 5; q++) { const a = -Math.PI / 2 + (q - 2) * 0.5; ctx.fillStyle = rgba('#CFEFF6', 0.8); ctx.beginPath(); ctx.arc(x - 50 * sc + Math.cos(a) * 14 * (ju - 0.85) * 20, cy0 - 4 + Math.sin(a) * 10 * (ju - 0.85) * 20, 2.5, 0, TAU); ctx.fill(); }
        }
        if (pk > 0 && (ju <= 0 || ju >= 1)) {
          // başını sudan çıkarıp adama bakar
          ctx.save(); ctx.beginPath(); ctx.rect(x - pw * 2, cy0 - 200, pw * 4, 200 + ph * 0.1); ctx.clip();
          K.fish(ctx, x - pw * 0.35, cy0 + 14 * sc - pk * 16 * sc, 30 * sc, { sx: -1, rot: -1.0, wag: 0.3 * Math.sin(t * 6) });
          ctx.restore();
        }
        return;
      }
      if (s.kind === 'butterfly') {
        // kelebek çiçeğinden kalkıp adamın uzattığı parmağın ucuna konar
        K.stemFlower(ctx, s.x, y + 3, B.tw * sc * 0.5, 13, B.seed, { t });
        const fk = E.inOutSine(seg(t, 21.0, 21.55));
        const top = [s.x, y - B.tw * sc * 0.5 - 24];
        const bxp = lerp(top[0], tip[0] - 4, fk) + Math.sin(Math.PI * fk) * 40, byp = lerp(top[1], tip[1] - 16, fk) - Math.sin(Math.PI * fk) * 80;
        later.push(() => K.butterfly(ctx, bxp, byp, B.s * sc * k * (fk >= 1 ? 0.9 : 1), { t, fly: fk > 0.02 && fk < 1 ? 1 : 0, phase: 1.3, rot: fk >= 1 ? 0 : Math.sin(t * 2) * 0.2 }));
        return;
      }
      const draw1 = () => { ctx.save(); ctx.translate(x, 0); ctx.scale(squash, 1); ctx.translate(-x, 0); K.drawBeing(ctx, s.kind, x, y, o); ctx.restore(); };
      if (s.row === 0) later.push(draw1); else draw1();
    };
    // arka sıra → adam → ön sıra
    for (let i = 0; i < SLOTS.length; i++) if (SLOTS[i].row === 1) drawSlot(i);
    const front = [];
    for (let i = 0; i < SLOTS.length; i++) if (SLOTS[i].row === 0) drawSlot(i);
    front.push(...later.splice(0));
    // adam: sade açılma (büyüme/halka yok)
    const ma = E.smooth(seg(t, 17.9, 18.3));
    if (ma > 0.001) {
      ctx.fillStyle = rgba('#1E1A40', 0.28 * ma); ctx.beginPath(); ctx.ellipse(MANX + 10, G + 2, 54, 8, 0, 0, TAU); ctx.fill();
      if (ma >= 0.999) M.drawMan(ctx, p, { x: MANX, y: G, h: MANH, dir: 1, light: LA });
      else {
        // saydam uzuvlar üst üste binmesin: önce ayrı katmana çiz, sonra bütün olarak aç
        if (!LAYER) LAYER = createCanvas(C.W, C.H);
        const lx = LAYER.getContext('2d');
        lx.setTransform(1, 0, 0, 1, 0, 0); lx.clearRect(0, 0, C.W, C.H); lx.setTransform(ctx.getTransform());
        M.drawMan(lx, p, { x: MANX, y: G + (1 - ma) * 6, h: MANH, dir: 1, light: LA });
        ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = ma; ctx.drawImage(LAYER, 0, 0); ctx.restore();
      }
    }
    for (const f of front) f();
    fireflies(ctx, t, 1);
    ctx.restore();
    // ön plan: koyu çimen öbekleri (anlam bandının altında kalır)
    const fdy = (1060 - cy) * 1.8 + 30;
    if (fdy < 420) { ctx.save(); ctx.translate(0, fdy); ctx.drawImage(fgCv(), -40, 1560, C.W + 80, 420); ctx.restore(); }
  },
  sfx: [
    { t: 17.95, type: 'rustle', gain: 0.14 },
    { t: 18.68, type: 'sparkle', gain: 0.24 },
    { t: 19.42, type: 'rustle', gain: 0.24 },
    { t: 21.0, type: 'birds', gain: 0.16 },
  ],
};
